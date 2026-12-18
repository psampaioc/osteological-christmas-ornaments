import json,time,sys
from pathlib import Path
import numpy as np,trimesh
sys.path.insert(0,'/workspace/osteological-christmas-ornaments')
import mesh_common as mc
from thread_balance import intersection,thread_balance
R=Path('/workspace/osteological-christmas-ornaments');P=Path('/workspace/scratch/connection-audit');src=R/'revisions/2026-12-07-120-percent-minimal/ornaments/infant_cranium_13_months_ornament.stl';m=trimesh.load_mesh(src);st=time.time();coords=[
 ('jaw_left',[-13.35099678,-9.14532776,7.37765121],[-14.15099678,-10.74532776,8.17765121],1.25),
 ('jaw_right',[13.04900322,-9.14532776,6.57765121],[13.04900322,-10.74532776,6.57765121],1.25),
 ('posterior_base_left',[-8.15099678,-16.74532776,-11.02234879],[-8.15099678,-16.74532776,-12.22234879],1.1),
 ('posterior_base_right',[6.64900322,-16.74532776,-12.22234879],[6.64900322,-16.74532776,-13.02234879],1.1),
 ('spine_left',[-4.95099678,-19.14532776,-1.02234879],[-4.15099678,-20.34532776,-0.62234879],1.2),
 ('spine_right',[4.64900322,-16.34532776,-1.82234879],[3.44900322,-20.34532776,-1.02234879],1.2),
 ('cranial_shell_left',[-8.55099678,27.65467224,-7.82234879],[-7.75099678,28.45467224,-6.62234879],1.0)]
parts=[];records=[]
for name,a,b,r in coords:
 a=np.array(a);b=np.array(b);d=b-a;L=np.linalg.norm(d);c=trimesh.creation.cylinder(radius=r,height=L,sections=40);T=trimesh.geometry.align_vectors([0,0,1],d/L);T[:3,3]=(a+b)/2;c.apply_transform(T);s1=trimesh.creation.icosphere(subdivisions=2,radius=r);s1.apply_translation(a);s2=trimesh.creation.icosphere(subdivisions=2,radius=r);s2.apply_translation(b);joint=trimesh.boolean.union([c,s1,s2],engine='manifold');over=intersection(m,joint);v=float(over.volume) if over else 0;assert v>.05,(name,v);parts.append(joint);records.append({'name':name,'endpoint_main_mm':a.tolist(),'endpoint_other_mm':b.tolist(),'radius_mm':r,'overlap_with_prior_mm3':v,'total_joint_mm3':float(joint.volume)})
 print(name,'length',round(L,2),'overlap',round(v,3),flush=True)
res=trimesh.boolean.union([m,*parts],engine='manifold');print('union',len(res.faces),len(res.split()),res.is_watertight,flush=True);removed=trimesh.boolean.difference([m,res],engine='manifold');lost=float(removed.volume) if removed is not None and not removed.is_empty else 0.;eye=np.array([4.128955810546875,31.755480000000002,-6.010207305908204]);probes=[]
for r,L in [(.995,4.4),(.4,20)]:
 p=trimesh.creation.cylinder(radius=r,height=L,sections=192);p.apply_translation(eye);x=intersection(res,p);probes.append(float(x.volume) if x is not None else 0.)
result={'source_sha256':mc.sha256(src),'baseline_volume_mm3':m.volume,'result_volume_mm3':res.volume,'added_mm3':res.volume-m.volume,'source_material_removed_mm3':lost,'source_extents_mm':m.extents.tolist(),'result_extents_mm':res.extents.tolist(),'bore_thread_obstruction_mm3':probes,'joints':records,'integrity':mc.mesh_integrity(res),'thread_balance':thread_balance(res,eye),'elapsed_seconds':round(time.time()-st,2)}
P.joinpath('infant_reinforced_120.stl').write_bytes(res.export(file_type='stl'));P.joinpath('infant_reinforced_qa.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k not in ('thread_balance','joints')},indent=2),flush=True)
