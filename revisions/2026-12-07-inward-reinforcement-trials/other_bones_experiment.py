import json,time,sys
from pathlib import Path
import numpy as np,trimesh
R=Path(__file__).resolve().parents[2];P=Path('/tmp/ornament-inward-trials');P.mkdir(parents=True,exist_ok=True);names=['atlas_C1','vertebra_T6','sphenoid','adult_cranium']
for name in names:
 try:
  t=time.monotonic();m=trimesh.load_mesh(R/'assets/ornaments'/f'{name}_ornament.stl');j=json.loads((R/'revisions/2026-12-05-v41-micro-eyelet/qa'/f'{name}.json').read_text());eye=np.array(j['attachment']['eyelet_center_mm']);center=m.bounds.mean(axis=0); print(name,'source',len(m.faces),'center',center,flush=True)
  copies=[]
  for s in [.995,.990,.985,.980]:
   q=m.copy();q.apply_translation(-center);q.apply_scale(s);q.apply_translation(center);copies.append(q)
  u=trimesh.boolean.union(copies,engine='manifold');guard=trimesh.creation.cylinder(radius=3.8,height=24,sections=96);guard.apply_translation(eye);u=trimesh.boolean.difference([u,guard],engine='manifold');f=trimesh.boolean.union([m,u],engine='manifold');parts=f.split();neg=sum(abs(x.volume) for x in parts if x.volume<0);pos=[x for x in parts if x.volume>0]; print(name,'parts',len(parts),'negative_vol',neg,'positive',len(pos),'elapsed',round(time.monotonic()-t,1),flush=True)
  if len(pos)==1 and neg<.1: f=pos[0]
  rng=np.random.default_rng(20261207);points,fi=trimesh.sample.sample_surface(m,3000,seed=rng);n=m.face_normals[fi];origins=points+.5*n;directions=-n
  def hits(mesh):
   loc,ids,_=mesh.ray.intersects_location(origins,directions,multiple_hits=True);dist=np.einsum('ij,ij->i',loc-origins[ids],directions[ids]);good=dist>1e-5;ids,dist=ids[good],dist[good];order=np.lexsort((dist,ids));ids,dist=ids[order],dist[order];first=np.full(len(points),np.nan);second=np.full(len(points),np.nan);prev=-1
   for i,d in zip(ids,dist):
    if i!=prev:first[i]=d;prev=i
    elif np.isnan(second[i]) and d>first[i]+.005:second[i]=d
   return first,second
  a,b=hits(m);c,d=hits(f);ok=np.isfinite(a)&np.isfinite(b)&np.isfinite(c)&np.isfinite(d)&(abs(a-.5)<.03);before=b[ok]-a[ok];after=d[ok]-c[ok];shift=a[ok]-c[ok];res={'name':name,'rays':int(ok.sum()),'old_min_mm':float(before.min()),'new_min_mm':float(after.min()),'old_below_04':int(sum(before<.4)),'new_below_04':int(sum(after<.4)),'added_volume_percent':float(100*(f.volume/m.volume-1)),'external_shift_p95':float(np.percentile(shift,95)),'external_shift_max':float(shift.max()),'external_shift_gt_005':int(sum(shift>.05)),'neg_voids_total_mm3':neg,'positive_components':len(pos),'watertight':f.is_watertight};print(json.dumps(res),flush=True);(P/f'{name}_trial_qa.json').write_text(json.dumps(res,indent=2));f.export(P/f'{name}_trial.stl')
 except Exception as e:print(name,'ERROR',repr(e),flush=True)
