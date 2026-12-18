import sys,json,zipfile,xml.etree.ElementTree as ET
src,out=sys.argv[1:];updates={'support_top_z_distance':'0.24','support_bottom_z_distance':'0.24','support_object_xy_distance':'0.4','support_base_pattern_spacing':'3.0','support_interface_spacing':'0.6','tree_support_branch_diameter':'2.0','tree_support_tip_diameter':'0.6'}
with zipfile.ZipFile(src) as z,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as w:
 for info in z.infolist():
  n=info.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  b=z.read(n)
  if n=='Metadata/project_settings.config':a=json.loads(b);a.update(updates);b=json.dumps(a,indent=2).encode()
  elif n=='Metadata/model_settings.config':
   root=ET.fromstring(b)
   for obj in root.findall('object'):
    for node in obj.findall('metadata'):
     if node.attrib.get('key') in updates:node.attrib['value']=updates[node.attrib['key']]
   b=ET.tostring(root,encoding='utf-8',xml_declaration=True)
  w.writestr(info.filename,b)
