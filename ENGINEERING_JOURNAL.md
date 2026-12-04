# Engineering journal

This journal records recoverable work only. Times are UTC where recorded. Other detailed records are preserved in the private revision snapshots and generated validation JSON.

## 2026-12-04 — source acquisition

BoneHub visible-human CT meshes for 18 collection entries were downloaded at the pinned dataset revision `9cdfccfc74a42ea657c2adf055513e6371239f49`. Source hashes, exact paths, sizes and timestamps were recorded in `qa/acquisition.json`; the dataset states CC BY 4.0. The sphenoid was obtained from BodyParts3D via Wikimedia Commons (CC BY-SA 2.1 JP according to that file's page). Nevit Dilmen's 13-month baby cranium was obtained via Wikimedia Commons (CC BY-SA 3.0). It is not a neonatal specimen. Sources are credited in the private delivery attribution and the acquisition records. Original meshes were kept unmodified.

## 2026-12-04 — prior production and miniature redesign

The original supplied hook was fused to scaled anatomy for the first production. The 80 mm femur STL was retained as the comparison reference. Exact earlier timestamps not present in the records are not inferred.

A separate miniature design initially opened upwards. The defaults were 8 mm OD, 5 mm ID, 1.5 mm radial wall, 2.8 mm depth and 2.5 mm opening, with 7 and 9 mm coupons. The run produced 20 individual STLs, 15 PASS and 5 REVIEW, with a 13-month infant cranium in place of a neonatal skull. Review cases included the clavicle, C1, T6, mandible and infant cranium. The 8 mm version did not meet the later corrected opening orientation and is superseded. See [the prior report](revisions/2026-12-04-upward-hook/VALIDATION_REPORT.md), [prior catalogue](revisions/2026-12-04-upward-hook/catalogue_front.png), [coupon geometry](revisions/2026-12-04-upward-hook/hook_test_coupons.png) and [femur comparison](revisions/2026-12-04-upward-hook/femur_previous_vs_revised.png). The old suspension simulation used a lower inner arc contact and must not be used to judge the corrected hook.

The private snapshot was created at approximately 19:31 UTC at `/workspace/ornament-revisions/2026-12-04-miniature-upward/` and contains the old delivery, all available renders, QA and source scripts. Its availability is tied to this workspace; selected evidence is committed here.

## 2026-12-04 — corrected lower-right 7 mm hook

At 19:31–19:35 UTC, `generate_legacy_mini_hook.py` independently reconstructed the profile from the supplied hook's bottom endpoint and lower-right opening. Computed gap centre 316.658°, clear opening 2.5 mm, inner diameter 4 mm, outer diameter 7 mm, wall 1.5 mm, depth 2.8 mm and nominal embedded root 3 mm. The independent coupon and hook are each watertight single-component volumes. A 2 mm circular branch insertion sweep through the canonical gap had zero intersection with the hook profile. The upper internal arc is continuous. See [canonical views with a simulated branch](revisions/2026-12-04-legacy-7mm/canonical_views_branch.png) and [canonical validation](revisions/2026-12-04-legacy-7mm/canonical_validation.json).

Commands: `.venv/bin/python generate_legacy_mini_hook.py`, `.venv/bin/python render_canonical_hook.py`, `.venv/bin/python refine_v3.py --only femur`, and `.venv/bin/python refine_v3.py`. The first straight radial branch sweep continued down into the shaft; it was replaced with a two-segment physically clear insertion path. The femur's first corrected fit had a 3.77° worst simulated tilt; additional candidate positions reduced this to 2.94°, still above the previous 2° target and therefore held for review. Simulation now uses the upper inner arc as the support.

Environment observed: Python in `.venv`, Trimesh 5.2.2, Manifold3D 3.5.5, NumPy 2.5.5, SciPy 1.18.1, Shapely 2.2.0, Matplotlib 3.11.2, mapbox-earcut 2.1.0, embreex 4.4.0.post1. These were observed package versions, not a guarantee of future availability.

A branch-path sweep is a geometric approximation, not an actual fit, load or print test. Mass, thickness and hanging calculations have sampling and modelling limits; use an actual Bambu Studio slice and test print before relying on the hook.

At approximately 19:45 UTC the corrected batch produced 20 STLs: 12 geometry-screen PASS and 8 REVIEW. The 7 mm hook is frontal on all pieces and uses a swept 2 mm branch insertion clearance test; a 0.75 mm hook lift was used on scapula/sternum and a 1.5 mm lift on clavicle/sphenoid to find clearance. These lifts reduce nominal embedded root depth from 3 mm to 2.25 mm or 1.5 mm respectively. The gap insertion path in the first batch is radial then horizontal; the clavicle retry uses a slight upward bend. Every delivered case records its overlap and root lift. The long-bone worst-case calculated tilts were femur 2.94°, tibia 3.42°, fibula 0.97°, and clavicle 4.32°. Mandible was approximately 50°; it remains REVIEW. The 13-month infant skull remains REVIEW because the original had two disconnected shells and very fine detail. The other review cases and exact values are in [the corrected report](revisions/2026-12-04-legacy-7mm/VALIDATION_REPORT.md), [CSV](revisions/2026-12-04-legacy-7mm/validation.csv), and per-piece JSON.

The 20 corrected individual STLs and one coupon were assembled with four consistent-scale catalogue sheets and 80 per-piece images in a private ZIP; the ZIP integrity and item count were checked. [Front catalogue](revisions/2026-12-04-legacy-7mm/catalogue/catalogue_front.png) and [hanging catalogue](revisions/2026-12-04-legacy-7mm/catalogue/catalogue_hanging.png). Geometry screens do not demonstrate slicer acceptance or physical strength. Complete previous and corrected per-piece images and QA are versioned in the repository; larger former binaries and the initial femur comparison reference remain in the private workspace snapshot.

GitHub's release asset endpoint returned HTTP 401 when uploading the 65 MB ZIP to a draft release. The empty draft was removed; individual license-checked STLs are instead stored on the review branch under `assets/ornaments/`, with Creative Commons attribution and source-specific terms in `ATTRIBUTION.md`. The ZIP remains available in the workspace.

A [same-scale femur comparison](revisions/2026-12-04-legacy-7mm/femur_previous_vs_corrected.png) was rendered from the preserved initial 80 mm femur STL and the corrected 100 mm femur STL. The larger initial hook and the corrected 7 mm hook are visible directly.
