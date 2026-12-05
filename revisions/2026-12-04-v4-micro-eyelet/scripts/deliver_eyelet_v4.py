#!/usr/bin/env python3
"""Validate and assemble the Micro Eyelet v4 collection outside the git tree."""
from __future__ import annotations
import csv,json,shutil,zipfile
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import trimesh
import mesh_common as mc
import generate_eyelet_v4 as eye
R=Path(__file__).resolve().parent
D=R.parent/'osteological-ornaments-v4-micro-eyelet'
rows=list(csv.DictReader((R/'collection.csv').open()));records=[]
for row in rows:
 rec=json.loads((R/'qa'/'v4_pieces'/f"{row['name']}.json").read_text())
 if not rec.get('export'):raise SystemExit('Missing export for '+row['name'])
 p=R/rec['export']['path'];mesh=mc.load_mesh(p)
 if mc.sha256(p)!=rec['export']['sha256']:raise SystemExit('STL hash mismatch: '+row['name'])
 checks=mc.mesh_integrity(mesh)
 if not (checks['finite_vertices'] and checks['watertight'] and checks['winding_consistent'] and checks['is_volume'] and checks['components']==1 and checks['non_two_face_edges']==0):raise SystemExit('Reimport integrity failed '+row['name'])
 if max(mesh.extents)>160:raise SystemExit('Build envelope exceeded '+row['name'])
 # Repeat the through-hole test on the actual binary STL, including the bone.
 probe=trimesh.creation.cylinder(radius=.995,height=eye.DEPTH+2,sections=256)
 probe.apply_translation(rec['attachment']['eyelet_center_mm'])
 overlap=trimesh.boolean.intersection([mesh,probe],engine='manifold',check_volume=True)
 obstruction=float(overlap.volume) if overlap is not None and len(overlap.faces) else 0.
 if abs(obstruction)>1e-4:raise SystemExit(f"Bore obstructed after reimport: {row['name']} {obstruction}")
 thread_probe=trimesh.creation.cylinder(radius=.4,height=20.,sections=64)
 thread_probe.apply_translation(rec['attachment']['eyelet_center_mm'])
 hit=trimesh.boolean.intersection([mesh,thread_probe],engine='manifold',check_volume=True)
 access=float(hit.volume) if hit is not None and len(hit.faces) else 0.
 if abs(access)>1e-4:raise SystemExit(f"Thread access obstructed after reimport: {row['name']} {access}")
 rec['delivery_revalidation']={'sha256_matches':True,'mesh':checks,'bore_probe_diameter_mm':1.99,'bore_obstruction_volume_mm3':obstruction,
   'thread_access_probe_diameter_mm':.8,'thread_access_probe_length_mm':20.,'thread_access_obstruction_mm3':access}
 records.append(rec);print('Revalidated',row['name'],flush=True)
if len(records)!=20:raise SystemExit('Expected 20 ornaments')
for name in ('STL','Eyelet_Coupon','Catalogue','Renders','Attachment_Closeups','Validation','Femur_Comparison'): (D/name).mkdir(parents=True,exist_ok=True)
for r in records:
 shutil.copy2(R/r['export']['path'],D/'STL'/f"{r['name']}_ornament.stl")
 for view in ('front','side','perspective','hanging','hanging_front'):
  p=R/'renders'/'v4'/f"{r['name']}_{view}.png"
  if not p.exists():raise SystemExit('Missing individual render '+str(p))
  shutil.copy2(p,D/'Renders'/p.name)
 p=R/'renders'/'v4_closeups'/f"{r['name']}_attachment.png"
 if not p.exists():raise SystemExit('Missing root closeup '+str(p))
 shutil.copy2(p,D/'Attachment_Closeups'/p.name)
print('Rendering same-scale catalogues',flush=True)
mc.render_catalogue(records,D/'Catalogue')
shutil.copy2(R/'renders'/'v4'/'catalogue_hanging_front.png',D/'Catalogue'/'catalogue_hanging_front.png')
for name in ('micro_eyelet_5mm_coupon.stl','canonical_validation.json'):
 shutil.copy2(R/'output'/'v4_eyelet'/name,D/'Eyelet_Coupon'/name)
