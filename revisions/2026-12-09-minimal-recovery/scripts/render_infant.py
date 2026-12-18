import sys
from pathlib import Path
import numpy as np,trimesh,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-09-minimal-recovery';sys.path.insert(0,str(R))
import mesh_common as mc
before=mc.load_mesh(R/'assets/ornaments/infant_cranium_13_months_ornament.stl');now=mc.load_mesh(D/'ornaments/infant_cranium_13_months.stl');previous=mc.load_mesh(R/'revisions/2026-12-07-connected-supports/ornaments/infant_cranium_13_months_ornament.stl')
for view in ('front','side','perspective'):mc.render_mesh(now,{'name':'Cranio infantil - recuperacao minima','status':'teste digital'},D/f'renders/infant_{view}.png',view)
fig,axs=plt.subplots(1,2,figsize=(11,6));
for ax,m,title in zip(axs,[before,now],['Primeiro modelo testado','Novo modelo: anatomia +20%']):
 c=m.copy()
 if len(c.faces)>30000:c=c.simplify_quadric_decimation(face_count=30000)
 tris=c.vertices[c.faces];norm=c.face_normals;light=.55+.45*np.clip(abs(norm[:,2]),0,1);cols=np.clip(np.array([.88,.88,.86])[None,:]*light[:,None]+.05,0,1);order=np.argsort(tris[:,:,2].mean(axis=1));ax.add_collection(PolyCollection(tris[order][:,:,[0,1]],facecolors=cols[order],edgecolors='none'));ax.set_xlim(-42,42);ax.set_ylim(-45,40);ax.set_aspect('equal');ax.axis('off');ax.set_title(title)
fig.suptitle('Comparação na mesma escala física • malhas simplificadas',fontsize=14);fig.savefig(D/'renders/infant_comparacao_frontal.png',dpi=150,bbox_inches='tight');plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(11,6));
for ax,m,title in zip(axs,[previous,now],['Revisão anterior: com estruturas centrais','Recuperação mínima: sem estruturas centrais']):
 section=m.section(plane_origin=[0,0,0],plane_normal=[1,0,0]);assert section is not None
 for line in section.discrete:ax.plot(line[:,2],line[:,1],lw=.65,c='#454545')
 ax.set_xlim(-42,42);ax.set_ylim(-45,40);ax.set_aspect('equal');ax.set_title(title);ax.set_xlabel('profundidade mm');ax.set_ylabel('altura mm');ax.grid(alpha=.12)
fig.suptitle('Corte digital no centro • contornos, não uma fotografia',fontsize=14);fig.savefig(D/'renders/infant_corte_comparacao.png',dpi=150,bbox_inches='tight');plt.close(fig)
