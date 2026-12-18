"""Replace one named 3MF object's solid mesh without changing transform or other objects."""
import sys,zipfile,io,re,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,trimesh
src=Path(sys.argv[1]);mesh=trimesh.load_mesh(sys.argv[2]);out=Path(sys.argv[3]);name=sys.argv[4];C='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';P='http://schemas.microsoft.com/3dmanufacturing/production/2015/06';ns={'m':C}
with zipfile.ZipFile(src) as z, zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as w:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));ob=next(o for o in meta.findall('object') if any(m.get('key')=='name' and m.get('value')==name for m in o.findall('metadata')));part=ob.find('part');p={x.get('key'):x.get('value') for x in part.findall('metadata')};off=np.array([float(p.get('source_offset_'+k,0)) for k in ('x','y','z')]);v=mesh.vertices-off;root=ET.fromstring(z.read('3D/3dmodel.model'));resource=next(o for o in root.findall('.//m:resources/m:object',ns) if o.get('id')==ob.get('id'));component=resource.find('.//m:component',ns);path=component.get(f'{{{P}}}path').lstrip('/');oid=component.get('objectid');buf=io.StringIO();buf.write('<mesh><vertices>\n');
 for x,y,zv in v:buf.write(f'<vertex x="{x:.9g}" y="{y:.9g}" z="{zv:.9g}"/>\n')
 buf.write('</vertices><triangles>\n')
 for a,b,c in mesh.faces:buf.write(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>\n')
 buf.write('</triangles></mesh>');newmesh=buf.getvalue().encode();del buf
 for info in z.infolist():
  n=info.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  b=z.read(n)
  if n==path:
   pat=rb'(<object\s+id="'+oid.encode()+rb'"[^>]*>).*?(</object>)';match=re.search(pat,b,flags=re.S);assert match,'object missing';segment=match.group(0);segment,count=re.subn(rb'<mesh>.*?</mesh>',lambda _:newmesh,segment,count=1,flags=re.S);assert count==1;b=b[:match.start()]+segment+b[match.end():]
  elif n=='Metadata/model_settings.config':
   for node in (ob,part):
    for x in node.findall('metadata'):
     if x.get('face_count'):x.set('face_count',str(len(mesh.faces)))
   part.find('mesh_stat').set('face_count',str(len(mesh.faces)));b=ET.tostring(meta,encoding='utf-8',xml_declaration=True)
  w.writestr(info,b)
print('created',out,'vertices',len(v),'faces',len(mesh.faces),'object',name,'path',path)
