"""Set tree overhang threshold to 30 degrees globally and per-object; remove stale G-code."""
import json,sys,zipfile,xml.etree.ElementTree as ET
src,dst=sys.argv[1:]
with zipfile.ZipFile(src) as z,zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as out:
 for info in z.infolist():
  n=info.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  b=z.read(n)
  if n=='Metadata/project_settings.config':
   j=json.loads(b);j['support_threshold_angle']='30';b=json.dumps(j,indent=2).encode()
  elif n=='Metadata/model_settings.config':
   root=ET.fromstring(b)
   for obj in root.findall('object'):
    for node in [obj,*obj.findall('part')]:
     for m in node.findall('metadata'):
      if m.get('key')=='support_threshold_angle':m.set('value','30')
   b=ET.tostring(root,encoding='utf-8',xml_declaration=True)
  out.writestr(info,b)
