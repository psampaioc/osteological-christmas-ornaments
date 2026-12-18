#!/usr/bin/env python3
"""Compare v3 open-hook femur and v4 eyelet femur at identical scale."""
from pathlib import Path
import json
import numpy as np
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
R=Path(__file__).resolve().parent
qa=json.loads((R/'qa'/'v4_pieces'/'femur.json').read_text())
old=R/'revisions'/'2026-12-04-legacy-7mm'/'ornaments'/'femur_ornament.stl'
new=R/qa['export']['path']; meshes=[]
for p in (old,new):
 m=trimesh.load(p,force='mesh',process=True);m.apply_translation(-m.center_mass);meshes.append(m)
fig,axs=plt.subplots(2,1,figsize=(11,6),facecolor='white')
for ax,m,title in zip(axs,meshes,['Previous v3 · 100 mm femur · 7 mm open hook','Final v4 · 100 mm femur · 5 mm closed eyelet']):
 tri=m.vertices[m.faces];order=np.argsort(tri[:,:,2].mean(axis=1));shade=.5+.5*np.abs(m.face_normals[:,2]);colors=np.clip(np.array([.88,.88,.86])[None,:]*shade[:,None]+.05,0,1)
 ax.add_collection(PolyCollection(tri[order][:,:,:2],facecolors=colors[order],edgecolors='none'));ax.set_xlim(-55,55);ax.set_ylim(-22,22);ax.set_aspect('equal');ax.axis('off');ax.set_title(title+' · complete bounds '+ ' × '.join(f'{v:.1f}' for v in m.extents)+' mm')
fig.suptitle('Femur revision comparison · same physical scale',fontsize=15);fig.tight_layout()
out=R/'renders'/'v4'/'femur_v3_vs_v4.png';out.parent.mkdir(parents=True,exist_ok=True);fig.savefig(out,dpi=160,bbox_inches='tight')
