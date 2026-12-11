#!/usr/bin/env python3
"""Produce Micro Eyelet v4 directly from the original anatomical meshes."""
from __future__ import annotations
import argparse,csv,json,math,os
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import trimesh
from scipy.spatial import cKDTree
import mesh_common as mc
import generate_eyelet_v4 as eye
ROOT=Path(__file__).resolve().parent
LONG={'femur','tibia','fibula','clavicle'}


def intersection(a,b):
 m=trimesh.boolean.intersection([a,b],engine='manifold',check_volume=True)
 return m if isinstance(m,trimesh.Trimesh) and len(m.faces) else None

def source_path(row):
 # This legacy filename is the original, unchanged 13-month infant source.
 return ROOT/'input'/'originals'/('20_newborn_skull.stl' if row['id']=='20' else f"{row['id']}_{row['name']}.stl")

def connect_infant(mesh):
 parts=sorted(mesh.split(only_watertight=False),key=lambda p:abs(p.volume),reverse=True)
 if len(parts)!=2:return mesh,{'attempted':False,'reason':f'expected two shells, found {len(parts)}'}
 distance,index=cKDTree(parts[0].vertices).query(parts[1].vertices,k=1)
 j=int(np.argmin(distance)); p=parts[1].vertices[j];q=parts[0].vertices[int(index[j])]
 gap=float(distance[j]); midpoint=(p+q)/2
 # A minimal 1.1 mm-diameter ball bridges the 0.193 mm separation.
 bridge=trimesh.creation.icosphere(subdivisions=3,radius=0.55);bridge.apply_translation(midpoint)
 overlap0=intersection(parts[0],bridge);overlap1=intersection(parts[1],bridge)
 if overlap0 is None or overlap1 is None: return mesh,{'attempted':True,'success':False,'reason':'bridge has no volumetric overlap with both shells','gap_mm':gap}
 merged=trimesh.boolean.union([mesh,bridge],engine='manifold',check_volume=True)
 checks=mc.mesh_integrity(merged)
 added=float(merged.volume-mesh.volume)
 result={'attempted':True,'success':bool(checks['components']==1 and checks['watertight'] and checks['is_volume']),
  'original_components':2,'bridge_radius_mm':.55,'bridge_center_mm':midpoint.tolist(),
  'nearest_original_shell_gap_mm':gap,'overlap_shell_1_mm3':float(overlap0.volume),
  'overlap_shell_2_mm3':float(overlap1.volume),'net_added_volume_mm3':added,'result_components':checks['components'],
  'method':'local sphere bridging the nearest points of the two existing shells; no other anatomy remeshed'}
 return (merged if result['success'] else mesh),result

def thread_balance(mesh,center):
 cases=mc.estimated_mass_cases(mesh);scenarios=[]
 for case in cases:
  com=np.array(case['estimated_center_of_mass_mm'])
  for xoff in (-.10,0.,.10):
   for zoff in (-.4,0.,.4):
    point=np.array([center[0]+xoff,center[1]+math.sqrt(max(0,1-xoff*xoff)),center[2]+zoff])
    d=com-point;drop=-d[1]
    angle=math.degrees(math.atan2(float(np.linalg.norm(d[[0,2]])),drop)) if drop>0 else 180.
    pitch=math.degrees(math.atan2(abs(d[0]),drop)) if drop>0 else 180.
    scenarios.append({'infill':case['infill_fraction'],'contact_mm':point.tolist(),'center_of_mass_mm':com.tolist(),'display_rotation_3d_deg':angle,'long_axis_inclination_deg':pitch,'vertical_drop_mm':drop})
 nominal=next(s for s in scenarios if s['infill']==.2 and abs(s['contact_mm'][0]-center[0])<1e-6 and abs(s['contact_mm'][2]-center[2])<1e-6)
 p=np.array(nominal['contact_mm']);d=np.array(nominal['center_of_mass_mm'])-p
 transform=np.eye(4)
 # A free flexible thread permits a stable equilibrium with COM below contact,
 # including cases whose starting orientation was initially top-heavy.
 if np.linalg.norm(d)>1e-8:
  a=trimesh.geometry.align_vectors(d/np.linalg.norm(d),[0,-1,0]);rot=a[:3,:3]
  transform[:3,:3]=rot;transform[:3,3]=p-rot@p
 return {'model':'0.4–0.8 mm flexible thread, contact on top of inner bore; no rigid branch','thread_diameter_mm':[.4,.8],
  'contact_variations_x_mm':[-.1,0.,.1],'contact_variations_z_mm':[-.4,0.,.4],
  'infill_fractions':[.1,.2,.3],'mass_cases':cases,'nominal_contact_point_mm':nominal['contact_mm'],
  'nominal_center_of_mass_mm':nominal['center_of_mass_mm'],'nominal_initial_3d_rotation_deg':nominal['display_rotation_3d_deg'],
  'max_3d_rotation_deg':max(s['display_rotation_3d_deg'] for s in scenarios),
  'max_long_axis_inclination_deg':max(s['long_axis_inclination_deg'] for s in scenarios),
  'minimum_initial_vertical_drop_mm':min(s['vertical_drop_mm'] for s in scenarios),
  'scenarios':len(scenarios),'equilibrium_transform_4x4':transform.tolist(),
  'assumptions':'Single flexible-thread support at inner upper bore; ±0.1 mm lateral, ±0.4 mm through-hole contact; shell-equivalent + 10–30% infill; no friction, knot, supports, or material distortion modelled.'}

