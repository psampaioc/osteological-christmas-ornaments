import json,time,sys
from pathlib import Path
import numpy as np,trimesh
sys.path.insert(0,'/workspace/osteological-christmas-ornaments')
import mesh_common as mc
from thread_balance import intersection
P=Path('/workspace/scratch/connection-audit');t=time.time();m=trimesh.load_mesh(P/'infant_reinforced_120.stl');c=np.array([0.,9.6,-2.4]);eye=np.array([4.128955810546875,31.75548,-6.010207305908204]);copies=[]
for s in [.995,.990,.985]:
 q=m.copy();q.apply_translation(-c);q.apply_scale(s);q.apply_translation(c);copies.append(q)
u=trimesh.boolean.union(copies,engine='manifold');mask=trimesh.creation.box(extents=[120,80,120]);mask.apply_translation([0,49.6,0]);u=trimesh.boolean.intersection([u,mask],engine='manifold');guard=trimesh.creation.cylinder(radius=3.8,height=24,sections=96);guard.apply_translation(eye);u=trimesh.boolean.difference([u,guard],engine='manifold');f=trimesh.boolean.union([m,u],engine='manifold');parts=f.split();positive=[x for x in parts if x.volume>0];negative=[x for x in parts if x.volume<0];print('shells',len(positive),len(negative),'negative cavity vol',sum(abs(x.volume) for x in negative),flush=True)
if len(positive)==1 and sum(abs(x.volume) for x in negative)<.1:f=positive[0]
old_minus=trimesh.boolean.difference([m,f],engine='manifold');loss=abs(old_minus.volume) if old_minus is not None and not old_minus.is_empty else 0;probes=[]
for r,L in ((.995,4.4),(.4,20)):
 p=trimesh.creation.cylinder(radius=r,height=L,sections=192);p.apply_translation(eye);i=intersection(f,p);probes.append(abs(float(i.volume)) if i is not None else 0)
f.export(P/'infant_liner_trial.stl');print('volume add',f.volume-m.volume,'loss',loss,'probes',probes,flush=True)
rng=np.random.default_rng(20261207);points,fi=trimesh.sample.sample_surface(m,10000,seed=rng);n=m.face_normals[fi];ori=points+2*n;dirs=-n

def hits(mesh):
 loc,ids,_=mesh.ray.intersects_location(ori,dirs,multiple_hits=True);dist=np.einsum('ij,ij->i',loc-ori[ids],dirs[ids]);good=dist>1e-5;ids,dist=ids[good],dist[good];order=np.lexsort((dist,ids));ids,dist=ids[order],dist[order];a=np.full(len(points),np.nan);b=np.full(len(points),np.nan);prev=-1
 for i,d in zip(ids,dist):
  if i!=prev:a[i]=d;prev=i
  elif np.isnan(b[i]) and d>a[i]+.005:b[i]=d
 return a,b
x1,x2=hits(m);y1,y2=hits(f);ok=np.isfinite(x1)&np.isfinite(x2)&np.isfinite(y1)&np.isfinite(y2)&(abs(x1-2)<.03);shift=x1[ok]-y1[ok];old=x2[ok]-x1[ok];new=y2[ok]-y1[ok];dome=points[ok,1]>9.6;result={'source_volume_mm3':m.volume,'result_volume_mm3':f.volume,'added_mm3':f.volume-m.volume,'removed_mm3':loss,'probes_mm3':probes,'valid_rays':int(ok.sum()),'dome_rays':int(dome.sum()),'external_shift_gt_005_count':int(sum(shift>.05)),'external_shift_max_mm':float(shift.max()),'external_shift_p99_mm':float(np.percentile(shift,99)),'dome_old_below_04':int(sum(old[dome]<.4)),'dome_new_below_04':int(sum(new[dome]<.4)),'dome_old_p05_mm':float(np.percentile(old[dome],5)),'dome_new_p05_mm':float(np.percentile(new[dome],5)),'integrity':mc.mesh_integrity(f),'elapsed':time.time()-t};(P/'infant_liner_qa.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
