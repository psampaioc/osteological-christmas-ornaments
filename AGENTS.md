# Osteological ornaments: active 120% trial instructions

## Scope and inputs

The active collection contains the 20 existing anatomical source meshes in `collection.csv`, stored byte-for-byte in `sources/originals/`. The current candidate enlarges the v4.1 anatomy uniformly by 20% while retaining its anatomical poses and a single unscaled 5 mm eyelet. Preserve this minimal-change direction and the existing print evidence. The 13-month infant candidate includes six discrete permanent internal braces, the earlier bridge and eyelet backing; the other 19 retain the original anatomical shape. The tibia eyelet was locally adjusted by less than 0.3 mm for balance. Do not generate bones or reacquire the existing source models. Do not treat these candidates as physically proven. The infant is a **13-month infant cranium**, never a neonatal specimen. Do not include a cyclopia skull or display stand.

Use the source SHA-256, pose, uniform scale, saved attachment point and infant bridge recipe from `revisions/2026-12-04-v4-micro-eyelet/qa/`. For the 120% candidate, reconstruct and uniformly scale the original prepared bone using the recorded v4 transform, then add a separate 5 mm eyelet at the scaled attachment; do not scale a fused eyelet or reuse an open hook. Preserve the documented infant bridge, backing, six internal struts and tiny local thread-clearance cut. Save any further local changes and affected metrics in the journal. No prior open-hook STL is used as anatomy input. Archived STL and code remain under `revisions/` as historical evidence.

## Active eyelet and suspension

Use `generate_eyelet_v41.py`: nominal 5.0 mm outside diameter, 2.0 mm minimum bore, 1.5 mm radial wall at the unfilleted midplane, 2.0 mm axial depth and 0.35 mm front/rear fillets. Both inner and outer edge fillets leave a nominal 0.8 mm radial flat at the faces and widen the face entrances to 2.7 mm. Preserve the broad 4.1 mm integrated root, nominal 0.7 mm initial embedment and no exposed stem. Generate one eyelet size and one coupon.

Use a flexible 0.4–0.8 mm thread model and re-evaluate the fused mass and equilibrium when the eyelet changes. For femur, tibia, fibula and clavicle, worst estimated long-axis inclination at or below 5° is the target; the 120% tibia is approximately 5.96° in the specified worst-case model and must remain disclosed as a minor presentation deviation. For other anatomy prioritize stable recognizable hanging views; treat presentation concerns separately from structural failures.

## Checks and delivery

1. Run `.venv/bin/python generate_eyelet_v41.py` and the targeted `refine_eyelet_v41.py --only femur --only sacrum --only talus` before the remaining saved placements after any geometry change. Inspect front, lateral and perspective close-ups.
2. Verify actual volumetric union, the intended 120% bone transform and prepared-bone volume, root overlap, a 1.99 mm reimported bore probe, a 0.8 mm by 20 mm local thread-access probe, connected components, finite vertices, consistent winding, watertight positive volume and boolean volume accounting. Do not silently accept blocked or disconnected parts. Preserve the infant structural REVIEW: its enlarged local bridge, eyelet backing and thin source shell are unproven for physical strength.
3. The A1 mini envelope is 180 × 180 × 180 mm with a stock 0.4 mm nozzle. Screen the 2 mm depth and fine rounded edges for 0.12 mm layers. Inspect actual toolpaths only when a compatible slicer is available; distinguish geometric screening from a physical print, hole-fit, load or hanging test.
4. Provide all 20 individual STLs, one coupon, comparison images, close-ups, catalogue and validation report in a verified ZIP. All ornaments are designed as single fused pieces; supports may require removal. Clearly identify structural concerns and sampling limitations.

## Plate-local and thickness verification

A nozzle diameter or minimum-bead setting is not proof of a minimum physical wall thickness. Record whether the model geometry was actually reinforced, whether features can be omitted or widened, the nominal G-code line-width evidence, and which details remain untested. Sub-0.4 mm decorative details may be retained, but do not assume they will print or treat thin load-bearing structures as cosmetic without evidence. Do not mark the infant cranium or any print physically approved without a physical test.

