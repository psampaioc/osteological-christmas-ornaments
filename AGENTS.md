# Osteological ornaments: active v4 instructions

## Scope and deliverables

Produce the 20 anatomically faithful ornaments described by `collection.csv` using existing original source meshes only. Preserve each source unchanged, the latest uniform target size, and the established anatomical display orientation. Do not invent bones, include the cyclopia skull, or create a display stand. The infant source is a **13-month infant cranium**, never a neonatal specimen. Do not repeat acquisition when the recorded originals are available.

Every current ornament must start from its original bone mesh and have exactly one **Micro Eyelet v4**, fused directly into the bone. The prior supplied and 7 mm open hooks are historical designs only: never load an old fused ornament as v4 input, attach a new eyelet to an old hook, or deliver open-hook geometry as the active design. Historical scripts, STLs, images and reports live under `revisions/` and are not the current pipeline.

## Active eyelet

Use `generate_eyelet_v4.py`: 5.0 mm outer diameter, 2.0 mm nominal through-hole, 1.5 mm radial wall, 2.4 mm extrusion depth, approximately 0.6–0.8 mm initial annulus embedment, approximately 3–4 mm connection footprint, no exposed stem. The ring and rounded root must overlap the bone as a volume. Measure the overlap and local solid substrate, and verify that neither the bone nor root obstructs the hole. Use one eyelet size and one test coupon. Do not generate alternative sizes unless requested.

A flexible 0.4–0.8 mm thread passes through the eyelet; model the contact at the upper inner wall, with a transparent range of contact and infill assumptions. Validate free 3D equilibrium. For femur, tibia, fibula and clavicle, worst estimated long-axis inclination at or below 5° is the target. For other anatomy do not apply an arbitrary tilt limit; describe large rotations and use the rendered hanging view to review recognizability. Distinguish cosmetic presentation issues from mesh integrity and structural concerns.

## Workflow and quality

1. Run `.venv/bin/python generate_eyelet_v4.py` and `.venv/bin/python produce_eyelet_v4.py --only femur` first after geometry changes. Inspect the coupon and femur views, boolean overlap, 2 mm hole, dimensions, equilibrium, watertightness and connected components before the batch.
2. Run `.venv/bin/python produce_eyelet_v4.py` to process source meshes, then `render_eyelet_details_v4.py` and the delivery builder. Uniformly scale only the anatomical mesh. The 13-month infant file may have a legacy source filename; exports and reports must use `infant_cranium_13_months`.
3. An anatomical source can have multiple shells. Preserve it unchanged and record any minimally invasive connection as a separate geometric operation, including bridge dimensions, overlap with each shell and added volume. Do not quietly hide a fragile bridge or fill natural openings.
4. Check finite vertices, consistent winding, watertight positive solid, non-manifold edges, component count, actual eyelet/bone intersection, union volume, clear through-hole, scale and full model envelope. Reopen every STL for validation. A closed watertight mesh does not prove a strong printed root. Flag sub-nozzle features, thin supporting substrate and weak connections explicitly.
5. The A1 mini envelope is 180 × 180 × 180 mm with a stock 0.4 mm nozzle. Screen 0.12 mm layers, eyelet wall widths, feasible orientation and supports. Only claim actual slicer acceptance or physical strength when a real slicer or physical test has been performed. Report finite ray sampling, estimated mass and simplified contact assumptions.
6. Produce one STL per collection item, a 5 mm eyelet coupon, front/lateral/perspective and hanging views, close-up attachments, a same-scale catalogue, previous-versus-final femur comparison, dimension/mass/mesh validation, attribution and a verified ZIP. Clearly label any REVIEW files.

## Source rights and repository

Preserve `ATTRIBUTION.md`, pinned source provenance, applicable CC BY and CC BY-SA terms, and notices for changes to source anatomy. Verify source-specific redistribution before adding assets to the public repository. Commit permitted derivative STLs under `assets/ornaments/`; keep restricted material separately private. Preserve prior STLs as archived revisions. Update the existing draft PR rather than merging it automatically.

## Engineering record

Keep `ENGINEERING_JOURNAL.md`, `DESIGN_DECISIONS.md` and `CHANGELOG.md` current. Record timestamps, commands, software versions, source hashes, decisions, failures, quantitative QA, honest limitations and links to representative evidence. Do not invent unavailable history. Version renders, per-piece QA and comparison evidence under a new `revisions/` directory before regenerating outputs. Keep historical specifications clearly labelled as superseded and maintain active documentation for v4 only.
