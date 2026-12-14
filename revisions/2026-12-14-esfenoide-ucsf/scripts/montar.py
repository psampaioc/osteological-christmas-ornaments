import sys,json,numpy as np,trimesh
sys.path.insert(0,'/workspace/osteological-christmas-ornaments')
from generate_eyelet_v41 import make_eyelet
m=trimesh.load('/workspace/scratch/esfenoide-ucsf-1412/reparado.stl',force='mesh');scale=74.4/m.extents[1];m.apply_scale(scale)
# Existing ornament convention: widest axis X, hanging direction Y, hole axis Z.
transform=np.array([[0,1,0,0],[0,0,1,0],[1,0,0,0],[0,0,0,1]],float);m.apply_transform(transform);m.apply_translation(-m.center_mass)
print('SCALE',scale,'BONE_BOUNDS',m.bounds.tolist(),'CENTER',m.center_mass.tolist(),flush=True)
coords=np.array([(x,z) for x in np.arange(-8,8.01,1) for z in np.arange(-8,8.01,1)])
orig=np.array([[x,45.,z] for x,z in coords]);dirs=np.tile([0.,-1.,0.],(len(orig),1));loc,ray,tri=m.ray.intersects_location(orig,dirs,multiple_hits=True);candidates=[]
for i in range(len(orig)):
 points=loc[ray==i];points=points[np.argsort(-points[:,1])]
 if len(points)<2:continue
 top=points[0,1]; chord=top-points[1,1]
 if chord<2.8:continue
 x,z=coords[i];score=0.35*top-0.7*abs(x)-0.2*abs(z)+min(chord,8)*0.2;candidates.append((score,x,top,z,chord))
print('ray candidates',len(candidates),'best',sorted(candidates,reverse=True)[:6],flush=True)
ring=make_eyelet();ring.apply_scale(1.2); tested=[]
for score,x,y,z,chord in sorted(candidates,reverse=True)[:35]:
 e=ring.copy(); e.apply_translation([x,y,z]); bore=trimesh.creation.cylinder(radius=1.19,height=5.0,sections=96);bore.apply_translation([x,y+2.16,z])
 try:
  inter=trimesh.boolean.intersection([m,e],engine='manifold');vol=0 if inter is None else abs(inter.volume)
  bi=trimesh.boolean.intersection([m,bore],engine='manifold');bvol=0 if bi is None else abs(bi.volume)
 except Exception as ex:print('BOOLEAN ERROR',str(ex));continue
 tested.append((score,x,y,z,chord,vol,bvol))
 print('test',tested[-1],flush=True)
 if vol>=3 and bvol<1e-4:
  fused=trimesh.boolean.union([m,e],engine='manifold');print('FUSED',fused.is_volume,len(fused.split()),len(fused.faces),flush=True)
  if fused.is_volume and len(fused.split())==1:
   m.export('/workspace/scratch/esfenoide-ucsf-1412/osso_posicionado.stl');fused.export('/workspace/scratch/esfenoide-ucsf-1412/esfenoide_com_argola.stl')
   d={'scale':scale,'orientation':'new (Y,Z,X) -> ornament (X,Y,Z), then center of mass at origin','bone_bounds':m.bounds.tolist(),'bone_extents':m.extents.tolist(),'root':[x,y,z],'eyelet_center':[x,y+2.16,z],'eyelet_outer_diameter_mm':6.,'eyelet_bore_diameter_mm':2.4,'bone_eyelet_intersection_mm3':vol,'bone_bore_intersection_mm3':bvol,'local_vertical_chord_mm':chord,'mesh_faces':len(fused.faces),'mesh_watertight':fused.is_watertight,'mesh_components':len(fused.split())};open('/workspace/scratch/esfenoide-ucsf-1412/argola.json','w').write(json.dumps(d,indent=2));break
else:raise RuntimeError('No adequate eyelet candidate')
