import os
import json,sys,zipfile,xml.etree.ElementTree as ET,re,math,collections
from pathlib import Path
project=Path(sys.argv[1]);out=Path(sys.argv[2]);places=json.loads((Path(os.environ.get('ORNAMENT_TRIAL_DIR','/tmp/ornament120'))/'plate_120_bounds.json').read_text());places=[{'name':p['name'],'x':p['min'][0],'y':p['min'][1],'w':p['max'][0]-p['min'][0],'h':p['max'][1]-p['min'][1]} for p in places];data={};pat=re.compile(r'([XYE])(-?\d*\.?\d+)')
with zipfile.ZipFile(project) as z:
 r=ET.fromstring(z.read('Metadata/slice_info.config'))
 for plate in r.findall('plate'):
  pid=int(next(x.attrib['value'] for x in plate.findall('metadata') if x.attrib.get('key')=='index'));g=f'Metadata/plate_{pid}.gcode'
  if g not in z.namelist():continue
  names={o.attrib['identify_id']:o.attrib['name'].removesuffix('_scaled120_trial.stl') for o in plate.findall('object')};objs={p['name']:p for p in places if p['name'] in names.values()};feature='';obj=None;x=y=None;zheight=0.;hits=collections.Counter();examples={}
  for line in z.open(g):
   line=line.decode('utf-8','replace')
   if line.startswith('; Z_HEIGHT:'):zheight=float(line.split(':',1)[1]);continue
   if line.startswith('; FEATURE:'):feature=line.split(':',1)[1].strip();continue
   if line.startswith('; OBJECT_ID:'):obj=line.split(':',1)[1].strip();continue
   if not line.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
   d={k:float(v) for k,v in pat.findall(line.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
   if feature.startswith('Support') and d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None:
    owner=names.get(obj)
    if owner in objs:
     for name,p in objs.items():
      if name==owner:continue
      # Bed-coordinate XY bounding box only; this deliberately overflags.
      if max(x,nx)<p['x']-.25 or min(x,nx)>p['x']+p['w']+.25 or max(y,ny)<p['y']-.25 or min(y,ny)>p['y']+p['h']+.25:continue
      key=(owner,name);hits[key]+=1;examples.setdefault(key,{'z_mm':zheight,'line':line.strip()})
   x,y=nx,ny
  data[str(pid)]=[{'support_owner':k[0],'neighbor_bbox':k[1],'count':v,'example':examples[k]} for k,v in hits.items()]
  print('plate',pid,'potential bbox crossings',len(hits),list(hits.items())[:12],flush=True)
out.write_text(json.dumps({'method':'Support extrusion endpoint bounding boxes compared with neighboring model XY bounding boxes; no z or full arc geometry; overflags and underflags possible','plates':data},indent=2))
