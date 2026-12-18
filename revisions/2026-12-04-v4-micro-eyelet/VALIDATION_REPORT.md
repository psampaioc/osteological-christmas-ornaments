# Micro Eyelet v4 — validation report

Generated UTC: 2026-12-04T20:07:02.586882+00:00

20 STL ornaments: 19 pass the stated digital screen; 1 requires structural review. All 20 are provided for inspection.

## Eyelet and reconstruction

Each result was built from its original, unmodified anatomical source mesh. Exactly one v4 eyelet was unioned directly to each bone. The old open hooks are not inputs to these STLs. Nominal eyelet OD 5.0 mm, ID 2.0 mm, wall 1.5 mm, depth 2.4 mm, ring embedment 0.7 mm, rounded foot width 4.1 mm, no exposed stem. The nominal 2 mm bore was checked for bone intrusion; a 1.99 mm cylinder was checked against the final reimported STL. A 0.8 mm-diameter, 20 mm-long straight local thread-access corridor was also checked in the reimported STL. Polygonal approximation and printer tolerances can reduce the physical hole.

## Structural review

- **Infant cranium (13 months)**: sampled anatomy below 0.4 mm may disappear with a 0.4 mm nozzle; at least 5% of sampled chords below 0.8 mm; fine anatomy requires slicer inspection; infant bridge has very small intersection with the thin main skull shell; physical joining strength is uncertain; sampled local attachment chord is under 1.5 mm; root strength requires review

The infant cranium is a 13-month specimen. Its source had two shells separated by approximately 0.193 mm after scaling. A 0.55 mm radius sphere was united at their nearest points (about 0.643 mm³ net added volume), producing one watertight component. The bridge overlaps the thin main skull shell by only about 0.0026 mm³; this and the local attachment thickness make its physical strength uncertain.

## Presentation review

- **atlas_C1**: predicted free-thread rotation up to 44.9° from the source display pose; inspect the hanging render for recognizability. This is a cosmetic/orientation issue, distinct from root strength.
- **axis_C2**: predicted free-thread rotation up to 48.1° from the source display pose; inspect the hanging render for recognizability. This is a cosmetic/orientation issue, distinct from root strength.
- **mandible**: predicted free-thread rotation up to 62.9° from the source display pose; inspect the hanging render for recognizability. This is a cosmetic/orientation issue, distinct from root strength.

## Dimensions, mass, balance and mesh results

`Validation/validation.csv` lists bone width, height, depth and volume; sampled minimum and 5th-percentile anatomy chord; local attachment substrate chord; actual eyelet intersection; bore checks; estimated mass at 20% infill; support point, centre of mass, inclination and 3D rotation; mesh checks and complete model bounds. Detailed transforms, attempts, all 10/20/30% infill estimates and bridge metrics are in `Validation/validation.json`. Thickness is sampled and is not an exhaustive minimum.

Thread balance uses the upper inner bore contact, 0.4–0.8 mm flexible thread, contact offsets of ±0.1 mm in the eyelet plane and ±0.4 mm along its depth, and a shell-equivalent model with 10–30% infill. It assumes frictionless free rotation, without knot or support effects. Long-axis inclination and 3D roll are reported separately.

## Bambu Lab A1 mini

All complete pieces fit the conservative 160 mm envelope inside the 180 × 180 × 180 mm build volume. The 1.5 mm eyelet wall corresponds to 3.75 times the stock 0.4 mm nozzle diameter, and 2.4 mm depth corresponds to 20 nominal 0.12 mm layers when that depth is placed along the printer Z axis. Starting orientation: eyelet plane parallel to the build plate if feasible, then use supports or a stable supported orientation for the anatomy as required. Check the actual first-layer contact and support placement in the slicer.

No compatible slicer was available; no Bambu Studio toolpaths, physical print, hole fit, attachment strength or hanging test were performed. Some anatomical features are thinner than 0.4 mm and may not survive the stock nozzle.

## Sources

See `ATTRIBUTION.md` for source-specific Creative Commons terms, credits and modifications. Prior versions are preserved in the repository under `revisions/`.
