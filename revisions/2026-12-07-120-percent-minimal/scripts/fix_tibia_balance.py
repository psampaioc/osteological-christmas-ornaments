import os
import sys,json,time,numpy as np,trimesh
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import generate_eyelet_v41 as eye
from refine_eyelet_v41 import bone_from_v4
from thread_balance import intersection,thread_balance
R=Path(__file__).resolve().parents[3];P=Path(os.environ.get('ORNAMENT_TRIAL_DIR','/tmp/ornament120'));j=json.loads((R/'revisions/2026-12-05-v41-micro-eyelet/qa/tibia.json').read_text());m=bone_from_v4(j);m.apply_scale(1.2);sh=eye.make_eyelet();best=None;tests=[]
for x in np.linspace(-5.3,-4.5,5):
 for z in np.linspace(-1.5,1.5,7):
  loc,_,_=m.ray.intersects_location([[x,30,z]],[[0,-1,0]],multiple_hits=True)
  if not len(loc):continue
  point=loc[np.argmax(loc[:,1])];hook=sh.copy();hook.apply_translation(point);o=intersection(m,hook)
  if o is None or o.volume<1:continue
  f=trimesh.boolean.union([m,hook],engine='manifold');c=point+[0,eye.CENTER_Y,0];test=[]
  for rad,L in [(.995,4.4),(.4,20)]:
   p=trimesh.creation.cylinder(radius=rad,height=L,sections=96);p.apply_translation(c);i=intersection(f,p);test.append(i.volume if i else 0)
  if any(k>1e-4 for k in test):continue
  bal=thread_balance(f,c);tilt=bal['max_long_axis_inclination_deg'];item={'base':point.tolist(),'root_overlap':o.volume,'tilt':tilt,'probes':test,'balance':bal};tests.append(item);print('x',round(x,2),'z',round(z,2),'y',round(point[1],2),'tilt',round(tilt,2),flush=True)
  if best is None or tilt<best[0]:best=(tilt,item,f)
if best:
 print('best',best[0],best[1]['base'],flush=True);best[2].export(P/'tibia_scaled120_balanced_trial.stl');(P/'tibia_balance_best.json').write_text(json.dumps(best[1],indent=2))
(P/'tibia_balance_trials.json').write_text(json.dumps(tests,indent=2))
