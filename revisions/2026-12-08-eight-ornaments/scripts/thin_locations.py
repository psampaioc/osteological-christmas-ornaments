import json,sys
from pathlib import Path
import trimesh,numpy as np
from scipy.cluster.vq import kmeans2
R=Path('/workspace/osteological-christmas-ornaments');files={'T6':R/'revisions/2026-12-07-connected-supports/ornaments/vertebra_T6_ornament.stl','adult':R/'revisions/2026-12-07-adult-complete/adult_complete_ornament.stl','infant':R/'revisions/2026-12-07-connected-supports/ornaments/infant_cranium_13_months_ornament.stl','sphenoid':R/'revisions/2026-12-07-connected-supports/ornaments/sphenoid_ornament.stl'}
for name,f in files.items():
 m=trimesh.load_mesh(f);p,idx=trimesh.sample.sample_surface(m,8000,seed=np.random.default_rng(550));n=m.face_normals[idx];orig=p-n*.02;dr=-n;loc,ray,_=m.ray.intersects_location(orig,dr,multiple_hits=True);dist=np.einsum('ij,ij->i',loc-orig[ray],dr[ray]);ok=(dist>.05)&(dist<max(m.extents)*1.05);d=np.full(len(p),np.inf);np.minimum.at(d,ray[ok],dist[ok]);a=p[d<.45];print(name,'<.45',len(a),flush=True)
 if len(a):
  cent,lab=kmeans2(a,min(10,len(a)),minit='points',seed=42)
  for i,c in enumerate(cent):
   sel=np.where(lab==i)[0];print('  centroid',np.round(c,2).tolist(),'n',len(sel),'minmax',np.round(a[sel].min(0),2).tolist(),np.round(a[sel].max(0),2).tolist(),flush=True)
