"""Bound nominal model/support/brim deposition centerlines, including sampled arcs.
Does not check nozzle carriage, thermal expansion or actual line width outside bed.
"""
import math,re,sys,json,zipfile
from pathlib import Path
f=Path(sys.argv[1]);out=Path(sys.argv[2]);reg=re.compile(r'([XYEIJ])(-?\d*\.?\d+)');feature='';x=y=None;zheight=0.;bounds=[float('inf'),float('inf'),float('inf'),float('-inf'),float('-inf'),float('-inf')];cnt=0
with zipfile.ZipFile(f) as z:
 for raw in z.open('Metadata/plate_1.gcode'):
  s=raw.decode(errors='replace')
  if s.startswith('; Z_HEIGHT:'):zheight=float(s.split(':',1)[1]);continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in reg.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and ('X' in d or 'Y' in d) and feature!='Custom':
   pts=[(x,y),(nx,ny)]
   if s.startswith(('G2 ','G3 ')) and ('I' in d or 'J' in d):
    cx=x+d.get('I',0);cy=y+d.get('J',0);r=math.hypot(x-cx,y-cy);a=math.atan2(y-cy,x-cx);b=math.atan2(ny-cy,nx-cx);delta=(b-a)%(2*math.pi) if s.startswith('G3 ') else -((a-b)%(2*math.pi));delta=delta if abs(delta)>1e-8 else 2*math.pi;steps=max(1,math.ceil(r*abs(delta)/.25));pts.extend((cx+r*math.cos(a+delta*i/steps),cy+r*math.sin(a+delta*i/steps)) for i in range(steps+1))
   for xx,yy in pts:bounds[0]=min(bounds[0],xx);bounds[1]=min(bounds[1],yy);bounds[2]=min(bounds[2],zheight);bounds[3]=max(bounds[3],xx);bounds[4]=max(bounds[4],yy);bounds[5]=max(bounds[5],zheight)
   cnt+=1
  x,y=nx,ny
assert cnt and all(-.01<=v<=180.01 for v in bounds),(f,bounds);out.write_text(json.dumps({'project':str(f),'nominal_extrusion_centerline_bounds_mm':{'min':bounds[:3],'max':bounds[3:]},'segments':cnt,'method':'E-positive non-Custom G-code endpoints and 0.25mm arc samples, excluding purge and travel. Centerline only; not line width or full nozzle/carriage envelope.'},indent=2));print(f.name,[round(x,2) for x in bounds],flush=True)
