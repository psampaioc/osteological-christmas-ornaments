import os
import json, random
from pathlib import Path
shapes=[s for s in json.loads((Path(__file__).resolve().parent/'packing_shapes.json').read_text()) if s['name']!='infant_cranium_13_months_ornament'];random.seed(27041)

def fits_free(new,rect):
 x,y,w,h=rect;X,Y,W,H=new
 return not (X>=x+w or X+W<=x or Y>=y+h or Y+H<=y)
def place_free(rects,box):
 X,Y,W,H=box;out=[]
 for x,y,w,h in rects:
  if not fits_free(box,(x,y,w,h)):out.append((x,y,w,h));continue
  if X>x:out.append((x,y,X-x,h))
  if X+W<x+w:out.append((X+W,y,x+w-X-W,h))
  if Y>y:out.append((x,y,w,Y-y))
  if Y+H<y+h:out.append((x,Y+H,w,y+h-Y-H))
 keep=[]
 for i,a in enumerate(out):
  if a[2]<=1e-6 or a[3]<=1e-6:continue
  if any(i!=j and a[0]>=b[0]-1e-8 and a[1]>=b[1]-1e-8 and a[0]+a[2]<=b[0]+b[2]+1e-8 and a[1]+a[3]<=b[1]+b[3]+1e-8 and (a!=b or j<i) for j,b in enumerate(out)):continue
  keep.append(a)
 return keep

def trial(pad,edge,method):
 free=[];placements=[];order=sorted(shapes,key=lambda s:-(s['area']**random.uniform(.75,1.25))*random.uniform(.55,1.45))
 for s in order:
  options=[]
  for n,rects in enumerate(free+[[(edge,edge,180-2*edge,180-2*edge)]]):
   for fx,fy,fw,fh in rects:
    for v in s['variants']:
     w,h=v['w']+2*pad,v['h']+2*pad
     if w>fw+1e-8 or h>fh+1e-8:continue
     short=min(fw-w,fh-h);long=max(fw-w,fh-h);waste=fw*fh-w*h
     score= (n*100000 + (short*100+long if method==0 else waste+short*5) + random.random()*15)
     options.append((score,n,(fx,fy,w,h),v))
  if not options:return None
  _,n,box,v=min(options,key=lambda x:x[0]);
  if n==len(free):free.append([(edge,edge,180-2*edge,180-2*edge)])
  free[n]=place_free(free[n],box);placements.append({'name':s['name'],'plate':n+1,'x':box[0]+pad,'y':box[1]+pad,'w':v['w'],'h':v['h'],'deg':v['deg'],'minx':v['minx'],'miny':v['miny']})
 return placements
best=None
for i in range(2500):
 p=trial(7,5,i%2)
 if best is None or max(x['plate'] for x in p)<max(x['plate'] for x in best):
  best=p;print('iteration',i,'plates',max(x['plate'] for x in best),flush=True);(Path(os.environ.get('ORNAMENT_TRIAL_DIR','/tmp/ornament120'))/'compact_search_placements.json').write_text(json.dumps(best,indent=2))
print('final groups')
for i in range(1,max(x['plate'] for x in best)+1):print(i,[x['name'] for x in best if x['plate']==i])
