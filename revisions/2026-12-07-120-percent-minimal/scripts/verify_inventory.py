import os
import json,zipfile,xml.etree.ElementTree as ET,struct,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-07-120-percent-minimal'; names=[];result=[]
for i in range(1,6):
 p=next((D/'plate_trials').glob(f'0{i}_*.3mf'))
 with zipfile.ZipFile(p) as z:
  root=ET.fromstring(z.read('Metadata/slice_info.config'));objs=root.findall('.//plate/object')
  for o in objs:
   name=o.attrib['name'].removesuffix('_scaled120_trial.stl')
   if 'infant_scaled120_minimal_core_clear_trial' in name:name='infant_cranium_13_months'
   f=D/'ornaments'/f'{name}_ornament.stl'
   if not f.exists():raise RuntimeError('missing STL for '+name)
   with open(f,'rb') as h:h.seek(80);n=struct.unpack('<I',h.read(4))[0]
   report=json.loads((Path(os.environ.get('ORNAMENT_TRIAL_DIR','/tmp/ornament120'))/(f'finalp{i}' if i<5 else 'minimal_textured')/'result.json').read_text());count=next(x['triangle_count'] for x in report['sliced_plates'][0]['objects'] if x['name']==o.attrib['name']);assert n==count,(name,n,count);item={'plate':i,'name':name,'stl_faces':n,'slicer_faces':count};result.append(item);names.append(name);print(item,flush=True)
assert len(names)==20 and len(set(names))==20 and names.count('femur')==1
(D/'qa/inventory.json').write_text(json.dumps(result,indent=2));print('Inventory distinct 20 and femur exactly once',flush=True)
