import json,sys,time
from pathlib import Path
import numpy as np,trimesh
R=Path(__file__).resolve().parents[3];sys.path.insert(0,str(R));import mesh_common as mc
P=Path(sys.argv[2]);P.mkdir(parents=True,exist_ok=True);base_path=Path(sys.argv[1]);base=trimesh.load_mesh(base_path);start=time.time();old=json.loads((R/'revisions/2026-12-10-ligacoes-infantis/qa/trial.json').read_text())['connections'];spec=[]
for j in old:
 a=np.array(j['endpoint_a_mm']);b=np.array(j['endpoint_b_mm']);rad=j['radius_mm'];name=j['name'];med=-np.sign((a[0]+b[0])/2)
 shift=.7 if name.startswith('jaw') else .75 if name.startswith('shell') else .6
 a[0]+=med*shift;b[0]+=med*shift
 if name.startswith('posterior'):a[2]+=.2;b[2]+=.2
 spec.append((name,a,b,rad))
spec += [('seam_new_top',np.array([-1.85,19.2,-26.5]),np.array([.0,19.2,-26.5]),.60),('seam_new_bottom',np.array([-1.1,10.1,-33.5]),np.array([.3,10.1,-33.5]),.60),('seam_existing_lower_a',np.array([-1.3,12.35,-32.0]),np.array([.35,12.35,-32.0]),.65),('seam_existing_lower_b',np.array([-1.3,12.9,-31.8]),np.array([.35,12.9,-31.8]),.55)]
def capsule(a,b,r):
 c=trimesh.creation.cylinder(radius=r,height=np.linalg.norm(b-a),sections=32);T=trimesh.geometry.align_vectors([0,0,1],b-a);T[:3,3]=(a+b)/2;c.apply_transform(T);caps=[];ov=[]
 for pt in (a,b):
  sp=trimesh.creation.icosphere(subdivisions=2,radius=r);sp.apply_translation(pt);caps.append(sp);inter=trimesh.boolean.intersection([base,sp],engine='manifold');ov.append(abs(float(inter.volume)) if inter else 0)
 return trimesh.boolean.union([c,*caps],engine='manifold'),ov
parts=[];records=[]
for name,a,b,r in spec:
 piece,ov=capsule(a,b,r);inter=trimesh.boolean.intersection([base,piece],engine='manifold');overlap=float(abs(inter.volume)) if inter else 0;parts.append(piece);records.append({'added_if_alone_mm3':float(piece.volume)-overlap,'name':name,'endpoint_a_mm':a.tolist(),'endpoint_b_mm':b.tolist(),'radius_mm':r,'endpoint_intersection_mm3':ov,'capsule_volume_mm3':float(piece.volume)});print(name,'overlaps',ov,flush=True)
f=trimesh.boolean.union([base,*parts],engine='manifold');f.export(P/'trial.stl');print('volume delta',f.volume-base.volume,'components',len(f.split()),'watertight',f.is_watertight,flush=True);(P/'trial.json').write_text(json.dumps({'base_sha256':mc.sha256(base_path),'added_mm3':float(f.volume-base.volume),'connections':records,'note':'No physical assurance; end overlaps are with entire mesh only.'},indent=2));print('elapsed',time.time()-start)