When checking eyelet paths in a multi-plate project, transform model and toolpaths into the same plate-local coordinates before comparing them. The 2026-12-06 five-plate centerline report did not do this for plates 2–5 and its no-hit claim is withdrawn; see `revisions/2026-12-06-extra-support-trays/EYELET_SCREEN_CORRECTION.md`. A centerline-only screen ignores bead width and is never a full hole-fit or support-removal test. Preserve rejected slicing experiments and geometry errors; a success exit code does not erase internal log errors. Treat headless results as digital trials, inspect actual slicer Preview when available, and do not claim physical validation.

## Repository and engineering record

Keep prior v4 and hook STLs, code and images archived under `revisions/`. Commit license-compatible source meshes under `sources/originals/`, current STLs under `assets/ornaments/`, and the current package under `deliverables/` when GitHub accepts it with source-specific CC BY and CC BY-SA attribution in `ATTRIBUTION.md`; keep any restricted data private. Update the existing draft PR without merging.

Maintain `ENGINEERING_JOURNAL.md`, `DESIGN_DECISIONS.md` and `CHANGELOG.md` with dates, actual commands, transforms, material decisions, failed checks, quantitative results, remaining limitations and visual evidence. Do not invent missing history. Version comparison images, QA, coupon and catalogue for each revision. Historical design dimensions are not active specifications.

## Current 120% connected-support trial (2026-12-07)

The active trial is `revisions/2026-12-07-connected-supports/`, not the earlier 120% or v4.1 assets. Keep the single 5 mm closed eyelet and source attribution. Preserve fine anatomy and prior revisions. The infant has seven local junction reinforcements, its earlier internal braces, and a dome liner; the separate adult skull has one local junction. The latest infant changes and 3MF supports remain physically unvalidated; do not claim a universal 0.4 mm minimum, guaranteed adhesion, removable support, or mechanical strength. Distinguish CAD bore geometry from slicer support obstruction and print physical evidence. The 03 mandible's eyelet has possible support paths: check Preview and record any changes. Retain the five 3MF projects, STLs, reports and render evidence when updating the PR.

## Ten-ornament selection (2026-12-07)

The user now selected the ten models listed in `revisions/2026-12-07-selected-ten/README.md`: adult cranium with the original mandible fused, plus a complete pelvis as a separate tenth ornament in addition to the isolated hip and sacrum. Standalone mandible and rib are excluded. The combined skull and pelvis are digital review candidates only; they need slicing, support preview and physical trials. Do not treat the old 20-piece plates as the chosen ten, and do not scale or reuse the separate jaw eyelet. Retain the registered anatomy, single eyelets, original source licensing and earlier revisions.

## Current eight-ornament selection (2026-12-08)

The latest user selection supersedes the earlier ten and contains infant cranium, reinforced complete adult cranium, complete pelvis, sphenoid, C2 and T6 as separate vertebrae, femur and clavicle: `revisions/2026-12-08-eight-ornaments/`. Keep the 5 mm closed eyelets and the infant's previous internal supports and liner. The adult jaw has two earlier connectors plus the new internal rod. The two T6 tip reinforcement variants were rejected as conspicuous; its thin tip remains vulnerable. The five 3MF projects were digitally sliced, bounds and holes screened, but are not physically validated. Do not promise success, universal minimum thickness, permanent-joint strength or support removal. Distinguish toolpath nominal widths from physical wall dimensions; check requested brim at Preview for plates 01 and 04. Previous selections, logs, images and print observations remain archived.

## Adult jaw visual preference (2026-12-08)

The user wants the adult mandible fixed while retaining a slightly open, visibly unobstructed central mouth. A visual comparison is at `revisions/2026-12-08-jaw-visual-review/`. The current third connector is lateral, and the overlay deliberately shows its hidden material. The two- and three-connector models are untested physically; do not claim the previous two are sufficient or insufficient based only on digital erosion. If the jaw is changed, update the adult 3MF and delivery archives and revalidate.
