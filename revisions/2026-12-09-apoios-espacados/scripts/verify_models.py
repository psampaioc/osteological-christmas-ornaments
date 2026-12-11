"""Compare 3MF source meshes and transform values; usage: source candidate."""
import hashlib,json,re,sys,zipfile,xml.etree.ElementTree as ET

def data(path):
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None
  meshes=[]
  for name in sorted(n for n in z.namelist() if n.startswith('3D/Objects/') and n.endswith('.model')):
   for match in re.findall(rb'<mesh(?:\s[^>]*)?>.*?</mesh>',z.read(name),flags=re.S):
    meshes.append(hashlib.sha256(match).hexdigest())
  root=ET.fromstring(z.read('3D/3dmodel.model'))
  transforms=[]
  for node in root.iter():
   if node.tag.endswith(('}component','}item')) and node.get('transform'):
    transforms.append(tuple(float(v) for v in node.get('transform').split()))
  return sorted(meshes),transforms
src,dst=map(data,sys.argv[1:]);assert src[0] == dst[0], 'Meshes differ'
assert len(src[1]) == len(dst[1]), 'Transform count differs'
assert all(len(a)==len(b) and all(abs(x-y)<1e-5 for x,y in zip(a,b)) for a,b in zip(src[1],dst[1])), 'Transform differs'
print(json.dumps({'mesh_count':len(src[0]), 'mesh_hashes_identical':True, 'transform_tolerance_mm':1e-5}))
