import collections,json,math,re,sys,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from shapely.geometry import LineString
from shapely.ops import unary_union
src=Path(sys.argv[1]);out=Path(sys.argv[2]);patt=re.compile(r'([XYEIJ])(-?\d*\.?\d+)')
with zipfile.ZipFile(src) as z:
 root=ET.fromstring(z.read('Metadata/slice_info.config'));names={o.get('identify_id'):o.get('name') for o in root.find('plate').findall('object')};obj=None;feature='';x=y=None;zv=0;wid=.42;counts=collections.Counter();extr=collections.Counter();first=collections.defaultdict(list)
 for raw in z.open('Metadata/plate_1.gcode'):
  s=raw.decode(errors='replace')
  if s.startswith('; Z_HEIGHT:'):zv=float(s.split(':',1)[1]);continue
  if s.startswith('; OBJECT_ID:'):obj=s.split(':',1)[1].strip();continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if s.startswith('; LINE_WIDTH:'):
   try:wid=float(s.split(':',1)[1].split()[0])
   except ValueError:pass
   continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in patt.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if d.get('E',0)>0 and x is not None and nx is not None and y is not None and ny is not None and ('X' in d or 'Y' in d):
   name=names.get(obj,'unknown');base='support' if feature.startswith('Support') else 'brim' if feature in ['Brim','Skirt'] else 'other' if feature=='Custom' else 'model';extr[(name,base)]+=d['E'];counts[(name,base)]+=1
   if abs(zv-.2)<.01 and base in ('model','support','brim'):
    arc=s.startswith(('G2 ','G3 ')) and ('I' in d or 'J' in d)
    if arc:
     cx=x+d.get('I',0);cy=y+d.get('J',0);rad=math.hypot(x-cx,y-cy);a=math.atan2(y-cy,x-cx);b=math.atan2(ny-cy,nx-cx);delta=(b-a)%(2*math.pi) if s.startswith('G3 ') else -((a-b)%(2*math.pi));delta=delta if abs(delta)>1e-8 else 2*math.pi;ts=np.linspace(0,1,max(2,math.ceil(rad*abs(delta)/.25)+1));points=np.column_stack([cx+rad*np.cos(a+ts*delta),cy+rad*np.sin(a+ts*delta)])
    else:points=np.array([[x,y],[nx,ny]])
    first[(name,base)].append(LineString(points).buffer(wid/2,cap_style='round',join_style='round'))
  x,y=nx,ny
 res={}
 for name in sorted(set(names.values())):
  res[name]={'model_filament_mm':round(extr[(name,'model')],1),'support_filament_mm':round(extr[(name,'support')],1),'brim_filament_mm':round(extr[(name,'brim')],1),'first_layer_areas_mm2':{kind:round(unary_union(lines).area,2) for (n,kind),lines in first.items() if n==name and lines}}
 out.write_text(json.dumps({'method':'Nominal G-code relative E for model/support/brim; projected XY first layer area union with line widths; approximates printed footprints, not adhesion, collisions, print quality or material strength.', 'objects':res},indent=2));print(json.dumps(res,indent=2))