shutil.copy2(R/'renders'/'v4'/'femur_v3_vs_v4.png',D/'Femur_Comparison'/'femur_v3_vs_v4.png')
shutil.copy2(R/'ATTRIBUTION.md',D/'ATTRIBUTION.md')
now=datetime.now(timezone.utc).isoformat();summary={'generated_utc':now,'revision':'v4 Micro Eyelet','records':records}
(D/'Validation'/'validation.json').write_text(json.dumps(summary,indent=2))
flat=[]
for r in records:
 d=r['dimensions_mm'];t=r['bone_sampled_local_thickness_mm'];a=r['attachment'];e=r['eyelet'];s=r['suspension'];f=r['fused_mesh']
 mass=next(c['estimated_mass_g_at_PLA_1.24_g_cm3'] for c in s['mass_cases'] if c['infill_fraction']==.2)
 flat.append({'id':r['id'],'name':r['display_name'],'status':r['status'],'source_sha256':r['source_sha256'],'bone_width_mm':d['width_x_mm'],
  'bone_height_mm':d['height_y_mm'],'bone_depth_mm':d['depth_z_mm'],'bone_volume_mm3':r['bone_volume_mm3'],
  'sampled_minimum_anatomy_chord_mm':t.get('minimum_mm'),'sampled_p05_anatomy_chord_mm':t.get('p05_mm'),
  'sampled_root_substrate_chord_mm':a['sampled_local_root_substrate_chord_mm'],'overlap_mm3':a['eyelet_bone_overlap_mm3'],
  'nominal_2mm_bone_bore_obstruction_mm3':a['nominal_2mm_bore_bone_intersection_mm3'],
  'stl_1_99mm_bore_obstruction_mm3':r['delivery_revalidation']['bore_obstruction_volume_mm3'],
  'thread_0_8mm_access_20mm_obstruction_mm3':r['delivery_revalidation']['thread_access_obstruction_mm3'],
  'estimated_20pct_infill_mass_g':mass,'estimated_worst_long_axis_inclination_deg':s['max_long_axis_inclination_deg'],
  'estimated_worst_3d_rotation_deg':s['max_3d_rotation_deg'],'contact_mm':json.dumps(s['nominal_contact_point_mm']),
  'estimated_com_mm':json.dumps(s['nominal_center_of_mass_mm']),'mesh_components':f['components'],'watertight':f['watertight'],
  'bounds_with_eyelet_mm':json.dumps(r['a1_mini_fit']['full_ornament_bounds_mm']),'union_volume_error_mm3':r['boolean_union']['volume_error_mm3'],
  'stl_sha256':r['export']['sha256'],'warnings':'; '.join(r['warnings']),'failures':'; '.join(r['failures'])})
