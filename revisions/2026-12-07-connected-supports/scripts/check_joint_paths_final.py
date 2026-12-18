import json,math,re,collections
from pathlib import Path
import numpy as np
P=Path('/workspace/scratch/connection-audit');j=json.loads((P/'infant_reinforced_qa.json').read_text());offset=np.array([-.18159008026123047,.28007698059082031,-4.1748104095458984]);A=np.array([[1.,0.,0.],[0.,0.,-1.],[0.,1.,0.]]);t=np.array([90.,89.99923,33.9754028]);spec=[]
for jnt in j['joints']:
 a=A@(np.array(jnt['endpoint_main_mm'])-offset)+t;b=A@(np.array(jnt['endpoint_other_mm'])-offset)+t;r=jnt['radius_mm'];spec.append({'name':jnt['name'],'a':a,'b':b,'r':r,'hits':collections.Counter(),'zmin':min(a[2],b[2])-r,'zmax':max(a[2],b[2])+r,'xmin':min(a[0],b[0])-r,'xmax':max(a[0],b[0])+r,'ymin':min(a[1],b[1])-r,'ymax':max(a[1],b[1])+r})
feature='';width=.42;h=.12;z=0.;x=y=None;pat=re.compile(r'([XYEIJ])(-?\d*\.?\d+)')
with open(P/'easy5/plate_1.gcode') as f:
 for line in f:
  if line.startswith('; Z_HEIGHT:'):z=float(line.split(':',1)[1]);continue
  if line.startswith('; LAYER_HEIGHT:'):h=float(line.split(':',1)[1]);continue
  if line.startswith('; FEATURE:'):feature=line.split(':',1)[1].strip();continue
  if not line.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in pat.findall(line.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if x is not None and y is not None and nx is not None and ny is not None and d.get('E',0)>0 and ('X' in d or 'Y' in d):
   arc=line.startswith(('G2 ','G3 ')) and ('I' in d or 'J' in d)
   if arc:
    cx=x+d.get('I',0);cy=y+d.get('J',0);rr=math.hypot(x-cx,y-cy);a0=math.atan2(y-cy,x-cx);a1=math.atan2(ny-cy,nx-cx);delta=(a1-a0)%(2*math.pi) if line.startswith('G3 ') else -((a0-a1)%(2*math.pi));delta=delta if abs(delta)>1e-8 else (2*math.pi if line.startswith('G3 ') else -2*math.pi);steps=max(1,math.ceil(rr*abs(delta)/.2))
   else:steps=max(1,math.ceil(math.hypot(nx-x,ny-y)/.2))
   for s in spec:
    if z-h/2<s['zmin'] or z-h/2>s['zmax']:continue
    if arc:
     if abs(cx-(s['xmin']+s['xmax'])/2)>rr+(s['xmax']-s['xmin'])/2 or abs(cy-(s['ymin']+s['ymax'])/2)>rr+(s['ymax']-s['ymin'])/2:continue
    elif max(x,nx)<s['xmin'] or min(x,nx)>s['xmax'] or max(y,ny)<s['ymin'] or min(y,ny)>s['ymax']:continue
    a=s['a'];b=s['b'];v=b-a;vv=v@v
    for k in range(steps+1):
     q=k/steps;xx=cx+rr*math.cos(a0+q*delta) if arc else x+q*(nx-x);yy=cy+rr*math.sin(a0+q*delta) if arc else y+q*(ny-y);p=np.array([xx,yy,z-h/2]);u=(p-a)@v/vv
     if .05<=u<=.95 and np.linalg.norm(p-(a+u*v))<=max(.3,s['r']-.25):s['hits'][feature]+=1;break
  x,y=nx,ny
res=[{'name':s['name'],'axis_start_print_mm':s['a'].tolist(),'axis_end_print_mm':s['b'].tolist(),'radius_mm':s['r'],'feature_hit_segments':dict(s['hits'])} for s in spec];(P/'easy5/joint_path_screen.json').write_text(json.dumps({'method':'Samples G0/G1/G2/G3 extrusion centerlines against each nominal CAD reinforcement rod, accepting distances below radius−0.25 mm and projection 5–95%; includes underlying prior mesh, so not proof of actual rod deposition, support coverage or physical strength.', 'joints':res},indent=2));print(json.dumps(res,indent=2))
