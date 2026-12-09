import json,sys
from pathlib import Path
import numpy as np,trimesh
from scipy.spatial import cKDTree
R=Path(__file__).resolve().parents[3];sys.path.insert(0,str(R))
import mesh_common as mc
import generate_eyelet_v41 as eye
from thread_balance import intersection,thread_balance
D=R/'revisions/2026-12-09-minimal-recovery'; paths=[R/'sources/originals'/f for f in ('12_hip_bone.stl','21_hip_right_for_pelvis.stl','03_sacrum.stl')];parts=[mc.load_mesh(p) for p in paths];rot=np.array([[1.,0,0],[0,0,1.],[0,-1.,0]]);p=np.vstack([q.vertices@rot.T for q in parts]);lo=p.min(axis=0);hi=p.max(axis=0);scale=90/max(hi-lo);center=(lo+hi)/2
for x in parts:x.vertices=(x.vertices@rot.T-center)*scale
records=[];connectors=[]
for first,second,howmany in [(0,2,1),(1,2,1),(0,1,1)]:
 a,b=parts[first],parts[second];tree=cKDTree(b.vertices);ds,ids=tree.query(a.vertices,workers=-1);order=np.argsort(ds);taken=[]
 for i in order:
  va=a.vertices[i];vb=b.vertices[ids[i]];c=(va+vb)/2
  if any(np.linalg.norm(c-t)<6 for t in taken):continue
  ball=trimesh.creation.icosphere(subdivisions=3,radius=1.5);ball.apply_translation(c);ai=intersection(ball,a);bi=intersection(ball,b);av=abs(ai.volume) if ai else 0;bv=abs(bi.volume) if bi else 0
  if av<.25 or bv<.25:continue
  taken.append(c);connectors.append(ball);records.append({'parts':[paths[first].name,paths[second].name],'center_mm':c.tolist(),'diameter_mm':3.,'part_overlap_mm3':[av,bv],'nearest_vertex_gap_mm':float(ds[i])});print('connection',records[-1],flush=True)
  if len(taken)==howmany:break
 assert len(taken)==howmany
bone=trimesh.boolean.union([*parts,*connectors],engine='manifold');print('bone parts',len(bone.split()),'watertight',bone.is_watertight,flush=True);assert len(bone.split())==1 and bone.is_volume
base=np.array([-.21,23.97,1.9]);shape=eye.make_eyelet();shape.apply_translation(base);touch=intersection(bone,shape);print('root overlap',touch.volume if touch else 0,flush=True);assert touch and touch.volume>.5
fused=trimesh.boolean.union([bone,shape],engine='manifold');cen=base+[0,eye.CENTER_Y,0]
clearance=trimesh.creation.cylinder(radius=.995,height=4.4,sections=96);clearance.apply_translation(cen);blocked=intersection(fused,clearance);removed=abs(blocked.volume) if blocked else 0.;assert removed<.05
if removed>1e-5:fused=trimesh.boolean.difference([fused,clearance],engine='manifold')
out=D/'ornaments/pelvis_complete.stl';fused.export(out);fused=mc.load_mesh(out);st=mc.mesh_integrity(fused);probes=[]
for rad,length in [(0.995,4.4),(.4,20)]:
 q=trimesh.creation.cylinder(radius=rad,height=length,sections=96);q.apply_translation(cen);h=intersection(fused,q);probes.append(abs(h.volume) if h else 0.)
print('probes',probes,flush=True);assert st['components']==1 and st['watertight'] and st['is_volume'] and st['non_two_face_edges']==0 and max(probes)<1e-4,(st,probes)
res={'source_paths':[str(x.relative_to(R)) for x in paths],'source_sha256':[mc.sha256(x) for x in paths],'original_common_CT_space':True,'rotation':rot.tolist(),'source_rotated_bbox_center':center.tolist(),'scale_factor':scale,'bone_bounding_extent_mm':(hi-lo).tolist(),'bone_max_mm':90,'connectors':records,'eyelet_base_mm':base.tolist(),'eyelet_center_mm':cen.tolist(),'eyelet_overlap_mm3':touch.volume,'bore_clearance_cut_mm3':removed,'thread_probe_intersections_mm3':probes,'integrity':st,'thread_balance':thread_balance(fused,cen),'stl_sha256':mc.sha256(out)};(D/'qa/pelvis.json').write_text(json.dumps(res,indent=2));print(json.dumps({k:v for k,v in res.items() if k!='thread_balance'},indent=2),flush=True)
for v in ('front','side','perspective'):mc.render_mesh(fused,{'name':'Complete pelvis','status':'REVIEW - unprinted'},D/f'renders/pelvis_{v}.png',v)
