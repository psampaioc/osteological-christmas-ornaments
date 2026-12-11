import sys
import numpy as np,trimesh,json
from pathlib import Path
m=trimesh.load_mesh(sys.argv[1]);v=m.vertices.copy();n=m.vertex_normals.copy();old_normals=m.face_normals.copy();q=v[:,[1,2]];lines=[(np.array([6.7,1.2]),np.array([5.4,1.9])),(np.array([5.4,1.9]),np.array([3.85,4.])),(np.array([3.85,4.]),np.array([3.1,6.7]))];dist=np.full(len(v),np.inf)
for a,b in lines:
 delta=b-a;t=np.clip(((q-a)@delta)/(delta@delta),0,1);closest=a+t[:,None]*delta;dist=np.minimum(dist,np.linalg.norm(q-closest,axis=1))
def smooth(a):return a*a*(3-2*a)
region=(v[:,0]>-22.1)&(v[:,0]<-18.7);w_dist=smooth(np.clip((1.05-dist)/.65,0,1));w_n=smooth(np.clip((n[:,0]-.1)/.45,0,1));weight=w_dist*w_n*region;print('vertices modified',int((weight>1e-5).sum()),'max displacement',float(weight.max()*.85),'bounds',v[weight>.01].min(0).tolist(),v[weight>.01].max(0).tolist(),flush=True)
v[:,0]+=weight*.85;m.vertices=v;dots=np.einsum('ij,ij->i',old_normals,m.face_normals);print('faces inverted',int((dots<0).sum()),'dot min',float(dots.min()),'faces over45deg',int((dots<.7071).sum()),flush=True);print('watertight',m.is_watertight,'volume',m.volume,'winding',m.is_winding_consistent);m.export(sys.argv[2]);Path(sys.argv[3]).write_text(json.dumps({'vertices_modified':int((weight>1e-5).sum()),'max_dx':float(weight.max()*.85),'faces_flipped':int((dots<0).sum()),'faces_45deg':int((dots<.7071).sum()),'method':'Smooth natural inner-facing surface displacement along +X, no original outer surface movement intended; watertight does not establish no self-intersection or strength.'},indent=2))
