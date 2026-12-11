import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
D=np.load('/workspace/scratch/connection-audit/scapula_voxels.npz');a=[D['xs'],D['ys'],D['zs']];m=ndi.binary_erosion(D['mask'],structure=ndi.generate_binary_structure(3,1),iterations=2);lab,n=ndi.label(m,structure=ndi.generate_binary_structure(3,3));cnt=np.bincount(lab.ravel());top=np.argsort(cnt[1:])[::-1][:3]+1;xyz=lambda a1:np.column_stack([a[j][a1[:,j]] for j in range(3)]);core=xyz(np.argwhere(lab==top[0]));obj=xyz(np.argwhere(lab==top[1]));dist,ix=cKDTree(core).query(obj,k=1,workers=-1);i=np.argmin(dist);print('component volume',len(obj)*.6**3,'distance',dist[i], 'main',core[ix[i]].tolist(),'other',obj[i].tolist(),'bounds',obj.min(0).tolist(),obj.max(0).tolist())
