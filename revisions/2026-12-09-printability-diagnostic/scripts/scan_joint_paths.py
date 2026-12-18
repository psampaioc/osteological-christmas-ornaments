"""Count model path presence near connector centers; not proof of load-bearing bonding."""
import collections,json,math,re,sys,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-09-minimal-recovery';ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};pat=re.compile(r'([XYEIJ])(-?\d*\.?\d+)')
for plate,qa,key in [('01_Cranio_Infantil_Teste','infant_jaw_r0_80','jaw_connectors'),('04_Bacia','pelvis','connectors'),('05_Cranio_Adulto','adult_complete','connectors')]:
 data=json.loads((D/'qa'/f'{qa}.json').read_text());js=data[key];centers=[]
 for c in js:
  if 'center_mm' in c:centers.append(c['center_mm'])
  else:centers.append([(a+b)/2 for a,b in zip(c['endpoint_a'],c['endpoint_b'])])
 with zipfile.ZipFile(D/'plates'/f'{plate}.3mf') as z:
  meta=ET.fromstring(z.read('Metadata/model_settings.config'));ob=meta.find('object');part={m.attrib.get('key'):m.attrib.get('value') for m in ob.find('part').findall('metadata')};off=np.array([float(part.get('source_offset_'+k,0)) for k in ('x','y','z')]);root=ET.fromstring(z.read('3D/3dmodel.model'));obj=root.find('.//m:resources/m:object',ns);ca=np.array(list(map(float,obj.find('.//m:component',ns).attrib['transform'].split())));ba=np.array(list(map(float,root.find('.//m:build/m:item',ns).attrib['transform'].split())));p=(np.array(centers)-off)@ca[:9].reshape(3,3)+ca[9:];p=p@ba[:9].reshape(3,3)+ba[9:];found=[collections.Counter() for _ in p];layer=[set() for _ in p];zheight=0.;feature='';x=y=None
  for raw in z.open('Metadata/plate_1.gcode'):
   s=raw.decode(errors='replace')
   if s.startswith('; Z_HEIGHT:'):zheight=float(s.split(':',1)[1]);continue
   if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
   if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
   d={k:float(v) for k,v in pat.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
   if d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and not feature.startswith(('Support','Custom','Brim','Skirt')) and ('X' in d or 'Y' in d):
    for i,pt in enumerate(p):
     radius=1.5 if plate!='01_Cranio_Infantil_Teste' else 1.0
     if abs(zheight-pt[2])>radius:continue
     # Conservative bounds; arc extrema not resolved, so hit count is approximate.
     if max(x,nx)<pt[0]-radius or min(x,nx)>pt[0]+radius or max(y,ny)<pt[1]-radius or min(y,ny)>pt[1]+radius:continue
     a=np.array([x,y]);b=np.array([nx,ny]);delta=b-a;t=np.clip(np.dot(pt[:2]-a,delta)/(np.dot(delta,delta)+1e-12),0,1);dist=np.linalg.norm(a+t*delta-pt[:2]);
     if dist<=radius:found[i][feature]+=1;layer[i].add(round(zheight,3))
   x,y=nx,ny
 results=[{'connector':j.get('name',j.get('parts')),'center_mesh_mm':c,'center_on_plate_mm':q.tolist(),'nearby_model_segments':dict(k),'n_layers':len(l),'z_min_max_mm':[min(l),max(l)] if l else None} for j,c,q,k,l in zip(js,centers,p,found,layer)]
 out={'method':'Nominal model path segments within about 1.0 mm (infant) or 1.5 mm (other) of connector center; endpoints approximated for curves; nearby original anatomy also counts. This cannot prove the connection has continuous paths, fusion, adhesion or strength.','results':results};path=R/'revisions/2026-12-09-printability-diagnostic/qa'/f'{qa}_joint_path_screen.json';path.write_text(json.dumps(out,indent=2));print(plate,[(x['connector'],x['n_layers'],x['nearby_model_segments']) for x in results],flush=True)
