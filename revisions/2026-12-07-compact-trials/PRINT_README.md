# Compact ornament trials — four plates, 0.4 mm nozzle

**These are digital trials, not certified production prints. The requested 0.4 mm minimum wall thickness is NOT verified or achieved everywhere.** The 0.4 mm nozzle and Arachne minimum-wall setting are not a guarantee of actual wall thickness. The STL anatomy has not been thickened; some sub-nozzle details may disappear or break, and the infant cranium remains structurally unproven after two unsatisfactory physical attempts. A scan of the slicer's nominal line-width comments found outer-wall paths as narrow as about 0.326 mm on the adult cranium, 0.347 mm on the sphenoid, and 0.204 mm on the infant lower half. Those numbers are slicer path-width estimates, not measured physical wall thicknesses. See `wall_width_flags.csv`.

## Files and plates

Open each 3MF as a separate project in Bambu Studio. Each project contains sliced G-code and its own support settings. If Bambu Studio changes a setting or requests it, re-slice and inspect Preview. All times and weights below are slicer estimates; no physical printing of these files has been performed.

| File | Objects | Estimate |
| --- | --- | --- |
| `01_Compact_Plate_1.3mf` | Sacrum, scapula, adult cranium, talus, rib 1, fibula | 8 h 28 min; 73.7 g |
| `02_Compact_Plate_2.3mf` | Mandible, T6 vertebra, sphenoid, sternum, femur, clavicle | 6 h 12 min; 49.4 g |
| `03_Compact_Plate_3.3mf` | Hip bone, C2, L4 vertebra, calcaneus, tibia, patella, C1 | 6 h 56 min; 63.6 g |
| `04_Infant_Two_Piece_Trial.3mf` | Infant cranium split into upper and lower parts, plus eyelet coupon | 3 h 20 min; 19.7 g |

The 19 non-infant ornaments are on three trays, with approximately 11.4 mm or more between their axis-aligned mesh bounding boxes. Actual support footprints can extend beyond mesh bounds. This is the best compact layout found using the tested rectangular-packing heuristic, not a proof of the mathematical minimum. The infant is intentionally separate because its previous one-piece tests failed or deformed. Its two parts must be aligned and glued after printing; the other 19 remain one-piece ornaments. The infant two-piece model is untested and may leave a visible seam.

A separate, optional `Femur_and_Coupon_Compact_Profile.3mf` is available alongside the archive for a roughly 48-minute first test. The complete plate 2 already includes the femur: printing both yields a duplicate. A first-test print is recommended before committing to a dense multi-object tray.

## Settings and risks

The projects assume a Bambu Lab A1 mini, physically installed 0.4 mm nozzle, 0.12 mm layers, textured PEI plate, and generic white PLA. Generic PLA profile commands are 220 °C nozzle and 65 °C bed; match the actual plate and filament or choose the correct profiles and re-slice. Main trays use Arachne with minimum wall width set to 100% of nozzle diameter and minimum feature size 25%, three walls, 15% infill, a 3 mm brim and automatic tree supports from the build plate. Adult cranium and tibia have targeted 30° support thresholds to reduce possible eyelet obstruction; most other objects use 40°. The infant trial uses four walls and a 6 mm brim. Arachne can alter, widen or omit fine features and still emitted nominal lines below 0.4 mm. Build-plate-only supports may leave difficult internal features; denser packing increases the cost of a failed object and support removal can damage thin details.

Each individual project sliced without an unsupported-overhang or outside-bed warning. The selected runs did not log the internal floating-fill/trapezoid errors encountered in earlier rejected experiments; headless display initialization warnings remained. The 19 model `<mesh>` payloads match the preceding extra-support project, so only placement and print settings changed. The 20th ornament is the previously documented experimental infant split. 3MF/ZIP CRCs and embedded G-code hashes were checked. A corrected plate-local **centerline-only** bore screen found no hits inside the central core of the 19 eyelets, the infant upper eyelet and femur test eyelet; it ignores extrusion width, layer volume, firmware behavior and physical printing. The screen does not certify holes or support removal. Simplified G-code-based diagrams are included, but they are not a graphical slicer preview or collision proof.

The earlier 2026-12-06 five-plate eyelet centerline QA was invalid for plates 2–5 because canvas positions were compared to plate-local G-code. Its clearance claim is withdrawn; see the repository correction. Inspect each new project in Bambu Studio Preview, especially supports, small anatomy and eyelets. Watch the first layers, stop if anything lifts, remove supports gently, and physically check every eyelet and the glued infant joint. No current project is certified to meet a 0.4 mm structural-thickness minimum or to print successfully.

Attribution and licenses are in `ATTRIBUTION.md`; individual prior ornament STLs and engineering revisions remain in the repository.
