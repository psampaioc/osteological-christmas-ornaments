import sys,json,time
from pathlib import Path
import numpy as np,trimesh
R=Path('/workspace/osteological-christmas-ornaments');sys.path.insert(0,str(R))
import mesh_common as mc
from thread_balance import intersection
P=Path('/workspace/scratch/eight'); src=R/'revisions/2026-12-07-connected-supports/ornaments/vertebra_T6_ornament.stl';m=mc.load_mesh(src);a=np.array([2.31,-21.50,-33.0]);b=np.array([2.31,-27.00,-34.4]);r=.75;d=b-a;L=np.linalg.norm(d);c=trimesh.creation.cylinder(radius=r,height=L,sections=32);T=trimesh.geometry.align_vectors([0,0,1],d/L);T[:3,3]=(a+b)/2;c.apply_transform(T);s=[]
for x in (a,b):
 h=trimesh.creation.icosphere(subdivisions=2,radius=r);h.apply_translation(x);s.append(h)
beam=trimesh.boolean.union([c,*s],engine='manifold');o=intersection(m,beam);print('beam overlap',o.volume if o else 0,flush=True);f=trimesh.boolean.union([m,beam],engine='manifold');f.export(P/'t6_tip_candidate.stl');f=mc.load_mesh(P/'t6_tip_candidate.stl');ctr=np.array(json.loads((R/'revisions/2026-12-07-120-percent-minimal/qa/vertebra_T6_qa.json').read_text())['eyelet_center_mm']);tests=[]
for rad,length in [(0.995,4.4),(.4,20)]:
 p=trimesh.creation.cylinder(radius=rad,height=length,sections=96);p.apply_translation(ctr);z=intersection(f,p);tests.append(abs(z.volume) if z else 0)
q={'added_mm3':f.volume-m.volume,'overlap_mm3':o.volume if o else 0,'radius_mm':r,'endpoints':[a.tolist(),b.tolist()],'original_sha256':mc.sha256(src),'result_sha256':mc.sha256(P/'t6_tip_candidate.stl'),'probe_mm3':tests,'integrity':mc.mesh_integrity(f),'sampled_after':mc.sampled_surface_thickness(f,1600)};(P/'t6_tip_qa.json').write_text(json.dumps(q,indent=2));print(q,flush=True)
for v in ('front','side','perspective'):
 mc.render_mesh(m,{'name':'T6 before reinforcement','status':'REVIEW'},P/f't6_before_{v}.png',v);mc.render_mesh(f,{'name':'T6 tip reinforcement','status':'REVIEW'},P/f't6_after_{v}.png',v)
