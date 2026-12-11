# Christmas ornaments — reinforced infant edition

Generated UTC: 2026-12-05T10:45:27.549189+00:00

20 individual ornaments: 19 pass the documented digital screen; the 13-month infant cranium remains REVIEW. The 19 other STL files are unchanged from v4.1. All 20 are single watertight components intended as one-piece prints; no glue or assembly is required. Add thread and remove slicer-generated supports after printing.

## Infant cranium local improvement

Two local, additive reinforcements were united directly onto the existing v4.1 fused STL. A small ellipsoidal backing lies mostly inside the scalp beneath the existing eyelet. A 3.2 mm diameter sphere enlarges the existing bridge between the original two shells. The eyelet position, dimensions, thread opening and other skull geometry were retained.

At the eyelet centre, a single contiguous vertical-ray chord changed from 0.42 to 1.98 mm. Nine nearby sample chords after reinforcement range from 1.74 to 1.99 mm; these samples are not a global minimum thickness. Eyelet/bone intersection increased from 2.27 to 6.59 mm³.
The bridge intersection with the main original shell increased from 0.0026 to 0.112 mm³. The two additions contribute approximately 26.75 mm³ of material. A boolean difference detected no material removed above the 0.002 mm³ numerical tolerance. The 1.99 mm bore probe was clear; the 0.8 mm-diameter, 20 mm-long local thread-access probe had 0.000020 mm³ numerical overlap, below the 0.0001 mm³ tolerance. The added pad and bridge did not intersect a nominal 2 mm probe.

The infant remains REVIEW: large areas of the original skull have sub-nozzle features, and a watertight union, sampled chords and overlap volumes do not establish printed bonding or real strength. Inspect in the slicer, print cautiously, and assess the bridge and eyelet physically. The specimen is 13 months old, not a neonate.

## Eyelet and printer

Each v4.1 eyelet has 5.0 mm maximum outer diameter, 2.0 mm minimum bore, 1.5 mm radial wall at the middle, 2.0 mm axial depth and 0.35 mm front/rear fillets. The openings flare to 2.7 mm at the faces and the radial flat at each face is nominally 0.8 mm, about two stock 0.4 mm nozzle widths. All complete model bounds fit within the 180 × 180 × 180 mm A1 mini volume. No compatible slicer or physical printer was available, so no 0.12 mm-layer toolpaths, hole fit, support behavior, load test or physical hanging test were verified.

## Validation and sources

`Validation/validation.csv` summarizes dimensions, sampled thickness, overlaps, mass estimates, balance, components and STL hashes. `Validation/validation.json` includes per-piece details, provenance and infant local test data. The flexible-thread model assumes 0.4–0.8 mm thread, contact offsets and 10–30% infill; actual hanging depends on print, thread and knots. C1, C2 and mandible have notable simulated rotations documented as presentation concerns.

The source-specific Creative Commons notices and permitted uses are in `ATTRIBUTION.md` and `Sources/`. Original source meshes and all historical versions are stored separately in the repository.
