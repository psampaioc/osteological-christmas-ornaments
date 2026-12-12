import zipfile,re,sys,json,math
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage
pat=re.compile(r'([XYEIJ])(-?\d*\.?\d+)');pitch=.2;I=Image.new('1',(901,901));dr=ImageDraw.Draw(I);z=0.;feature='';x=y=None;count=0
with zipfile.ZipFile(sys.argv[1]) as zf:
 for raw in zf.open('Metadata/plate_1.gcode'):
  s=raw.decode(errors='replace')
  if s.startswith('; Z_HEIGHT:'):
   z=float(s.split(':',1)[1]);
   if z>.201:break
   continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={a:float(b) for a,b in pat.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if abs(z-.2)<.01 and feature.startswith('Support') and d.get('E',0)>0 and x is not None and nx is not None and y is not None and ny is not None and ('X'in d or 'Y'in d):
   if s.startswith(('G2 ','G3 ')) and ('I'in d or 'J'in d):
    cx=x+d.get('I',0);cy=y+d.get('J',0);r=math.hypot(x-cx,y-cy);a=math.atan2(y-cy,x-cx);b=math.atan2(ny-cy,nx-cx);delta=(b-a)%(2*math.pi) if s.startswith('G3 ') else -((a-b)%(2*math.pi));delta=delta if abs(delta)>1e-8 else 2*math.pi;n=max(2,math.ceil(r*abs(delta)/.2));points=[(round((cx+r*math.cos(a+delta*i/n))/pitch),round((cy+r*math.sin(a+delta*i/n))/pitch)) for i in range(n+1)]
   else:points=[(round(x/pitch),round(y/pitch)),(round(nx/pitch),round(ny/pitch))]
   dr.line(points,fill=1,width=2);count+=1
  x,y=nx,ny
m=np.asarray(I,dtype=bool);m=ndimage.binary_closing(m,structure=np.ones((3,3)));lab,n=ndimage.label(m);sizes=np.bincount(lab.ravel());n2=int(sum(sizes[1:]*pitch*pitch>=1));print(sys.argv[1], 'base_components_ge_1mm2=',n2,'area=',round(m.sum()*pitch*pitch,1),'segments=',count)
