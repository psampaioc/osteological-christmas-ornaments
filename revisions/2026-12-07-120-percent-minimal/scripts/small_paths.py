import sys,re,json,zipfile,xml.etree.ElementTree as ET,math,collections
from pathlib import Path
project,out,bore=sys.argv[1:];pat=re.compile(r'([XYE])(-?\d*\.?\d+)'); report={}
with zipfile.ZipFile(project) as z:
 r=ET.fromstring(z.read('Metadata/slice_info.config'));plate=r.find('plate');names={o.attrib['identify_id']:o.attrib['name'] for o in plate.findall('object')};feature='';obj=None;x=y=None;zheight=0.;width=.42;D=collections.defaultdict(list)
 for b in z.open('Metadata/plate_1.gcode'):
  line=b.decode('utf-8','replace')
  if line.startswith('; Z_HEIGHT:'):zheight=float(line.split(':',1)[1]);continue
  if line.startswith('; LINE_WIDTH:'):
   try:width=float(line.split(':',1)[1].split()[0])
   except:pass
   continue
  if line.startswith('; FEATURE:'):feature=line.split(':',1)[1].strip();continue
  if line.startswith('; OBJECT_ID:'):obj=line.split(':',1)[1].strip();continue
  if not line.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in pat.findall(line.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if d.get('E',0)>0 and nx is not None and ny is not None and width<.3 and ('wall' in feature.lower()):D[(names.get(obj,'unknown'),feature)].append((nx,ny,zheight,width))
  x,y=nx,ny
centers={a['name']:a['center_mm'] for a in json.loads(Path(bore).read_text())['plates']['1']}
for (name,feature),arr in D.items():
 stem=name.removesuffix('_scaled120_trial.stl');c=centers.get(stem);dist=min((math.dist(v[:3],c) for v in arr),default=None) if c else None
 report[name+' | '+feature]={'count':len(arr),'nominal_min_width_mm':min(x[3] for x in arr),'near_eyelet_center_distance_mm':dist,'bounds_min_mm':[min(v[i] for v in arr) for i in range(3)],'bounds_max_mm':[max(v[i] for v in arr) for i in range(3)]}
print(json.dumps(report,indent=2));Path(out).write_text(json.dumps(report,indent=2))
