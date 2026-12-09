"""Locally join the two infant jaw contact sites; choose no central structures."""
import json,sys
from pathlib import Path
import numpy as np,trimesh
R=Path(__file__).resolve().parents[3];sys.path.insert(0,str(R))
import mesh_common as mc
from thread_balance import intersection,thread_balance
D=R/'revisions/2026-12-09-printability-diagnostic';r=float(sys.argv[1]);baseline=D/'qa/infant_120_baseline_without_jaw.stl';m=mc.load_mesh(baseline);j=json.loads((D/'qa/infant_120_baseline_without_jaw.json').read_text());ctr=np.array(j['eyelet_center_mm']);parts=[];joints=[]
for name,aa,bb in [('left',[-13.35099678,-9.14532776,7.37765121],[-14.15099678,-10.74532776,8.17765121]),('right',[13.04900322,-9.14532776,6.57765121],[13.04900322,-10.74532776,6.57765121])]:
 a=np.array(aa);b=np.array(bb);d=b-a;rod=trimesh.creation.cylinder(radius=r,height=np.linalg.norm(d),sections=40);T=trimesh.geometry.align_vectors([0,0,1],d);T[:3,3]=(a+b)/2;rod.apply_transform(T);caps=[]
 for pt in (a,b):
  sphere=trimesh.creation.icosphere(subdivisions=2,radius=r);sphere.apply_translation(pt);caps.append(sphere)
 piece=trimesh.boolean.union([rod,*caps],engine='manifold');over=intersection(m,piece);joints.append({'name':name,'endpoint_a':aa,'endpoint_b':bb,'radius_mm':r,'intersection_with_baseline_mm3':abs(over.volume) if over else 0,'total_piece_mm3':piece.volume});parts.append(piece)
f=trimesh.boolean.union([m,*parts],engine='manifold');added=f.volume-m.volume;removed=[]
for radius,length in [(1.0,4.4),(.45,20)]:
 p=trimesh.creation.cylinder(radius=radius,height=length,sections=192);p.apply_translation(ctr);before=intersection(f,p);vol=abs(before.volume) if before else 0.;assert vol<.5,(radius,vol);removed.append({'radius_mm':radius,'length_mm':length,'intersection_removed_mm3':vol});f=trimesh.boolean.difference([f,p],engine='manifold') if vol>1e-6 else f
suffix=f'{r:.2f}'.replace('.','_');out=D/'qa'/f'infant_jaw_r{suffix}.stl';f.export(out);f=mc.load_mesh(out);stats=mc.mesh_integrity(f);probes=[]
for radius,length in [(.995,4.4),(.4,20)]:
 p=trimesh.creation.cylinder(radius=radius,height=length,sections=96);p.apply_translation(ctr);i=intersection(f,p);probes.append(abs(i.volume) if i else 0.)
record={'jaw_connectors':joints,'added_volume_before_bore_cuts_mm3':added,'bore_clearance_cuts':removed,'eyelet_center_mm':ctr.tolist(),'integrity':stats,'bore_probes_mm3':probes,'base_sha256':mc.sha256(baseline),'output_sha256':mc.sha256(out)};(D/'qa'/f'infant_jaw_r{suffix}.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2),flush=True);assert stats['components']==1 and stats['watertight'] and stats['is_volume'] and stats['non_two_face_edges']==0 and max(probes)<1e-4
