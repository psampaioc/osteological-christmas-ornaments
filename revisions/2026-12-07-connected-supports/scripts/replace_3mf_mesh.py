import sys,zipfile,xml.etree.ElementTree as ET, numpy as np,trimesh,io,json,re
src,match,meshpath,dst,rot=sys.argv[1:];NS={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};R=np.array([[-0.169501028,-0.0480052919,0.984360144],[-0.0480052919,0.998029495,0.0404056901],[-0.984360144,-0.0404056901,-0.171471534]]) if rot=='adult' else np.eye(3)
m=trimesh.load_mesh(meshpath);m.apply_transform(np.block([[R,np.zeros((3,1))],[np.zeros((1,3)),np.ones((1,1))]]))
with zipfile.ZipFile(src) as z,zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as w:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));obj=next(o for o in meta.findall('object') if any(x.attrib.get('key')=='name' and match in x.attrib.get('value','') for x in o.findall('metadata')));oid=obj.attrib['id'];p=obj.find('part');pvals={x.attrib.get('key'):x.attrib.get('value') for x in p.findall('metadata')};offset=np.array([float(pvals['source_offset_'+k]) for k in ('x','y','z')]);verts=m.vertices-offset;root=ET.fromstring(z.read('3D/3dmodel.model'));o=next(o for o in root.findall('.//m:resources/m:object',NS) if o.attrib['id']==oid);comp=o.find('.//m:component',NS);target=next(v for k,v in comp.attrib.items() if k.endswith('}path')).lstrip('/');print('object',oid,'path',target,'offset',offset,'faces',len(m.faces),flush=True)
 for x in obj.findall('metadata'):
  if 'face_count' in x.attrib:x.attrib['face_count']=str(len(m.faces))
 stat=p.find('mesh_stat')
 if stat is not None:stat.attrib['face_count']=str(len(m.faces))
 for info in z.infolist():
  n=info.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  if n=='Metadata/model_settings.config':w.writestr(n,ET.tostring(meta,encoding='utf-8',xml_declaration=True));continue
  if n=='Metadata/project_settings.config':
   cfg=json.loads(z.read(n));cfg['support_on_build_plate_only']='0';cfg['enable_support']='1';cfg['support_type']='tree(auto)';w.writestr(n,json.dumps(cfg,indent=2));continue
  if n!=target:w.writestr(n,z.read(n));continue
  old=z.read(n);beg=old.index(b'<vertices>')+len(b'<vertices>');end=old.index(b'</triangles>')+len(b'</triangles>');pref=old[:beg];suffix=old[end:]
  with w.open(n,'w') as f:
   f.write(pref+b'\n');buf=io.StringIO()
   for idx,v in enumerate(verts):
    buf.write('     <vertex x="%.9g" y="%.9g" z="%.9g"/>\n'%tuple(v))
    if idx%10000==9999:f.write(buf.getvalue().encode());buf.seek(0);buf.truncate(0)
   f.write(buf.getvalue().encode());f.write(b'    </vertices>\n    <triangles>\n');buf=io.StringIO()
   for idx,face in enumerate(m.faces):
    buf.write('     <triangle v1="%d" v2="%d" v3="%d"/>\n'%tuple(face))
    if idx%10000==9999:f.write(buf.getvalue().encode());buf.seek(0);buf.truncate(0)
   f.write(buf.getvalue().encode());f.write(b'    </triangles>');f.write(suffix)
print('wrote',dst,flush=True)
