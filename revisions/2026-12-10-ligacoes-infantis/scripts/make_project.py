import sys,zipfile,io,json,re,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,trimesh
src=Path(sys.argv[1]);mesh=trimesh.load_mesh(sys.argv[2]);out=Path(sys.argv[3]);name='cranio_infantil_ligacoes_localizadas.stl'
with zipfile.ZipFile(src) as z, zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as w:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));ob=meta.find('object');part=ob.find('part');p={x.get('key'):x.get('value') for x in part.findall('metadata')};off=np.array([float(p.get('source_offset_'+k,0)) for k in ('x','y','z')]);v=mesh.vertices-off
 buf=io.StringIO();buf.write('<mesh><vertices>\n');
 for x,y,zv in v:buf.write(f'<vertex x="{x:.9g}" y="{y:.9g}" z="{zv:.9g}"/>\n')
 buf.write('</vertices><triangles>\n')
 for a,b,c in mesh.faces:buf.write(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>\n')
 buf.write('</triangles></mesh>');newmesh=buf.getvalue().encode();del buf
 for info in z.infolist():
  n=info.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  b=z.read(n)
  if n=='3D/Objects/object_1.model':b,count=re.subn(rb'<mesh>.*?</mesh>',lambda _:newmesh,b,count=1,flags=re.S);assert count==1
  elif n=='Metadata/model_settings.config':
   for node in (ob,part):
    for x in node.findall('metadata'):
     if x.get('key') in ('name','source_file'):x.set('value',name)
     if x.get('face_count'):x.set('face_count',str(len(mesh.faces)))
   stat=part.find('mesh_stat');stat.set('face_count',str(len(mesh.faces)));b=ET.tostring(meta,encoding='utf-8',xml_declaration=True)
  w.writestr(info,b)
print('created',out,'vertices',len(v),'faces',len(mesh.faces),'offset',off)
