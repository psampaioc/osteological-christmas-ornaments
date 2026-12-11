import sys,zipfile,xml.etree.ElementTree as ET
src,out,*names=sys.argv[1:]
with zipfile.ZipFile(src) as z,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as w:
 for info in z.infolist():
  b=z.read(info.filename)
  if info.filename=='Metadata/model_settings.config':
   root=ET.fromstring(b)
   for o in root.findall('object'):
    name=next(m.attrib.get('value') for m in o.findall('metadata') if m.attrib.get('key')=='name').removesuffix('_scaled120_trial.stl')
    if name in names:
     for m in o.findall('metadata'):
      if m.attrib.get('key')=='support_threshold_angle':o.remove(m)
     ET.SubElement(o,'metadata',{'key':'support_threshold_angle','value':'30'})
   b=ET.tostring(root,encoding='utf-8',xml_declaration=True)
  w.writestr(info.filename,b)
