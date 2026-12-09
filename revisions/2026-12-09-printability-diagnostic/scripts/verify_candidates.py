"""Check selected slice against unchanged print mesh, transform, settings and G-code."""
import zipfile,xml.etree.ElementTree as ET,json,hashlib,re
from pathlib import Path
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-09-printability-diagnostic';S=R/'revisions/2026-12-09-minimal-recovery';out={}
for num,old,new in [('01','01_Cranio_Infantil_Teste','01_Infantil_Paredes_Finas_Teste'),('05','05_Cranio_Adulto','05_Adulto_Paredes_Finas_Teste')]:
 a=S/'plates'/f'{old}.3mf';b=D/'plates'/f'{new}.3mf';sl=json.loads((D/'qa'/f'{num}_classic_thin_slice_result.json').read_text());assert sl['return_code']==0 and not sl['sliced_plates'][0]['warning_message'];assert not any(t in (D/'qa'/f'{num}_classic_thin_slice.log').read_text() for t in ('ZFiller','SkeletalTrapezoidation'))
 with zipfile.ZipFile(a) as za,zipfile.ZipFile(b) as zb:
  assert zb.testzip() is None
  def geom(z):return re.findall(rb'<object id="1".*?</object>',z.read('3D/Objects/object_1.model'),re.S)[0]
  assert geom(za)==geom(zb),'print mesh differs'
  ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
  def tr(z):
   x=ET.fromstring(z.read('3D/3dmodel.model'));return (x.find('.//m:resources/m:object/m:components/m:component',ns).attrib['transform'],x.find('.//m:build/m:item',ns).attrib['transform'])
  assert tr(za)==tr(zb),'main object transform differs'
  ca=json.loads(za.read('Metadata/project_settings.config'));cb=json.loads(zb.read('Metadata/project_settings.config'));diff={k:[ca.get(k),cb.get(k)] for k in set(ca)|set(cb) if ca.get(k)!=cb.get(k)}
  print(num,'settings differences',diff,flush=True)
  assert ca['detect_thin_wall']=='0' and cb['detect_thin_wall']=='1' and cb['curr_bed_type']=='Textured PEI Plate' and cb['nozzle_diameter']==['0.4']
  assert set(diff)=={'detect_thin_wall'},diff
  g=hashlib.sha256(zb.read('Metadata/plate_1.gcode')).hexdigest();out[num]={'mesh_xml_sha256':hashlib.sha256(geom(zb)).hexdigest(),'gcode_sha256':g,'settings_differences':diff,'print_transform':tr(zb),'3mf_sha256':hashlib.sha256(b.read_bytes()).hexdigest()}
(D/'qa/candidate_integrity.json').write_text(json.dumps(out,indent=2));print('PASS: unchanged mesh/pose, only detect_thin_wall changed, valid ZIPs and slicer results')
