#!/usr/bin/env python3
"""Replace only v4 eyelets at recorded positions; do not optimize anatomy."""
from __future__ import annotations
import argparse,csv,json,math,copy
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import trimesh
import mesh_common as mc
import generate_eyelet_v41 as eye
from thread_balance import intersection,thread_balance
R=Path(__file__).resolve().parent
LONG={'femur','clavicle','tibia','fibula'}

def bone_from_v4(record):
 src=R/'sources'/'originals'/f"{record['id']}_{record['name']}.stl"
 if not src.exists():src=R/record['source_path']
 if not src.exists():raise FileNotFoundError(f'Original source missing: {src}')
 if mc.sha256(src)!=record['source_sha256']:raise ValueError('source hash differs from saved v4 source')
 bone=mc.load_mesh(src)
 transform=np.eye(4);transform[:3,:3]=np.asarray(record['pose']['rotation_matrix'])
 bone.apply_transform(transform);bone.apply_translation(-bone.center_mass)
 bone.apply_scale(record['scale_factor_uniform']);bone.apply_translation(-bone.center_mass)
 d=record['dimensions_mm']
 if not np.allclose(bone.extents,[d['width_x_mm'],d['height_y_mm'],d['depth_z_mm']],atol=1e-5):raise ValueError('stored transform does not reproduce original bone extents')
 if abs(float(bone.volume)-record['bone_volume_mm3'])>max(.01,abs(record['bone_volume_mm3'])*1e-6):raise ValueError('transformed original bone volume differs from v4')
 bridge=record.get('infant_shell_connection')
 if bridge and bridge.get('success'):
  ball=trimesh.creation.icosphere(subdivisions=3,radius=bridge['bridge_radius_mm']);ball.apply_translation(bridge['bridge_center_mm'])
  bone=trimesh.boolean.union([bone,ball],engine='manifold',check_volume=True)
  if not isinstance(bone,trimesh.Trimesh) or not bone.is_volume:raise ValueError('cannot reproduce saved infant bridge')
 expected=record['boolean_union']['original_bone_after_bridge_mm3']
 if abs(float(bone.volume)-expected)>max(.02,abs(expected)*1e-6):raise ValueError('prepared bone differs from previously saved v4 bone volume')
 return bone

