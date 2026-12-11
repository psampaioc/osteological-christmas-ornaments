import json,sys,zipfile,xml.etree.ElementTree as ET,re,math
import numpy as np
from scipy import ndimage
from pathlib import Path
joint=json.loads(Path(sys.argv[1]).read_text())[int(sys.argv[2])];output=Path(sys.argv[3]);paths=[sys.argv[4]];report={};pat=re.compile(r'([XYEIJ])(-?\d*\.?\d+)')
for path in paths:
 with zipfile.ZipFile(path) as z:
  meta=ET.fromstring(z.read('Metadata/model_settings.config'));ob=next(o for o in meta.findall('object') if any(x.get('key')=='name' and x.get('value')==joint['object'] for x in o.findall('metadata')));p={x.get('key'):x.get('value') for x in ob.find('part').findall('metadata')};off=np.array([float(p.get('source_offset_'+k,0)) for k in ('x','y','z')]);root=ET.fromstring(z.read('3D/3dmodel.model'));ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};resource=next(o for o in root.findall('.//m:resources/m:object',ns) if o.get('id')==ob.get('id'));item=next(i for i in root.findall('.//m:build/m:item',ns) if i.get('objectid')==ob.get('id'));ca=np.array(list(map(float,resource.find('.//m:component',ns).get('transform').split())));ba=np.array(list(map(float,item.get('transform').split())));ends=np.array(joint['endpoints']);ends=((ends-off)@ca[:9].reshape(3,3)+ca[9:])@ba[:9].reshape(3,3)+ba[9:];lo=ends.min(0)-1.5;hi=ends.max(0)+1.5;pitch=.1;loz=math.floor(lo[2]/.12)*.12;hi[2]=math.ceil(hi[2]/.12)*.12;lo[2]=loz;shape=np.ceil((hi-lo)/[pitch,pitch,.12]).astype(int)+2;vox=np.zeros(tuple(shape),bool);x=y=None;zv=0;feature='';width=.42;layers=set()
  for line in z.open('Metadata/plate_1.gcode'):
   s=line.decode(errors='replace')
   if s.startswith('; Z_HEIGHT:'):zv=float(s.split(':',1)[1]);continue
   if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
   if s.startswith('; LINE_WIDTH:'):
    try:width=float(s.split(':',1)[1].split()[0])
    except ValueError:pass
    continue
   if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
   d={k:float(v) for k,v in pat.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
   if d.get('E',0)>0 and x is not None and nx is not None and y is not None and ny is not None and not feature.startswith(('Support','Custom','Brim','Skirt')) and lo[2]-.06<=zv<=hi[2]+.06 and ('X' in d or 'Y' in d):
    arc=s.startswith(('G2 ','G3 ')) and ('I' in d or 'J' in d)
    if arc:
     cx=x+d.get('I',0);cy=y+d.get('J',0);rr=math.hypot(x-cx,y-cy);a=math.atan2(y-cy,x-cx);b=math.atan2(ny-cy,nx-cx);dd=(b-a)%(2*math.pi) if s.startswith('G3 ') else -((a-b)%(2*math.pi));dd=dd if abs(dd)>1e-8 else 2*math.pi;ts=np.linspace(0,1,max(2,math.ceil(rr*abs(dd)/.05)+1));xx=cx+rr*np.cos(a+ts*dd);yy=cy+rr*np.sin(a+ts*dd)
    else:
     if max(x,nx)<lo[0]-1 or min(x,nx)>hi[0]+1 or max(y,ny)<lo[1]-1 or min(y,ny)>hi[1]+1:x,y=nx,ny;continue
     ts=np.linspace(0,1,max(2,math.ceil(math.hypot(nx-x,ny-y)/.05)+1));xx=x+ts*(nx-x);yy=y+ts*(ny-y)
    ix=np.rint((xx-lo[0])/pitch).astype(int);iy=np.rint((yy-lo[1])/pitch).astype(int);iz=int(round((zv-lo[2])/.12));rad=math.ceil(width/(2*pitch));
    for dx in range(-rad,rad+1):
     for dy in range(-rad,rad+1):
      if dx*dx+dy*dy>(width/(2*pitch))**2:continue
      X=ix+dx;Y=iy+dy;valid=(X>=0)&(X<shape[0])&(Y>=0)&(Y<shape[1]);
      if 0<=iz<shape[2]:vox[X[valid],Y[valid],iz]=True;layers.add(round(zv,3))
   x,y=nx,ny
  grid=np.indices(tuple(shape));coords=np.stack([lo[0]+grid[0]*pitch,lo[1]+grid[1]*pitch,lo[2]+grid[2]*.12],axis=-1);seeds=[np.sum((coords-e)**2,axis=-1)<=joint['radius']**2 for e in ends];out={}
  for conn in [1,3]:
   labels,_=ndimage.label(vox,structure=ndimage.generate_binary_structure(3,conn));left=set(labels[seeds[0]])-{0};right=set(labels[seeds[1]])-{0};out[str(conn)]={'first_touched':bool(left),'second_touched':bool(right),'same_component':bool(left&right)}
  report[Path(path).name]={'endpoints_build_mm':ends.tolist(),'layers_sampled':len(layers),'occupancy_voxels':int(vox.sum()),'connectivity':out};print(path,report[Path(path).name],flush=True)
output.write_text(json.dumps({'method':'Nominal model extrusion paths, sampled 0.05mm, raster XY 0.1mm and Z 0.12mm; local component test for endpoint balls. This is approximate, not proof of layer fusion or strength and may include original anatomy.', 'results':report},indent=2))
