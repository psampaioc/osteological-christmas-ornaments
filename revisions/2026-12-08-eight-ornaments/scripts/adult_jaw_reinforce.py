import json,sys
from pathlib import Path
import numpy as np,trimesh
R=Path('/workspace/osteological-christmas-ornaments');sys.path.insert(0,str(R))
import mesh_common as mc
from thread_balance import intersection,thread_balance
P=Path('/workspace/scratch/eight');src=R/'revisions/2026-12-07-adult-complete/adult_complete_ornament.stl';m=mc.load_mesh(src);a=np.array([16.28605156,-23.63021851,5.43601151]);b=np.array([12.68605156,-29.03021851,10.83601151]);r=1.5;d=b-a;L=np.linalg.norm(d);c=trimesh.creation.cylinder(radius=r,height=L,sections=40);T=trimesh.geometry.align_vectors([0,0,1],d/L);T[:3,3]=(a+b)/2;c.apply_transform(T);caps=[]
for p in (a,b):
 sphere=trimesh.creation.icosphere(subdivisions=2,radius=r);sphere.apply_translation(p);caps.append(sphere)
beam=trimesh.boolean.union([c,*caps],engine='manifold');o=intersection(m,beam);print('beam overlap',o.volume if o else 0,flush=True);f=trimesh.boolean.union([m,beam],engine='manifold');f.export(P/'adult_jaw_extra.stl');f=mc.load_mesh(P/'adult_jaw_extra.stl');ctr=np.array(json.loads((R/'revisions/2026-12-07-adult-complete/qa/complete_skull.json').read_text())['eyelet_center_mm']);tests=[]
for rad,length in [(0.995,4.4),(.4,20)]:
 p=trimesh.creation.cylinder(radius=rad,height=length,sections=96);p.apply_translation(ctr);z=intersection(f,p);tests.append(abs(z.volume) if z else 0)
q={'added_mm3':f.volume-m.volume,'overlap_mm3':o.volume if o else 0,'radius_mm':r,'endpoints':[a.tolist(),b.tolist()],'original_sha256':mc.sha256(src),'result_sha256':mc.sha256(P/'adult_jaw_extra.stl'),'probe_mm3':tests,'integrity':mc.mesh_integrity(f),'balance':thread_balance(f,ctr)};(P/'adult_jaw_extra_qa.json').write_text(json.dumps(q,indent=2));print({k:v for k,v in q.items() if k!='balance'},flush=True)
for v in ('front','side','perspective'):
 mc.render_mesh(m,{'name':'Adult skull before extra jaw connector','status':'REVIEW'},P/f'adult_before_{v}.png',v);mc.render_mesh(f,{'name':'Adult skull with extra jaw connector','status':'REVIEW'},P/f'adult_extra_{v}.png',v)
