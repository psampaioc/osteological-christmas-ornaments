import os
#!/usr/bin/env python3
"""Coarse G-code centerline screen: flag extrusion in eyelet bore cores.

This approximates G2/G3 arcs by linear samples and treats nozzle moves as lines with no
width; it does not prove hole clearance or physical printability.
"""
import collections,json,math,re,sys,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
repo=Path(__file__).resolve().parents[3];project=Path(sys.argv[1]);out=Path(sys.argv[2]); ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
adult=np.array([[-0.169501028,-0.0480052919,0.984360144],[-0.0480052919,0.998029495,0.0404056901],[-0.984360144,-0.0404056901,-0.171471534]])
with zipfile.ZipFile(project) as z:
 r=ET.fromstring(z.read('Metadata/model_settings.config'));items={};plates={}
 for o in r.findall('object'):
  name=next(m.attrib.get('value') for m in o.findall('metadata') if m.attrib.get('key')=='name');part=o.find('part');p={m.attrib.get('key'):m.attrib.get('value') for m in part.findall('metadata')};items[o.attrib['id']]={'name':name,'offset':np.array([float(p['source_offset_'+k]) for k in ('x','y','z')])}
 for plate in r.findall('plate'):
  pid=next(m.attrib.get('value') for m in plate.findall('metadata') if m.attrib.get('key')=='plater_id');plates[int(pid)]=[{m.attrib.get('key'):m.attrib.get('value') for m in i.findall('metadata')}['object_id'] for i in plate.findall('model_instance')]
 root=ET.fromstring(z.read('3D/3dmodel.model'))
 for b in root.findall('.//m:build/m:item',ns):
  vals=list(map(float,b.attrib['transform'].split()));items[b.attrib['objectid']]['R']=np.array(vals[:9]).reshape(3,3).T;items[b.attrib['objectid']]['t']=np.array(vals[9:])
 reports={}
 for plate,ids in plates.items():
  probes=[]
  for id in ids:
   obj=items[id];stem=obj['name'].removesuffix('_scaled120_trial.stl');j=(Path(os.environ.get('ORNAMENT_TRIAL_DIR','/tmp/ornament120'))/'collection')/f'{stem}_qa.json'
   if stem=='upper_with_eyelet.stl':
    stem='infant_upper';c=np.array([3.440796508789063,26.7629,-5.008506088256837]);A=np.array([[1.,0.,0.],[0.,0.,-1.],[0.,1.,0.]])
   elif j.exists():
    d=json.loads(j.read_text());c=np.array(d['eyelet_center_mm']);A=adult if stem=='adult_cranium' else np.eye(3)
   else:continue
   center=obj['R']@(A@c-obj['offset'])+obj['t'];columns=math.ceil(math.sqrt(len(plates)));center-=np.array([220.*((plate-1)%columns),-220.*((plate-1)//columns),0.]);axis=obj['R']@A@np.array([0.,0.,1.]);probes.append({'name':stem,'center':center,'axis':axis,'hits':collections.Counter(),'examples':{}})
  feature='';x=y=None;zheight=0.;width=.45;layer_height=.12;pat=re.compile(r'([XYEIJ])(-?\d*\.?\d+)')
  for line in z.open(f'Metadata/plate_{plate}.gcode'):
   line=line.decode('utf-8','replace')
   if line.startswith('; Z_HEIGHT:'):zheight=float(line.split(':',1)[1]);continue
   if line.startswith('; LINE_WIDTH:'):
    try: width=float(line.split(':',1)[1].split()[0])
    except ValueError: pass
    continue
   if line.startswith('; LAYER_HEIGHT:'):
    try: layer_height=float(line.split(':',1)[1].split()[0])
    except ValueError: pass
    continue
   if line.startswith('; FEATURE:'):feature=line.split(':',1)[1].strip();continue
   if not line.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
   d={k:float(v) for k,v in pat.findall(line.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
   if d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and ('X' in d or 'Y' in d):
    arc=line.startswith(('G2 ','G3 ')) and ('I' in d or 'J' in d)
    if arc:
     acx=x+d.get('I',0);acy=y+d.get('J',0);radius=math.hypot(x-acx,y-acy);start=math.atan2(y-acy,x-acx);end=math.atan2(ny-acy,nx-acx)
     delta=(end-start)%(2*math.pi) if line.startswith('G3 ') else -((start-end)%(2*math.pi))
     if abs(delta)<1e-8:delta=(2*math.pi if line.startswith('G3 ') else -2*math.pi)
     steps=max(1,math.ceil(radius*abs(delta)/.08))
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
  reports[str(plate)]=[{'name':pr['name'],'center_mm':pr['center'].tolist(),'axis':pr['axis'].tolist(),'hits':dict(pr['hits']),'examples':pr['examples']} for pr in probes]
  print('plate',plate,[(pr['name'],dict(pr['hits'])) for pr in probes],flush=True)
 out.write_text(json.dumps({'method':'Conservative approximate screen for 0.8 mm thread core against nominal extrusion width and layer height within the eyelet depth; arc paths sampled at 0.08 mm; may flag false positives and does not check full access corridor or physical printing','plates':reports},indent=2))
