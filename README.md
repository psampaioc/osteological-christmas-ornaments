# Osteological Christmas ornaments — Micro Eyelet v4.1

Twenty anatomical ornaments, each a single fused STL with a closed eyelet for 0.4–0.8 mm thread. V4.1 refines the existing v4 eyelet in place: 5.0 mm maximum outer diameter, 2.0 mm minimum bore, 1.5 mm radial wall at the midplane, 2.0 mm axial depth, 0.35 mm front and rear fillets, and a broad integrated root without a stem. The fillets widen each bore entrance to 2.7 mm and leave a nominal 0.8 mm radial flat at the faces.

![V4.1 femur attachment](revisions/2026-12-05-v41-micro-eyelet/closeups/femur_attachment.png)

[Updated catalogue](revisions/2026-12-05-v41-micro-eyelet/catalogue/catalogue_front.png) · [Simulated hanging](revisions/2026-12-05-v41-micro-eyelet/catalogue/catalogue_hanging_front.png) · [V4 versus v4.1 comparison](revisions/2026-12-05-v41-micro-eyelet/comparison/femur_eyelet_v4_vs_v41.png) · [Validation report](revisions/2026-12-05-v41-micro-eyelet/VALIDATION_REPORT.md)

The individual current STLs are in [`assets/ornaments/`](assets/ornaments/); the single eyelet test coupon is in the v4.1 revision directory. Each ornament is a single fused piece, with no assembly or glue required. Supports may need removal after printing.

## Targeted reproduction

The active refinement reuses each original bone, the exact recorded v4 pose, scale and eyelet transform. It reconstructs the same bone surface only because removing the fused old eyelet directly could also cut away overlapping anatomy; it does not search for new attachment points or re-acquire models. The source filenames, including the historic infant source name, remain unchanged; the output is correctly named `infant_cranium_13_months`.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python generate_eyelet_v41.py
python render_eyelet_v41.py
python refine_eyelet_v41.py --only femur --only sacrum --only talus
python refine_eyelet_v41.py
python render_collection_v41.py
python render_eyelet_details_v41.py
python render_thread_hanging_v41.py
python render_femur_comparison_v41.py
python render_eyelet_comparisons_v41.py
python deliver_eyelet_v41.py
```

The builder writes the ZIP outside the git working tree. Source terms and identifiers are in [ATTRIBUTION.md](ATTRIBUTION.md), [SOURCES.md](SOURCES.md) and `provenance/`; missing originals must be obtained under their recorded terms. Previous v4 and hook STLs, scripts, reports and renderings remain in `revisions/`.

## Printability and review

All current STL bounds fit the Bambu Lab A1 mini's 180 mm build volume. The 2 mm bore and local 0.8 mm thread-access corridor are checked digitally. The 0.8 mm face land is approximately two stock 0.4 mm nozzle widths; inspect the actual 0.12 mm layer toolpaths, supports and first-layer contact in Bambu Studio. A geometry pass does not establish slicer acceptance, physical hole fit or strength.

The **infant cranium (13 months)** remains a structural REVIEW item: its source had two separate thin shells; the small bridge joining them has only about 0.0026 mm³ overlap with the main shell, and the eyelet's sampled local supporting chord is about 0.42 mm. Its one-piece STL needs a physical test or a stronger local bridge before relying on it. Some other fine anatomical details may be below nozzle resolution. The mandible and some vertebrae have substantial simulated hanging rotation, recorded separately as presentation concerns.

## Engineering records

[Engineering journal](ENGINEERING_JOURNAL.md) · [Design decisions](DESIGN_DECISIONS.md) · [Changelog](CHANGELOG.md) · [Agent instructions](AGENTS.md) · [Attribution](ATTRIBUTION.md) · [Sources](SOURCES.md)

Anatomical derivatives and renderings retain source-specific CC BY and CC BY-SA terms. The [MIT license](LICENSE) applies to project code and original eyelet geometry, not to third-party anatomy.
