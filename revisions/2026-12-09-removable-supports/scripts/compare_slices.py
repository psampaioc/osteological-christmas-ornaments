"""Summarize nominal support extrusion, time and setting differences in saved slices.
Calculated E assumes relative mode M83, as emitted by these Bambu profiles. This is
not a support-removal force, contact-area, physical bridge or strength test.
"""
import collections,json,re,sys,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-09-removable-supports';S=R/'revisions/2026-12-09-minimal-recovery/plates';T=R/'revisions/2026-12-09-printability-diagnostic/plates'
old=[T/'01_Infantil_Paredes_Finas_Teste.3mf',S/'02_Femur_Clavicula.3mf',S/'03_C2_T6_Esfenoide.3mf',S/'04_Bacia.3mf',T/'05_Adulto_Paredes_Finas_Teste.3mf'];reg=re.compile(r'(?:^|\s)E(-?\d*\.?\d+)')
def scan(p):
 sums=collections.Counter();counts=collections.Counter();feature='';mode=None
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None;cfg=json.loads(z.read('Metadata/project_settings.config'))
  for raw in z.open('Metadata/plate_1.gcode'):
   s=raw.decode(errors='replace')
   if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();counts[feature]+=1;continue
   if s.startswith('M83'):mode='relative'
   if s.startswith('M82'):mode='absolute'
   if s.startswith(('G1 ','G2 ','G3 ')):
    m=reg.search(s.split(';',1)[0])
    if m and float(m.group(1))>0:
     assert mode=='relative', (p,mode)
     sums[feature]+=float(m.group(1))
  settings={k:cfg.get(k) for k in ('support_top_z_distance','support_bottom_z_distance','support_object_xy_distance','tree_support_tip_diameter','support_threshold_angle','support_interface_top_layers','support_interface_spacing','support_type','support_on_build_plate_only','wall_generator','detect_thin_wall','layer_height','nozzle_diameter','curr_bed_type')}
  return {'support_e_mm':sums['Support'],'interface_e_mm':sums['Support interface'],'model_e_mm':sum(v for k,v in sums.items() if not k.startswith(('Support','Custom','Brim','Skirt'))),'feature_comments':dict(counts),'settings':settings}
summary={}
for i in range(5):
 n=f'{i+1:02}';matches=list((D/'plates').glob(n+'_*.3mf'));
 if not matches:continue
 p=matches[0];baseline=scan(old[i]);new=scan(p);q=json.loads((D/'qa'/f'{n}_slice_result.json').read_text());sl=q['sliced_plates'][0];summary[n]={'baseline':baseline,'candidate':new,'relative_support_e':(new['support_e_mm']+new['interface_e_mm'])/(baseline['support_e_mm']+baseline['interface_e_mm']),'seconds':sl['total_predication'],'grams':sl['filaments'][0]['total_used_g'],'warning':sl['warning_message']};print(n,'old/new support filament mm',round(baseline['support_e_mm']+baseline['interface_e_mm'],1),round(new['support_e_mm']+new['interface_e_mm'],1),'ratio',round(summary[n]['relative_support_e'],3),flush=True)
(D/'qa/slice_comparison.json').write_text(json.dumps({'method':'G-code extrusion E summed by feature. Different path lengths do not measure sufficiency or removability.','plates':summary},indent=2))