def run_one(row,shape):
 name=row['name'];old_path=R/'revisions'/'2026-12-04-v4-micro-eyelet'/'qa'/f'{name}.json';old=json.loads(old_path.read_text())
 outqa=R/'qa'/'v41_pieces'/f'{name}.json';outqa.parent.mkdir(parents=True,exist_ok=True)
 rec=copy.deepcopy(old);rec['revision']='v4.1';rec['created_utc']=datetime.now(timezone.utc).isoformat();rec['baseline_v4_stl_sha256']=old['export']['sha256']
 for folder in ('v41_final','v41_review'):(R/'output'/folder/f'{name}_ornament.stl').unlink(missing_ok=True)
 try:
  bone=bone_from_v4(old);base=np.array(old['attachment']['surface_point_mm']);center=base+np.array([0,eye.CENTER_Y,0])
  m=shape.copy();m.apply_translation(base);touch=intersection(bone,m)
  overlap=float(touch.volume) if touch is not None else 0.
  if overlap<.5:raise ValueError(f'insufficient volumetric eyelet overlap: {overlap:.5f} mm3')
  joined=trimesh.boolean.union([bone,m],engine='manifold',check_volume=True)
  if not isinstance(joined,trimesh.Trimesh) or not len(joined.faces):raise ValueError('Manifold union failed')
  stats=mc.mesh_integrity(joined)
  probe=trimesh.creation.cylinder(radius=.995,height=eye.DEPTH+2,sections=256);probe.apply_translation(center)
  obstruction=intersection(joined,probe);blocked=float(obstruction.volume) if obstruction is not None else 0.
  accessprobe=trimesh.creation.cylinder(radius=.4,height=20.,sections=64);accessprobe.apply_translation(center)
  access=intersection(joined,accessprobe);accessvol=float(access.volume) if access is not None else 0.
  expected=float(bone.volume+m.volume-overlap);err=abs(float(joined.volume)-expected)
  balance=thread_balance(joined,center)
  # The geometry is fixed at the original transform; only affected metrics are recalculated.
  structural=[]
  if not(stats['watertight'] and stats['winding_consistent'] and stats['is_volume'] and stats['components']==1 and stats['non_two_face_edges']==0):structural.append('mesh is not a single watertight oriented volume')
  if abs(blocked)>=1e-4:structural.append('1.99 mm bore probe obstructed')
  if abs(accessvol)>=1e-4:structural.append('0.8 mm local thread access corridor obstructed')
  if err>max(.1,expected*.0005):structural.append('boolean union volume mismatch')
  if max(joined.extents)>160:structural.append('A1 mini practical envelope exceeded')
  local=old['attachment']['sampled_local_root_substrate_chord_mm']
  if local<1.5:structural.append('local substrate chord under 1.5 mm; root strength requires review')
  if overlap<1:structural.append('root overlap under 1 mm³; strength requires review')
  bridge=old.get('infant_shell_connection',{})
  if bridge and bridge.get('overlap_shell_1_mm3',0)<.05:structural.append('infant bridge has very small main-shell overlap; strength requires review')
  if name in LONG and balance['max_long_axis_inclination_deg']>5:structural.append('worst long-axis inclination exceeds 5 degrees')
  if balance['minimum_initial_vertical_drop_mm']<=0:structural.append('contact position is not above centre of mass in all scenarios')
  status='REVIEW' if structural else 'PASS'
  outdir=R/'output'/('v41_review' if structural else 'v41_final');outdir.mkdir(parents=True,exist_ok=True);out=outdir/f'{name}_ornament.stl';joined.export(out)
  reread=mc.load_mesh(out);rr=mc.mesh_integrity(reread)
  rehole=intersection(reread,probe);reholevol=float(rehole.volume) if rehole is not None else 0.
  reaccess=intersection(reread,accessprobe);reaccessvol=float(reaccess.volume) if reaccess is not None else 0.
  if not(rr['watertight'] and rr['is_volume'] and rr['components']==1 and rr['winding_consistent'] and rr['non_two_face_edges']==0) or abs(reholevol)>=1e-4 or abs(reaccessvol)>=1e-4:
   raise ValueError('reimport failed mesh or thread/bore checks')
  rec['status']=status;rec['failures']=structural
  rec['warnings']=[w for w in old['warnings'] if 'bridge has very small' not in w and 'root strength' not in w and 'large predicted 3D rotation' not in w]
  if name not in LONG and balance['max_3d_rotation_deg']>25:rec['warnings'].append('large predicted 3D rotation from source orientation; cosmetic orientation merits inspection')
  rec['attachment'].update({'eyelet_center_mm':center.tolist(),'eyelet_bone_overlap_mm3':overlap,'overlap_bounds_mm':touch.extents.tolist(),
   'surface_point_mm':base.tolist(),'reused_v4_transform':True,'nominal_2mm_bore_bone_intersection_mm3':old['attachment']['nominal_2mm_bore_bone_intersection_mm3']})
  rec['eyelet']={'count':1,'outer_diameter_mm':eye.OD,'inner_diameter_mm':eye.ID,'radial_wall_mm':eye.RADIAL_WALL,
   'extrusion_depth_mm':eye.DEPTH,'front_rear_fillet_radius_mm':eye.FILLET,'nominal_face_opening_mm':eye.ID+2*eye.FILLET,
   'nominal_radial_land_at_face_mm':eye.RADIAL_WALL-2*eye.FILLET,
   'nominal_ring_embedment_mm':eye.EMBED,'exposed_stem_mm':0,'bore_probe_diameter_mm':1.99,'bore_probe_intersection_mm3':reholevol,
   'thread_access_probe_diameter_mm':.8,'thread_access_probe_length_mm':20,'thread_access_probe_intersection_mm3':reaccessvol}
  rec['boolean_union']={'original_bone_after_bridge_mm3':float(bone.volume),'eyelet_volume_mm3':float(m.volume),
   'intersection_volume_mm3':overlap,'union_volume_mm3':float(joined.volume),'expected_union_volume_mm3':expected,'volume_error_mm3':err}
  rec['suspension']=balance;rec['fused_mesh']=stats;rec['stl_reimport_validation']=rr
  rec['a1_mini_fit']['full_ornament_bounds_mm']=list(map(float,joined.extents));rec['a1_mini_fit']['slicer_application_run']=False
  rec['export']={'path':str(out.relative_to(R)),'sha256':mc.sha256(out),'bytes':out.stat().st_size}
  rec['refinement']={'method':'replace eyelet only at saved v4 transform; source bone reconstructed from its recorded pose and uniform scale; no placement search',
   'previous_eyelet_depth_mm':2.4,'current_eyelet_depth_mm':2.0,'fillet_radius_mm':.35,
   'bone_volume_matches_v4':True,'prepared_bone_volume_mm3':float(bone.volume),'v4_bone_volume_mm3':old['boolean_union']['original_bone_after_bridge_mm3'],
   'surface_point_unchanged':bool(np.allclose(base,old['attachment']['surface_point_mm'],atol=1e-9)),
   'previous_overlap_mm3':old['attachment']['eyelet_bone_overlap_mm3'],
   'previous_long_axis_inclination_deg':old['suspension']['max_long_axis_inclination_deg']}
  outqa.write_text(json.dumps(rec,indent=2))
  print(name,status,'overlap',round(overlap,3),'bore',round(reholevol,6),'thread',round(reaccessvol,6),'tilt',round(balance['max_long_axis_inclination_deg'],2),flush=True)
  return rec
 except Exception as exc:
  rec['status']='ERROR';rec['failures']=[f'{type(exc).__name__}: {exc}'];rec.pop('export',None);outqa.write_text(json.dumps(rec,indent=2));print(name,'ERROR',rec['failures'][-1],flush=True);return rec

def main():
 p=argparse.ArgumentParser();p.add_argument('--only',action='append',default=[]);a=p.parse_args();rows=list(csv.DictReader((R/'collection.csv').open()));wanted=set(a.only)
 if wanted:rows=[row for row in rows if row['name'] in wanted]
 if wanted and {r['name'] for r in rows}!=wanted:p.error('unknown ornament')
 eye.main();shape=eye.make_eyelet();result=[run_one(row,shape) for row in rows]
 print('Refined',len(result),'PASS',sum(x['status']=='PASS' for x in result),'REVIEW',sum(x['status']=='REVIEW' for x in result),'ERROR',sum(x['status']=='ERROR' for x in result),flush=True)
 return int(any(x['status']=='ERROR' for x in result))
if __name__=='__main__':raise SystemExit(main())
