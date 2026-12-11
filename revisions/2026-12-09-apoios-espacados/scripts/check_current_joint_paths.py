import collections,json,re,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3]; p=R/'revisions/2026-12-09-colecao-compacta/plates/Bandeja_02_Bacia_Cranio_Adulto.3mf'; ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}; pat=re.compile(r'([XYE])(-?\d*\.?\d+)')
data={'pelvis_complete.stl':json.loads((R/'revisions/2026-12-09-minimal-recovery/qa/pelvis.json').read_text())['connectors'],'adult_complete.stl':json.loads((R/'revisions/2026-12-09-minimal-recovery/qa/adult_complete.json').read_text())['connectors']}
with zipfile.ZipFile(p) as z:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));root=ET.fromstring(z.read('3D/3dmodel.model')); objs={o.get('id'):o for o in root.findall('.//m:resources/m:object',ns)};build={i.get('objectid'):i for i in root.findall('.//m:build/m:item',ns)};identify={}
 for ins in meta.findall('.//plate/model_instance'):
  m={x.get('key'):x.get('value') for x in ins.findall('metadata')};identify[m['object_id']]=m['identify_id']
 checks=[]
 for ob in meta.findall('object'):
  info={x.get('key'):x.get('value') for x in ob.findall('metadata')};name=info['name']; part={x.get('key'):x.get('value') for x in ob.find('part').findall('metadata')};off=np.array([float(part.get('source_offset_'+k,0)) for k in ('x','y','z')]);comp=objs[ob.get('id')].find('.//m:component',ns);ca=np.array(list(map(float,comp.get('transform').split())));ba=np.array(list(map(float,build[ob.get('id')].get('transform').split())))
  for joint in data[name]:
   center=np.array(joint['center_mm']);world=((center-off)@ca[:9].reshape(3,3)+ca[9:])@ba[:9].reshape(3,3)+ba[9:];checks.append({'object':name,'id':identify[ob.get('id')],'joint':joint.get('name',joint.get('parts')),'world_center':world,'layers':set(),'features':collections.Counter()})
 feature='';obj='';x=y=None;zheight=0
 for raw in z.open('Metadata/plate_1.gcode'):
  s=raw.decode(errors='replace')
  if s.startswith('; OBJECT_ID:'):obj=s.split(':',1)[1].strip();continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if s.startswith('; Z_HEIGHT:'):zheight=float(s.split(':',1)[1]);continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in pat.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and not feature.startswith(('Support','Custom','Brim','Skirt')) and ('X' in d or 'Y' in d):
   for c in checks:
    pt=c['world_center'];radius=1.5
    if obj!=c['id'] or abs(zheight-pt[2])>radius:continue
    if max(x,nx)<pt[0]-radius or min(x,nx)>pt[0]+radius or max(y,ny)<pt[1]-radius or min(y,ny)>pt[1]+radius:continue
    a=np.array([x,y]);b=np.array([nx,ny]);delta=b-a;t=np.clip(np.dot(pt[:2]-a,delta)/(np.dot(delta,delta)+1e-12),0,1)
    if np.linalg.norm(a+t*delta-pt[:2])<=radius:c['features'][feature]+=1;c['layers'].add(round(zheight,3))
  x,y=nx,ny
out=[]
for c in checks:
 layers=sorted(c['layers']);out.append({'object':c['object'],'joint':c['joint'],'center_on_plate_mm':c['world_center'].tolist(),'layers':len(layers),'feature_counts':dict(c['features']),'z_range':([min(layers),max(layers)] if layers else None)})
result={'method':'Current embedded G-code: model extrusion paths within 1.5mm of nominal joint center. Arcs approximated by chords; nearby original anatomy counts too. Presence is not proof of connectivity, bonding or strength.','results':out};Path('current_joint_paths.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
