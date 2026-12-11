#!/usr/bin/env python3
"""Add small local eyelet backing and shell bridge to the v4.1 infant STL."""
from __future__ import annotations
import copy,json
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import trimesh
import mesh_common as mc
import generate_eyelet_v41 as eye
from refine_eyelet_v41 import bone_from_v4
from thread_balance import intersection,thread_balance
R=Path(__file__).resolve().parent
NAME='infant_cranium_13_months'

def vol(m):return float(m.volume) if m is not None and len(m.faces) else 0.

def main():
 old=json.loads((R/'revisions'/'2026-12-05-v41-micro-eyelet'/'qa'/f'{NAME}.json').read_text())
 previous=R/'assets'/'ornaments'/f'{NAME}_ornament.stl'
 # The old STL is also archived; use the archive as the stable baseline.
 archived=R/'revisions'/'2026-12-05-v41-micro-eyelet'/'ornaments'/f'{NAME}_ornament.stl'
 if archived.exists(): previous=archived
 if mc.sha256(previous)!=old['export']['sha256']:raise ValueError('v4.1 baseline hash does not match QA')
 oldmesh=mc.load_mesh(previous);bone=bone_from_v4(old)
 source_path=R/'sources'/'originals'/f"{old['id']}_{NAME}.stl"
 if not source_path.exists():source_path=R/old['source_path']
 source=mc.load_mesh(source_path);t=np.eye(4);t[:3,:3]=np.asarray(old['pose']['rotation_matrix']);source.apply_transform(t);source.apply_translation(-source.center_mass);source.apply_scale(old['scale_factor_uniform']);source.apply_translation(-source.center_mass)
 parts=sorted(source.split(),key=lambda m:abs(m.volume),reverse=True)
 if len(parts)!=2:raise ValueError('Expected the two original source shells')
 pos=np.asarray(old['attachment']['surface_point_mm']);normalpoint,distance,face=trimesh.proximity.closest_point(bone,np.array([pos]));normal=bone.face_normals[face[0]].astype(float);normal/=np.linalg.norm(normal)
 if distance[0]>.05 or normal[1]<.5:raise ValueError('Cannot find the intended outward crown surface')
 # A flattened ellipsoid is mostly inside the original scalp. It reinforces
 # about a 4.8 by 4.4 mm region beneath the existing eyelet, with no neck.
 pad=trimesh.creation.icosphere(subdivisions=3,radius=1.0);pad.apply_scale([2.4,2.2,.9]);pad.apply_transform(trimesh.geometry.align_vectors([0,0,1],normal));pad.apply_translation(pos-.6*normal)
 # Replace neither source shell nor the old bridge; increase the local joint
 # using a 3.2 mm diameter sphere at the existing nearest-point bridge.
 bridge=trimesh.creation.icosphere(subdivisions=3,radius=1.6);bridge.apply_translation(old['infant_shell_connection']['bridge_center_mm'])
 pad_bone_overlap=vol(intersection(bone,pad));bridge_overlap=[vol(intersection(part,bridge)) for part in parts]
 if pad_bone_overlap<1.0 or min(bridge_overlap)<.05:raise ValueError('reinforcement does not meaningfully overlap all intended solids')
 reinforcedbone=trimesh.boolean.union([bone,pad,bridge],engine='manifold',check_volume=True)
 if not isinstance(reinforcedbone,trimesh.Trimesh):raise ValueError('reinforced bone union failed')
 before=mc.root_site_measurements(bone,pos[0],pos[2]);after=mc.root_site_measurements(reinforcedbone,pos[0],pos[2])
 # Union the additions onto the existing fused STL, preserving its eyelet and
 # every existing bone facet wherever Manifold leaves the surface untouched.
 first_overlap=vol(intersection(oldmesh,pad))
 first=trimesh.boolean.union([oldmesh,pad],engine='manifold',check_volume=True)
 second_overlap=vol(intersection(first,bridge))
 final=trimesh.boolean.union([first,bridge],engine='manifold',check_volume=True)
 expected_final=float(oldmesh.volume+pad.volume-first_overlap+bridge.volume-second_overlap)
 volume_error=abs(float(final.volume)-expected_final)
 if volume_error>max(.1,abs(expected_final)*.0005):raise ValueError('reinforcement union volume mismatch')
 stats=mc.mesh_integrity(final)
 if not(stats['watertight'] and stats['winding_consistent'] and stats['is_volume'] and stats['components']==1 and stats['non_two_face_edges']==0):raise ValueError('union is not one watertight volume')
 removed=trimesh.boolean.difference([oldmesh,final],engine='manifold',check_volume=True);removed_volume=vol(removed)
 if abs(removed_volume)>.002:raise ValueError(f'previous material was unexpectedly removed: {removed_volume} mm3')
 center=np.array(old['attachment']['eyelet_center_mm']);tests=[]
 for radius,length in ((.995,4.),(.4,20.)):
  probe=trimesh.creation.cylinder(radius=radius,height=length,sections=256);probe.apply_translation(center)
  tests.append(vol(intersection(final,probe)))
 if any(abs(x)>=1e-4 for x in tests):raise ValueError(f'bore or thread corridor obstructed: {tests}')
 nominal_probe=trimesh.creation.cylinder(radius=1.,height=4.4,sections=512);nominal_probe.apply_translation(center)
 added_bore_obstructions=[vol(intersection(nominal_probe,shape)) for shape in (pad,bridge)]
 if any(abs(x)>=1e-4 for x in added_bore_obstructions):raise ValueError(f'added reinforcement obstructs nominal 2 mm bore: {added_bore_obstructions}')
 eyemesh=eye.make_eyelet();eyemesh.apply_translation(pos)
 old_root=vol(intersection(bone,eyemesh));new_root=vol(intersection(reinforcedbone,eyemesh))
 if after['vertical_chord_mm']<1.5 or new_root<old_root:raise ValueError('backing did not improve the sampled root connection')
 balance=thread_balance(final,center)
 out=R/'output'/'infant_reinforced'/f'{NAME}_ornament.stl';out.parent.mkdir(parents=True,exist_ok=True);final.export(out)
 reload=mc.load_mesh(out);check=mc.mesh_integrity(reload)
 if not(check['watertight'] and check['is_volume'] and check['winding_consistent'] and check['components']==1 and check['non_two_face_edges']==0):raise ValueError('exported STL failed reimport')
 reimport_tests=[]
 for radius,length in ((.995,4.),(.4,20.)):
  probe=trimesh.creation.cylinder(radius=radius,height=length,sections=256);probe.apply_translation(center)
  reimport_tests.append(vol(intersection(reload,probe)))
 if any(abs(x)>=1e-4 for x in reimport_tests):raise ValueError(f'reimported STL obstructs bore or thread: {reimport_tests}')
 samples=[]
 for dx in (-.5,0.,.5):
  for dz in (-.5,0.,.5):
   b=mc.root_site_measurements(bone,pos[0]+dx,pos[2]+dz)
   a=mc.root_site_measurements(reinforcedbone,pos[0]+dx,pos[2]+dz)
   samples.append({'dx_mm':dx,'dz_mm':dz,'before_mm':b['vertical_chord_mm'] if b else None,'after_mm':a['vertical_chord_mm'] if a else None})
 # Keep REVIEW because most source skull features have not been thickened and
 # actual FDM bonding and the small bridge remain untested.
 rec=copy.deepcopy(old);rec['revision']='v4.1 infant local reinforcement';rec['created_utc']=datetime.now(timezone.utc).isoformat();rec['status']='REVIEW'
 rec['failures']=['Infant skull still has broad areas thinner than 0.4 mm; source geometry may not survive the stock nozzle','Physical bridge, eyelet and thin-shell strength remain untested']
 rec['warnings']=['Sampled anatomy below 0.4 mm may disappear with a 0.4 mm nozzle','The local backing improves only the eyelet region, not all thin anatomical features']
 rec['infant_reinforcement']={'method':'two additive local unions to the prior v4.1 fused STL; existing bone and eyelet are preserved',
  'baseline_stl_sha256':mc.sha256(previous),'eyelet_position_unchanged_mm':pos.tolist(),
  'outward_normal_at_eyelet':normal.tolist(),'eyelet_backing':{'shape':'ellipsoid mostly inside skull','radii_mm':[2.4,2.2,.9],
   'center_offset_inward_mm':.6,'bone_overlap_mm3':pad_bone_overlap,'sampled_vertical_chord_before_mm':before['vertical_chord_mm'],
   'sampled_vertical_chord_after_mm':after['vertical_chord_mm'],'sampled_chord_method':'one contiguous vertical ray at the eyelet surface point; not a global thickness minimum',
   'eyelet_bone_overlap_before_mm3':old_root,'eyelet_bone_overlap_after_mm3':new_root, 'local_chord_samples':samples},
  'shell_bridge':{'shape':'sphere over the existing bridge','radius_mm':1.6,'diameter_mm':3.2,
   'source_shell_overlap_mm3':bridge_overlap,'previous_sphere_radius_mm':.55,
   'previous_main_shell_overlap_mm3':old['infant_shell_connection']['overlap_shell_1_mm3']},
  'incremental_final_volume_mm3':float(final.volume-oldmesh.volume),'previous_material_removed_mm3':removed_volume, 'union_volume_error_mm3':volume_error,
  'bore_probe_1_99mm_intersection_mm3':tests[0],'thread_access_0_8mm_intersection_mm3':tests[1], 'reimported_bore_obstruction_mm3':reimport_tests[0],'reimported_thread_access_obstruction_mm3':reimport_tests[1],
  'added_pad_and_bridge_nominal_2mm_bore_obstruction_mm3':added_bore_obstructions,
  'note':'Local geometric improvement only; support and bridge strength require slicer and physical testing.'}
 rec['attachment']['sampled_local_root_substrate_chord_mm']=min(after['vertical_chord_mm'],after['depth_z_chord_mm']);rec['attachment']['eyelet_bone_overlap_mm3']=new_root
 rec['baseline_boolean_union']=rec['boolean_union']
 rec['boolean_union']={'method':'sequential union of prior fused STL, local pad and bridge','baseline_volume_mm3':float(oldmesh.volume),
  'pad_volume_mm3':float(pad.volume),'pad_baseline_intersection_mm3':first_overlap,
  'bridge_volume_mm3':float(bridge.volume),'bridge_intersection_after_pad_mm3':second_overlap,
  'union_volume_mm3':float(final.volume),'expected_union_volume_mm3':expected_final,'volume_error_mm3':volume_error}
 rec['eyelet']['bore_probe_intersection_mm3']=reimport_tests[0];rec['eyelet']['thread_access_probe_intersection_mm3']=reimport_tests[1]
 rec['suspension']=balance;rec['fused_mesh']=stats;rec['stl_reimport_validation']=check
 rec['a1_mini_fit']['full_ornament_bounds_mm']=final.extents.tolist();rec['a1_mini_fit']['within_practical_envelope']=bool(max(final.extents)<160)
 rec['export']={'path':str(out.relative_to(R)),'sha256':mc.sha256(out),'bytes':out.stat().st_size}
 q=R/'qa'/'infant_reinforced.json';q.write_text(json.dumps(rec,indent=2))
 print(json.dumps(rec['infant_reinforcement'],indent=2));print('STL',out,'status',rec['status'],'bounds',final.extents.tolist(),'tilt3d',balance['max_3d_rotation_deg'])
if __name__=='__main__':main()
