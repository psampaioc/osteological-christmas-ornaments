# Osteological Christmas ornaments

This project makes small anatomical Christmas-tree ornaments from existing CT-derived meshes. Each bone is uniformly scaled and fused with an open, printable hook. The target collection contains 20 bones and skull models; the available infant cranium is from a 13-month-old specimen. A cyclopia skull and display stand are outside the collection.

![The 7 mm hook with a simulated branch](revisions/2026-12-04-legacy-7mm/canonical_views_branch.png)

The corrected hook has a 7 mm outer diameter, a 4 mm inner diameter, a 2.5 mm opening in the lower-right quadrant and a continuous upper arc. It is an independent reconstruction of the supplied legacy hook concept. The earlier upward-opening miniature hook is preserved as a documented revision, and is superseded.

[Previous run's front catalogue](revisions/2026-12-04-upward-hook/catalogue_front.png) · [Earlier femur comparison](revisions/2026-12-04-upward-hook/femur_previous_vs_revised.png) · [Prior validation](revisions/2026-12-04-upward-hook/VALIDATION_REPORT.md)

## Reproduction

Use Python 3 and the dependencies in `requirements.txt`. Acquisition and usage terms for third-party inputs must be checked first. Source records, including the BoneHub pinned revision and external model credits, are described in [SOURCES.md](SOURCES.md) and [ENGINEERING_JOURNAL.md](ENGINEERING_JOURNAL.md). Place the required existing STLs under `input/originals/` using the names in `collection.csv`; the external source models are not fetched by `fetch_atlas.py`.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python fetch_atlas.py
python generate_legacy_mini_hook.py
python render_canonical_hook.py
python refine_v3.py --only femur
python refine_v3.py
```

The pipeline scales only the anatomical model, searches root locations, checks overlap and branch insertion, runs Manifold3D union, and records mesh, dimension, mass and balance information. Geometry screening is not a slicer check or physical strength test. The Bambu Lab A1 mini envelope is 180 mm per axis; inspect each STL, supports, small features and actual toolpaths in Bambu Studio before printing. Print the 7 mm coupon to assess the real branch fit.

## Engineering records

- [Engineering journal](ENGINEERING_JOURNAL.md)
- [Design decisions](DESIGN_DECISIONS.md)
- [Changelog](CHANGELOG.md)
- [Agent instructions](AGENTS.md)
- [Sources and licensing](SOURCES.md)

Representative prior-run BoneHub derivative images: Alavi and Asseln, *Visible-Human-3d-Models* dataset, CC BY 4.0, https://doi.org/10.57967/hf/10464; scaled, reoriented and fused to a hook. The historical catalogue also depicts BodyParts3D/DBCLS sphenoid (CC BY-SA 2.1 JP; https://commons.wikimedia.org/wiki/File:BodyParts3D_FJ6485_Sphenoid_bone.stl) and Nevit Dilmen's *Baby cranium, 13m* (CC BY-SA 3.0; https://commons.wikimedia.org/wiki/File:3DPX-003169_Baby_cranium_NevitDilmen.stl). See the linked file pages for full license terms. The catalogue images depict modified, scaled models.

The tracked [attribution record](ATTRIBUTION.md) identifies source-specific license terms and changes. The final package includes all 20 individual STLs, 7 mm coupon, catalogues and detailed validation; models identified as REVIEW need further design or print assessment. A branch-insertion sweep checks a short, finite region around the hook; branch curvature and surrounding geometry still need physical testing.

Individual license-checked derivatives are versioned in [`assets/ornaments/`](assets/ornaments/). Consult the corrected [validation report](revisions/2026-12-04-legacy-7mm/VALIDATION_REPORT.md) before choosing a file.

[Compare the original and corrected femur at the same scale](revisions/2026-12-04-legacy-7mm/femur_previous_vs_corrected.png).
