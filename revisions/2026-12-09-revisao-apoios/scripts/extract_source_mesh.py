"""Extract first component in original mesh coordinates for geometric screens."""
from pathlib import Path
import sys,zipfile,re,xml.etree.ElementTree as ET
import numpy as np,trimesh
project=Path(sys.argv[1]);out=Path(sys.argv[2]);ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
with zipfile.ZipFile(project) as z:
 root=ET.fromstring(z.read('3D/3dmodel.model'));co=root.find('.//m:resources/m:object/m:components/m:component',ns);ca=np.array(list(map(float,co.get('transform').split())));assert np.allclose(ca,np.array([1,0,0,0,1,0,0,0,1,0,0,0])), 'Only the identity first-component transform is supported';path=next(v for k,v in co.attrib.items() if k.endswith('}path')).lstrip('/');data=z.read(path);verts=np.asarray(re.findall(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',data),dtype=float);faces=np.asarray(re.findall(rb'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',data),dtype=int);meta=ET.fromstring(z.read('Metadata/model_settings.config'));part=meta.find('object/part');m={x.get('key'):x.get('value') for x in part.findall('metadata')};offset=np.array([float(m['source_offset_'+k]) for k in ('x','y','z')]);assert len(verts)>0 and len(faces)>0
mesh=trimesh.Trimesh(vertices=verts+offset,faces=faces,process=False);mesh.export(out);print('exported',out,len(verts),'vertices',len(faces),'faces')
