# Osteological ornaments: active v4.1 instructions

## Scope and inputs

The active collection contains the 20 existing anatomical source meshes in `collection.csv`, stored byte-for-byte in `sources/originals/`. The infant has an additional documented local reinforcement; all other current ornaments retain their v4.1 outputs. Preserve their recorded v4 dimensions, poses and eyelet placement transforms for v4.1 refinements; do not generate bones, re-acquire available models or rerun attachment optimization for this revision. The infant is a **13-month infant cranium**, never a neonatal specimen. Do not include a cyclopia skull or display stand.

Use the source SHA-256, pose, uniform scale, saved attachment point and infant bridge recipe from `revisions/2026-12-04-v4-micro-eyelet/qa/`. To replace an old fused eyelet without subtracting bone material, `refine_eyelet_v41.py` reconstructs the same bone from its unchanged original and recorded transform, then unions only the replacement eyelet at the stored position. It compares bone dimensions and volume against the v4 record. It does not search for a new position. No prior open-hook STL is used as anatomy input. Archived STL and code remain under `revisions/` as historical evidence.

## Active eyelet and suspension

Use `generate_eyelet_v41.py`: nominal 5.0 mm outside diameter, 2.0 mm minimum bore, 1.5 mm radial wall at the unfilleted midplane, 2.0 mm axial depth and 0.35 mm front/rear fillets. Both inner and outer edge fillets leave a nominal 0.8 mm radial flat at the faces and widen the face entrances to 2.7 mm. Preserve the broad 4.1 mm integrated root, nominal 0.7 mm initial embedment and no exposed stem. Generate one eyelet size and one coupon.

Use a flexible 0.4–0.8 mm thread model and re-evaluate the fused mass and equilibrium when the eyelet changes. For femur, tibia, fibula and clavicle, worst estimated long-axis inclination at or below 5° is the target. For other anatomy prioritize stable recognizable hanging views; treat presentation concerns separately from structural failures.

## Checks and delivery

1. Run `.venv/bin/python generate_eyelet_v41.py` and the targeted `refine_eyelet_v41.py --only femur --only sacrum --only talus` before the remaining saved placements after any geometry change. Inspect front, lateral and perspective close-ups.
2. Verify actual volumetric union, unchanged bone transform and prepared-bone volume, root overlap, a 1.99 mm reimported bore probe, a 0.8 mm by 20 mm local thread-access probe, connected components, finite vertices, consistent winding, watertight positive volume and boolean volume accounting. Do not silently accept blocked or disconnected parts. Preserve the infant structural REVIEW: its enlarged local bridge, eyelet backing and thin source shell are unproven for physical strength.
3. The A1 mini envelope is 180 × 180 × 180 mm with a stock 0.4 mm nozzle. Screen the 2 mm depth and fine rounded edges for 0.12 mm layers. Inspect actual toolpaths only when a compatible slicer is available; distinguish geometric screening from a physical print, hole-fit, load or hanging test.
4. Provide all 20 individual STLs, one coupon, comparison images, close-ups, catalogue and validation report in a verified ZIP. All ornaments are designed as single fused pieces; supports may require removal. Clearly identify structural concerns and sampling limitations.

## Repository and engineering record

Keep prior v4 and hook STLs, code and images archived under `revisions/`. Commit license-compatible source meshes under `sources/originals/`, current STLs under `assets/ornaments/`, and the current package under `deliverables/` when GitHub accepts it with source-specific CC BY and CC BY-SA attribution in `ATTRIBUTION.md`; keep any restricted data private. Update the existing draft PR without merging.

Maintain `ENGINEERING_JOURNAL.md`, `DESIGN_DECISIONS.md` and `CHANGELOG.md` with dates, actual commands, transforms, material decisions, failed checks, quantitative results, remaining limitations and visual evidence. Do not invent missing history. Version comparison images, QA, coupon and catalogue for each revision. Historical design dimensions are not active specifications.
