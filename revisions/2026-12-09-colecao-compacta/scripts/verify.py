"""Checks retained project mesh XML against known source, slice and coarse QA.
Does not certify support removability, mechanical strength, adhesion or toolhead clearance.
"""
from pathlib import Path
import hashlib,json,re,xml.etree.ElementTree as ET,zipfile
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-09-colecao-compacta'; ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
P=R/'revisions/2026-12-09-tree-support-audit/plates';S=R/'revisions/2026-12-09-removable-supports/plates'
src={'pelvis_complete':P/'04_Bacia.3mf','adult_complete':S/'05_Cranio_Adulto.3mf','femur':P/'02_Femur_Clavicula.3mf','clavicle':P/'02_Femur_Clavicula.3mf','axis_C2':P/'03_C2_T6_Esfenoide.3mf','vertebra_T6':P/'03_C2_T6_Esfenoide.3mf','sphenoid':P/'03_C2_T6_Esfenoide.3mf'}
def hashes(z):
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));root=ET.fromstring(z.read('3D/3dmodel.model'));objs={o.get('id'):o for o in root.findall('.//m:resources/m:object',ns)};h={}; overrides={}
 for x in meta.findall('object'):
  m={p.get('key'):p.get('value') for p in x.findall('metadata') if p.get('key')};name=m['name'].removesuffix('.stl');comp=objs[x.get('id')].find('.//m:component',ns);path=next(v for k,v in comp.attrib.items() if k.endswith('}path')).lstrip('/');part=comp.get('objectid');b=z.read(path);match=re.search(rb'<object id="'+part.encode()+rb'"[^>]*>\s*(<mesh>.*?</mesh>)',b,re.S);assert match,name;h[name]=hashlib.sha256(match.group(1)).hexdigest();overrides[name]=m
 return h,overrides
results={};seen=set()
for plate,expected,support in [(2,{'pelvis_complete','adult_complete'},'normal(auto)'),(3,{'femur','clavicle','axis_C2','vertebra_T6','sphenoid'},'tree(auto)')]:
 p=next((D/'plates').glob(f'Bandeja_{plate:02}_*.3mf'));q=json.loads((D/'qa'/f'{plate:02}_result.json').read_text());bores=json.loads((D/'qa'/f'{plate:02}_bore.json').read_text());bed=json.loads((D/'qa'/f'{plate:02}_bed.json').read_text());assert q['return_code']==0 and q['sliced_plates'][0]['warning_message']=='';assert all(not x['hits'] for v in bores['plates'].values() for x in v);assert all(not x for x in bed['potential_crossings'].values())
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None;h,overrides=hashes(z);assert set(h)==expected and seen.isdisjoint(expected);seen|=expected;c=json.loads(z.read('Metadata/project_settings.config'));assert c['printer_model']=='Bambu Lab A1 mini' and c['nozzle_diameter']==['0.4'] and c['curr_bed_type']=='Textured PEI Plate' and c['layer_height']=='0.12' and c['support_type']==support and c['support_top_z_distance']=='0.24' and c['support_bottom_z_distance']=='0.24' and c['support_object_xy_distance']=='0.45' and c['outer_wall_speed']==['30'] and c['detect_thin_wall']=='1'
  for name in h:
   with zipfile.ZipFile(src[name]) as old: assert hashes(old)[0][name]==h[name], name
   for k in ('support_type','support_top_z_distance','support_threshold_angle','outer_wall_speed','detect_thin_wall'):
    if k in overrides[name]:assert overrides[name][k]==(c[k][0] if isinstance(c[k],list) else c[k])
  gcode=z.read('Metadata/plate_1.gcode');results[str(plate)]={'project':p.name,'objects':sorted(h),'support_type':support,'seconds':q['sliced_plates'][0]['total_predication'],'mass_g':q['sliced_plates'][0]['filaments'][0]['total_used_g'],'mesh_hashes_unchanged':h,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'gcode_sha256':hashlib.sha256(gcode).hexdigest(),'bore_screens_clear':True,'coarse_crossing_screens_clear':True}
assert seen==set(src)
inf=R/'revisions/2026-12-09-referencia-120-argola-5mm/plates/Cranio_infantil_120_argola_5mm_fatiado.3mf';original=json.loads((inf.parents[1]/'qa/verified_project.json').read_text());assert hashlib.sha256(inf.read_bytes()).hexdigest()==original['project_sha256']
results['1']={'project':str(inf.relative_to(R)),'objects':['infant_cranium_13_months'],'support_type':'normal(auto)','sha256':original['project_sha256'],'seconds':original['estimate_seconds'],'mass_g':original['estimate_grams']}
(D/'qa/verified_collection.json').write_text(json.dumps({'method':'CRC, source mesh hashes, per-object overrides, settings, slice reports, approximate eyelet and support/neighbor screens; no physical success, access, forces, layer adhesion, material tolerance or nozzle envelope guarantee.','plates':results},indent=2)+'\n');print(json.dumps(results,indent=2))
