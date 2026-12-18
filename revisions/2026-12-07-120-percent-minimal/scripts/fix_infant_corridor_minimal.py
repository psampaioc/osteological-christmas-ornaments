import os
import sys,json,time
from pathlib import Path
import numpy as np,trimesh
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from thread_balance import intersection
P=Path(os.environ.get('ORNAMENT_TRIAL_DIR','/tmp/ornament120'));m=trimesh.load_mesh(P/'infant_cranium_13_months_scaled120_minimal_trial.stl');j=json.loads((P/'infant_cranium_13_months_scaled120_minimal_qa.json').read_text());c=np.array(j['eyelet_center_mm']);p=trimesh.creation.cylinder(radius=.45,height=20,sections=256);p.apply_translation(c);i=intersection(m,p);print('removed',i.volume if i else 0,flush=True);f=trimesh.boolean.difference([m,p],engine='manifold');parts=f.split();print('parts',len(parts),'volumes',[(x.volume) for x in parts],flush=True);print('watertight',f.is_watertight,'is_volume',f.is_volume,flush=True)
for r,h in [(.995,4.4),(.4,20)]:
 p=trimesh.creation.cylinder(radius=r,height=h,sections=192);p.apply_translation(c);a=intersection(f,p);print('probe',r,a.volume if a else 0,flush=True)
f.export(P/'infant_scaled120_minimal_core_clear_trial.stl');j.update({'original_thread_corridor_intersection_mm3':j['bore_thread_intersection_mm3'][1],'corridor_repair_radius_mm':.45,'material_removed_mm3':i.volume if i else 0.,'fixed_volume_mm3':f.volume,'fixed_components':len(parts),'fixed_watertight':f.is_watertight});(P/'infant_scaled120_minimal_core_clear_qa.json').write_text(json.dumps(j,indent=2))
