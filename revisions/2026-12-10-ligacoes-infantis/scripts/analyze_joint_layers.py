"""Raster local nominal extrusion footprints around each capsule in each plane. Approximate, not physical."""
import collections,json,math,re,sys,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
spec=json.loads(Path(sys.argv[1]).read_text())['connections']; ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};pat=re.compile(r'([XYEIJ])(-?\d*\.?\d+)');report={};pitch=.10
for arg in sys.argv[3:]:
 name,path=arg.split('=',1)
 with zipfile.ZipFile(path) as z:
  meta=ET.fromstring(z.read('Metadata/model_settings.config'));ob=meta.find('object');part={x.get('key'):x.get('value') for x in ob.find('part').findall('metadata')};off=np.array([float(part.get('source_offset_'+k,0)) for k in ('x','y','z')]);root=ET.fromstring(z.read('3D/3dmodel.model'));obj=root.find('.//m:resources/m:object',ns);ca=np.array(list(map(float,obj.find('.//m:component',ns).get('transform').split())));ba=np.array(list(map(float,root.find('.//m:build/m:item',ns).get('transform').split())))
  js=[]
  for s in spec:
   ends=np.array([s['endpoint_a_mm'],s['endpoint_b_mm']]);ends=((ends-off)@ca[:9].reshape(3,3)+ca[9:])@ba[:9].reshape(3,3)+ba[9:];rad=s['radius_mm'];lo=ends[:,:2].min(axis=0)-2.5;hi=ends[:,:2].max(axis=0)+2.5;shape=np.ceil((hi-lo)/pitch).astype(int)+1
   js.append({'name':s['name'],'ends':ends,'r':rad,'lo':lo,'hi':hi,'shape':shape,'layers':{}})
  feature='';x=y=None;zheight=0.;width=.42
  for raw in z.open('Metadata/plate_1.gcode'):
   s=raw.decode(errors='replace')
   if s.startswith('; Z_HEIGHT:'):zheight=float(s.split(':',1)[1]);continue
   if s.startswith('; LINE_WIDTH:'):
    try:width=float(s.split(':',1)[1].split()[0])
    except:pass
    continue
   if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
   if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
   d={k:float(v) for k,v in pat.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
   if d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and not feature.startswith(('Support','Custom','Brim','Skirt')) and ('X' in d or 'Y' in d):
    for j in js:
     e=j['ends'];r=j['r'];lo=j['lo'];hi=j['hi']
     # Only layers intersecting both endpoint balls are useful for a local path-connectivity screen.
     if abs(zheight-e[0,2])>r or abs(zheight-e[1,2])>r:continue
     # Conservative bounds: allow for arc curvature with 2mm margin.
     if max(x,nx)<lo[0]-2 or min(x,nx)>hi[0]+2 or max(y,ny)<lo[1]-2 or min(y,ny)>hi[1]+2:continue
     arc=s.startswith(('G2 ','G3 ')) and ('I' in d or 'J' in d)
     if arc:
      cx=x+d.get('I',0);cy=y+d.get('J',0);rr=math.hypot(x-cx,y-cy);a=math.atan2(y-cy,x-cx);b=math.atan2(ny-cy,nx-cx);delta=(b-a)%(2*math.pi) if s.startswith('G3 ') else -((a-b)%(2*math.pi));delta=delta if abs(delta)>1e-8 else 2*math.pi;steps=max(1,math.ceil(rr*abs(delta)/.08));t=np.linspace(0,1,steps+1);xx=cx+rr*np.cos(a+t*delta);yy=cy+rr*np.sin(a+t*delta)
     else:
      steps=max(1,math.ceil(math.hypot(nx-x,ny-y)/.08));t=np.linspace(0,1,steps+1);xx=x+t*(nx-x);yy=y+t*(ny-y)
     ind=np.column_stack(((xx-lo[0])/pitch,(yy-lo[1])/pitch)).round().astype(int);valid=(ind[:,0]>=0)&(ind[:,1]>=0)&(ind[:,0]<j['shape'][0])&(ind[:,1]<j['shape'][1]);ind=ind[valid]
     if not len(ind):continue
     # Disk rasterized per line at its nominal width; handles width changes without combining wrong sizes.
     img=j['layers'].setdefault(round(zheight,4),np.zeros(tuple(j['shape']),bool));rpx=int(math.ceil(width/(2*pitch)));offs=[(i,k) for i in range(-rpx,rpx+1) for k in range(-rpx,rpx+1) if i*i+k*k <= (width/(2*pitch))**2]
     for i,k in offs:
      xx2=ind[:,0]+i;yy2=ind[:,1]+k;ok=(xx2>=0)&(yy2>=0)&(xx2<j['shape'][0])&(yy2<j['shape'][1]);img[xx2[ok],yy2[ok]]=True
   x,y=nx,ny
  output=[]
  for j in js:
   rows=[];e=j['ends'];r=j['r'];lo=j['lo'];xx,yy=np.indices(tuple(j['shape']));wx=lo[0]+xx*pitch;wy=lo[1]+yy*pitch
   for zh,img in sorted(j['layers'].items()):
    lab,_=ndi.label(img,structure=np.ones((3,3),bool));z0=np.sqrt(max(0,r*r-(zh-e[0,2])**2));z1=np.sqrt(max(0,r*r-(zh-e[1,2])**2));a=(wx-e[0,0])**2+(wy-e[0,1])**2<=z0**2;b=(wx-e[1,0])**2+(wy-e[1,1])**2<=z1**2;la=set(lab[a])-{0};lb=set(lab[b])-{0};rows.append({'z_mm':zh,'endpoint_0_touched':bool(la),'endpoint_1_touched':bool(lb),'same_nominal_footprint':bool(la&lb)})
   output.append({'joint':j['name'],'candidate_layers':len(rows),'both_endpoint_footprints_touch':sum(x['same_nominal_footprint'] for x in rows),'layers':rows})
  report[name]=output
Path(sys.argv[2]).write_text(json.dumps({'method':'G-code extruding model path nominal XY footprints rasterized at 0.1mm, arcs sampled 0.08mm. For planes intersecting both endpoint spheres, test if same connected raster component meets both sphere cross sections. Only 2D nominal contact, not physical fusion, supporting layers, strength or proof of a separate bridge; original anatomy counts too.', 'results':report},indent=2))
for n,rows in report.items():print(n,[(r['joint'],r['both_endpoint_footprints_touch'],r['candidate_layers']) for r in rows])
