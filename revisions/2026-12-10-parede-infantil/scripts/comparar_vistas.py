import numpy as np,trimesh,matplotlib,sys
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
base=trimesh.load_mesh(sys.argv[1]);new=trimesh.load_mesh(sys.argv[2]);out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True);W=900
def render(m,sign):
 ys=np.linspace(1,11,W);zs=np.linspace(-1,11,W);y,z=np.meshgrid(ys,zs);o=np.column_stack([np.full(W*W,sign*90),y.ravel(),z.ravel()]);d=np.tile([-sign,0,0],(len(o),1));loc,ray,face=m.ray.intersects_location(o,d,multiple_hits=False);depth=np.full(W*W,np.inf);depth[ray]=90-sign*loc[:,0];rgb=np.ones((W*W,3));nm=m.face_normals[face];shade=np.clip(.53+.37*np.abs(nm@np.array([.3,.5,.812]))+.1*np.abs(nm[:,0]),0,1);rgb[ray]=shade[:,None]*np.array([.88,.89,.87]);return rgb.reshape(W,W,3),depth.reshape(W,W)
for sign in [1,-1]:
 a,da=render(base,sign);b,db=render(new,sign);c=b.copy();pos=np.isfinite(db)&((~np.isfinite(da))|(db<da-.04));c[pos]=[.85,.16,.12];fig,axs=plt.subplots(1,3,figsize=(15,6))
 for ax,img,title in zip(axs,[a,b,c],['Anterior','Com prolongamento','Mudança visível em vermelho']):ax.imshow(img,origin='lower',extent=[1,11,-1,11]);ax.invert_xaxis();ax.set_aspect('equal');ax.set_title(title);ax.grid(alpha=.2)
 fig.suptitle('Parede longa — vista lateral ' +str(sign));fig.tight_layout();fig.savefig(out/f'zoom_lateral_{sign}.png',dpi=150,bbox_inches='tight');plt.close(fig)
