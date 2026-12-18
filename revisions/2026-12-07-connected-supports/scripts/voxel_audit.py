import sys,json,time
from pathlib import Path
import numpy as np,trimesh
from scipy import ndimage as ndi
P=Path('/workspace/scratch/connection-audit');R=Path('/workspace/osteological-christmas-ornaments');name=sys.argv[1];pitch=float(sys.argv[2]) if len(sys.argv)>2 else .4;m=trimesh.load_mesh(R/'revisions/2026-12-07-120-percent-minimal/ornaments'/f'{name}_ornament.stl');start=time.time();b=m.bounds;xs=np.arange(b[0,0]-.25,b[1,0]+.25,pitch);ys=np.arange(b[0,1]-.25,b[1,1]+.25,pitch);zs=np.arange(b[0,2]-.25,b[1,2]+.25,pitch);xx,yy=np.meshgrid(xs,ys,indexing='ij');origins=np.column_stack([xx.ravel(),yy.ravel(),np.full(xx.size,b[0,2]-1)]);dirs=np.tile([0.,0.,1.],(len(origins),1));print(name,'grid',len(xs),len(ys),len(zs),'rays',len(origins),flush=True);loc,ids,_=m.ray.intersects_location(origins,dirs,multiple_hits=True);print('hits',len(loc),'sec',round(time.time()-start,1),flush=True);order=np.lexsort((loc[:,2],ids));ids=ids[order];vals=loc[order,2];mask=np.zeros((len(xs)*len(ys),len(zs)),dtype=bool);breaks=np.r_[0,np.flatnonzero(np.diff(ids))+1,len(ids)];odd=0
for aa,bb in zip(breaks[:-1],breaks[1:]):
 ii=ids[aa];v=vals[aa:bb];v=v[np.r_[True,np.diff(v)>1e-5]]
 if len(v)%2:odd+=1;continue
 for z0,z1 in zip(v[::2],v[1::2]):mask[ii]|=(zs>=z0)&(zs<=z1)
mask=mask.reshape(len(xs),len(ys),len(zs));print('odd rays',odd,'filled voxels',mask.sum(),flush=True);np.savez_compressed(P/f'{name}_voxels.npz',mask=mask,xs=xs,ys=ys,zs=zs,pitch=pitch)
results=[]
for erosion in (0,1,2):
 kernel=ndi.generate_binary_structure(3,1);a=mask if not erosion else ndi.binary_erosion(mask,structure=kernel,iterations=erosion);lab,n=ndi.label(a,structure=ndi.generate_binary_structure(3,3));cnt=np.bincount(lab.ravel());indices=np.argsort(cnt[1:])[::-1][:25]+1;row=[]
 for i in indices:
  if cnt[i]<3:continue
  q=np.argwhere(lab==i);lo=q.min(0);hi=q.max(0);cent=q.mean(0);to_xyz=lambda p:[float(xs[0]+p[0]*pitch),float(ys[0]+p[1]*pitch),float(zs[0]+p[2]*pitch)];row.append({'voxels':int(cnt[i]),'volume_mm3':round(float(cnt[i]*pitch**3),2),'centroid':to_xyz(cent),'bbox_min':to_xyz(lo),'bbox_max':to_xyz(hi)})
 results.append({'erosion_steps':erosion,'components':n,'largest':row});print('erosion',erosion,'components',n,'largest',json.dumps(row[:12]),flush=True)
(P/f'{name}_voxel_audit.json').write_text(json.dumps({'pitch_mm':pitch,'note':'Sampling at voxel centers; erosion by a 6-neighbor kernel identifies possible narrow connections, not a physical strength proof. Odd parity rays are skipped.','odd_rays':odd,'results':results},indent=2));print('done',round(time.time()-start,1),flush=True)
