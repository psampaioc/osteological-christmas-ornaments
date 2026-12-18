import sys,zipfile,xml.etree.ElementTree as ET
src=sys.argv[1];out=sys.argv[2];dz=float(sys.argv[3]);C='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';P='http://schemas.microsoft.com/3dmanufacturing/production/2015/06';ET.register_namespace('',C);ET.register_namespace('p',P)
with zipfile.ZipFile(src) as z,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as w:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));ob=next(o for o in meta.findall('object') if any(x.get('value')=='sphenoid.stl' for x in o.findall('metadata')));objid=ob.get('id');ids={x.get('id') for x in ob.findall('part') if x.get('subtype')=='support_enforcer'}
 for x in list(ob.findall('part')):
  if x.get('id') in ids: ob.remove(x)
 root=ET.fromstring(z.read('3D/3dmodel.model'));resource=next(o for o in root.findall('.//{*}resources/{*}object') if o.get('id')==objid);components=resource.find('{*}components')
 for c in list(components):
  if c.get('objectid') in ids:components.remove(c)
 item=next(i for i in root.findall('.//{*}build/{*}item') if i.get('objectid')==objid); tr=list(map(float,item.get('transform').split()));tr[11]+=dz;item.set('transform',' '.join(format(v,'.10g') for v in tr))
 for info in z.infolist():
  b=z.read(info.filename)
  if info.filename=='Metadata/model_settings.config':b=ET.tostring(meta,encoding='utf-8',xml_declaration=True)
  elif info.filename=='3D/3dmodel.model':b=ET.tostring(root,encoding='utf-8',xml_declaration=True)
  w.writestr(info,b)
 print('removed',len(ids),'obsolete support markers, dz',dz)
