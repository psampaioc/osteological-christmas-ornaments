import sys
from pathlib import Path
import numpy as np,trimesh,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-08-eight-ornaments';P=D/'ornaments';files=[('Cranio infantil',P/'infant_cranium_13_months.stl'),('Cranio adulto',P/'adult_complete_reinforced.stl'),('Bacia completa',P/'pelvis_complete.stl'),('Esfenoide',P/'sphenoid.stl'),('Vertebra C2',P/'axis_C2.stl'),('Vertebra T6',P/'vertebra_T6.stl'),('Femur',P/'femur.stl'),('Clavicula',P/'clavicle.stl')];fig,axs=plt.subplots(4,2,figsize=(10,15))
for ax,(name,path) in zip(axs.flat,files):
 m=trimesh.load_mesh(path)
 if len(m.faces)>12000:
  try:m=m.simplify_quadric_decimation(face_count=12000)
  except Exception:pass
 tri=m.vertices[m.faces];norm=m.face_normals;light=.55+.45*np.clip(abs(norm[:,2]),0,1);colors=np.clip(np.array([.88,.88,.86])[None,:]*light[:,None]+.05,0,1);order=np.argsort(tri[:,:,2].mean(axis=1));ax.add_collection(PolyCollection(tri[order][:,:,[0,1]],facecolors=colors[order],edgecolors='none'));ax.set_xlim(-70,70);ax.set_ylim(-70,70);ax.set_aspect('equal');ax.axis('off');ax.set_title(name,fontsize=12)
fig.suptitle('Oito enfeites · mesma escala física · revisão digital',fontsize=15);fig.tight_layout(rect=(0,0,1,.97));fig.savefig(D/'renders/catalogo_frontal.png',dpi=150,bbox_inches='tight')
