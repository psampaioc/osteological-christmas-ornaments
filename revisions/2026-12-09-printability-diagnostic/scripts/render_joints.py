"""X-ray projections of approximate connector locations for engineering review."""
import json
from pathlib import Path
import numpy as np,trimesh,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
R=Path(__file__).resolve().parents[3];S=R/'revisions/2026-12-09-minimal-recovery';D=R/'revisions/2026-12-09-printability-diagnostic'
for name,qa,key in [('infant_cranium_13_months','infant_jaw_r0_80','jaw_connectors'),('adult_complete','adult_complete','connectors'),('pelvis_complete','pelvis','connectors')]:
 data=json.loads((S/'qa'/f'{qa}.json').read_text())[key];coords=[];labels=[]
 for i,c in enumerate(data):
  coords.append(c.get('center_mm',[(a+b)/2 for a,b in zip(c.get('endpoint_a',[]),c.get('endpoint_b',[]))]));labels.append(c.get('name',str(i+1)))
 coords=np.array(coords);m=trimesh.load_mesh(S/'ornaments'/f'{name}.stl')
 if len(m.faces)>40000:
  try:m=m.simplify_quadric_decimation(face_count=40000)
  except Exception:pass
 t=m.vertices[m.faces];fig,axs=plt.subplots(1,2,figsize=(10,5))
 for ax,(u,v,w,title) in zip(axs,[(0,1,2,'Frente'),(2,1,0,'Lado')]):
  order=np.argsort(t[:,:,w].mean(axis=1));ax.add_collection(PolyCollection(t[order][:,:,[u,v]],facecolors='#deddd8',edgecolors='none'));ax.scatter(coords[:,u],coords[:,v],s=55,facecolors='none',edgecolors='#c21f27',lw=2)
  for p,l in zip(coords,labels):ax.annotate(l,(p[u],p[v]),xytext=(5,5),textcoords='offset points',color='#8c1010',fontsize=9)
  ax.set_aspect('equal');ax.autoscale_view();ax.set_title(title+' (raio X)');ax.set_xlabel('mm');ax.set_ylabel('mm')
 fig.suptitle(name+' · centros das ligações permanentes');fig.text(.5,.015,'Projeção atravessa a peça: círculo indica posição, não tamanho nem visibilidade real da união.',ha='center',fontsize=8);fig.tight_layout(rect=(0,.06,1,.95));fig.savefig(D/'renders'/f'{name}_joint_locations.png',dpi=150);plt.close(fig)
