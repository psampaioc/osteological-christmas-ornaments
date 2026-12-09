"""Conservative approximate 0.8-mm thread-core vs nominal G-code extrusion screen.
The model-to-build transforms are read from the 3MF. Does not prove clearances,
access, removal, or physical printing. Potential false positives and negatives.
"""
import collections,json,math,re,sys,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];project=Path(sys.argv[1]);out=Path(sys.argv[2]);ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
centers={}
for name in ('femur','clavicle','axis_C2','vertebra_T6','sphenoid'):
 q=json.loads((R/'revisions/2026-12-07-120-percent-minimal/qa'/f'{name}_qa.json').read_text());centers[name]=np.array(q['eyelet_center_mm'])
centers['infant_cranium_13_months']=np.array(json.loads((R/'revisions/2026-12-09-minimal-recovery/qa/infant_jaw_r0_80.json').read_text())['eyelet_center_mm'])
centers['cranio_infantil_120_argola_5mm']=centers['infant_cranium_13_months']
centers['cranio_infantil_120_sem_bolinha']=centers['infant_cranium_13_months']
centers['adult_complete']=np.array(json.loads((R/'revisions/2026-12-07-adult-complete/qa/complete_skull.json').read_text())['eyelet_center_mm'])
centers['adult_complete_reinforced']=centers['adult_complete']
centers['pelvis_complete']=np.array(json.loads((R/'revisions/2026-12-07-full-pelvis/qa/pelvis.json').read_text())['eyelet_center_mm'])
with zipfile.ZipFile(project) as z:
 r=ET.fromstring(z.read('Metadata/model_settings.config'));items={};plates={}
 for o in r.findall('object'):
  name=next(m.attrib.get('value') for m in o.findall('metadata') if m.attrib.get('key')=='name');name=name.removesuffix('_scaled120_trial.stl').removesuffix('_ornament.stl').removesuffix('.stl');part={m.attrib.get('key'):m.attrib.get('value') for m in o.find('part').findall('metadata')};offset=np.array([float(part.get('source_offset_'+k,0)) for k in ('x','y','z')]);items[o.attrib['id']]={'name':name,'offset':offset}
 for plate in r.findall('plate'):
  pid=int(next(m.attrib.get('value') for m in plate.findall('metadata') if m.attrib.get('key')=='plater_id'));plates[pid]=[{m.attrib.get('key'):m.attrib.get('value') for m in i.findall('metadata')}['object_id'] for i in plate.findall('model_instance')]
 root=ET.fromstring(z.read('3D/3dmodel.model'));objs={o.attrib['id']:o for o in root.findall('.//m:resources/m:object',ns)}
 for b in root.findall('.//m:build/m:item',ns):
  oid=b.attrib['objectid'];comp=objs[oid].find('.//m:component',ns);ca=np.array(list(map(float,comp.attrib['transform'].split())));ba=np.array(list(map(float,b.attrib['transform'].split())));items[oid]['C']=ca;items[oid]['B']=ba
 reports={}
 for plate,ids in plates.items():
  probes=[]
  for oid in ids:
   obj=items[oid];name=obj['name'];assert name in centers,(name,centers.keys());ca=obj['C'];ba=obj['B'];center=((centers[name]-obj['offset'])@ca[:9].reshape(3,3)+ca[9:])@ba[:9].reshape(3,3)+ba[9:];columns=math.ceil(math.sqrt(len(plates)));center-=np.array([220.*((plate-1)%columns),-220.*((plate-1)//columns),0.]);axis=np.array([0.,0.,1.])@ca[:9].reshape(3,3)@ba[:9].reshape(3,3);axis/=np.linalg.norm(axis);probes.append({'name':name,'center':center,'axis':axis,'hits':collections.Counter(),'examples':{}})
  feature='';x=y=None;zheight=0.;width=.45;layer_height=.12;pat=re.compile(r'([XYEIJ])(-?\d*\.?\d+)')
  for line in z.open(f'Metadata/plate_{plate}.gcode'):
   line=line.decode('utf-8','replace')
   if line.startswith('; Z_HEIGHT:'):zheight=float(line.split(':',1)[1]);continue
   if line.startswith('; LINE_WIDTH:'):
    try:width=float(line.split(':',1)[1].split()[0])
    except ValueError:pass
    continue
   if line.startswith('; LAYER_HEIGHT:'):
    try:layer_height=float(line.split(':',1)[1].split()[0])
    except ValueError:pass
    continue
   if line.startswith('; FEATURE:'):feature=line.split(':',1)[1].strip();continue
   if not line.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
   d={k:float(v) for k,v in pat.findall(line.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
   if d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and ('X' in d or 'Y' in d):
    arc=line.startswith(('G2 ','G3 ')) and ('I' in d or 'J' in d)
    if arc:
     acx=x+d.get('I',0);acy=y+d.get('J',0);radius=math.hypot(x-acx,y-acy);start=math.atan2(y-acy,x-acx);end=math.atan2(ny-acy,nx-acx);delta=(end-start)%(2*math.pi) if line.startswith('G3 ') else -((start-end)%(2*math.pi));delta=delta if abs(delta)>1e-8 else (2*math.pi if line.startswith('G3 ') else -2*math.pi);steps=max(1,math.ceil(radius*abs(delta)/.08))
    else:steps=max(1,math.ceil(math.hypot(nx-x,ny-y)/.08))
    for pr in probes:
     c=pr['center'];a=pr['axis'];reach=2.2
     if abs(zheight-c[2])>reach:continue
     if arc:
      if abs(acx-c[0])>radius+reach or abs(acy-c[1])>radius+reach:continue
     elif max(x,nx)<c[0]-reach or min(x,nx)>c[0]+reach or max(y,ny)<c[1]-reach or min(y,ny)>c[1]+reach:continue
     for i in range(steps+1):
      t=i/steps;xx=acx+radius*math.cos(start+t*delta) if arc else x+t*(nx-x);yy=acy+radius*math.sin(start+t*delta) if arc else y+t*(ny-y);v=np.array([xx,yy,zheight])-c;ax=float(v@a);rad=float(np.linalg.norm(v-ax*a))
      if abs(ax)<1.0+layer_height/2 and rad<.4+width/2+layer_height/2:
       pr['hits'][feature]+=1;pr['examples'].setdefault(feature,{'z_mm':zheight,'line':line.strip()});break
   x,y=nx,ny
  reports[str(plate)]=[{'name':pr['name'],'center_mm':pr['center'].tolist(),'axis':pr['axis'].tolist(),'hits':dict(pr['hits']),'examples':pr['examples']} for pr in probes];print('plate',plate,[(p['name'],dict(p['hits'])) for p in probes],flush=True)
 out.write_text(json.dumps({'method':'Conservative approximate 0.8-mm thread-core, nominal line width, arcs sampled at 0.08 mm; not physical fit or whole access corridor.','plates':reports},indent=2))
