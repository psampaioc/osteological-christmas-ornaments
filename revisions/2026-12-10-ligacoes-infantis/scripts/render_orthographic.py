import json,time,sys,numpy as np,trimesh,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
P=Path(sys.argv[3]);P.mkdir(parents=True,exist_ok=True);base=trimesh.load_mesh(sys.argv[1]);new=trimesh.load_mesh(sys.argv[2]);W=640;results={}
def render(m,u,v,depth,sign,lo,hi):
 h=np.linspace(*lo,W);vv=np.linspace(*hi,W);uu,vv2=np.meshgrid(h,vv);orig=np.zeros((W*W,3));orig[:,u]=uu.ravel();orig[:,v]=vv2.ravel();orig[:,depth]=sign*90;dire=np.zeros_like(orig);dire[:,depth]=-sign;loc,ray,face=m.ray.intersects_location(orig,dire,multiple_hits=False);t=np.full(W*W,np.inf);t[ray]=90-sign*loc[:,depth];rgb=np.ones((W*W,3));lights=np.array([.3,.5,.812]);lights/=np.linalg.norm(lights);nm=m.face_normals[face];shade=np.clip(.53+.37*np.abs(nm@lights)+.1*np.abs(nm[:,depth]),0,1);rgb[ray]=shade[:,None]*np.array([.88,.89,.87]);return rgb.reshape(W,W,3),t.reshape(W,W)
for name,u,v,d,sign,lo,hi in [('frente',0,1,2,1,(-27,27),(-39,40)),('atras',0,1,2,-1,(-27,27),(-39,40)),('lado_direito',2,1,0,1,(-42,34),(-39,40)),('lado_esquerdo',2,1,0,-1,(-42,34),(-39,40)),('topo',0,2,1,1,(-27,27),(-42,34))]:
 t0=time.time();a,da=render(base,u,v,d,sign,lo,hi);b,db=render(new,u,v,d,sign,lo,hi);changed=np.isfinite(db)&((~np.isfinite(da))|(db<da-.04));over=b.copy();over[changed]=[.85,.16,.12];fig,axs=plt.subplots(1,3,figsize=(15,6))
 for ax,img,title in zip(axs,[a,b,over],['Atual','Ensaio com ligações','Mudanças aparentes em vermelho']):ax.imshow(img,origin='lower',extent=[*lo,*hi]);ax.set_aspect('equal');ax.set_title(title);ax.axis('off')
 fig.suptitle(name+' · comparação por raios, sem apoios de fatiamento');fig.tight_layout();fig.savefig(P/f'comparacao_{name}.png',dpi=150,bbox_inches='tight');plt.close(fig);results[name]={'changed_pixels':int(changed.sum()),'visible_pixels':int(np.isfinite(db).sum()),'pct':round(float(changed.sum()/max(1,np.isfinite(db).sum())*100),4)};print(name,results[name],round(time.time()-t0,1),flush=True)
(P/'visible_changes.json').write_text(json.dumps(results,indent=2))
