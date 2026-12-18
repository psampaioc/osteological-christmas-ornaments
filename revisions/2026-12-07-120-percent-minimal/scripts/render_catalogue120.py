import os
import json,csv,sys
from pathlib import Path
import numpy as np,trimesh,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
P=Path(os.environ.get('ORNAMENT_TRIAL_DIR','/tmp/ornament120'));R=Path(__file__).resolve().parents[3];rows=list(csv.DictReader((R/'collection.csv').open()));fig,axs=plt.subplots(5,4,figsize=(14,18))
for ax,row in zip(axs.flat,rows):
 name=row['name'];f=P/'collection'/f'{name}_scaled120_trial.stl' if name!='infant_cranium_13_months' else P/'infant_scaled120_minimal_core_clear_trial.stl';m=trimesh.load_mesh(f)
 if len(m.faces)>5000:
  try:m=m.simplify_quadric_decimation(face_count=5000)
  except:pass
 tri=m.vertices[m.faces];norm=m.face_normals;light=.55+.45*np.clip(abs(norm[:,2]),0,1);colors=np.clip(np.array([.88,.88,.86])[None,:]*light[:,None]+.05,0,1);order=np.argsort(tri[:,:,2].mean(axis=1));ax.add_collection(PolyCollection(tri[order][:,:,[0,1]],facecolors=colors[order],edgecolors='none'));ax.set_xlim(-70,70);ax.set_ylim(-70,70);ax.set_aspect('equal');ax.axis('off');ax.set_title(name.replace('_',' ')+' · trial',fontsize=8)
fig.suptitle('120% anatomy · same physical scale · trial collection',fontsize=17);fig.tight_layout(rect=(0,0,1,.97));fig.savefig(P/'catalogue_120_front_trial.png',dpi=130,bbox_inches='tight')
