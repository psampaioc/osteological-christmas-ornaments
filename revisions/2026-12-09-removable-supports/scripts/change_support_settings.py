"""Clone an existing sliced Bambu project and edit only support separation/tips.
The STL mesh, pose, support blockers, machine, PLA and all other settings remain.
A new slice is mandatory because stale G-code is deliberately removed.
"""
import json,sys,zipfile,xml.etree.ElementTree as ET
src,dst,*vals=sys.argv[1:];gap=vals[0] if vals else '0.24';xy=vals[1] if len(vals)>1 else '0.45';tip=vals[2] if len(vals)>2 else '0.6'
with zipfile.ZipFile(src) as z,zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as out:
 for info in z.infolist():
  n=info.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  b=z.read(n)
  if n=='Metadata/project_settings.config':
   j=json.loads(b);j['support_top_z_distance']=gap;j['support_bottom_z_distance']=gap;j['support_object_xy_distance']=xy;j['tree_support_tip_diameter']=tip;b=json.dumps(j,indent=2).encode()
  if n=='Metadata/model_settings.config':
   root=ET.fromstring(b);changes={'support_top_z_distance':gap,'support_bottom_z_distance':gap,'support_object_xy_distance':xy,'tree_support_tip_diameter':tip}
   for obj in root.findall('object'):
    for node in [obj,*obj.findall('part')]:
     for m in node.findall('metadata'):
      if m.get('key') in changes:m.set('value',changes[m.get('key')])
   b=ET.tostring(root,encoding='utf-8',xml_declaration=True)
  out.writestr(info,b)
