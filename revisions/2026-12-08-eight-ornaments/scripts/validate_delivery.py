import json,zipfile,xml.etree.ElementTree as ET,hashlib,struct
from pathlib import Path
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-08-eight-ornaments';S=Path('/workspace/scratch/eight');selected={'01':('/workspace/scratch/connection-audit/easy5','infant_cranium_13_months.stl'),'02':(str(S/'longbones_blocked'),None),'03':(str(S/'vertebrae_blocked_pattern'),None),'04':(str(S/'pelvis_flat_textured'),None),'05':(str(S/'adult_textured'),None)};results=[];names=[]
def local_name(s):
 return s.removesuffix('_scaled120_trial.stl').removesuffix('_ornament.stl').removesuffix('.stl')
for n in ('01','02','03','04','05'):
 f=next((D/'plates').glob(n+'_*.3mf')); d=Path(selected[n][0]);q=json.loads((d/'result.json').read_text());assert q['return_code']==0 and len(q['sliced_plates'])==1 and not q['sliced_plates'][0]['warning_message'],(n,q.get('error_string'),q.get('sliced_plates'));log=(d/'slice.log').read_text();assert 'ZFiller' not in log and 'SkeletalTrapezoidation' not in log,n
 with zipfile.ZipFile(f) as z:
  assert z.testzip() is None;ET.fromstring(z.read('Metadata/model_settings.config'));cfg=json.loads(z.read('Metadata/project_settings.config'));assert cfg['printer_model']=='Bambu Lab A1 mini' and cfg['nozzle_diameter']==['0.4'] and cfg['curr_bed_type']=='Textured PEI Plate' and cfg['enable_support']=='1',n;g=z.read('Metadata/plate_1.gcode');sha=hashlib.sha256(g).hexdigest();assert sha==hashlib.sha256((d/'plate_1.gcode').read_bytes()).hexdigest(),n
  features={};texts=g.decode(errors='replace')
  for line in texts.splitlines():
   if line.startswith('; FEATURE:'):key=line.split(':',1)[1].strip();features[key]=features.get(key,0)+1
  assert any('Support' in k for k in features),n
 for o in q['sliced_plates'][0]['objects']:
  name=local_name(o['name']);name={'infant_scaled120_minimal_core_clear_trial':'infant_cranium_13_months','pelvis_complete':'pelvis_complete','adult_complete_reinforced':'adult_complete_reinforced'}.get(name,name);path=D/'ornaments'/f'{name}.stl';assert path.exists(),(o['name'],path)
  with path.open('rb') as t:t.seek(80);count=struct.unpack('<I',t.read(4))[0]
  assert count==o['triangle_count'],(name,count,o['triangle_count']);names.append(name)
 slab=q['sliced_plates'][0];results.append({'plate':n,'file':f.name,'items':[o['name'] for o in slab['objects']],'estimated_seconds':slab['total_predication'],'estimated_grams':slab['filaments'][0]['total_used_g'],'gcode_sha256':sha,'support_type':cfg.get('support_type'),'support_threshold_angle':cfg.get('support_threshold_angle'),'top_z_gap_mm':cfg.get('support_top_z_distance'),'bottom_z_gap_mm':cfg.get('support_bottom_z_distance'),'support_tip_diameter_mm':cfg.get('tree_support_tip_diameter'),'support_branch_diameter_mm':cfg.get('tree_support_branch_diameter'),'brim_requested':cfg.get('brim_type'),'brim_width_mm':cfg.get('brim_width'),'observed_brim_feature_comments':features.get('Brim',0),'feature_comments':features,'nozzle_diameter':cfg['nozzle_diameter'],'layer_height':cfg.get('layer_height'),'bed_type':cfg['curr_bed_type'],'slicer_warnings':slab['warning_message']})
assert len(names)==8 and len(set(names))==8 and names.count('femur')==1,names
(D/'qa/delivery_integrity.json').write_text(json.dumps({'method':'CRC, parseable model XML, profile, slicer results and warning checks, embedded G-code SHA-256, STL face counts and one copy per selected object; model bounds checked separately; no physical printing guarantee.','plates':results},indent=2));print('PASS: five projects, eight unique items, one femur')
for x in results:print(x['plate'],round(x['estimated_seconds']/3600,2),'h',round(x['estimated_grams'],1),'g','brim feature comments',x['observed_brim_feature_comments'])
