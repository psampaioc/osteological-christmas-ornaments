"""Deterministic inward surface-normal chord sampling: screening, not true min wall thickness.
Finite triangle normals, gaps, nonparallel faces, and ray artifacts can give false values.
"""
import sys,json,time,hashlib
from pathlib import Path
import numpy as np,trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
R=Path(__file__).resolve().parents[3];src=R/'revisions/2026-12-09-minimal-recovery/ornaments';D=R/'revisions/2026-12-09-printability-diagnostic';out={}
names=['infant_cranium_13_months','adult_complete','pelvis_complete','sphenoid','axis_C2','vertebra_T6','femur','clavicle']
for name in names:
 p=src/(name+'.stl');m=trimesh.load_mesh(p);N=5000 if name in names[:3] else 2000
 point,face=trimesh.sample.sample_surface(m,N,seed=np.random.default_rng(20261209));norm=m.face_normals[face];org=point-norm*.002
 loc,ids,_=m.ray.intersects_location(org,-norm,multiple_hits=True);dist=np.einsum('ij,ij->i',loc-org[ids],-norm[ids]);d=np.full(N,np.inf);valid=(dist>.003)&(dist<max(m.extents)*1.05);np.minimum.at(d,ids[valid],dist[valid]);d+=.002;ok=np.isfinite(d);small=ok&(d<.4)
 data={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'samples':N,'valid_rays':int(ok.sum()),'below_0_4_mm':int(small.sum()),'quantiles_mm':{str(k):float(np.quantile(d[ok],k)) for k in [0,.01,.05,.5]},'note':'Nearest inward normal chord, deterministic surface area samples, not a local thickness certificate and not actual nozzle extrusion width. Some short rays can arise from openings, geometry or ray precision.'};out[name]=data;np.savez_compressed(D/'qa'/f'{name}_rays.npz',points=point,face=face,chord=d)
 # Two projections: points are x-ray style, no depth/visibility inferred.
 vis=m
 if len(m.faces)>18000:
  try:vis=m.simplify_quadric_decimation(face_count=18000)
  except Exception:pass
 t=vis.vertices[vis.faces];fig,axs=plt.subplots(1,2,figsize=(10,5))
 for ax,(u,v,w,title) in zip(axs,[(0,1,2,'Frente (raio X)'),(2,1,0,'Lado (raio X)')]):
  order=np.argsort(t[:,:,w].mean(axis=1));ax.add_collection(PolyCollection(t[order][:,:,[u,v]],facecolors='#deddd8',edgecolors='none'));ax.scatter(point[small,u],point[small,v],c='#c52929',s=3,alpha=.72,rasterized=True);ax.set_aspect('equal');ax.autoscale_view();ax.set_xlabel('mm');ax.set_ylabel('mm');ax.set_title(title)
 fig.suptitle(name+' · pontos amostrados com corda normal < 0,4 mm');fig.text(.5,.015,'Projeção atravessa a peça; pontos podem ser internos. Não é mapa completo ou garantia de espessura.',ha='center',fontsize=8);fig.tight_layout(rect=(0,.06,1,.95));fig.savefig(D/'renders'/f'{name}_thin_samples.png',dpi=130);plt.close(fig)
 print(name,json.dumps(data),flush=True)
 (D/'qa/sampled_surface_chords.json').write_text(json.dumps(out,indent=2))
