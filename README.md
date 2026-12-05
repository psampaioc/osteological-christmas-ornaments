# Osteological Christmas ornaments — Micro Eyelet v4

Twenty ornaments made from existing anatomical meshes, scaled uniformly and fused directly to a single closed eyelet for hanging from 0.4–0.8 mm thread. The active design has a 5.0 mm outer diameter, 2.0 mm nominal bore, 1.5 mm radial wall, 2.4 mm depth and no exposed stem. The separate infant specimen is a **13-month infant cranium**.

![Eyelet on the femur](revisions/2026-12-04-v4-micro-eyelet/closeups/femur_attachment.png)

[Front catalogue](revisions/2026-12-04-v4-micro-eyelet/catalogue/catalogue_front.png) · [Simulated hanging catalogue](revisions/2026-12-04-v4-micro-eyelet/catalogue/catalogue_hanging_front.png) · [Previous vs v4 femur](revisions/2026-12-04-v4-micro-eyelet/femur_v3_vs_v4.png) · [Validation report](revisions/2026-12-04-v4-micro-eyelet/VALIDATION_REPORT.md)

Individual v4 files are in [`assets/ornaments/`](assets/ornaments/). The one eyelet test coupon is in the v4 revision directory. Reports identify structural REVIEW items and separately describe cosmetic orientation concerns. Legacy open-hook STLs, scripts, visual evidence and reports are archived under `revisions/` and are not the current design.

## Reproduction

Use the previously acquired original meshes in `input/originals/` and the existing provenance records. The infant's source filename is historically `20_newborn_skull.stl`; its export and labels use `infant_cranium_13_months`. The active pipeline never uses the archived ornament STLs as anatomical inputs.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python generate_eyelet_v4.py
python produce_eyelet_v4.py --only femur
python produce_eyelet_v4.py
python rerender_v4.py
python render_eyelet_details_v4.py
python render_thread_hanging_v4.py
python render_femur_comparison_v4.py
python deliver_eyelet_v4.py
```

The builder writes a ZIP outside the git working tree. Original sources and their licenses are identified in [ATTRIBUTION.md](ATTRIBUTION.md), [SOURCES.md](SOURCES.md) and `provenance/`; download any missing source directly under its recorded terms. The archived femur STL is used only for the comparison image.

## Printing and validation

The complete model bounds are screened against a 160 mm practical envelope, within the Bambu Lab A1 mini's 180 mm build volume. The design is intended for its 0.4 mm nozzle and 0.12 mm layers. Try positioning the eyelet plane parallel to the build plate and inspect first-layer contact and anatomical supports in Bambu Studio. A geometry pass does not establish slicer toolpaths, hole fit, attachment strength or physical print performance. The sampled anatomy thickness is not an exhaustive minimum.

The infant cranium contains a small added bridge joining its original two shells. Its very thin shell and small bridge overlap are a structural REVIEW item. The mandible and some vertebrae have substantial simulated hanging rotation; those are described as presentation concerns, not a separate structural failure.

## Engineering records

- [Engineering journal](ENGINEERING_JOURNAL.md)
- [Design decisions](DESIGN_DECISIONS.md)
- [Changelog](CHANGELOG.md)
- [Agent instructions](AGENTS.md)
- [Source attribution and license terms](ATTRIBUTION.md)
- [Source acquisition notes](SOURCES.md)

The anatomical derivatives and renderings have source-specific Creative Commons terms, including share-alike requirements for the sphenoid and infant cranium; see [ATTRIBUTION.md](ATTRIBUTION.md). Project code and original eyelet geometry are licensed under [MIT](LICENSE).
