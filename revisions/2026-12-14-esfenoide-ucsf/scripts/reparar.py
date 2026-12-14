import trimesh,numpy as np,networkx as nx,json
from shapely.geometry import Polygon
m=trimesh.load('/workspace/scratch/esfenoide-ucsf-1412/original.stl',force='mesh'); parts=sorted(m.split(only_watertight=False),key=lambda p:len(p.faces),reverse=True); m=parts[0]
u,c=np.unique(m.edges_sorted,axis=0,return_counts=True);g=nx.Graph();g.add_edges_from(u[c==1]);cycles=nx.cycle_basis(g);assert len(cycles)==1 and len(cycles[0])==5
indices=np.array(cycles[0]);points=m.vertices[indices];center=points.mean(0);u0,s,v=np.linalg.svd(points-center); xy=(points-center)@v[:2].T
poly=Polygon(xy);assert poly.is_valid and poly.area>0
verts,faces=trimesh.creation.triangulate_polygon(poly,engine='earcut');dist=np.linalg.norm(verts[:,None,:]-xy[None,:,:],axis=2);assert dist.min(axis=1).max()<1e-8
faces=indices[dist.argmin(axis=1)[faces]]
fixed=trimesh.Trimesh(vertices=m.vertices,faces=np.vstack((m.faces,faces)),process=False);trimesh.repair.fix_winding(fixed);trimesh.repair.fix_normals(fixed,multibody=True)
assert fixed.is_volume and len(fixed.split())==1
fixed.export('/workspace/scratch/esfenoide-ucsf-1412/reparado.stl')
print(json.dumps({'source_faces':57915,'discarded_fragments_faces':[len(c.faces) for c in parts[1:]],'patched_edges':5,'patch_3d_max_span_mm':float(np.linalg.norm(points[:,None,:]-points[None,:,:],axis=2).max()),'patch_faces':len(faces),'final_faces':len(fixed.faces),'watertight':fixed.is_watertight,'volume':fixed.volume,'component_count':len(fixed.split())},indent=2))
