# Source register

The v4.1 refinement reuses the 20 source STL meshes acquired for prior revisions, now preserved byte-for-byte in `sources/originals/`. Each active ornament retains the recorded v4 transform; source geometry is reconstructed only to replace the overlapping eyelet without cutting bone. The current infant model additionally has the documented local bridge and eyelet backing. Acquisition paths, hashes and source metadata are preserved in `provenance/` and the v4 QA records; those originals remain available as historical sources; the UCSF sphenoid described below was subsequently acquired.

## BoneHub CT meshes — 18 ornaments

The 18 individual anatomical models are from BoneHub's *Visible-Human-3d-Models* dataset, revision `9cdfccfc74a42ea657c2adf055513e6371239f49`: https://huggingface.co/datasets/BoneHub/visible-human-3d-models/tree/9cdfccfc74a42ea657c2adf055513e6371239f49. The dataset states CC BY 4.0. Alavi, S. H., & Asseln, M. (2026), https://doi.org/10.57967/hf/10464. Related source: Andreassen et al. (2023), *Scientific Data* 10, 34, https://doi.org/10.1038/s41597-022-01905-2. The sacrum source includes coccyx; the adult cranial source combines maxilla and cranium.

## Active sphenoid — UCSF scan, 2026-12-14

SBCVL_UCSF, “Sphenoid Bone”, https://sketchfab.com/3d-models/sphenoid-bone-9d99fb27345e4fd9ad636f1908f1a97e. 3D scanning, mesh postprocessing/sculpting and texturing: Roberto Rodriguez Rubio, MD. CC BY 4.0. User-provided original DAE and texture files are preserved under `sources/originals/ucsf-sphenoid/`. The prior BodyParts3D mesh below remains in history and is not the active 03 sphenoid. See `revisions/2026-12-14-esfenoide-ucsf/README.md` for repair and print limitations.

## Sphenoid

BodyParts3D / Database Center for Life Science, `BodyParts3D_FJ6485_Sphenoid_bone.stl`: https://commons.wikimedia.org/wiki/File:BodyParts3D_FJ6485_Sphenoid_bone.stl. Wikimedia Commons describes the file as CC BY-SA 2.1 JP. The prior Cults listing was not the file used in this collection.

## Infant cranium, 13 months

Nevit Dilmen, *3DPX-003169 Baby cranium, 13m*: https://commons.wikimedia.org/wiki/File:3DPX-003169_Baby_cranium_NevitDilmen.stl. Wikimedia Commons lists CC BY-SA 3.0. This source is a 13-month infant cranium, not a neonatal skull. Its historically named local source file `20_newborn_skull.stl` is preserved byte-for-byte in `sources/originals/20_infant_cranium_13_months.stl`; active labels and exports use `infant_cranium_13_months`. The v4 model adds a local bridge between the two source shells; the later reinforced infant adds a larger local bridge and eyelet backing, as described in the validation report. The previously researched Printables listing was not the file used.

See [ATTRIBUTION.md](ATTRIBUTION.md) for links to license terms, derivative changes and credits. The archived and v4 STLs retain the respective source terms; the repository MIT license applies to project code and original design, not to third-party anatomy.

## Right hip for the complete pelvis — 2026-12-07

The full-pelvis candidate additionally uses BoneHub `01_Male/LOWER_EXTREMITY_RIGHT/HIP_RIGHT.stl` from the same pinned dataset and CC BY 4.0 terms described above. Source URL: https://huggingface.co/datasets/BoneHub/visible-human-3d-models/resolve/9cdfccfc74a42ea657c2adf055513e6371239f49/visible_human_3d_models/CT/Mesh/01_Male/LOWER_EXTREMITY_RIGHT/HIP_RIGHT.stl . The byte-for-byte source is `sources/originals/21_hip_right_for_pelvis.stl`, SHA-256 `9f4d7253b0aad2ab861f09c963f19db5c91f74ebb0df56d2a08aade56dd2473d`. The left and right hip and sacrum preserve their common source registration in the complete-pelvis derivative; locally fused connectors and an eyelet were added.