def process(row):
 name=row['name']; src=source_path(row); q=ROOT/'qa'/'v4_pieces'/f'{name}.json';q.parent.mkdir(parents=True,exist_ok=True)
 rec={'id':row['id'],'name':name,'display_name':'Infant cranium (13 months)' if row['id']=='20' else name,
      'created_utc':datetime.now(timezone.utc).isoformat(),'source_path':str(src.relative_to(ROOT)),
      'source_sha256':mc.sha256(src),'status':'REVIEW','warnings':[],'failures':[]}
 for folder in ('v4_final','v4_review'):
  (ROOT/'output'/folder/f'{name}_ornament.stl').unlink(missing_ok=True)
 try:
  original=mc.load_mesh(src);original_stats=mc.mesh_integrity(original); rec['source_mesh']=original_stats
  if not (original_stats['watertight'] and original_stats['is_volume'] and original_stats['winding_consistent']):raise ValueError('original source is not an oriented watertight volume')
  posed,pose=mc.display_pose(original,name);scale=float(row['target_max_mm'])/max(posed.extents);posed.apply_scale(scale);posed.apply_translation(-posed.center_mass)
  rec['pose']=pose;rec['scale_factor_uniform']=float(scale)
  rec['target_bone_max_dimension_mm']=float(row['target_max_mm'])
  rec['dimensions_mm']={'width_x_mm':float(posed.extents[0]),'height_y_mm':float(posed.extents[1]),'depth_z_mm':float(posed.extents[2]),'max_mm':float(max(posed.extents))}
  rec['bone_volume_mm3']=float(posed.volume)
  if row['id']=='20':posed,rec['infant_shell_connection']=connect_infant(posed)
  bone_stats=mc.mesh_integrity(posed);rec['bone_topology_before_eyelet']=bone_stats
  thick=mc.sampled_surface_thickness(posed,sample_count=1600,seed=1204+int(row['id']));rec['bone_sampled_local_thickness_mm']=thick
  if thick.get('minimum_mm') is not None and thick['minimum_mm']<.4:rec['warnings'].append('sampled anatomy below 0.4 mm may disappear with a 0.4 mm nozzle')
  if thick.get('p05_mm') is not None and thick['p05_mm']<.8:rec['warnings'].append('at least 5% of sampled chords below 0.8 mm; fine anatomy requires slicer inspection')
  sites=mc.candidate_sites(posed,name)
  if not sites:raise ValueError('no reachable superior surface')
  estimated=np.array(mc.estimated_mass_cases(posed)[1]['estimated_center_of_mass_mm'])
  def approx(s):
   dy=s['top_y_mm']+eye.CENTER_Y+eye.ID/2-estimated[1]
   if dy<=0:return 10000+abs(dy)
   dx=abs(s['x_mm']-estimated[0]); dz=max(0,abs(s['z_mm']-estimated[2])-.25)
   return math.degrees(math.atan2(dx if name in LONG else math.hypot(dx,dz),dy))
  ordered=sorted(sites,key=approx); candidates=[]
  for s in ordered[:12]+sites[:6]+sorted(sites,key=lambda a:a["top_y_mm"],reverse=True)[:15]:
   if s not in candidates:candidates.append(s)
  base=eye.make_eyelet()
  # Anatomical intrusion is tested against the full nominal 2 mm circle.
  hole=trimesh.creation.cylinder(radius=1.0,height=eye.DEPTH+2,sections=256);hole.apply_translation([0,eye.CENTER_Y,0])
  default_lifts={}
  lift=float(os.environ.get('EYELET_SURFACE_LIFT_MM',default_lifts.get(name,0)))
  attempts=[];options=[]
  for s in candidates:
   v=np.array([s['x_mm'],s['top_y_mm']+lift,s['z_mm']]); placed=base.copy();placed.apply_translation(v)
   probe=hole.copy();probe.apply_translation(v)
   try:
    overlap=intersection(posed,placed);vol=float(overlap.volume) if overlap is not None else 0.
    obstruction=intersection(posed,probe);blocked=float(obstruction.volume) if obstruction is not None else 0.
    local=min(s['vertical_chord_mm'],s['depth_z_chord_mm'])
    attempt={'surface_point_mm':v.tolist(),'eyelet_bone_overlap_mm3':vol,'hole_2mm_bone_obstruction_mm3':blocked,'surface_lift_mm':lift,
             'sampled_root_substrate_chord_mm':local,'estimated_pitch_deg':approx(s)}
    attempts.append(attempt)
    if vol>=.5 and blocked<1e-4 and local>0.0:
     # Check a 0.8 mm thread against a 20 mm long straight access corridor.
     access=trimesh.creation.cylinder(radius=.4,height=20.,sections=64)
     access.apply_translation(v+np.array([0,eye.CENTER_Y,0]))
     access_hit=intersection(posed,access)
     access_volume=float(access_hit.volume) if access_hit is not None else 0.
     attempt['thread_access_0_8mm_20mm_bone_obstruction_mm3']=access_volume
     if abs(access_volume)>=1e-4:continue
     # Upper bound on shift due to the small eyelet is resolved by final simulation.
     score=approx(s)+max(0.,2.-vol)*2+max(0.,1.5-local)*8
     options.append((score,s,v,placed,vol,blocked,local,overlap))
   except Exception as exc:attempts.append({'surface_point_mm':v.tolist(),'error':str(exc)})
  rec['attachment_attempts']=attempts
  if not options:raise ValueError('no candidate provided clear 1.99 mm bore and volumetric root overlap')
  options.sort(key=lambda x:x[0]); score,site,t,placed,overlapvol,blocked,local,overlap=options[0]
  final=trimesh.boolean.union([posed,placed],engine='manifold',check_volume=True)
  if not isinstance(final,trimesh.Trimesh) or not len(final.faces):raise ValueError('boolean union failed')
  stats=mc.mesh_integrity(final)
  finalprobe=trimesh.creation.cylinder(radius=.995,height=eye.DEPTH+2,sections=256);finalprobe.apply_translation(t+np.array([0,eye.CENTER_Y,0]));obs=intersection(final,finalprobe);finalblock=float(obs.volume) if obs is not None else 0.
  expected=float(posed.volume+placed.volume-overlapvol);delta=abs(float(final.volume)-expected)
  center=t+np.array([0,eye.CENTER_Y,0]);balance=thread_balance(final,center)
  initialok=balance['minimum_initial_vertical_drop_mm']>0
  valid=stats['watertight'] and stats['winding_consistent'] and stats['is_volume'] and stats['components']==1 and stats['non_two_face_edges']==0 and finalblock<1e-4 and delta<max(.1,expected*.0005) and max(final.extents)<160 and overlapvol>=.5
  if name in LONG and balance['max_long_axis_inclination_deg']>5:
   rec['warnings'].append('worst estimated long-axis inclination exceeds 5 degrees');valid=False
  if row['id']=='20' and rec.get('infant_shell_connection',{}).get('overlap_shell_1_mm3',0)<.05:
   rec['warnings'].append('infant bridge has very small intersection with the thin main skull shell; physical joining strength is uncertain');valid=False
  if not initialok:rec['warnings'].append('initial pose places centre of mass above contact for some scenarios; inspect equilibrium orientation');valid=False
  if local<1.5:rec['warnings'].append('sampled local attachment chord is under 1.5 mm; root strength requires review');valid=False
  if overlapvol<1.0:rec['warnings'].append('eyelet intersection is under 1 mm³; root strength requires review');valid=False
  if stats['components']!=1:rec['failures'].append(f"export contains {stats['components']} disconnected components");valid=False
  if finalblock>=1e-4:rec['failures'].append('1.99 mm bore test intersects final solid');valid=False
  if balance['max_3d_rotation_deg']>25 and name not in LONG:rec['warnings'].append('large predicted 3D rotation from source orientation; cosmetic orientation merits inspection')
  footprint=overlap.extents.tolist()
  rec['attachment']={'surface_point_mm':t.tolist(),'eyelet_center_mm':center.tolist(),'nominal_annulus_embedment_mm':eye.EMBED,'surface_lift_mm':lift,'centerline_embedment_mm':eye.EMBED-lift,
   'eyelet_bone_overlap_mm3':overlapvol,'nominal_2mm_bore_bone_intersection_mm3':blocked,'thread_access_check':'0.8 mm diameter, 20 mm long straight local corridor','overlap_bounds_mm':footprint,'root_width_mm':4.1,'root_depth_mm':eye.DEPTH,
   'sampled_local_root_substrate_chord_mm':local,'selected_site':site,'reinforcement':'rounded pad beneath bore; no exposed stem'}
  rec['eyelet']={'count':1,'outer_diameter_mm':eye.OD,'inner_diameter_mm':eye.ID,'radial_wall_mm':eye.RADIAL_WALL,
   'extrusion_depth_mm':eye.DEPTH,'nominal_ring_embedment_mm':eye.EMBED,'exposed_stem_mm':0,
   'bore_probe_diameter_mm':1.99,'bore_probe_intersection_mm3':finalblock}
  rec['boolean_union']={'original_bone_after_bridge_mm3':float(posed.volume),'eyelet_volume_mm3':float(placed.volume),
   'intersection_volume_mm3':overlapvol,'union_volume_mm3':float(final.volume),'expected_union_volume_mm3':expected,'volume_error_mm3':delta}
  rec['suspension']=balance;rec['fused_mesh']=stats
  rec['a1_mini_fit']={'build_volume_mm':[180,180,180],'safety_envelope_mm':[160,160,160],
    'full_ornament_bounds_mm':list(map(float,final.extents)),'within_practical_envelope':bool(max(final.extents)<160),
    'stock_nozzle_mm':.4,'requested_layer_height_mm':.12,'slicer_application_run':False,
    'print_orientation_suggestion':'Orient the eyelet plane parallel to the build plate if feasible; inspect anatomy supports and first-layer contact in slicer.'}
  outdir=ROOT/'output'/('v4_final' if valid else 'v4_review');outdir.mkdir(parents=True,exist_ok=True);out=outdir/f'{name}_ornament.stl';final.export(out)
  reread=mc.load_mesh(out);rr=mc.mesh_integrity(reread);rec['stl_reimport_validation']=rr
  if not (rr['watertight'] and rr['is_volume'] and rr['winding_consistent'] and rr['components']==1 and rr['non_two_face_edges']==0):
   valid=False;rec['warnings'].append('reimported STL did not meet single-volume geometry criterion')
   if outdir.name=='v4_final':
    target=ROOT/'output'/'v4_review'/out.name;target.parent.mkdir(parents=True,exist_ok=True);out.replace(target);out=target
  rec['status']='PASS' if valid else 'REVIEW'
  rec['export']={'path':str(out.relative_to(ROOT)),'sha256':mc.sha256(out),'bytes':out.stat().st_size}
  rec['_mesh']=final;rec['_eyelet']=placed;rec['_bone']=posed
  print(name,rec['status'],'overlap',round(overlapvol,3),'hole',round(finalblock,6),'tilt',round(balance['max_long_axis_inclination_deg'],2),'components',stats['components'],flush=True)
 except Exception as exc:
  rec['failures'].append(f'{type(exc).__name__}: {exc}');print(name,'ERROR',rec['failures'][-1],flush=True)
 q.write_text(json.dumps({k:v for k,v in rec.items() if not k.startswith('_')},indent=2))
 return rec

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--only',action='append',default=[]);args=parser.parse_args()
 rows=list(csv.DictReader((ROOT/'collection.csv').open())); wanted={x.lower() for x in args.only}
 if wanted:rows=[r for r in rows if r['name'].lower() in wanted]
 if wanted and {r['name'].lower() for r in rows}!=wanted:parser.error('unknown ornament')
 eye.main(); records=[]
 for row in rows:
  rec=process(row);records.append(rec)
  if '_mesh' not in rec:continue
  mesh=rec['_mesh']; hanging=mesh.copy();hanging.apply_transform(np.array(rec['suspension']['equilibrium_transform_4x4']))
  for kind in ('front','side','perspective','hanging'):
   mc.render_mesh(hanging if kind=='hanging' else mesh,rec,ROOT/'renders'/'v4'/f"{rec['name']}_{kind}.png",kind)
 print('Processed',len(records),'PASS',sum(r['status']=='PASS' for r in records),'REVIEW',sum(r['status']!='PASS' for r in records),flush=True)
 return 0 if all('_mesh' in r for r in records) else 1
if __name__=='__main__':raise SystemExit(main())