with (D/'Validation'/'validation.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=flat[0].keys(),lineterminator='\n');w.writeheader();w.writerows(flat)
review=[r for r in records if r['status']!='PASS']; cosmetic=[r for r in records if any('cosmetic' in w for w in r['warnings'])]
report=['# Micro Eyelet v4 — validation report','',f'Generated UTC: {now}','',
 f"20 STL ornaments: {20-len(review)} pass the stated digital screen; {len(review)} requires structural review. All 20 are provided for inspection.",
 '', '## Eyelet and reconstruction','',
 'Each result was built from its original, unmodified anatomical source mesh. Exactly one v4 eyelet was unioned directly to each bone. The old open hooks are not inputs to these STLs. Nominal eyelet OD 5.0 mm, ID 2.0 mm, wall 1.5 mm, depth 2.4 mm, ring embedment 0.7 mm, rounded foot width 4.1 mm, no exposed stem. The nominal 2 mm bore was checked for bone intrusion; a 1.99 mm cylinder was checked against the final reimported STL. A 0.8 mm-diameter, 20 mm-long straight local thread-access corridor was also checked in the reimported STL. Polygonal approximation and printer tolerances can reduce the physical hole.',
 '', '## Structural review','']
if review:
 for r in review:report.append(f"- **{r['display_name']}**: "+'; '.join(r['warnings']+r['failures']))
else:report.append('- None in this digital screen.')
report+=['','The infant cranium is a 13-month specimen. Its source had two shells separated by approximately 0.193 mm after scaling. A 0.55 mm radius sphere was united at their nearest points (about 0.643 mm³ net added volume), producing one watertight component. The bridge overlaps the thin main skull shell by only about 0.0026 mm³; this and the local attachment thickness make its physical strength uncertain.','', '## Presentation review','']
for r in cosmetic:report.append(f"- **{r['display_name']}**: predicted free-thread rotation up to {r['suspension']['max_3d_rotation_deg']:.1f}° from the source display pose; inspect the hanging render for recognizability. This is a cosmetic/orientation issue, distinct from root strength.")
report+=['', '## Dimensions, mass, balance and mesh results','',
 '`Validation/validation.csv` lists bone width, height, depth and volume; sampled minimum and 5th-percentile anatomy chord; local attachment substrate chord; actual eyelet intersection; bore checks; estimated mass at 20% infill; support point, centre of mass, inclination and 3D rotation; mesh checks and complete model bounds. Detailed transforms, attempts, all 10/20/30% infill estimates and bridge metrics are in `Validation/validation.json`. Thickness is sampled and is not an exhaustive minimum.',
 '', 'Thread balance uses the upper inner bore contact, 0.4–0.8 mm flexible thread, contact offsets of ±0.1 mm in the eyelet plane and ±0.4 mm along its depth, and a shell-equivalent model with 10–30% infill. It assumes frictionless free rotation, without knot or support effects. Long-axis inclination and 3D roll are reported separately.',
 '', '## Bambu Lab A1 mini','',
 'All complete pieces fit the conservative 160 mm envelope inside the 180 × 180 × 180 mm build volume. The 1.5 mm eyelet wall corresponds to 3.75 times the stock 0.4 mm nozzle diameter, and 2.4 mm depth corresponds to 20 nominal 0.12 mm layers when that depth is placed along the printer Z axis. Starting orientation: eyelet plane parallel to the build plate if feasible, then use supports or a stable supported orientation for the anatomy as required. Check the actual first-layer contact and support placement in the slicer.',
 '', 'No compatible slicer was available; no Bambu Studio toolpaths, physical print, hole fit, attachment strength or hanging test were performed. Some anatomical features are thinner than 0.4 mm and may not survive the stock nozzle.',
 '', '## Sources','', 'See `ATTRIBUTION.md` for source-specific Creative Commons terms, credits and modifications. Prior versions are preserved in the repository under `revisions/`.','']
(D/'VALIDATION_REPORT.md').write_text('\n'.join(report))
(D/'README.txt').write_text('Micro Eyelet v4: 20 individual STLs, one coupon, 5 catalogue views, 100 individual views, 20 attachment closeups, a femur comparison and validation. REVIEW is an explicit structural concern. Open individual STLs in Bambu Studio and inspect supports, 0.12 mm layers and toolpaths before printing. No slicer or physical test was performed.\n')
archive=D/'Micro_Eyelet_v4_Osteological_Ornaments.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(D.rglob('*')):
  if p.is_file() and p!=archive:z.write(p,p.relative_to(D).as_posix())
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert len([n for n in z.namelist() if n.startswith('STL/') and n.endswith('.stl')])==20
 assert len([n for n in z.namelist() if n.startswith('Eyelet_Coupon/') and n.endswith('.stl')])==1
 assert len([n for n in z.namelist() if n.startswith('Attachment_Closeups/') and n.endswith('.png')])==20
print(f'ZIP {archive} ({archive.stat().st_size} bytes): PASS={20-len(review)} REVIEW={len(review)}',flush=True)
