import xml.etree.ElementTree as ET, zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[1]/'2026-12-07-compact-trials';P=Path('/tmp/ornament-inward-trials');P.mkdir(parents=True,exist_ok=True)
for i,names in {1:{'sacrum','scapula'},2:{'vertebra_T6','sphenoid','clavicle'},3:{'hip_bone','calcaneus'}}.items():
 src=R/f'Compact_Plate_{i}.3mf';out=P/f'plate_{i}_support30_unsliced.3mf'
 with zipfile.ZipFile(src) as z,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as w:
  for info in z.infolist():
   if info.filename.startswith('Metadata/plate_') and (info.filename.endswith('.gcode') or info.filename.endswith('.gcode.md5')):continue
   b=z.read(info.filename)
   if info.filename=='Metadata/model_settings.config':
    root=ET.fromstring(b)
    for o in root.findall('object'):
     name=next(m.attrib['value'] for m in o.findall('metadata') if m.attrib.get('key')=='name').removesuffix('_ornament.stl')
     if name in names:
      for m in o.findall('metadata'):
       if m.attrib.get('key')=='support_threshold_angle':o.remove(m)
      ET.SubElement(o,'metadata',{'key':'support_threshold_angle','value':'30'})
    b=ET.tostring(root,encoding='utf-8',xml_declaration=True)
   w.writestr(info,b)
 print(out,flush=True)
