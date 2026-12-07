import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
D=np.load('/workspace/scratch/connection-audit/adult_cranium_voxels.npz');a=[D['xs'],D['ys'],D['zs']];m=ndi.binary_erosion(D['mask'],structure=ndi.generate_binary_structure(3,1),iterations=2);lab,n=ndi.label(m,structure=ndi.generate_binary_structure(3,3));cnt=np.bincount(lab.ravel());top=np.argsort(cnt[1:])[::-1][:2]+1;xyz=lambda a1:np.column_stack([a[j][a1[:,j]] for j in range(3)]);core=xyz(np.argwhere(lab==top[0]));obj=xyz(np.argwhere(lab==top[1]));
for region,mc,oc in [('right1',lambda x:x[:,0]>0,lambda x:x[:,0]>0),('right2',lambda x:x[:,0]>-1,lambda x:x[:,0]>1),('center',lambda x:abs(x[:,0])<4,lambda x:abs(x[:,0])<4),('left3',lambda x:x[:,0]<-3,lambda x:x[:,0]<-3)]:
 A=core[mc(core)];B=obj[oc(obj)];dist,ix=cKDTree(A).query(B,k=1,workers=-1);i=np.argmin(dist);print(region,dist[i],A[ix[i]].tolist(),B[i].tolist())
