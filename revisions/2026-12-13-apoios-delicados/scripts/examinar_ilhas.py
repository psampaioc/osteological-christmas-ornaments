import sys,zipfile,re,collections,math
z0,x0,y0,r=map(float,sys.argv[2:]);pat=re.compile(r'([XYE])(-?\d*\.?\d+)');feature='';z=0;x=y=None;count=collections.Counter();samples={}
with zipfile.ZipFile(sys.argv[1]) as f:
 for raw in f.open('Metadata/plate_1.gcode'):
  s=raw.decode(errors='replace')
  if s.startswith('; Z_HEIGHT:'):z=float(s.split(':',1)[1]);continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in pat.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if abs(z-z0)<.01 and nx is not None and ny is not None and d.get('E',0)>0 and math.hypot(nx-x0,ny-y0)<=r:
   count[feature]+=1;samples.setdefault(feature,s.strip())
  x,y=nx,ny
print('region',z0,x0,y0,dict(count));print(samples)
