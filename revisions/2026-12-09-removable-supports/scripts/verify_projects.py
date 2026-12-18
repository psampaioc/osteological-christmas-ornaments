"""Verify plate projects, mesh identity, placement, effective support options, and embedded G-code.
Only digital checks; they do not prove print success, support strength or removability.
"""
import collections,hashlib,json,re,xml.etree.ElementTree as ET,zipfile
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-09-removable-supports';S=R/'revisions/2026-12-09-minimal-recovery/plates';T=R/'revisions/2026-12-09-printability-diagnostic/plates';expected=json.loads((D/'qa/verified_projects.json').read_text())['plates'];old=[T/'01_Infantil_Paredes_Finas_Teste.3mf',S/'02_Femur_Clavicula.3mf',S/'03_C2_T6_Esfenoide.3mf',S/'04_Bacia.3mf',T/'05_Adulto_Paredes_Finas_Teste.3mf'];ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};allnames=[];report={}
def model(z):
 cfg=ET.fromstring(z.read('Metadata/model_settings.config'));root=ET.fromstring(z.read('3D/3dmodel.model'));objects={o.get('id'):o for o in root.findall('.//m:resources/m:object',ns)};build={i.get('objectid'):i for i in root.findall('.//m:build/m:item',ns)};out={}
 for o in cfg.findall('object'):
  m={p.get('key'):p.get('value') for p in o.findall('metadata') if p.get('key')};name=m['name'];c=objects[o.get('id')].find('.//m:component',ns);path=next(v for k,v in c.attrib.items() if k.endswith('}path')).lstrip('/');part=c.get('objectid');b=z.read(path);pattern=rb'<object id="'+part.encode()+rb'"[^>]*>\s*(<mesh>.*?</mesh>)';x=re.search(pattern,b,re.S);assert x,(name,path,part);out[name]={'mesh_hash':hashlib.sha256(x.group(1)).hexdigest(),'comp':np.array(list(map(float,c.get('transform').split()))),'build':np.array(list(map(float,build[o.get('id')].get('transform').split()))),'overrides':m}
 return out
for i in range(5):
 n=f'{i+1:02}';a=old[i];b=next((D/'plates').glob(n+'_*.3mf'));q=json.loads((D/'qa'/f'{n}_slice_result.json').read_text());sl=q['sliced_plates'][0];log=(D/'qa'/f'{n}_slice.log').read_text();assert q['return_code']==0 and not sl['warning_message'] and 'ZFiller' not in log and 'SkeletalTrapezoidation' not in log
 with zipfile.ZipFile(a) as za,zipfile.ZipFile(b) as zb:
  assert zb.testzip() is None;old_m=model(za);new_m=model(zb);assert set(old_m)==set(new_m),(n,old_m.keys(),new_m.keys());cfg=json.loads(zb.read('Metadata/project_settings.config'));assert cfg['printer_model']=='Bambu Lab A1 mini' and cfg['nozzle_diameter']==['0.4'] and cfg['layer_height']=='0.12' and cfg['curr_bed_type']=='Textured PEI Plate';assert cfg['enable_support']=='1' and cfg['support_on_build_plate_only']=='1';assert cfg['support_top_z_distance']=='0.24' and cfg['support_bottom_z_distance']=='0.24';assert cfg['support_type']==('normal(auto)' if n in ('01','05') else 'tree(auto)')
  for name in old_m:
   x,y=old_m[name],new_m[name];assert x['mesh_hash']==y['mesh_hash'],(n,name,'mesh changed');assert np.allclose(x['comp'],y['comp'],rtol=0,atol=.00005) and np.allclose(x['build'],y['build'],rtol=0,atol=.00005),(n,name,'pose');ov=y['overrides']
   for k in ('support_top_z_distance','support_bottom_z_distance','support_object_xy_distance','support_type'):
    if k in ov:assert ov[k]==cfg[k],(n,name,k,ov[k],cfg[k])
   allnames.append(name)
  g=hashlib.sha256(zb.read('Metadata/plate_1.gcode')).hexdigest();assert g==expected[n]['gcode_sha256']
  bore=json.loads((D/'qa'/f'{b.stem}_bore.json').read_text());assert all(not p['hits'] for ps in bore['plates'].values() for p in ps),(n,bore)
  bed=json.loads((D/'qa'/f'{b.stem}_bed.json').read_text());assert all(not x for x in bed['potential_crossings'].values()),(n,bed['potential_crossings'])
  report[n]={'project':b.name,'objects':list(new_m),'slicer_result':q['return_code'],'warning':sl['warning_message'],'time_seconds':sl['total_predication'],'mass_grams':sl['filaments'][0]['total_used_g'],'gcode_sha256':g,'project_sha256':hashlib.sha256(b.read_bytes()).hexdigest(),'support_type':cfg['support_type'],'support_top_z_distance':cfg['support_top_z_distance'],'support_xy_distance':cfg['support_object_xy_distance'],'tip_diameter_if_tree':cfg['tree_support_tip_diameter'] if cfg['support_type'].startswith('tree') else None,'filament_color_metadata':cfg['filament_colour'],'models':[{'name':name,'mesh_hash':v['mesh_hash']} for name,v in new_m.items()]}
assert len(allnames)==8 and len(set(allnames))==8 and sum('femur' in n.lower() for n in allnames)==1,allnames
(D/'qa/verified_projects.json').write_text(json.dumps({'method':'Mesh XML hashes, model transforms, effective support overrides, 3MF CRC, slicer results and log, embedded G-code hash, rough bed/cross-support and bore probes; no physical simulation or testing.','plates':report},indent=2));print('PASS: five plate projects, eight unique unchanged meshes, selected settings and bore/bed screens')
for n,v in report.items():print(n, v['support_type'],round(v['time_seconds']/3600,2),'h',round(v['mass_grams'],1),'g','filament color',v['filament_color_metadata'])
