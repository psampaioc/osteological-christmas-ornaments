"""Check transformed 3MF model vertex bounds and coarse inter-object support XY paths.
Only the first component is measured (printed model; blockers are nonprinted).
Support screen is a conservative bounding-box heuristic; no full nozzle, Z, or arc check.
"""
import collections,json,math,re,sys,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
project=Path(sys.argv[1]);out=Path(sys.argv[2]);ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};vpat=re.compile(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"');mpat=re.compile(r'([XYE])(-?\d*\.?\d+)')
with zipfile.ZipFile(project) as z:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));names={o.attrib['id']:next(m.attrib.get('value') for m in o.findall('metadata') if m.attrib.get('key')=='name') for o in meta.findall('object')};root=ET.fromstring(z.read('3D/3dmodel.model'));objs={o.attrib['id']:o for o in root.findall('.//m:resources/m:object',ns)};bounds={}
 for b in root.findall('.//m:build/m:item',ns):
  oid=b.attrib['objectid'];comp=objs[oid].find('.//m:component',ns);path=next(v for k,v in comp.attrib.items() if k.endswith('}path')).lstrip('/');verts=np.array(vpat.findall(z.read(path)),dtype=float);ca=np.array(list(map(float,comp.attrib['transform'].split())));ba=np.array(list(map(float,b.attrib['transform'].split())));verts=(verts@ca[:9].reshape(3,3)+ca[9:])@ba[:9].reshape(3,3)+ba[9:];lo=verts.min(axis=0);hi=verts.max(axis=0);assert np.all(lo>=-.01) and np.all(hi<=180.01),(names[oid],lo,hi);bounds[names[oid]]={'min_mm':lo.tolist(),'max_mm':hi.tolist()}
 info=ET.fromstring(z.read('Metadata/slice_info.config'));results={}
 for plate in info.findall('plate'):
  pid=int(next(x.attrib['value'] for x in plate.findall('metadata') if x.attrib.get('key')=='index'));g=f'Metadata/plate_{pid}.gcode'
  if g not in z.namelist():continue
  mapping={o.attrib['identify_id']:o.attrib['name'] for o in plate.findall('object')};feature='';obj=None;x=y=None;zheight=0.;hits=collections.Counter();examples={}
  for line in z.open(g):
   line=line.decode('utf-8','replace')
   if line.startswith('; Z_HEIGHT:'):zheight=float(line.split(':',1)[1]);continue
   if line.startswith('; FEATURE:'):feature=line.split(':',1)[1].strip();continue
   if line.startswith('; OBJECT_ID:'):obj=line.split(':',1)[1].strip();continue
   if not line.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
   d={k:float(v) for k,v in mpat.findall(line.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
   if feature.startswith('Support') and d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None:
    owner=mapping.get(obj)
    if owner in bounds:
     for name,p in bounds.items():
      if name==owner:continue
      lo=p['min_mm'];hi=p['max_mm']
      if max(x,nx)<lo[0]-.25 or min(x,nx)>hi[0]+.25 or max(y,ny)<lo[1]-.25 or min(y,ny)>hi[1]+.25:continue
      key=(owner,name);hits[key]+=1;examples.setdefault(key,{'z_mm':zheight,'line':line.strip()})
   x,y=nx,ny
  results[str(pid)]=[{'support_owner':k[0],'neighbor_bbox':k[1],'count':v,'example':examples[k]} for k,v in hits.items()]
 out.write_text(json.dumps({'method':'Full transformed model vertex bounds; approximate support XY endpoint bounds only, not arcs, Z or nozzle collision. Blockers excluded.','object_bounds':bounds,'potential_crossings':results},indent=2));print(project.name,'bounds',len(bounds),'potential crossings',results,flush=True)
