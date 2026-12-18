"""Enable 5mm outer brim on all objects; preserve all other settings, remove stale G-code."""
import json,sys,zipfile,xml.etree.ElementTree as ET
src,dst=sys.argv[1:];changes={'brim_type':'outer_only','brim_width':'5','brim_object_gap':'0.1'}
with zipfile.ZipFile(src) as z,zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as out:
 for info in z.infolist():
  n=info.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  b=z.read(n)
  if n=='Metadata/project_settings.config':
   j=json.loads(b);j.update(changes);b=json.dumps(j,indent=2).encode()
  elif n=='Metadata/model_settings.config':
   root=ET.fromstring(b)
   for obj in root.findall('object'):
    for node in [obj,*obj.findall('part')]:
     for m in node.findall('metadata'):
      if m.get('key') in changes:m.set('value',changes[m.get('key')])
   b=ET.tostring(root,encoding='utf-8',xml_declaration=True)
  out.writestr(info,b)
