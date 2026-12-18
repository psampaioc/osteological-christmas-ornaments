"""Switch support type for the process and each explicit object override; remove stale G-code.
Does not alter meshes, poses, or other print settings. Reslice before printing.
"""
import json,sys,zipfile,xml.etree.ElementTree as ET
src,dst=sys.argv[1:]
with zipfile.ZipFile(src) as z,zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as out:
 for info in z.infolist():
  n=info.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  b=z.read(n)
  if n=='Metadata/project_settings.config':
   j=json.loads(b);j['support_type']='normal(auto)';b=json.dumps(j,indent=2).encode()
  elif n=='Metadata/model_settings.config':
   root=ET.fromstring(b)
   for obj in root.findall('object'):
    for node in [obj,*obj.findall('part')]:
     for m in node.findall('metadata'):
      if m.get('key')=='support_type':m.set('value','normal(auto)')
   b=ET.tostring(root,encoding='utf-8',xml_declaration=True)
  out.writestr(info,b)
