import sys,json,zipfile,xml.etree.ElementTree as ET
src,out=sys.argv[1:]
with zipfile.ZipFile(src) as z,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as w:
 for info in z.infolist():
  b=z.read(info.filename)
  if info.filename=='Metadata/project_settings.config':a=json.loads(b);a['support_type']='normal(auto)';a['support_on_build_plate_only']='0';b=json.dumps(a,indent=2).encode()
  elif info.filename=='Metadata/model_settings.config':
   root=ET.fromstring(b)
   for obj in root.findall('object'):
    for node in obj.findall('metadata'):
     if node.attrib.get('key')=='support_type':node.attrib['value']='normal(auto)'
     if node.attrib.get('key')=='support_on_build_plate_only':node.attrib['value']='0'
   b=ET.tostring(root,encoding='utf-8',xml_declaration=True)
  w.writestr(info.filename,b)
