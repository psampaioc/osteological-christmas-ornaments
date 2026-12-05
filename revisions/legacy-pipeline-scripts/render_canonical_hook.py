from pathlib import Path
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.collections import PolyCollection
import trimesh
import generate_legacy_mini_hook as h

out=Path('output/hook_v3'); out.mkdir(parents=True,exist_ok=True)
m=h.build(); branch=trimesh.creation.cylinder(radius=1,height=10,sections=64)
branch.apply_translation([0,h.CY+1,0])
fig=plt.figure(figsize=(14,4.7),facecolor='white')
for j in range(3):
 ax=fig.add_subplot(1,3,j+1,projection='3d' if j==2 else None)
 if j<2:
  i,k,d=(0,1,2) if j==0 else (2,1,0)
  for mesh,col in ((m,'#c7af86'),(branch,'#8a949c')):
   t=mesh.vertices[mesh.faces]; order=np.argsort(t[:,:,d].mean(axis=1))
   ax.add_collection(PolyCollection(t[order][:,:,[i,k]],facecolor=col,edgecolor='none'))
  ax.set_xlim(-6,6);ax.set_ylim(-3,9);ax.set_aspect('equal');ax.axis('off')
 else:
  for mesh,col in ((m,'#c7af86'),(branch,'#8a949c')):
   ax.add_collection3d(Poly3DCollection(mesh.vertices[mesh.faces],facecolor=col,edgecolor='none'))
  ax.set_xlim(-6,6);ax.set_ylim(-3,9);ax.set_zlim(-6,6);ax.set_box_aspect((1,1,1));ax.view_init(elev=20,azim=-60);ax.set_axis_off()
 ax.set_title(['Front · gap lower right','Lateral · 2 mm branch','Perspective · branch contact'][j])
fig.suptitle('Canonical 7 mm hook · upper arc support · 2 mm branch',fontsize=15)
fig.tight_layout();fig.savefig(out/'canonical_views_branch.png',dpi=180,bbox_inches='tight')
