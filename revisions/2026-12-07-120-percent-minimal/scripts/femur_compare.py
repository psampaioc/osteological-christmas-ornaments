import os
import sys
from pathlib import Path
import numpy as np,trimesh,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
R=Path(__file__).resolve().parents[3];P=Path(os.environ.get('ORNAMENT_TRIAL_DIR','/tmp/ornament120'));fig,axs=plt.subplots(2,1,figsize=(12,5))
for ax,fn,title in zip(axs,[R/'assets/ornaments/femur_ornament.stl',P/'collection/femur_scaled120_trial.stl'],['Previous · 100 mm anatomy','120% candidate · 120 mm anatomy; 5 mm eyelet']):
 m=trimesh.load_mesh(fn);m=m.simplify_quadric_decimation(face_count=12000);tri=m.vertices[m.faces];norm=m.face_normals;light=.55+.45*np.clip(abs(norm[:,2]),0,1);colors=np.clip(np.array([.88,.88,.86])[None,:]*light[:,None]+.05,0,1);order=np.argsort(tri[:,:,2].mean(axis=1));ax.add_collection(PolyCollection(tri[order][:,:,[0,1]],facecolors=colors[order],edgecolors='none'));ax.set_xlim(-70,70);ax.set_ylim(-20,25);ax.set_aspect('equal');ax.axis('off');ax.set_title(title)
fig.suptitle('Femur comparison · same physical scale');fig.tight_layout();fig.savefig(R/'revisions/2026-12-07-120-percent-minimal/renders/femur_100_vs_120.png',dpi=150,bbox_inches='tight')
