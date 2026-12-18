import json,numpy as np
from pathlib import Path
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
P=Path('/workspace/scratch/connection-audit');d=np.load(P/'infant_cranium_13_months_voxels.npz');mask=d['mask'];axes=[d['xs'],d['ys'],d['zs']];pitch=float(d['pitch']);kernel=ndi.generate_binary_structure(3,1)
def xyz(indices):return np.column_stack([axes[j][indices[:,j]] for j in range(3)])
def nn(A,B):
 if len(A)==0 or len(B)==0:return None
 tree=cKDTree(A);dist,idx=tree.query(B,k=1,workers=-1);i=np.argmin(dist);return {'distance':float(dist[i]),'main':A[idx[i]].tolist(),'other':B[i].tolist()}
for level in (1,2):
 m=ndi.binary_erosion(mask,structure=kernel,iterations=level);lab,n=ndi.label(m,structure=ndi.generate_binary_structure(3,3));cnt=np.bincount(lab.ravel());top=np.argsort(cnt[1:])[::-1][:6]+1;core=xyz(np.argwhere(lab==top[0]));print('LEVEL',level,'top',[(int(i),int(cnt[i])) for i in top],flush=True)
 for i in top[1:4]:
  obj=xyz(np.argwhere(lab==i));print('piece',int(i),'vol',round(cnt[i]*pitch**3,1),'centroid',obj.mean(0).round(2).tolist(),flush=True)
  for side,cond in [('all',lambda x:np.ones(len(x),bool)),('left',lambda x:x[:,0]<-3),('right',lambda x:x[:,0]>3),('back',lambda x:x[:,2]<12),('mid',lambda x:abs(x[:,0])<4)]:
   print(side,nn(core[cond(core)],obj[cond(obj)]),flush=True)
