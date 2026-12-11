"""Approximate screen for model extrusion in new adult-jaw reinforcing rod; not proof of deposition/strength."""
import collections,json,math,re,sys,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];P=R/'revisions/2026-12-08-eight-ornaments';project=Path(sys.argv[1]);out=Path(sys.argv[2]);ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};q=json.loads((P/'qa/adult_jaw_extra_qa.json').read_text());a,b=map(np.array,q['endpoints']);radius=q['radius_mm'];hits=collections.Counter();examples={}
with zipfile.ZipFile(project) as z:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));obj=next(x for x in meta.findall('object') if any(m.attrib.get('key')=='name' and 'adult_complete_reinforced' in m.attrib.get('value','') for m in x.findall('metadata')));part={m.attrib.get('key'):m.attrib.get('value') for m in obj.find('part').findall('metadata')};off=np.array([float(part.get('source_offset_'+k,0)) for k in ('x','y','z')]);root=ET.fromstring(z.read('3D/3dmodel.model'));o=next(x for x in root.findall('.//m:resources/m:object',ns) if x.attrib['id']==obj.attrib['id']);comp=o.find('.//m:component',ns);ca=np.array(list(map(float,comp.attrib['transform'].split())));item=next(x for x in root.findall('.//m:build/m:item',ns) if x.attrib['objectid']==obj.attrib['id']);ba=np.array(list(map(float,item.attrib['transform'].split())));xf=lambda p:((p-off)@ca[:9].reshape(3,3)+ca[9:])@ba[:9].reshape(3,3)+ba[9:];a=xf(a);b=xf(b);v=b-a;vv=v@v
 feature='';x=y=None;zheight=0.;height=.12;pat=re.compile(r'([XYEIJ])(-?\d*\.?\d+)')
 for line in z.open('Metadata/plate_1.gcode'):
  line=line.decode('utf-8','replace')
  if line.startswith('; Z_HEIGHT:'):zheight=float(line.split(':',1)[1]);continue
  if line.startswith('; LAYER_HEIGHT:'):height=float(line.split(':',1)[1].split()[0]);continue
  if line.startswith('; FEATURE:'):feature=line.split(':',1)[1].strip();continue
  if not line.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(vv) for k,vv in pat.findall(line.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and ('X' in d or 'Y' in d):
   if zheight-height/2<min(a[2],b[2])-radius or zheight-height/2>max(a[2],b[2])+radius:x,y=nx,ny;continue
   arc=line.startswith(('G2 ','G3 ')) and ('I' in d or 'J' in d)
   if arc:
    cx=x+d.get('I',0);cy=y+d.get('J',0);rr=math.hypot(x-cx,y-cy);a0=math.atan2(y-cy,x-cx);a1=math.atan2(ny-cy,nx-cx);delta=(a1-a0)%(2*math.pi) if line.startswith('G3 ') else -((a0-a1)%(2*math.pi));delta=delta if abs(delta)>1e-8 else (2*math.pi if line.startswith('G3 ') else -2*math.pi);steps=max(1,math.ceil(rr*abs(delta)/.2))
   else:steps=max(1,math.ceil(math.hypot(nx-x,ny-y)/.2))
   for k in range(steps+1):
    t=k/steps;xx=cx+rr*math.cos(a0+t*delta) if arc else x+t*(nx-x);yy=cy+rr*math.sin(a0+t*delta) if arc else y+t*(ny-y);p=np.array([xx,yy,zheight-height/2]);u=(p-a)@v/vv
    if .05<=u<=.95 and np.linalg.norm(p-(a+u*v))<=radius-.25:hits[feature]+=1;examples.setdefault(feature,line.strip());break
  x,y=nx,ny
res={'method':'Sample G-code centerlines within nominal reinforcing rod; preexisting mesh may contribute, so not proof of structural deposition, bonding or strength.','axis_start_print_mm':a.tolist(),'axis_end_print_mm':b.tolist(),'radius_mm':radius,'hits':dict(hits),'examples':examples};out.write_text(json.dumps(res,indent=2));print(res)
