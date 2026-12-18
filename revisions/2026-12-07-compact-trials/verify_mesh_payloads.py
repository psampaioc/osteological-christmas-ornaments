import hashlib,sys,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
N={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
def get(path):
 with zipfile.ZipFile(path) as z:
  x=ET.fromstring(z.read('Metadata/model_settings.config'));names={o.attrib['id']:next(m.attrib['value'] for m in o.findall('metadata') if m.attrib.get('key')=='name') for o in x.findall('object')};r=ET.fromstring(z.read('3D/3dmodel.model'));d={}
  for o in r.findall('.//m:resources/m:object',N):
   i=o.attrib['id'];c=o.find('.//m:component',N);p=next(v for k,v in c.attrib.items() if k.endswith('}path')).lstrip('/');data=z.read(p);start=data.index(b'<mesh>');end=data.index(b'</mesh>')+len(b'</mesh>');d[names[i]]=hashlib.sha256(data[start:end]).hexdigest()
  return d
prior=get(sys.argv[1]);count=0
for p in sys.argv[2:]:
 cur=get(p)
 for name,sha in cur.items():
  print(Path(p).name,name,'match',sha==prior.get(name));count+=1
print('total models checked',count)
