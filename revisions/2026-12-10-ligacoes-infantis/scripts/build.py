import json,time,sys
from pathlib import Path
import numpy as np,trimesh
R=Path(__file__).resolve().parents[3];sys.path.insert(0,str(R))
import mesh_common as mc
base_path=Path(sys.argv[1]);P=Path(sys.argv[2]);P.mkdir(parents=True,exist_ok=True);base=trimesh.load_mesh(base_path);start=time.time();shift=np.array([0.,.43,0.]);assert mc.sha256(base_path)=='7e2dda4618930db77053723a518aae501bdaa01523f4a5a43636072f0eece9ba', 'Unexpected baseline: extract the 3MF from commit 42acf83 using the documented script.'
# Jaw endpoints are from earlier 0.4-mm eroded-component search; both ends land on distinct major cores.
spec=[('jaw_left',np.array([-13.35099678,-9.14532776,7.37765121])+shift,np.array([-14.15099678,-10.74532776,8.17765121])+shift,1.0),('jaw_right',np.array([13.04900322,-9.14532776,6.57765121])+shift,np.array([13.04900322,-10.74532776,6.57765121])+shift,1.0),('shell_left',np.array([-19.35,10.08,8.98]),np.array([-18.95,10.88,10.18]),.75),('shell_right',np.array([19.45,10.48,6.98]),np.array([18.65,10.48,8.18]),.75),('front_suture',np.array([-1.4,25.3,18.6]),np.array([1.0,25.3,18.6]),.6),('back_suture',np.array([-1.4,27.3,-11.8]),np.array([1.0,27.3,-11.8]),.6)]
spec = [item for item in spec if item[0] not in ('front_suture','back_suture')]
spec.extend([('posterior_base_left',np.array([-8.15099678,-16.74532776,-11.02234879])+shift,np.array([-8.15099678,-16.74532776,-12.22234879])+shift,.8),('posterior_base_right',np.array([6.64900322,-16.74532776,-12.22234879])+shift,np.array([6.64900322,-16.74532776,-13.02234879])+shift,.8)])
parts=[];records=[]
for name,a,b,r in spec:
 d=b-a;c=trimesh.creation.cylinder(radius=r,height=np.linalg.norm(d),sections=32);T=trimesh.geometry.align_vectors([0,0,1],d);T[:3,3]=(a+b)/2;c.apply_transform(T);caps=[];overlaps=[]
 for pt in (a,b):
  sp=trimesh.creation.icosphere(subdivisions=2,radius=r);sp.apply_translation(pt);caps.append(sp); inter=trimesh.boolean.intersection([base,sp],engine='manifold');overlaps.append(float(inter.volume) if inter else 0.)
 rod=trimesh.boolean.union([c,*caps],engine='manifold');inter=trimesh.boolean.intersection([base,rod],engine='manifold');parts.append(rod);records.append({'name':name,'endpoint_a_mm':a.tolist(),'endpoint_b_mm':b.tolist(),'radius_mm':r,'endpoint_intersection_mm3':overlaps,'total_overlap_mm3':float(inter.volume) if inter else 0.,'capsule_volume_mm3':float(rod.volume)});print(name,'endpoint overlap',overlaps,flush=True)
assert all(min(c['endpoint_intersection_mm3'])>.03 for c in records)
f=trimesh.boolean.union([base,*parts],engine='manifold');print('union completed',len(f.faces),flush=True);f.export(P/'trial.stl');print('base',base.volume,'trial',f.volume,'added',f.volume-base.volume,'components',len(f.split()),'watertight',f.is_watertight,flush=True)
(P/'trial.json').write_text(json.dumps({'base_sha256':mc.sha256(base_path),'added_mm3':float(f.volume-base.volume),'connections':records,'note':'The 0.4-mm erosion cores and endpoint overlap are geometric proxies, not evidence of print or bond strength.'},indent=2));print('elapsed',time.time()-start,flush=True)
