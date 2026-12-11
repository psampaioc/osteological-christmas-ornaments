import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
D=np.load('/workspace/scratch/connection-audit/adult_cranium_voxels.npz');m=D['mask'];axes=[D['xs'],D['ys'],D['zs']];er=ndi.binary_erosion(m,structure=ndi.generate_binary_structure(3,1),iterations=2);lab,n=ndi.label(er,structure=ndi.generate_binary_structure(3,3));cnt=np.bincount(lab.ravel());top=np.argsort(cnt[1:])[::-1][:5]+1;xyz=lambda a:np.column_stack([axes[j][a[:,j]] for j in range(3)]);core=xyz(np.argwhere(lab==top[0]));obj=xyz(np.argwhere(lab==top[1]));print('centroids',core.mean(0),obj.mean(0),'bounds',obj.min(0),obj.max(0),flush=True)
for side,cond in [('all',lambda x:np.ones(len(x),bool)),('left',lambda x:x[:,0]<-3),('right',lambda x:x[:,0]>3),('back',lambda x:x[:,2]<25)]:
 a=core[cond(core)];b=obj[cond(obj)]
 if not len(a) or not len(b):continue
 dist,idx=cKDTree(a).query(b,k=1,workers=-1);i=np.argmin(dist);print(side,'distance',dist[i], 'main',a[idx[i]].tolist(),'other',b[i].tolist(),flush=True)
