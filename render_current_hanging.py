#!/usr/bin/env python3
"""Draw gravity-aligned hanging catalogue with the reinforced infant STL."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import mesh_common as mc
R=Path(__file__).resolve().parent
V=R/'revisions/2026-12-05-v41-micro-eyelet';W=R/'revisions/2026-12-05-infant-reinforcement'
rows=json.loads((V/'qa'/'validation.json').read_text())['records']
for i,r in enumerate(rows):
 if r['id']=='20':rows[i]=json.loads((W/'qa'/'infant_cranium_13_months.json').read_text())
fig,axs=plt.subplots(5,4,figsize=(16,20),facecolor='white')
for idx,r in enumerate(rows):
 p=R/'assets'/'ornaments'/f"{r['name']}_ornament.stl";m=mc.load_mesh(p);m.apply_transform(np.array(r['suspension']['equilibrium_transform_4x4']))
 if len(m.faces)>10000:
  try:m=m.simplify_quadric_decimation(face_count=10000)
  except Exception:pass
 tri=m.vertices[m.faces];order=np.argsort(tri[:,:,2].mean(axis=1));shade=.5+.5*np.abs(m.face_normals[:,2]);colors=np.clip(np.array([.88,.88,.86])[None,:]*shade[:,None]+.05,0,1)
 point=np.array(r['suspension']['nominal_contact_point_mm']);point=(np.array(r['suspension']['equilibrium_transform_4x4'])@np.r_[point,1])[:3]
 def draw(ax):
  ax.add_collection(PolyCollection(tri[order][:,:,:2],facecolors=colors[order],edgecolors='none'));ax.plot([point[0],point[0]],[point[1],point[1]+13],color='#4e6570',linewidth=.65);ax.set_aspect('equal');ax.axis('off')
 ax=axs[idx//4,idx%4];draw(ax);ax.set_xlim(-60,60);ax.set_ylim(-60,60);ax.set_title(r['display_name']+' · '+r['status'],fontsize=9)
 if r['id']=='20':
  f,a=plt.subplots(figsize=(5,5),facecolor='white');draw(a);xy=m.vertices[:,:2];lo=xy.min(axis=0);hi=xy.max(axis=0);hi[1]=max(hi[1],point[1]+13);margin=max(3,float(max(hi-lo))*.08);a.set_xlim(lo[0]-margin,hi[0]+margin);a.set_ylim(lo[1]-margin,hi[1]+margin);a.set_title(r['display_name']+' · simulated thread · gravity down',fontsize=11);f.tight_layout();f.savefig(W/'renders'/f"{r['name']}_hanging_front.png",dpi=135,bbox_inches='tight');plt.close(f)
fig.suptitle('Simulated flexible-thread equilibrium · front view · common scale · gravity down',fontsize=16);fig.tight_layout(rect=(0,0,1,.98));fig.savefig(W/'catalogue'/'catalogue_hanging_front.png',dpi=130,bbox_inches='tight');plt.close(fig)
