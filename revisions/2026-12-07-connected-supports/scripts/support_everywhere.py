import sys,json,zipfile,xml.etree.ElementTree as ET
src,out=sys.argv[1:]
with zipfile.ZipFile(src) as z,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as w:
 for info in z.infolist():
  n=info.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  b=z.read(n)
  if n=='Metadata/project_settings.config':
   a=json.loads(b);a['support_on_build_plate_only']='0';a['enable_support']='1';a['support_type']='tree(auto)';b=json.dumps(a,indent=2).encode()
  elif n=='Metadata/model_settings.config':
   root=ET.fromstring(b)
   for obj in root.findall('object'):
    for node in obj.findall('metadata'):
     if node.attrib.get('key')=='support_on_build_plate_only':node.attrib['value']='0'
   b=ET.tostring(root,encoding='utf-8',xml_declaration=True)
  w.writestr(info.filename,b)
