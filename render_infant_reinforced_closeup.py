#!/usr/bin/env python3
"""Close-up renders of actual v4 unions in their display coordinates."""
from pathlib import Path
import argparse,json
import numpy as np
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
R=Path(__file__).resolve().parent

def render(record):
 m=trimesh.load(R/record['export']['path'],force='mesh',process=True)
 center=np.array(record['attachment']['eyelet_center_mm']);t=m.vertices[m.faces]
 # Include faces touching the bounding region, not only those with centroids in it.
 mask=(np.max(t[:,:,0],axis=1)>center[0]-7)&(np.min(t[:,:,0],axis=1)<center[0]+7)&(np.max(t[:,:,1],axis=1)>center[1]-7)&(np.min(t[:,:,1],axis=1)<center[1]+6)&(np.max(t[:,:,2],axis=1)>center[2]-5)&(np.min(t[:,:,2],axis=1)<center[2]+5)
 t=t[mask];norm=m.face_normals[mask]
 fig=plt.figure(figsize=(11,4),facecolor='white')
 for i in range(3):
  ax=fig.add_subplot(1,3,i+1,projection='3d' if i==2 else None)
  if i<2:
   x,y,d=(0,1,2) if i==0 else (2,1,0)
   order=np.argsort(t[:,:,d].mean(axis=1)); shade=.5+.5*np.abs(norm[:,d]);c=np.clip(np.array([.88,.88,.86])[None,:]*shade[:,None]+.05,0,1)
   ax.add_collection(PolyCollection(t[order][:,:,[x,y]],facecolors=c[order],edgecolors='none'))
   ax.set_xlim(center[x]-7,center[x]+7);ax.set_ylim(center[y]-7,center[y]+6);ax.set_aspect('equal');ax.axis('off')
  else:
   light=np.array([-.4,.55,.72]);light/=np.linalg.norm(light);shade=.45+.55*np.clip(norm@light,0,1);c=np.clip(np.array([.88,.88,.86])[None,:]*shade[:,None]+.05,0,1)
   ax.add_collection3d(Poly3DCollection(t,facecolors=c,edgecolors='none'))
   ax.set_xlim(center[0]-7,center[0]+7);ax.set_ylim(center[1]-7,center[1]+6);ax.set_zlim(center[2]-6.5,center[2]+6.5);ax.set_box_aspect((14,13,13));ax.view_init(elev=25,azim=-60,vertical_axis='y');ax.set_axis_off()
  ax.set_title(('Front','Lateral','Perspective')[i])
 fig.suptitle(f"{record['display_name']} · locally reinforced eyelet · {record['status']}",fontsize=13);fig.tight_layout()
 out=R/'renders'/'infant_reinforced'/f"{record['name']}_attachment.png";out.parent.mkdir(parents=True,exist_ok=True);fig.savefig(out,dpi=160,bbox_inches='tight');plt.close(fig)
if __name__=='__main__':
 import mesh_common as mc
 qa=R/'qa'/'infant_reinforced.json'
 if not qa.exists():qa=R/'revisions'/'2026-12-05-infant-reinforcement'/'qa'/'infant_cranium_13_months.json'
 r=json.loads(qa.read_text())
 if not (R/r['export']['path']).exists():r['export']['path']=str((R/'assets'/'ornaments'/f"{r['name']}_ornament.stl").relative_to(R))
 mesh=mc.load_mesh(R/r['export']['path']);hanging=mesh.copy();hanging.apply_transform(np.array(r['suspension']['equilibrium_transform_4x4']))
 for kind in ('front','side','perspective','hanging'):
  mc.render_mesh(hanging if kind=='hanging' else mesh,r,R/'renders'/'infant_reinforced'/f"{r['name']}_{kind}.png",kind)
 render(r)
