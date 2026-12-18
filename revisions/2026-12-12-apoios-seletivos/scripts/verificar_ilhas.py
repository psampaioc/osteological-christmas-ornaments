"""Heuristic: raster G-code, report freshly extruded 2D islands far from previous model/support.
Does not simulate bridging, stability, adhesion, thermal behavior or physical bonding.
"""
import zipfile,re,math,json,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
p=Path(sys.argv[1]);out=Path(sys.argv[2]);pitch=.25;S=721;pat=re.compile(r'([XYEIJ])(-?\d*\.?\d+)');k=np.ones((5,5),bool); layers={};z=0.;feature='';width=.42;x=y=None
with zipfile.ZipFile(p) as arc:
 for raw in arc.open('Metadata/plate_1.gcode'):
  s=raw.decode(errors='replace')
  if s.startswith('; Z_HEIGHT:'):z=round(float(s.split(':',1)[1]),3);continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if s.startswith('; LINE_WIDTH:'):
   try:width=float(s.split(':',1)[1].split()[0])
   except ValueError:pass
   continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={a:float(b) for a,b in pat.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and ('X' in d or 'Y' in d):
   typ='support' if feature.startswith('Support') else 'model' if feature not in ('Brim','Skirt','Custom') else None
   if typ:
    if z not in layers: layers[z]={t:Image.new('1',(S,S)) for t in ('model','support')}
    image=layers[z][typ];draw=ImageDraw.Draw(image);arc_motion=s.startswith(('G2 ','G3 ')) and ('I' in d or 'J' in d)
    if arc_motion:
     cx=x+d.get('I',0);cy=y+d.get('J',0);r=math.hypot(x-cx,y-cy);a=math.atan2(y-cy,x-cx);b=math.atan2(ny-cy,nx-cx);delta=(b-a)%(2*math.pi) if s.startswith('G3 ') else -((a-b)%(2*math.pi));delta=delta if abs(delta)>1e-8 else 2*math.pi;n=max(2,math.ceil(r*abs(delta)/.25));pts=[(round((cx+r*math.cos(a+delta*i/n))/pitch),round((cy+r*math.sin(a+delta*i/n))/pitch)) for i in range(n+1)]
    else:pts=[(round(x/pitch),round(y/pitch)),(round(nx/pitch),round(ny/pitch))]
    draw.line(pts,fill=1,width=max(1,round(width/pitch)))
  x,y=nx,ny
lastmodel=None;history=[];records=[]
for zz,im in sorted(layers.items()):
 model=np.asarray(im['model'],dtype=bool);support=np.asarray(im['support'],dtype=bool)
 prior=lastmodel if lastmodel is not None else np.zeros_like(model)
 # Support below with up to the configured separation plus one layer.
 supp=np.zeros_like(model)
 for h,hs in history:
  if 0<zz-h<=.5:supp|=hs
 bearing=ndimage.binary_dilation(prior|supp,structure=k)
 missing=model&~bearing
 labels,n=ndimage.label(missing);sizes=np.bincount(labels.ravel());count=int(sum(sizes[1:]>=12));area=float(missing.sum()*pitch*pitch)
 if zz>.3 and count:
  ids=np.flatnonzero(sizes>=12);ids=ids[ids!=0];centroids=ndimage.center_of_mass(missing,labels,ids);pts=[{'x_mm':round(c[1]*pitch,2),'y_mm':round(c[0]*pitch,2),'area_mm2':round(float(sizes[i])*pitch*pitch,2)} for i,c in zip(ids,centroids)];records.append({'z_mm':zz,'candidate_islands_ge_0_75mm2':count,'uncovered_area_mm2':round(area,2),'largest_mm2':round(float(sizes[1:].max(initial=0))*pitch*pitch,2),'centroids':pts})
 if model.any():lastmodel=model
 history.append((zz,support));history=[v for v in history if zz-v[0]<.6]
result={'method':'Approx raster 0.25mm; material beyond 0.5mm of most recent non-empty model layer or support within 0.5mm below, per model layer; components >=0.75mm²; ignores bridge feasibility, orientation, width accuracy and thermal/mechanical physics. Does not prove printability or absence of failures.','layers_with_candidates':len(records),'candidate_islands_sum':sum(v['candidate_islands_ge_0_75mm2'] for v in records),'total_uncovered_area_mm2_layers':round(sum(v['uncovered_area_mm2'] for v in records),2),'records':records}
out.write_text(json.dumps(result,indent=2));print(p.parent.name, result['layers_with_candidates'],result['candidate_islands_sum'],result['total_uncovered_area_mm2_layers'])
