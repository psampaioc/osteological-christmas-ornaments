"""Summarize nominal slicer extrusion widths for model segments; not physical measurements."""
import collections,json,math,re,sys,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
f=Path(sys.argv[1]);out=Path(sys.argv[2]);p=re.compile(r'([XYEIJ])(-?\d*\.?\d+)')
with zipfile.ZipFile(f) as z:
 r=ET.fromstring(z.read('Metadata/slice_info.config')); mapping={o.attrib['identify_id']:o.attrib['name'] for o in r.findall('.//object')};res={};feature='';obj=None;w=.42;h=0.;x=y=None
 for raw in z.open('Metadata/plate_1.gcode'):
  s=raw.decode(errors='replace')
  if s.startswith('; OBJECT_ID:'):obj=s.split(':',1)[1].strip();continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if s.startswith('; LINE_WIDTH:'):
   try:w=float(s.split(':',1)[1].split()[0])
   except ValueError:pass
   continue
  if s.startswith('; Z_HEIGHT:'):h=float(s.split(':',1)[1]);continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in p.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and ('X' in d or 'Y' in d) and not feature.startswith(('Support','Custom','Brim','Skirt')):
   name=mapping.get(obj,'unknown');v=res.setdefault(name,{'length_mm':0.,'under_0_3_mm':0.,'under_0_4_mm':0.,'width_min':1e9,'feature_under_0_3_mm':collections.Counter(),'examples':[]})
   length=math.hypot(nx-x,ny-y)
   if s.startswith(('G2 ','G3 ')) and ('I' in d or 'J' in d):
    ax=x+d.get('I',0);ay=y+d.get('J',0);rad=math.hypot(x-ax,y-ay);start=math.atan2(y-ay,x-ax);end=math.atan2(ny-ay,nx-ax);delta=(end-start)%(2*math.pi) if s.startswith('G3 ') else (start-end)%(2*math.pi);length=rad*(delta if delta>1e-8 else 2*math.pi)
   v['length_mm']+=length;v['width_min']=min(w,v['width_min'])
   if w<.4:v['under_0_4_mm']+=length
   if w<.3:
    v['under_0_3_mm']+=length;v['feature_under_0_3_mm'][feature]+=length
    if len(v['examples'])<8:v['examples'].append({'z_mm':h,'width_mm':w,'feature':feature,'line':s.strip()})
  x,y=nx,ny
 for v in res.values():v['feature_under_0_3_mm']=dict(v['feature_under_0_3_mm'])
 out.write_text(json.dumps({'project':f.name,'limitation':'Nominal slicer line widths and centerline length, not measured physical extrusion or guaranteed connectivity. Model only.','objects':res},indent=2));print(f.name,[(k,round(v['length_mm']),round(v['under_0_3_mm']),round(v['under_0_4_mm']),round(v['width_min'],3)) for k,v in res.items()],flush=True)
