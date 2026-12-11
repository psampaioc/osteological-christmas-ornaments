#!/usr/bin/env python3
"""Assemble the corrected private 7 mm hook collection."""
import csv, hashlib, json, shutil, zipfile
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import trimesh
from refine_v3 import render_catalogue
from deliver_refined import report_row
R=Path(__file__).resolve().parent
D=R.parent/'osteological-ornaments-corrected-7mm'
rows=list(csv.DictReader((R/'collection.csv').open()))
records=[]
for row in rows:
 p=R/'qa'/'v3_pieces'/f"{row['name']}.json"
 rec=json.loads(p.read_text()); rec['label']=row['label']
 if not rec.get('export'): raise RuntimeError(f"missing export {row['name']}")
 f=R/rec['export']['path']; raw=f.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=rec['export']['sha256']:raise RuntimeError('hash mismatch '+str(f))
 mesh=trimesh.load(f,force='mesh',process=True)
 if not (mesh.is_watertight and mesh.is_winding_consistent and mesh.is_volume and np.isfinite(mesh.vertices).all()): raise RuntimeError('invalid reimport '+str(f))
 rec['delivery_revalidation']={'components':len(mesh.split(only_watertight=False)),'watertight':mesh.is_watertight,'volume_mm3':mesh.volume,'bounds_mm':mesh.extents.tolist()}
 records.append(rec)
for name in ('STL','Catalogue','Renders','Hook_Test','Validation','Revision_Comparison'): (D/name).mkdir(parents=True,exist_ok=True)
for rec in records:
 shutil.copy2(R/rec['export']['path'],D/'STL'/f"{rec['name']}_ornament.stl")
 for img in (R/'renders'/'v3').glob(rec['name']+'_*.png'):shutil.copy2(img,D/'Renders'/img.name)
render_catalogue(records,D/'Catalogue')
for fname in ('hook_coupon_7mm_lower_right.stl','canonical_views_branch.png','canonical_validation.json'):
 shutil.copy2(R/'output'/'hook_v3'/fname,D/'Hook_Test'/fname)
shutil.copy2(R/'revisions'/'2026-12-04-legacy-7mm'/'femur_previous_vs_corrected.png', D/'Revision_Comparison'/'femur_previous_vs_corrected.png')
for fname in ('femur_previous_vs_revised.png','VALIDATION_REPORT.md','validation.csv'):
 shutil.copy2(R/'revisions'/'2026-12-04-upward-hook'/fname,D/'Revision_Comparison'/('prior_'+fname))
flat=[report_row(r) for r in records]
with (D/'Validation'/'validation.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=flat[0].keys());w.writeheader();w.writerows(flat)
(D/'Validation'/'validation.json').write_text(json.dumps({'generated_utc':datetime.now(timezone.utc).isoformat(),'records':records},indent=2))
review=[r for r in records if r['status']!='PASS']
lines=['# Corrected 7 mm hook collection','',f"{len(records)} individual ornament STLs: {len(records)-len(review)} geometry-screen PASS and {len(review)} REVIEW. All are included for inspection.",'','The hook has a 7 mm outer diameter, 4 mm inner diameter, 1.5 mm radial wall, 2.8 mm depth and 2.5 mm gap at the lower right. The continuous upper inner arc is the assumed branch contact surface. Each placement uses a 2 mm branch insertion sweep against anatomy.','', 'The complete ornament bounds fit within the 160 mm practical envelope, inside the Bambu Lab A1 mini 180 mm build volume. No Bambu Studio slice, physical print, load test, or real hanging test was performed. Estimated thickness and mass are samples/approximations.','', '## Review pieces','']
for r in review:
 lines.append('- **'+r['name']+'**: '+('; '.join(r['warnings']+r['failures']) or 'Review required')+'.')
lines+=['','## Print considerations','','The small hook and root must be physically tested, especially where the root was lifted to clear the branch insertion path. Per-piece root overlap, root lift, thickness samples, source, mass scenarios and 3D suspension assumptions are in Validation/validation.json; tabular data is in validation.csv. The thin features of some skulls and vertebrae may be lost with a 0.4 mm nozzle. The infant cranium is a 13-month-old specimen and retains two separate source components.','','For a first print, inspect the femur and coupon in the slicer; femur remains REVIEW because worst calculated tilt exceeds 2°. The hook faces front, and the balance simulation assumes the branch contacts the upper inner arc.','', '## Attribution','',"BoneHub anatomy: Alavi and Asseln, Visible-Human-3d-Models, CC BY 4.0, https://doi.org/10.57967/hf/10464; uniformly scaled, oriented and fused with a hook. Sphenoid: BodyParts3D / DBCLS, CC BY-SA 2.1 JP, https://commons.wikimedia.org/wiki/File:BodyParts3D_FJ6485_Sphenoid_bone.stl. Baby cranium, 13m: Nevit Dilmen, CC BY-SA 3.0, https://commons.wikimedia.org/wiki/File:3DPX-003169_Baby_cranium_NevitDilmen.stl. Both are modified by scaling, orientation and hook union. Per-source details and hashes are in validation.json. Personal project only.",'']
(D/'VALIDATION_REPORT.md').write_text('\n'.join(lines))
(D/'README.txt').write_text('20 STL files are in STL/. REVIEW models are clearly identified in VALIDATION_REPORT.md. One 7 mm hook test coupon is in Hook_Test/. Four catalogue sheets and individual front, lateral, perspective and simulated hanging images are included. Inspect in Bambu Studio and physically test the hook.\n')
archive=D/'Corrected_7mm_Osteological_Ornaments.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(D.rglob('*')):
  if p.is_file() and p!=archive:z.write(p,p.relative_to(D).as_posix())
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert len([n for n in z.namelist() if n.startswith('STL/') and n.endswith('.stl')])==20
 assert len([n for n in z.namelist() if n.startswith('Hook_Test/') and n.endswith('.stl')])==1
print('delivery',D,'pass',20-len(review),'review',len(review),'zip_bytes',archive.stat().st_size)
