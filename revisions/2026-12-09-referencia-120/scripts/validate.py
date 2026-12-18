"""Verify archive's unmodified source mesh, transform, settings and digital slices."""
from pathlib import Path
import hashlib,json,zipfile,xml.etree.ElementTree as ET,numpy as np
R=Path(__file__).resolve().parents[3]; D=R/'revisions/2026-12-09-referencia-120'; ref=R/'revisions/2026-12-05-infant-first-print/Infant_Cranium_and_Eyelet_A1_Mini.3mf'
p1=D/'plates/Cranio_Referencia_120_porcento.3mf';p2=D/'plates/Cranio_Referencia_120_Suportes_Normais.3mf';ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
def get(path):
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None
  root=ET.fromstring(z.read('3D/3dmodel.model')); items=root.findall('m:build/m:item',ns);assert len(items)==1
  settings=json.loads(z.read('Metadata/project_settings.config'));meta=ET.fromstring(z.read('Metadata/model_settings.config'));parts=list(meta.iter('part'))
  return {'mesh':z.read('3D/Objects/object_1.model'),'settings':settings,'transform':items[0].get('transform'),'parts':[(p.get('id'),p.get('subtype')) for p in parts],'has_gcode':any(n.endswith('.gcode') for n in z.namelist())}
# The reference has two items, hence read its source mesh and settings separately.
with zipfile.ZipFile(ref) as z: orig_mesh=z.read('3D/Objects/object_1.model');orig_settings=json.loads(z.read('Metadata/project_settings.config'))
b=get(p1);c=get(p2)
assert b['mesh']==c['mesh']==orig_mesh
assert b['settings']==orig_settings
assert b['transform']==c['transform']
assert b['parts']==c['parts']==[('1','normal_part')]
assert not b['has_gcode'] and not c['has_gcode']
diff={k:[b['settings'].get(k),c['settings'].get(k)] for k in b['settings'].keys()|c['settings'].keys() if b['settings'].get(k)!=c['settings'].get(k)}
assert set(diff)<= {'support_type','support_top_z_distance','support_bottom_z_distance','support_object_xy_distance','tree_support_tip_diameter'}
assert c['settings']['enable_support']=='1'
for name in ('fatiamento_perfil_original','fatiamento_suportes_normais'):
 q=json.loads((D/'qa'/f'{name}.json').read_text());assert q['return_code']==0 and q['sliced_plates'][0]['feature_type_times']['Support']>0
rec={'reference_sha256':hashlib.sha256(ref.read_bytes()).hexdigest(),'unchanged_reference_mesh_sha256':hashlib.sha256(orig_mesh).hexdigest(),'main_3mf_sha256':hashlib.sha256(p1.read_bytes()).hexdigest(),'normal_3mf_sha256':hashlib.sha256(p2.read_bytes()).hexdigest(),'mesh_identical_to_reference_byte_for_byte':True,'transform':b['transform'],'blockers_in_each':0,'objects_in_each':1,'profile_changes_from_reference_to_normal':diff,'stale_gcode_removed':True,'notes':'Reference file does not record manual changes before successful physical print. Slicer result is not physical validation; raw mesh remains delicate and jaw may separate.'}
(D/'qa/verification.json').write_text(json.dumps(rec,indent=2,ensure_ascii=False)+'\n');print(json.dumps(rec,indent=2,ensure_ascii=False))
