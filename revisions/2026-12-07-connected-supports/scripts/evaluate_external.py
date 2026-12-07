import json,time,sys
from pathlib import Path
import numpy as np,trimesh
P=Path('/workspace/scratch/connection-audit');t=time.time();m=trimesh.load_mesh(P/'infant_reinforced_120.stl');rng=np.random.default_rng(20261207);points,fi=trimesh.sample.sample_surface(m,16000,seed=rng);n=m.face_normals[fi];ori=points+2*n;dirs=-n;rad=points-np.array([0.,9.6,-2.4]);align=np.einsum('ij,ij->i',rad,n)/np.maximum(np.linalg.norm(rad,axis=1),1e-8)
def hits(mesh):
 loc,ids,_=mesh.ray.intersects_location(ori,dirs,multiple_hits=True);dist=np.einsum('ij,ij->i',loc-ori[ids],dirs[ids]);good=dist>1e-5;ids,dist=ids[good],dist[good];order=np.lexsort((dist,ids));ids,dist=ids[order],dist[order];a=np.full(len(points),np.nan);b=np.full(len(points),np.nan);prev=-1
 for i,d in zip(ids,dist):
  if i!=prev:a[i]=d;prev=i
  elif np.isnan(b[i]) and d>a[i]+.005:b[i]=d
 return a,b
x1,x2=hits(m);report={}
for label,file in [('radial','infant_liner_trial.stl'),('normal','infant_inner_normal_trial.stl')]:
 f=trimesh.load_mesh(P/file);y1,y2=hits(f);ok=np.isfinite(x1)&np.isfinite(x2)&np.isfinite(y1)&np.isfinite(y2)&(abs(x1-2)<.03);shift=x1-y1;res={}
 for nmask,cond in [('outward_dome',(align>.35)&(points[:,1]>9.6)),('outward_all',align>.35),('dome_all',points[:,1]>9.6),('non_dome',points[:,1]<=9.6)]:
  sel=ok&cond;vv=shift[sel];before=(x2-x1)[sel];after=(y2-y1)[sel];res[nmask]={'count':int(sel.sum()),'gt_005':int(sum(vv>.05)),'gt_02':int(sum(vv>.2)),'p99':float(np.percentile(vv,99)),'max':float(vv.max()),'below04_before':int(sum(before<.4)),'below04_after':int(sum(after<.4)),'p05_before':float(np.percentile(before,5)),'p05_after':float(np.percentile(after,5))}
 report[label]=res;print(label,json.dumps(res),flush=True)
(P/'external_surface_comparison.json').write_text(json.dumps(report,indent=2));print('elapsed',time.time()-t)
