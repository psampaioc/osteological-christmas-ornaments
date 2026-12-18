import json,sys
from pathlib import Path
import numpy as np,trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Polygon as MPolygon
from shapely.geometry import LineString,Point
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-08-jaw-visual-review';before=trimesh.load_mesh(R/'revisions/2026-12-07-adult-complete/adult_complete_ornament.stl');after=trimesh.load_mesh(R/'revisions/2026-12-08-eight-ornaments/ornaments/adult_complete_reinforced.stl');q=json.loads((R/'revisions/2026-12-08-eight-ornaments/qa/adult_jaw_extra_qa.json').read_text());two=json.loads((R/'revisions/2026-12-07-adult-complete/qa/complete_skull.json').read_text());added=trimesh.boolean.difference([after,before],engine='manifold');parts=added.split(only_watertight=False);parts=sorted(parts,key=lambda x:abs(x.volume),reverse=True);major=[x for x in parts if x.volume>1e-3];print('added volume',added.volume,'parts',len(parts),'major',len(major),flush=True);lo=np.min([x.bounds[0] for x in major],axis=0);hi=np.max([x.bounds[1] for x in major],axis=0);print('added bounds',lo,hi,flush=True)
a,b=map(np.array,q['endpoints']);rad=q['radius_mm'];
fig,axs=plt.subplots(2,2,figsize=(11,12),facecolor='white');fig.suptitle('Crânio adulto · comparação das ligações da mandíbula',fontsize=17,fontweight='bold')
def draw(ax,mesh,view,overlay=False):
 m=mesh.copy()
 if len(m.faces)>40000:
  try:m=m.simplify_quadric_decimation(face_count=40000)
  except Exception:pass
 i,j,d=(0,1,2) if view=='front' else (2,1,0);tri=m.vertices[m.faces];norm=m.face_normals;light=.50+.50*np.clip(abs(norm[:,d]),0,1);col=np.clip(np.array([.78,.79,.78])[None,:]*light[:,None]+.12,0,1);order=np.argsort(tri[:,:,d].mean(axis=1));ax.add_collection(PolyCollection(tri[order][:,:,[i,j]],facecolors=col[order],edgecolors='none'))
 if overlay:
  for joint in two['connectors']:
   center=np.array(joint['center_mm']);poly=Point(center[i],center[j]).buffer(joint['diameter_mm']/2,quad_segs=24);ax.add_patch(MPolygon(np.asarray(poly.exterior.coords),facecolor='#2474cc',edgecolor='white',linewidth=1,alpha=.84,zorder=4))
  poly=LineString([(a[i],a[j]),(b[i],b[j])]).buffer(rad,quad_segs=24);ax.add_patch(MPolygon(np.asarray(poly.exterior.coords),facecolor='#e3332c',edgecolor='white',linewidth=1,alpha=.90,zorder=5))
 if view=='front':ax.set_xlim(-27,27)
 else:ax.set_xlim(-13,40)
 ax.set_ylim(-52,2);ax.set_aspect('equal');ax.axis('off')
for ax,mesh,v,ov,title in [(axs[0,0],before,'front',False,'Anterior: apenas as duas laterais'),(axs[0,1],after,'front',False,'Atual: três ligações'),(axs[1,0],after,'front',True,'Raio-X frontal das ligações'),(axs[1,1],after,'side',True,'Raio-X lateral das ligações')]:
 draw(ax,mesh,v,ov);ax.set_title(title,fontsize=12,fontweight='bold')
fig.text(.5,.065,'Azul: ligações laterais anteriores  ·  Vermelho: terceira ligação',ha='center',fontsize=12,fontweight='bold');fig.text(.5,.04,'Raio-X: as cores mostram também material que fica oculto dentro do osso.',ha='center',fontsize=10);fig.text(.5,.018,'Visualização digital simplificada — não é fotografia de uma impressão.',ha='center',fontsize=10,color='#555555');fig.tight_layout(rect=(0,.08,1,.96));out=D/'renders/mandibula_comparacao_raiox.png';fig.savefig(out,dpi=160,bbox_inches='tight');plt.close(fig)
report={'description':'Boolean difference final reinforced mesh minus previous two-connector version. Positive components over 0.001 mm3 to ignore tiny negative numerical residue; verify side location without treating all rendered capsule as externally visible.','added_total_volume_mm3':float(added.volume),'major_component_count':len(major),'major_bounds_mm':{'min':lo.tolist(),'max':hi.tolist()},'centerline_endpoints_mm':[a.tolist(),b.tolist()],'capsule_nominal_diameter_mm':2*rad,'left_and_right_previous_connectors':two['connectors'],'image':str(out.relative_to(R))};(D/'qa/difference.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2),flush=True)
