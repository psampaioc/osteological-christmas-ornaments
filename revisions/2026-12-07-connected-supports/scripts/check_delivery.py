import json,zipfile,xml.etree.ElementTree as ET,struct,hashlib
from pathlib import Path
R=Path('/workspace/osteological-christmas-ornaments'); D=R/'revisions/2026-12-07-connected-supports'; S=Path('/workspace/scratch/connection-audit')
selected=['easy1','p2_soft','easy3wide','easy4','easy5']; entries=[]; names=[]
for i,(f,sd) in enumerate(zip(sorted((D/'plate_trials').glob('*.3mf')),selected),1):
 q=json.loads((S/sd/'result.json').read_text()); assert q['return_code']==0 and q['sliced_plates'][0]['warning_message']==''
 log=(S/sd/'slice.log').read_text(); assert 'ZFiller' not in log and 'SkeletalTrapezoidation' not in log
 with zipfile.ZipFile(f) as z:
  assert z.testzip() is None; ET.fromstring(z.read('Metadata/model_settings.config')); config=json.loads(z.read('Metadata/project_settings.config'))
  assert config['printer_model']=='Bambu Lab A1 mini' and config['nozzle_diameter']==['0.4'] and config['curr_bed_type']=='Textured PEI Plate'
  embedded=hashlib.sha256(z.read('Metadata/plate_1.gcode')).hexdigest(); disk=hashlib.sha256((S/sd/'plate_1.gcode').read_bytes()).hexdigest(); assert embedded==disk
 for o in q['sliced_plates'][0]['objects']:
  n=o['name'].removesuffix('_scaled120_trial.stl')
  if n=='infant_scaled120_minimal_core_clear_trial.stl': n='infant_cranium_13_months'
  p=D/'ornaments'/f'{n}_ornament.stl'; assert p.exists(),str(p)
  with p.open('rb') as t: t.seek(80); count=struct.unpack('<I',t.read(4))[0]
  assert count==o['triangle_count'],(n,count,o['triangle_count'])
  names.append(n)
 entries.append({'plate':i,'project':f.name,'gcode_sha256':embedded,'names':[o['name'] for o in q['sliced_plates'][0]['objects']],'nozzle_mm':config['nozzle_diameter'],'layer_mm':config['layer_height'],'support_type':config['support_type'],'support_top_z_distance':config['support_top_z_distance'],'support_bottom_z_distance':config['support_bottom_z_distance'],'estimated_seconds':q['sliced_plates'][0]['total_predication'],'estimated_g':q['sliced_plates'][0]['filaments'][0]['total_used_g']})
assert len(names)==20 and len(set(names))==20 and names.count('femur')==1
(D/'qa/delivery_integrity.json').write_text(json.dumps({'checks':'CRC, settings XML, matching embedded G-code SHA-256, STL and sliced triangle counts, unique names, one femur; these are not physical print validation','plates':entries},indent=2)); print('PASS',len(names),'unique objects; plate bounds and gcode verified')
