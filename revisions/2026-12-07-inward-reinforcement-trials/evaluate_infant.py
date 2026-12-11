import json,time
from pathlib import Path
import numpy as np,trimesh
P=Path('/tmp/ornament-inward-trials');P.mkdir(parents=True,exist_ok=True);R=Path(__file__).resolve().parents[2];t=time.perf_counter();old=trimesh.load_mesh(R/'assets/ornaments/infant_cranium_13_months_ornament.stl');a=trimesh.load_mesh(P/'infant_radial_sweep_trial.stl');parts=a.split();print('components',len(parts),'negatives',sum(1 for x in parts if x.volume<0),'positive',sum(1 for x in parts if x.volume>0),flush=True)
assert len([x for x in parts if x.volume>0])==1
f=max(parts,key=lambda x:x.volume);print('cleaned volume',f.volume,'watertight',f.is_watertight,'is_volume',f.is_volume,'elapsed',round(time.perf_counter()-t,1),flush=True)
# Verify old material and source bore are not removed/obstructed.
removed=trimesh.boolean.difference([old,f],engine='manifold');removed_vol=float(removed.volume) if removed is not None and not removed.is_empty else 0.;print('old material removed',removed_vol,'elapsed',round(time.perf_counter()-t,1),flush=True)
center=np.array([3.440796508789063,26.7629,-5.008506088256837]);probes=[]
for rad,length in [(0.995,4.4),(.4,20.)]:
 p=trimesh.creation.cylinder(radius=rad,height=length,sections=256);p.apply_translation(center);inter=trimesh.boolean.intersection([f,p],engine='manifold');v=0. if inter is None or inter.is_empty else float(inter.volume);probes.append(v)
print('bore/thread intersections',probes,'elapsed',round(time.perf_counter()-t,1),flush=True)
f.export(P/'infant_radial_sweep_cleaned.stl')
# Paired ray chords at the same old surface locations. Select dome points
# whose face normals point radially out; report only rays whose old first hit
# agrees with the sampled surface to within 0.03 mm. This is a sample, not a
# guaranteed external-envelope or global minimum test.
rng=np.random.default_rng(20261207);points,fi=trimesh.sample.sample_surface(old,7000,seed=rng);norm=old.face_normals[fi];rad=points-np.array([0.,8.,-2.]);align=np.einsum('ij,ij->i',norm,rad)/np.maximum(np.linalg.norm(rad,axis=1),1e-8);mask=(points[:,1]>8.)&(align>.35);p=points[mask];n=norm[mask];print('dome outward sampled',len(p),'elapsed',round(time.perf_counter()-t,1),flush=True)
origins=p+.5*n;directions=-n
def hits(mesh):
 loc,ids,_=mesh.ray.intersects_location(origins,directions,multiple_hits=True);dist=np.einsum('ij,ij->i',loc-origins[ids],directions[ids]);good=dist>1e-5;ids,dist=ids[good],dist[good];order=np.lexsort((dist,ids));ids,dist=ids[order],dist[order];first=np.full(len(p),np.nan);second=np.full(len(p),np.nan);prev=-1
 for i,d in zip(ids,dist):
  if i!=prev:first[i]=d;prev=i
  elif np.isnan(second[i]) and d>first[i]+.005:second[i]=d
 return first,second
old1,old2=hits(old);new1,new2=hits(f);good=np.isfinite(old1)&np.isfinite(old2)&np.isfinite(new1)&np.isfinite(new2)&(abs(old1-.5)<.03);before=old2[good]-old1[good];after=new2[good]-new1[good];shift=old1[good]-new1[good];print('valid rays',good.sum(),'elapsed',round(time.perf_counter()-t,1),flush=True)
res={'source_volume_mm3':float(old.volume),'final_volume_mm3':float(f.volume),'extra_mm3':float(f.volume-old.volume),'removed_volume_mm3':removed_vol,'bore_thread_intersection_mm3':probes,'selected_rays':len(p),'valid_rays':int(good.sum()),'old_chord_min_mm':float(before.min()),'new_chord_min_mm':float(after.min()),'old_below_04_count':int(np.sum(before<.4)),'new_below_04_count':int(np.sum(after<.4)),'external_shift_p95_mm':float(np.percentile(shift,95)),'external_shift_max_mm':float(shift.max()),'external_shift_gt_005_count':int(np.sum(shift>.05)),'old_p05':float(np.percentile(before,5)),'new_p05':float(np.percentile(after,5)),'note':'Outward radial dome surface sampled along original normals. Positive shift means new surface protrudes; no full exterior or global thickness guarantee.'}
(P/'infant_radial_sweep_qa.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2),flush=True)
