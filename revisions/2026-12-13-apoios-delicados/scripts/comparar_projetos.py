import sys,zipfile,xml.etree.ElementTree as ET,re,numpy as np,json
C='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';P='http://schemas.microsoft.com/3dmanufacturing/production/2015/06';ns={'m':C};vp=re.compile(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"');tp=re.compile(rb'<triangle v1="([^"]+)" v2="([^"]+)" v3="([^"]+)"')
def load(p):
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None;settings=json.loads(z.read('Metadata/project_settings.config'));meta=ET.fromstring(z.read('Metadata/model_settings.config'));root=ET.fromstring(z.read('3D/3dmodel.model'));d={}
  for o in meta.findall('object'):
   name=next(m.get('value') for m in o.findall('metadata') if m.get('key')=='name');res=next(x for x in root.findall('.//m:resources/m:object',ns) if x.get('id')==o.get('id'));comp=res.find('.//m:component',ns);item=next(x for x in root.findall('.//m:build/m:item',ns) if x.get('objectid')==o.get('id'));path=comp.get(f'{{{P}}}path').lstrip('/');data=z.read(path);oid=comp.get('objectid');match=re.search(rb'<object\s+id="'+oid.encode()+rb'"[^>]*>.*?</object>',data,re.S);assert match,(name,oid);mesh=match.group(0);v=np.array(vp.findall(mesh),float);f=tp.findall(mesh);d[name]={'v':v,'f':f,'transform':np.array(list(map(float,item.get('transform').split()))),'comp_transform':np.array(list(map(float,comp.get('transform').split()))),'parts':[(x.get('id'),x.get('subtype')) for x in o.findall('part')]}
  return d,settings
A,aa=load(sys.argv[1]);B,bb=load(sys.argv[2]);assert set(A)==set(B);out={}
for name,a in A.items():
 b=B[name];equal=a['v'].shape==b['v'].shape and np.array_equal(a['v'],b['v']) and a['f']==b['f'];out[name]={'vertices_before':len(a['v']),'vertices_after':len(b['v']),'faces_before':len(a['f']),'faces_after':len(b['f']),'mesh_equal':bool(equal),'max_transform_diff':float(np.abs(a['transform']-b['transform']).max()),'max_comp_transform_diff':float(np.abs(a['comp_transform']-b['comp_transform']).max()),'parts_before':len(a['parts']),'parts_after':len(b['parts'])}
out['global_config_changes']={k:[aa.get(k),bb.get(k)] for k in aa.keys()|bb.keys() if aa.get(k)!=bb.get(k)}
print(json.dumps(out,indent=2));open(sys.argv[3],'w').write(json.dumps(out,indent=2))
