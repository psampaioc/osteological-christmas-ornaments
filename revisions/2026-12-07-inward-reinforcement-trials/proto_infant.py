import time,json
from pathlib import Path
import numpy as np,trimesh
P=Path('/tmp/ornament-inward-trials');P.mkdir(parents=True,exist_ok=True);R=Path(__file__).resolve().parents[2];t=time.perf_counter();m=trimesh.load_mesh(R/'assets/ornaments/infant_cranium_13_months_ornament.stl');c=np.array([0.,8.,-2.]);eye=np.array([3.440796508789063,26.7629,-5.008506088256837]);print('source',len(m.faces),'volume',m.volume,'bounds',m.bounds.tolist(),flush=True)
# Incremental, homothetic inward sweeps. This is explicitly experimental:
# a radial motion is NOT guaranteed to remain inside the anatomical envelope.
scales=[.995,.990,.985,.980,.975,.970];copies=[]
for s in scales:
 q=m.copy();q.apply_translation(-c);q.apply_scale(s);q.apply_translation(c);copies.append(q)
print('start scaled union',scales,'elapsed',round(time.perf_counter()-t,1),flush=True)
u=trimesh.boolean.union(copies,engine='manifold',check_volume=True);print('scaled union faces',len(u.faces),'vol',u.volume,'elapsed',round(time.perf_counter()-t,1),flush=True)
# Restrict reinforcement to the cranium dome, not face and neck.
mask=trimesh.creation.box(extents=[120,80,120]);mask.apply_translation([0,48,0]);u=trimesh.boolean.intersection([u,mask],engine='manifold',check_volume=True);print('trimmed faces',len(u.faces),'vol',u.volume,'elapsed',round(time.perf_counter()-t,1),flush=True)
# Exclude the entire original eyelet envelope and the vertical through-bore corridor.
guard=trimesh.creation.cylinder(radius=3.8,height=24,sections=96);guard.apply_translation(eye);u=trimesh.boolean.difference([u,guard],engine='manifold',check_volume=True);print('guarded reinforcement faces',len(u.faces),'vol',u.volume,'elapsed',round(time.perf_counter()-t,1),flush=True)
f=trimesh.boolean.union([m,u],engine='manifold',check_volume=True);print('final',len(f.faces),'vol',f.volume,'components',len(f.split()),'watertight',f.is_watertight,'elapsed',round(time.perf_counter()-t,1),flush=True);f.export(P/'infant_radial_sweep_trial.stl');print('exported',flush=True)
