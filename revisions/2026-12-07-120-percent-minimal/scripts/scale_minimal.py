import os
import sys,json,time
from pathlib import Path
import numpy as np,trimesh
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import mesh_common as mc
import generate_eyelet_v41 as eye
from refine_eyelet_v41 import bone_from_v4
from thread_balance import intersection,thread_balance
R=Path(__file__).resolve().parents[3];P=Path(os.environ.get('ORNAMENT_TRIAL_DIR','/tmp/ornament120'));S=1.2
for name in ['infant_cranium_13_months']:
 t=time.monotonic();rec=json.loads((R/'revisions/2026-12-05-v41-micro-eyelet/qa'/f'{name}.json').read_text());bone=bone_from_v4(rec);bone.apply_scale(S);base=np.array(rec['attachment']['surface_point_mm'])*S;ctr=base+[0,eye.CENTER_Y,0];print(name,'bone volume',bone.volume,'eyelet',ctr,flush=True)
 if name.startswith('infant'):
  # Prior joint reinforcement, scaled with bone; then internal radial braces.
  bridge=trimesh.creation.icosphere(subdivisions=3,radius=1.6*S);bridge.apply_translation(np.array(rec['infant_shell_connection']['bridge_center_mm'])*S)
  site=base;where,dist,face=trimesh.proximity.closest_point(bone,[site]);normal=bone.face_normals[face[0]];pad=trimesh.creation.icosphere(subdivisions=3,radius=1);pad.apply_scale([2.4,2.2,.9]);pad.apply_transform(trimesh.geometry.align_vectors([0,0,1],normal));pad.apply_translation(site-.6*normal)
  bone=trimesh.boolean.union([bone,bridge,pad],engine='manifold')
  center=np.array([0,12,-2])*S;directions=[]
  for y in (.2,.6):
   for a in np.linspace(0,2*np.pi,8,endpoint=False):directions.append(np.array([np.sqrt(1-y*y)*np.cos(a),y,np.sqrt(1-y*y)*np.sin(a)]))
  dirs=np.array(directions);loc,ids,_=bone.ray.intersects_location(np.repeat([center],len(dirs),axis=0),dirs,multiple_hits=True);members=[trimesh.creation.icosphere(subdivisions=2,radius=2.0)];members[0].apply_translation(center)
  for i,d in enumerate(dirs):
   if i not in (0,2,4,6,9,13):continue
   pts=loc[ids==i];dist=np.linalg.norm(pts-center,axis=1)
   if len(dist)==0:continue
   length=float(min(dist))+.35
   if length>32:continue
   cyl=trimesh.creation.cylinder(radius=.8,height=length,sections=24);T=trimesh.geometry.align_vectors([0,0,1],d);T[:3,3]=center+d*length/2;cyl.apply_transform(T);members.append(cyl)
  print('braces',len(members)-1,flush=True)
  rods=trimesh.boolean.union(members,engine='manifold');guard=trimesh.creation.cylinder(radius=3.8,height=24,sections=96);guard.apply_translation(ctr);rods=trimesh.boolean.difference([rods,guard],engine='manifold');rod_overlap=intersection(bone,rods);print('brace material',rods.volume,'overlap',rod_overlap.volume if rod_overlap else 0,flush=True);bone=trimesh.boolean.union([bone,rods],engine='manifold');print('bone parts',len(bone.split()),flush=True)
 shape=eye.make_eyelet();shape.apply_translation(base);touch=intersection(bone,shape);print('eye overlap',touch.volume if touch else 0,flush=True);f=trimesh.boolean.union([bone,shape],engine='manifold');f.export(P/f'{name}_scaled120_minimal_trial.stl');probes=[]
 for rad,L in [(.995,4.4),(.4,20)]:
  p=trimesh.creation.cylinder(radius=rad,height=L,sections=192);p.apply_translation(ctr);a=intersection(f,p);probes.append(a.volume if a else 0)
 report={'name':name,'scale_anatomy':S,'eyelet_diameter_mm':5.,'eyelet_bore_mm':2.,'eyelet_depth_mm':2.,'extents_mm':f.extents.tolist(),'watertight':f.is_watertight,'is_volume':f.is_volume,'components':len(f.split()),'volume_mm3':f.volume,'eyelet_overlap_mm3':touch.volume if touch else 0,'bore_thread_intersection_mm3':probes,'center_of_mass_mm':f.center_mass.tolist(),'eyelet_center_mm':ctr.tolist(),'elapsed_seconds':time.monotonic()-t}
 (P/f'{name}_scaled120_minimal_qa.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
