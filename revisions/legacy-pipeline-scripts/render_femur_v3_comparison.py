#!/usr/bin/env python3
"""Compare preserved 80 mm femur with the corrected 100 mm femur."""
from pathlib import Path
import numpy as np
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
R=Path(__file__).resolve().parent
paths=[R/'output/comparison/femur_previous_80mm_legacy_hook.stl',R/'output/v3_review/femur_ornament.stl']
fig,axs=plt.subplots(2,1,figsize=(11,6),facecolor='white')
for ax,path,title in zip(axs,paths,['Previous femur · 80 mm · 16 mm legacy ring','Corrected femur · 100 mm · 7 mm ring']):
 m=trimesh.load(path,force='mesh',process=True);m.apply_translation(-m.center_mass)
 t=m.vertices[m.faces];order=np.argsort(t[:,:,2].mean(axis=1)); shade=.62+.38*np.abs(m.face_normals[:,2]); colors=np.clip(np.array([.75,.66,.52])[None,:]*shade[:,None]+.06,0,1)
 ax.add_collection(PolyCollection(t[order][:,:,:2],facecolors=colors[order],edgecolors='none'))
 ax.set_xlim(-55,55);ax.set_ylim(-22,22);ax.set_aspect('equal');ax.axis('off');ax.set_title(title+' · complete bounds '+ ' × '.join(f'{v:.1f}' for v in m.extents)+' mm')
fig.suptitle('Femur comparison · same physical scale',fontsize=15);fig.tight_layout()
out=R/'revisions/2026-12-04-legacy-7mm/femur_previous_vs_corrected.png';fig.savefig(out,dpi=150,bbox_inches='tight')
