"""Measure length of support centerlines in approximate source-coordinate regions, incl arcs.
Proxies only; they do not prove a path enters a cavity, is removable or adequately supports.
"""
import json,re,zipfile,xml.etree.ElementTree as ET,math,sys
import numpy as np
from pathlib import Path
f=Path(sys.argv[1]);out=Path(sys.argv[2]);ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};pat=re.compile(r'([XYEIJ])(-?\d*\.?\d+)')
with zipfile.ZipFile(f) as z:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));ob=next(o for o in meta.findall('object') if any(m.get('key')=='name' and m.get('value')=='adult_complete.stl' for m in o.findall('metadata')));part={m.get('key'):m.get('value') for m in ob.find('part').findall('metadata')};off=np.array([float(part.get('source_offset_'+k,0)) for k in ('x','y','z')]);root=ET.fromstring(z.read('3D/3dmodel.model'));obj=next(o for o in root.findall('.//m:resources/m:object',ns) if o.get('id')==ob.get('id'));ca=np.array(list(map(float,obj.find('.//m:component',ns).get('transform').split())));ba=np.array(list(map(float,next(i for i in root.findall('.//m:build/m:item',ns) if i.get('objectid')==ob.get('id')).get('transform').split())));ic=np.linalg.inv(ca[:9].reshape(3,3));ib=np.linalg.inv(ba[:9].reshape(3,3));si=ET.fromstring(z.read('Metadata/slice_info.config'));oid=next(o.get('identify_id') for o in si.find('plate').findall('object') if o.get('name')=='adult_complete.stl');current='';feature='';x=y=None;zheight=0.;rows=[]
 for raw in z.open('Metadata/plate_1.gcode'):
  s=raw.decode(errors='replace')
  if s.startswith('; Z_HEIGHT:'):zheight=float(s.split(':',1)[1]);continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if s.startswith('; OBJECT_ID:'):current=s.split(':',1)[1].strip();continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in pat.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if current==oid and feature.startswith('Support') and d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and ('X' in d or 'Y' in d):
   arc=s.startswith(('G2 ','G3 ')) and ('I'in d or 'J'in d)
   if arc:
    cx=x+d.get('I',0);cy=y+d.get('J',0);r=math.hypot(x-cx,y-cy);a=math.atan2(y-cy,x-cx);b=math.atan2(ny-cy,nx-cx);delta=(b-a)%(2*math.pi) if s.startswith('G3 ') else -((a-b)%(2*math.pi));delta=delta if abs(delta)>1e-8 else 2*math.pi;n=max(1,math.ceil(r*abs(delta)/.5));t=(np.arange(n)+.5)/n;xx=cx+r*np.cos(a+t*delta);yy=cy+r*np.sin(a+t*delta)
   else:
    n=max(1,math.ceil(math.hypot(nx-x,ny-y)/.5));t=(np.arange(n)+.5)/n;xx=x+t*(nx-x);yy=y+t*(ny-y)
   rows.append(np.column_stack((xx,yy,np.full(n,zheight),np.full(n,d['E']/n))))
  x,y=nx,ny
p=np.concatenate(rows);src=((p[:,:3]-ba[9:])@ib-ca[9:])@ic+off
regions={'olho_esq':([-10.,-7.,25.],[7.,7.,9.]),'olho_dir':([10.,-7.,25.],[7.,7.,9.]),'boca':([0.,-32.,23.],[11.,3.,8.]),'interior_aproximado':([0.,7.,-4.],[12.,12.,12.])};d={'total_support_E_mm':round(float(p[:,3].sum()),2),'regions':{}}
for key,(c,r) in regions.items():
 m=(np.sum(((src-c)/r)**2,axis=1)<1);d['regions'][key]={'support_E_mm':round(float(p[m,3].sum()),2),'sampled_segments':int(m.sum()),'center':c,'radii':r}
d['method']='0.5mm approximate centerline samples, ellipsoids in source axes; not precise anatomical cavity boundaries or proof of path inside opening, nor support sufficiency.';out.write_text(json.dumps(d,indent=2));print(f.parent.name,d['total_support_E_mm'],{k:v['support_E_mm'] for k,v in d['regions'].items()})
