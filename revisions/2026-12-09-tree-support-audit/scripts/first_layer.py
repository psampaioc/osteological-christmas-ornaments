"""Summarize nominal first-layer path lengths and extrusion per object/feature."""
import collections,json,math,re,sys,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
p=Path(sys.argv[1]);out=Path(sys.argv[2]);reg=re.compile(r'([XYE])(-?\d*\.?\d+)');feature='';obj=None;x=y=None;zheight=None;first=None;v={}
with zipfile.ZipFile(p) as z:
 r=ET.fromstring(z.read('Metadata/slice_info.config'));names={o.get('identify_id'):o.get('name') for o in r.findall('.//object')}
 for raw in z.open('Metadata/plate_1.gcode'):
  s=raw.decode(errors='replace')
  if s.startswith('; Z_HEIGHT:'):
   zheight=float(s.split(':',1)[1]);first=zheight if first is None else first
   if zheight>first+.001:break
   continue
  if s.startswith('; OBJECT_ID:'):obj=s.split(':',1)[1].strip();continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(q) for k,q in reg.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if zheight is not None and d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and ('X' in d or 'Y' in d):
   name=names.get(obj,'unassigned');key=name+' | '+feature;q=v.setdefault(key,{'segments':0,'path_length_mm_approx':0.,'extruded_filament_mm':0.});q['segments']+=1;q['path_length_mm_approx']+=math.hypot(nx-x,ny-y);q['extruded_filament_mm']+=d['E']
  x,y=nx,ny
out.write_text(json.dumps({'project':str(p),'first_layer_z_mm':first,'notes':'G-code first layer. Length uses arc endpoints as straight chords. Presence or magnitude does not prove bed adhesion.','features':v},indent=2));print(p.name,'Z',first,[(k,round(x['path_length_mm_approx'],1),round(x['extruded_filament_mm'],2)) for k,x in v.items()],flush=True)
