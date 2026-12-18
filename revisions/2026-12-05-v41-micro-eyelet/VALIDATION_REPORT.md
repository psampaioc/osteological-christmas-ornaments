# Micro Eyelet v4.1 — validation report

Generated UTC: 2026-12-05T10:12:33.461698+00:00

20 STL ornaments: 19 pass the stated digital screen; 1 requires structural review. All 20 are provided for inspection.

## Eyelet and reconstruction

V4.1 replaces only the eyelet at each saved v4 placement and reconstructs the same bone from its original source, recorded transform and scale; no placement search or acquisition is repeated. The original source hash, bone bounds and volume are checked against v4. Exactly one eyelet is fused to each bone. The filleted eyelet has nominal OD 5.0 mm, minimum ID 2.0 mm, 1.5 mm radial wall at the unfilleted midplane, 2.0 mm depth, 0.35 mm front/rear fillets, 0.7 mm nominal embedment, a 4.1 mm rounded foot and no exposed stem. The fillets widen both face entrances to 2.7 mm and leave a nominal 0.8 mm radial flat at each face. A 1.99 mm bore probe and a 0.8 mm-diameter, 20 mm-long straight local thread-access probe were checked in each reimported STL; bone intrusion into the nominal 2 mm bore was checked in v4 and the bone/transform are unchanged. Polygonal approximation and printer tolerances can reduce the physical hole.

## Structural review

- **Infant cranium (13 months)**: sampled anatomy below 0.4 mm may disappear with a 0.4 mm nozzle; at least 5% of sampled chords below 0.8 mm; fine anatomy requires slicer inspection; local substrate chord under 1.5 mm; root strength requires review; infant bridge has very small main-shell overlap; strength requires review

All 20 ornaments are single fused STLs and require no assembly or glue; printed supports, if used, must be removed. The infant cranium is a 13-month specimen. Its source had two shells separated by approximately 0.193 mm after scaling. A 0.55 mm radius sphere was united at their nearest points (about 0.643 mm³ net added volume), producing one watertight component. The bridge overlaps the thin main skull shell by only about 0.0026 mm³; this and the local attachment thickness make its physical strength uncertain.

## Presentation review

- **atlas_C1**: predicted free-thread rotation up to 44.9° from the source display pose; inspect the hanging render for recognizability. This is a cosmetic/orientation issue, distinct from root strength.
- **axis_C2**: predicted free-thread rotation up to 48.1° from the source display pose; inspect the hanging render for recognizability. This is a cosmetic/orientation issue, distinct from root strength.
- **mandible**: predicted free-thread rotation up to 62.9° from the source display pose; inspect the hanging render for recognizability. This is a cosmetic/orientation issue, distinct from root strength.

## Dimensions, mass, balance and mesh results

`Validation/validation.csv` lists bone width, height, depth and volume; sampled minimum and 5th-percentile anatomy chord; local attachment substrate chord; actual eyelet intersection; bore checks; estimated mass at 20% infill; support point, centre of mass, inclination and 3D rotation; mesh checks and complete model bounds. Detailed transforms, attempts, all 10/20/30% infill estimates and bridge metrics are in `Validation/validation.json`. Thickness is sampled and is not an exhaustive minimum.

Thread balance uses the upper inner bore contact, 0.4–0.8 mm flexible thread, contact offsets of ±0.1 mm in the eyelet plane and ±0.4 mm along its depth, and a shell-equivalent model with 10–30% infill. It assumes frictionless free rotation, without knot or support effects. Long-axis inclination and 3D roll are reported separately.

## Bambu Lab A1 mini

All complete pieces fit the conservative 160 mm envelope inside the 180 × 180 × 180 mm build volume. The 1.5 mm midplane radial wall is 3.75 stock 0.4 mm nozzle widths; the fillets leave a nominal 0.8 mm radial flat at each outer face, approximately two nozzle widths. A 2 mm depth corresponds to approximately 16.7 nominal 0.12 mm layers when aligned with printer Z; an actual slicer must determine the discrete layers. Start with the eyelet plane parallel to the build plate if feasible, then inspect first-layer contact and supports for the anatomy.

No compatible slicer was available; no Bambu Studio toolpaths, physical print, hole fit, attachment strength or hanging test were performed. Some anatomical features are thinner than 0.4 mm and may not survive the stock nozzle.

## Sources

See `ATTRIBUTION.md` for source-specific Creative Commons terms, credits and modifications. Prior versions are preserved in the repository under `revisions/`.
