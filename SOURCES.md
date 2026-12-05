# Source register

The v4.1 refinement reuses the 20 source STL meshes acquired for prior revisions, now preserved byte-for-byte in `sources/originals/`. Each active ornament retains the recorded v4 transform; source geometry is reconstructed only to replace the overlapping eyelet without cutting bone. The current infant model additionally has the documented local bridge and eyelet backing. Acquisition paths, hashes and source metadata are preserved in `provenance/` and the v4 QA records; no new model acquisition is needed when those originals are available.

## BoneHub CT meshes — 18 ornaments

The 18 individual anatomical models are from BoneHub's *Visible-Human-3d-Models* dataset, revision `9cdfccfc74a42ea657c2adf055513e6371239f49`: https://huggingface.co/datasets/BoneHub/visible-human-3d-models/tree/9cdfccfc74a42ea657c2adf055513e6371239f49. The dataset states CC BY 4.0. Alavi, S. H., & Asseln, M. (2026), https://doi.org/10.57967/hf/10464. Related source: Andreassen et al. (2023), *Scientific Data* 10, 34, https://doi.org/10.1038/s41597-022-01905-2. The sacrum source includes coccyx; the adult cranial source combines maxilla and cranium.

## Sphenoid

BodyParts3D / Database Center for Life Science, `BodyParts3D_FJ6485_Sphenoid_bone.stl`: https://commons.wikimedia.org/wiki/File:BodyParts3D_FJ6485_Sphenoid_bone.stl. Wikimedia Commons describes the file as CC BY-SA 2.1 JP. The prior Cults listing was not the file used in this collection.

## Infant cranium, 13 months

Nevit Dilmen, *3DPX-003169 Baby cranium, 13m*: https://commons.wikimedia.org/wiki/File:3DPX-003169_Baby_cranium_NevitDilmen.stl. Wikimedia Commons lists CC BY-SA 3.0. This source is a 13-month infant cranium, not a neonatal skull. Its historically named local source file `20_newborn_skull.stl` is preserved byte-for-byte in `sources/originals/20_infant_cranium_13_months.stl`; active labels and exports use `infant_cranium_13_months`. The v4 model adds a local bridge between the two source shells; the later reinforced infant adds a larger local bridge and eyelet backing, as described in the validation report. The previously researched Printables listing was not the file used.

See [ATTRIBUTION.md](ATTRIBUTION.md) for links to license terms, derivative changes and credits. The archived and v4 STLs retain the respective source terms; the repository MIT license applies to project code and original design, not to third-party anatomy.
