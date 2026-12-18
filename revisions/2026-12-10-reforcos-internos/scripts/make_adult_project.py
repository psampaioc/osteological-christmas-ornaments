import sys,zipfile,io,re,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,trimesh
src,meshpath,out=map(Path,sys.argv[1:]);m=trimesh.load_mesh(meshpath);assert m.is_volume
with zipfile.ZipFile(src) as z,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as w:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));ob=next(o for o in meta.findall('object') if any(x.get('key')=='name' and x.get('value')=='adult_complete.stl' for x in o.findall('metadata')));part=ob.find('part');p={x.get('key'):x.get('value') for x in part.findall('metadata')};off=np.array([float(p.get('source_offset_'+k,0)) for k in ('x','y','z')]);v=m.vertices-off
 buf=io.StringIO();buf.write('<mesh><vertices>\n');
 for x,y,zv in v:buf.write(f'<vertex x="{x:.9g}" y="{y:.9g}" z="{zv:.9g}"/>\n')
 buf.write('</vertices><triangles>\n')
 for a,b,c in m.faces:buf.write(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>\n')
 buf.write('</triangles></mesh>');mesh=buf.getvalue().encode();part.find('mesh_stat').set('face_count',str(len(m.faces)))
 for info in z.infolist():
  n=info.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  b=z.read(n)
  if n=='3D/Objects/object_2.model':b,count=re.subn(rb'<mesh>.*?</mesh>',lambda _:mesh,b,count=1,flags=re.S);assert count==1
  elif n=='Metadata/model_settings.config':b=ET.tostring(meta,encoding='utf-8',xml_declaration=True)
  w.writestr(info,b)
print('created',out,'vertices',len(v),'faces',len(m.faces),'offset',off)
