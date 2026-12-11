import json,sys
from pathlib import Path
import numpy as np,trimesh
src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);m=trimesh.load_mesh(src);a=np.array([-19.0,3.1,7.0]);b=np.array([-18.9,2.0,8.15]);r=.60
# Axis follows the direction of the thin natural projection, curving inward.
t=np.linspace(0,1,16);P=(1-t[:,None])*a+t[:,None]*b;P[:,0]+=.45*np.sin(np.pi*t);rads=.60-.06*np.sin(np.pi*t)
verts=[];N=32
for i,p in enumerate(P):
 tangent=P[min(i+1,len(P)-1)]-P[max(i-1,0)];tangent/=np.linalg.norm(tangent);u=np.cross(tangent,[1.,0,0]);u/=np.linalg.norm(u);v=np.cross(tangent,u)
 for theta in np.arange(N)*2*np.pi/N: verts.append(p+rads[i]*(np.cos(theta)*u+np.sin(theta)*v))
faces=[]
for i in range(len(P)-1):
 for j in range(N):
  k=(j+1)%N;faces.extend([(i*N+j,i*N+k,(i+1)*N+j),(i*N+k,(i+1)*N+k,(i+1)*N+j)])
verts.extend([P[0],P[-1]]);start=len(verts)-2;end=start+1
for j in range(N):k=(j+1)%N;faces.append((start,k,j));faces.append((end,(len(P)-1)*N+j,(len(P)-1)*N+k))
tube=trimesh.Trimesh(vertices=verts,faces=faces,process=True);trimesh.repair.fix_normals(tube)
caps=[];ov=[]
for pt in [a,b]:
 s=trimesh.creation.icosphere(subdivisions=3,radius=r);s.apply_translation(pt);caps.append(s);cut=trimesh.boolean.intersection([m,s],engine='manifold');ov.append(abs(float(cut.volume)) if cut else 0)
bridge=trimesh.boolean.union([tube,*caps],engine='manifold');clip=trimesh.creation.box(extents=[9,8,7]);clip.apply_translation([-19.7,3.8,7.3]);local=trimesh.boolean.intersection([m,clip],engine='manifold');rows=[]
for part in local.split(only_watertight=False):
 if not part.is_volume or abs(part.volume)<.001:continue
 hits=[]
 for cap in caps:
  inter=trimesh.boolean.intersection([part,cap],engine='manifold');hits.append(float(abs(inter.volume)) if inter else 0.)
 rows.append({'volume':float(part.volume),'end_overlap':hits})
print('anchors overlap',ov, 'local parts',rows,flush=True)
f=trimesh.boolean.union([m,bridge],engine='manifold');f.export(str(out/'parede.stl'));f=trimesh.load_mesh(str(out/'parede.stl'));print('result',len(f.faces),f.is_volume,f.is_watertight,len(f.split()),'added',f.volume-m.volume,flush=True)
(out/'conexao.json').write_text(json.dumps({'connections':[{'name':'tip_natural_extension','endpoint_a_mm':a.tolist(),'endpoint_b_mm':b.tolist(),'radius_mm':r,'endpoint_intersection_mm3':ov}],'local_components':rows,'added_volume_mm3':f.volume-m.volume},indent=2))
