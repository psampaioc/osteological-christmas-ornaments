#!/usr/bin/env python3
"""Render the independent v4.1 eyelet from three orthogonal perspectives."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import generate_eyelet_v41 as e
m=e.make_eyelet();t=m.vertices[m.faces];norm=m.face_normals
fig=plt.figure(figsize=(12,4),facecolor='white')
for i in range(3):
 ax=fig.add_subplot(1,3,i+1,projection='3d' if i==2 else None)
 if i<2:
  x,y,d=(0,1,2) if i==0 else (2,1,0);order=np.argsort(t[:,:,d].mean(axis=1));light=.48+.52*np.abs(norm[:,d]);c=np.clip(np.array([.88,.88,.86])[None,:]*light[:,None]+.05,0,1)
  ax.add_collection(PolyCollection(t[order][:,:,[x,y]],facecolors=c[order],edgecolors='none'));ax.set_xlim(-4,4);ax.set_ylim(-1.5,5);ax.set_aspect('equal');ax.axis('off')
 else:
  light=np.array([-.4,.55,.72]);light/=np.linalg.norm(light);shade=.46+.54*np.clip(norm@light,0,1);c=np.clip(np.array([.88,.88,.86])[None,:]*shade[:,None]+.05,0,1)
  ax.add_collection3d(Poly3DCollection(t,facecolors=c,edgecolors='none'));ax.set_xlim(-4,4);ax.set_ylim(-1.5,5);ax.set_zlim(-4,4);ax.set_box_aspect((8,6.5,8));ax.view_init(elev=15,azim=-55,vertical_axis='y');ax.set_axis_off()
 ax.set_title(('Front','Lateral','Perspective')[i])
fig.suptitle('Micro Eyelet v4.1 · 5 mm outside · 2 mm bore · 2 mm depth · 0.35 mm fillets',fontsize=12);fig.tight_layout()
out=Path('output/v41_eyelet/canonical_views.png');fig.savefig(out,dpi=150,bbox_inches='tight');plt.close(fig)
