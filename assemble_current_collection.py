#!/usr/bin/env python3
"""Package tracked v4.1 ornaments with the improved infant cranium."""
from __future__ import annotations
import csv,hashlib,json,shutil,tempfile,zipfile
from datetime import datetime,timezone
from pathlib import Path
import mesh_common as mc
from current_collection import records,BASE,INFANT,R

DEST=R/'deliverables'/'Christmas_Ornaments_Infant_Reinforced.zip'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
 rows=records()
 for r in rows:
  source=R/'sources'/'originals'/f"{r['id']}_{r['name']}.stl"
  if not source.exists() or mc.sha256(source)!=r['source_sha256']:raise SystemExit(f"Source SHA mismatch: {r['name']}")
 if len(rows)!=20:raise SystemExit('Expected 20 ornament records')
 baby=next(r for r in rows if r['id']=='20');br=baby['infant_reinforcement'];back=br['eyelet_backing'];joint=br['shell_bridge']
 now=datetime.now(timezone.utc).isoformat();summary={'generated_utc':now,'revision':'v4.1 plus local infant reinforcement','records':rows}
 (INFANT/'qa'/'current_collection_validation.json').write_text(json.dumps(summary,indent=2))
 report=['# Christmas ornaments — reinforced infant edition','',f'Generated UTC: {now}','',
  '20 individual ornaments: 19 pass the documented digital screen; the 13-month infant cranium remains REVIEW. The 19 other STL files are unchanged from v4.1. All 20 are single watertight components intended as one-piece prints; no glue or assembly is required. Add thread and remove slicer-generated supports after printing.','',
  '## Infant cranium local improvement','',
  'Two local, additive reinforcements were united directly onto the existing v4.1 fused STL. A small ellipsoidal backing lies mostly inside the scalp beneath the existing eyelet. A 3.2 mm diameter sphere enlarges the existing bridge between the original two shells. The eyelet position, dimensions, thread opening and other skull geometry were retained.','',
  f"At the eyelet centre, a single contiguous vertical-ray chord changed from {back['sampled_vertical_chord_before_mm']:.2f} to {back['sampled_vertical_chord_after_mm']:.2f} mm. Nine nearby sample chords after reinforcement range from {min(s['after_mm'] for s in back['local_chord_samples'] if s['after_mm'] is not None):.2f} to {max(s['after_mm'] for s in back['local_chord_samples'] if s['after_mm'] is not None):.2f} mm; these samples are not a global minimum thickness. Eyelet/bone intersection increased from {back['eyelet_bone_overlap_before_mm3']:.2f} to {back['eyelet_bone_overlap_after_mm3']:.2f} mm³.",
  f"The bridge intersection with the main original shell increased from {joint['previous_main_shell_overlap_mm3']:.4f} to {joint['source_shell_overlap_mm3'][0]:.3f} mm³. The two additions contribute approximately {br['incremental_final_volume_mm3']:.2f} mm³ of material. A boolean difference detected no material removed above the 0.002 mm³ numerical tolerance. The 1.99 mm bore probe was clear; the 0.8 mm-diameter, 20 mm-long local thread-access probe had {br['reimported_thread_access_obstruction_mm3']:.6f} mm³ numerical overlap, below the 0.0001 mm³ tolerance. The added pad and bridge did not intersect a nominal 2 mm probe.",
  '', 'The infant remains REVIEW: large areas of the original skull have sub-nozzle features, and a watertight union, sampled chords and overlap volumes do not establish printed bonding or real strength. Inspect in the slicer, print cautiously, and assess the bridge and eyelet physically. The specimen is 13 months old, not a neonate.','',
  '## Eyelet and printer','',
  'Each v4.1 eyelet has 5.0 mm maximum outer diameter, 2.0 mm minimum bore, 1.5 mm radial wall at the middle, 2.0 mm axial depth and 0.35 mm front/rear fillets. The openings flare to 2.7 mm at the faces and the radial flat at each face is nominally 0.8 mm, about two stock 0.4 mm nozzle widths. All complete model bounds fit within the 180 × 180 × 180 mm A1 mini volume. No compatible slicer or physical printer was available, so no 0.12 mm-layer toolpaths, hole fit, support behavior, load test or physical hanging test were verified.','',
  '## Validation and sources','',
  '`Validation/validation.csv` summarizes dimensions, sampled thickness, overlaps, mass estimates, balance, components and STL hashes. `Validation/validation.json` includes per-piece details, provenance and infant local test data. The flexible-thread model assumes 0.4–0.8 mm thread, contact offsets and 10–30% infill; actual hanging depends on print, thread and knots. C1, C2 and mandible have notable simulated rotations documented as presentation concerns.','',
  'The source-specific Creative Commons notices and permitted uses are in `ATTRIBUTION.md` and `Sources/`. Original source meshes and all historical versions are stored separately in the repository.','']
 (INFANT/'VALIDATION_REPORT.md').write_text('\n'.join(report))
 flat=[]
 for r in rows:
  d=r['dimensions_mm'];t=r['bone_sampled_local_thickness_mm'];a=r['attachment'];s=r['suspension'];f=r['fused_mesh'];re=r['delivery_revalidation']
  mass=next(x['estimated_mass_g_at_PLA_1.24_g_cm3'] for x in s['mass_cases'] if x['infill_fraction']==.2)
  flat.append({'id':r['id'],'name':r['display_name'],'status':r['status'],'source_sha256':r['source_sha256'],
   'bone_width_mm':d['width_x_mm'],'bone_height_mm':d['height_y_mm'],'bone_depth_mm':d['depth_z_mm'],
   'source_bone_volume_mm3':r['bone_volume_mm3'],'baseline_sampled_min_anatomy_chord_mm':t.get('minimum_mm'),
   'baseline_sampled_p05_anatomy_chord_mm':t.get('p05_mm'),'local_root_sample_chord_mm':a['sampled_local_root_substrate_chord_mm'],
   'eyelet_bone_overlap_mm3':a['eyelet_bone_overlap_mm3'],'stl_1_99mm_bore_obstruction_mm3':re['bore_obstruction_volume_mm3'],
   'thread_0_8mm_access_20mm_obstruction_mm3':re['thread_access_obstruction_mm3'],'estimated_20pct_infill_mass_g':mass,
   'estimated_worst_long_axis_inclination_deg':s['max_long_axis_inclination_deg'],'estimated_worst_3d_rotation_deg':s['max_3d_rotation_deg'],
   'nominal_contact_mm':json.dumps(s['nominal_contact_point_mm']),'estimated_com_mm':json.dumps(s['nominal_center_of_mass_mm']),
   'mesh_components':f['components'],'watertight':f['watertight'],'bounds_with_eyelet_mm':json.dumps(r['a1_mini_fit']['full_ornament_bounds_mm']),
   'stl_sha256':r['export']['sha256'],'warnings':'; '.join(r['warnings']),'failures':'; '.join(r['failures'])})
 csvpath=INFANT/'validation.csv'
 with csvpath.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=flat[0].keys(),lineterminator='\n');w.writeheader();w.writerows(flat)
 DEST.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='ornament-package-') as tmp:
  stage=Path(tmp)/'contents';stage.mkdir()
  def put(src,rel):
   if not src.is_file():raise FileNotFoundError(src)
   dst=stage/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
  for r in rows:
   name=r['name'];put(R/r['export']['path'],f'STL/{name}_ornament.stl')
   for view in ('front','side','perspective','hanging','hanging_front'):
    source=(INFANT/'renders' if r['id']=='20' else BASE/'renders')/f'{name}_{view}.png'
    put(source,f'Renders/{name}_{view}.png')
   source=(INFANT/'renders' if r['id']=='20' else BASE/'closeups')/f'{name}_attachment.png'
   put(source,f'Attachment_Closeups/{name}_attachment.png')
  for p in (INFANT/'catalogue').glob('*.png'):put(p,'Catalogue/'+p.name)
  for p in (BASE/'comparison').glob('*.png'):put(p,'Earlier_Comparisons/'+p.name)
  put(INFANT/'infant_attachment_before_after.png','Infant_Comparison/infant_attachment_before_after.png')
  put(BASE/'micro_eyelet_5mm_v41_coupon.stl','Eyelet_Coupon/micro_eyelet_5mm_v41_coupon.stl')
  put(BASE/'canonical_validation.json','Eyelet_Coupon/canonical_validation.json')
  put(BASE/'canonical_views.png','Eyelet_Coupon/canonical_views.png')
  put(INFANT/'VALIDATION_REPORT.md','VALIDATION_REPORT.md');put(csvpath,'Validation/validation.csv');put(INFANT/'qa'/'current_collection_validation.json','Validation/validation.json')
  put(R/'ATTRIBUTION.md','ATTRIBUTION.md');put(R/'sources'/'README.md','Sources/README.md');put(R/'SOURCES.md','Sources/SOURCES.md')
  for p in (R/'provenance').glob('*.json'):put(p,'Sources/'+p.name)
  (stage/'README.txt').write_text('20 individual single-piece STLs, one coupon, 5 catalogues, 100 renders, 20 close-ups and validation are included. The infant is locally reinforced and remains REVIEW; inspect in your slicer and physically test the print. No physical test was performed.\n')
  tmpzip=Path(tmp)/'collection.zip'
  with zipfile.ZipFile(tmpzip,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
   for p in sorted(stage.rglob('*')):
    if p.is_file():z.write(p,p.relative_to(stage).as_posix())
  with zipfile.ZipFile(tmpzip) as z:
   names=z.namelist();bad=z.testzip()
   assert bad is None
   assert len([n for n in names if n.startswith('STL/') and n.endswith('.stl')])==20
   assert len([n for n in names if n.startswith('Eyelet_Coupon/') and n.endswith('.stl')])==1
   assert len([n for n in names if n.startswith('Catalogue/') and n.endswith('.png')])==5
   for r in rows:
    path=f"STL/{r['name']}_ornament.stl"
    if hashlib.sha256(z.read(path)).hexdigest()!=r['export']['sha256']:raise ValueError(f'ZIP hash mismatch: {path}')
  shutil.copy2(tmpzip,DEST)
 print(f'ZIP {DEST} bytes={DEST.stat().st_size} SHA256={sha(DEST)}; 19 PASS, 1 REVIEW',flush=True)
if __name__=='__main__':main()
