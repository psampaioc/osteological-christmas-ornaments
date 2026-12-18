import sys,zipfile,xml.etree.ElementTree as ET,re,json,collections,numpy as np
p=sys.argv[1];out=sys.argv[2];C='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';P='http://schemas.microsoft.com/3dmanufacturing/production/2015/06';ns={'m':C};pat=re.compile(r'([XYE])(-?\d*\.?\d+)')
with zipfile.ZipFile(p) as z:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));root=ET.fromstring(z.read('3D/3dmodel.model'));bbox={}
 for o in meta.findall('object'):
  name=next(m.get('value') for m in o.findall('metadata') if m.get('key')=='name');res=next(x for x in root.findall('.//m:resources/m:object',ns) if x.get('id')==o.get('id'));comp=res.find('.//m:component',ns);ca=np.array(list(map(float,comp.get('transform').split())));ba=np.array(list(map(float,next(x for x in root.findall('.//m:build/m:item',ns) if x.get('objectid')==o.get('id')).get('transform').split())));content=z.read(comp.get(f'{{{P}}}path').lstrip('/'));oid=comp.get('objectid');seg=re.search(rb'<object\s+id="'+oid.encode()+rb'"[^>]*>.*?</object>',content,re.S).group(0);v=np.array(re.findall(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',seg),float);w=(v@ca[:9].reshape(3,3)+ca[9:])@ba[:9].reshape(3,3)+ba[9:];bbox[name]=[w.min(0).tolist(),w.max(0).tolist()]
 info=ET.fromstring(z.read('Metadata/slice_info.config'));names={o.get('identify_id'):o.get('name') for o in info.find('plate').findall('object')};feature='';obj=None;x=y=None;zheight=0.;hits=collections.Counter();examples={};ranges=collections.defaultdict(list)
 for raw in z.open('Metadata/plate_1.gcode'):
  s=raw.decode(errors='replace')
  if s.startswith('; Z_HEIGHT:'):zheight=float(s.split(':',1)[1]);continue
  if s.startswith('; OBJECT_ID:'):obj=s.split(':',1)[1].strip();continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in pat.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if feature.startswith('Support') and d.get('E',0)>0 and x is not None and nx is not None and y is not None and ny is not None:
   owner=names.get(obj)
   if owner in bbox:
    for name,(lo,hi) in bbox.items():
     if name==owner:continue
     if max(x,nx)<lo[0]-.25 or min(x,nx)>hi[0]+.25 or max(y,ny)<lo[1]-.25 or min(y,ny)>hi[1]+.25 or zheight<lo[2]-.25 or zheight>hi[2]+.25:continue
     k=(owner,name);hits[k]+=1;examples.setdefault(k,{'z_mm':zheight,'line':s.strip()})
  x,y=nx,ny
 res={'bounds':bbox,'support_near_neighbor_bbox':[{'owner':a,'neighbor':b,'count':n,'example':examples[(a,b)]} for (a,b),n in hits.items()],'method':'vertices after project transforms; line endpoint bounding boxes vs neighboring 3D bounding boxes, coarse over/underflags arcs and true geometry; not nozzle collision simulation'}
 open(out,'w').write(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
