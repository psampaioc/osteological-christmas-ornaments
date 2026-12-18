import sys,zipfile,xml.etree.ElementTree as ET,re,numpy as np
ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};pat=re.compile(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"')
for fn in sys.argv[1:]:
 with zipfile.ZipFile(fn) as z:
  root=ET.fromstring(z.read('3D/3dmodel.model'));res={o.attrib['id']:o for o in root.findall('.//m:resources/m:object',ns)}
  for item in root.findall('.//m:build/m:item',ns):
   comp=res[item.attrib['objectid']].find('.//m:component',ns);path=next(v for k,v in comp.attrib.items() if k.endswith('}path')).lstrip('/');data=z.read(path);vals=pat.findall(data);verts=np.array(vals,dtype=float);a=np.array(list(map(float,comp.attrib['transform'].split())));verts=verts@a[:9].reshape(3,3)+a[9:];a=np.array(list(map(float,item.attrib['transform'].split())));verts=verts@a[:9].reshape(3,3)+a[9:];lo=verts.min(axis=0);hi=verts.max(axis=0);assert np.all(lo[:2]>=-0.01) and np.all(hi[:2]<=180.01) and lo[2]>=-.01,(item.attrib['objectid'],lo,hi);print(fn.split('/')[-1],item.attrib['objectid'],'min',np.round(lo,2),'max',np.round(hi,2),flush=True)
