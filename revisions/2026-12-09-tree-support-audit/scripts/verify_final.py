"""Verify three revised 3MF projects and test coupon. No physical guarantees."""
import hashlib,json,math,re,xml.etree.ElementTree as ET,zipfile
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-09-tree-support-audit';OLD=R/'revisions/2026-12-09-removable-supports/plates';ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};expected=json.loads((D/'qa/expected_gcode_sha256.json').read_text());res={};objects=[]
def info(z):
 cfg=ET.fromstring(z.read('Metadata/model_settings.config'));root=ET.fromstring(z.read('3D/3dmodel.model'));oo={o.get('id'):o for o in root.findall('.//m:resources/m:object',ns)};bb={i.get('objectid'):i for i in root.findall('.//m:build/m:item',ns)};out={}
 for o in cfg.findall('object'):
  m={p.get('key'):p.get('value') for p in o.findall('metadata') if p.get('key')};name=m['name'];c=oo[o.get('id')].find('.//m:component',ns);path=next(v for k,v in c.attrib.items() if k.endswith('}path')).lstrip('/');part=c.get('objectid');b=z.read(path);match=re.search(rb'<object id="'+part.encode()+rb'"[^>]*>\s*(<mesh>.*?</mesh>)',b,re.S);assert match
  out[name]={'mesh_hash':hashlib.sha256(match.group(1)).hexdigest(),'comp':np.array(list(map(float,c.get('transform').split()))),'build':np.array(list(map(float,bb[o.get('id')].get('transform').split()))),'overrides':m}
 return out
for n,variant,deg in [('02','02r15b',15.),('03','03b30',0.),('04','04r-15',-15.)]:
 a=next(OLD.glob(n+'_*.3mf'));b=next((D/'plates').glob(n+'_*.3mf'));q=json.loads((D/'qa'/f'{n}_selected_result.json').read_text());sl=q['sliced_plates'][0];log=(D/'qa'/f'{n}_selected_slice.log').read_text();assert q['return_code']==0 and not sl['warning_message'] and 'ZFiller' not in log and 'SkeletalTrapezoidation' not in log
 with zipfile.ZipFile(a) as za,zipfile.ZipFile(b) as zb:
  assert zb.testzip() is None;old=info(za);new=info(zb);assert set(old)==set(new);c=json.loads(zb.read('Metadata/project_settings.config'));assert c['printer_model']=='Bambu Lab A1 mini' and c['nozzle_diameter']==['0.4'] and c['layer_height']=='0.12' and c['curr_bed_type']=='Textured PEI Plate';assert c['support_type']=='tree(auto)' and c['support_threshold_angle']=='30' and c['enable_support']=='1' and c['support_on_build_plate_only']=='1';assert c['support_top_z_distance']=='0.24' and c['support_bottom_z_distance']=='0.24' and c['support_object_xy_distance']=='0.45' and c['tree_support_tip_diameter']=='0.6';assert c['brim_type']==('outer_only' if n in ('02','03') else 'auto_brim')
  angle=math.radians(deg);cc,ss=math.cos(angle),math.sin(angle);rot=np.array([[1.,0,0],[0,cc,ss],[0,-ss,cc]])
  for name in old:
   x,y=old[name],new[name];assert x['mesh_hash']==y['mesh_hash'],(name,'mesh');assert np.allclose(x['comp'],y['comp'],rtol=0,atol=.00005),(name,'component');relative=np.linalg.inv(x['build'][:9].reshape(3,3))@y['build'][:9].reshape(3,3);assert np.allclose(relative,rot,rtol=0,atol=.00005),(name,'roll',relative);ov=y['overrides']
   for k in ('support_top_z_distance','support_bottom_z_distance','support_object_xy_distance','support_type','support_threshold_angle','brim_type'):
    if k in ov:assert ov[k]==c[k],(name,k,ov[k],c[k])
   objects.append(name)
  bore=json.loads((D/'qa'/f'{variant}_bore.json').read_text());assert all(not p['hits'] for ps in bore['plates'].values() for p in ps),(n,bore)
  bed=json.loads((D/'qa'/f'{variant}_bed.json').read_text());assert all(not x for x in bed['potential_crossings'].values())
  first=json.loads((D/'qa'/f'{variant}_first_layer.json').read_text());g=hashlib.sha256(zb.read('Metadata/plate_1.gcode')).hexdigest();assert g==expected[n],(n,'G-code hash');res[n]={'project':b.name,'objects':list(new),'roll_from_previous_degrees':deg,'gcode_sha256':g,'project_sha256':hashlib.sha256(b.read_bytes()).hexdigest(),'time_seconds':sl['total_predication'],'mass_grams':sl['filaments'][0]['total_used_g'],'support_threshold_angle':c['support_threshold_angle'],'brim_type':c['brim_type'],'first_layer_features':first['features']}
assert len(objects)==6 and len(set(objects))==6 and sum('femur' in n.lower() for n in objects)==1
cp=D/'coupons/Teste_Suporte_Arvore.3mf';q=json.loads((D/'qa/coupon_result.json').read_text());assert q['return_code']==0 and not q['sliced_plates'][0]['warning_message'] and q['sliced_plates'][0]['feature_type_times']['Support interface']>0
with zipfile.ZipFile(cp) as z:
 assert z.testzip() is None;c=json.loads(z.read('Metadata/project_settings.config'));assert c['printer_model']=='Bambu Lab A1 mini' and c['support_type']=='tree(auto)' and c['support_threshold_angle']=='30' and c['support_top_z_distance']=='0.24' and c['tree_support_tip_diameter']=='0.6';res['coupon']={'sha256':hashlib.sha256(cp.read_bytes()).hexdigest(),'time_seconds':q['sliced_plates'][0]['total_predication'],'mass_grams':q['sliced_plates'][0]['filaments'][0]['total_used_g']}
(D/'qa/verified_final.json').write_text(json.dumps({'method':'Mesh hashes, rigid component/roll transforms, effective support options, 3MF CRC, slicer warnings/logs, model bounds and sampled support/bore proximity. No physical guarantees.','results':res},indent=2));print('PASS: unchanged mesh; expected poses; tree30 support options, per-object overrides, bore/bed screens, coupon')
for n in ('02','03','04'):print(n,round(res[n]['time_seconds']/3600,2),'h',round(res[n]['mass_grams'],1),'g')
