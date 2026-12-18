# Attribution and license record for versioned assets

## BoneHub anatomical meshes and derivatives

Alavi, S. H. and Asseln, M., *Visible-Human-3d-Models* dataset, https://doi.org/10.57967/hf/10464, snapshot `9cdfccfc74a42ea657c2adf055513e6371239f49`. Dataset license: Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/. Source: https://huggingface.co/datasets/BoneHub/visible-human-3d-models/tree/9cdfccfc74a42ea657c2adf055513e6371239f49 . Individual mesh paths and SHA-256 hashes appear in the per-piece QA JSON. V4 and v4.1 derivatives have been uniformly scaled, rotated and fused with a closed eyelet; v4.1 replaces the eyelet at the saved transform. Archived derivatives use earlier hooks. Some rendered previews simplify the surface for display.

## Active sphenoid — UCSF scan (2026-12-14)

“Sphenoid Bone”, SBCVL_UCSF, https://sketchfab.com/3d-models/sphenoid-bone-9d99fb27345e4fd9ad636f1908f1a97e . 3D scanning, mesh postprocessing/sculpting and texturing: Roberto Rodriguez Rubio, MD. Source license: Creative Commons Attribution 4.0, https://creativecommons.org/licenses/by/4.0/ . This project imported the user's original DAE, locally repaired a minute opening, removed two detached micro-fragments, resized and reoriented the bone, added a closed eyelet, and generated slicer supports. Source files and textures are in `sources/originals/ucsf-sphenoid/`; details are in `revisions/2026-12-14-esfenoide-ucsf/README.md`.

## Sphenoid

BodyParts3D, Database Center for Life Science (DBCLS), `BodyParts3D_FJ6485_Sphenoid_bone.stl`, https://commons.wikimedia.org/wiki/File:BodyParts3D_FJ6485_Sphenoid_bone.stl. The file's Commons metadata states CC BY-SA 2.1 Japan, https://creativecommons.org/licenses/by-sa/2.1/jp/. This project's v4 and v4.1 derivatives are uniformly scaled, rotated and fused with a closed eyelet. The applicable share-alike license applies to the derivative.

## Infant cranium

Nevit Dilmen, *3DPX-003169 Baby cranium, 13m*, https://commons.wikimedia.org/wiki/File:3DPX-003169_Baby_cranium_NevitDilmen.stl. The file's Commons metadata states CC BY-SA 3.0 Unported, https://creativecommons.org/licenses/by-sa/3.0/. This project's v4 and v4.1 derivatives are uniformly scaled, rotated and fused with a closed eyelet. The applicable share-alike license applies to the derivative. This is a 13-month specimen rather than a neonatal specimen. The v4 derivative adds a small local sphere connecting two original shells. The later reinforced infant derivative adds a larger local bridge and a small backing beneath the eyelet, as documented in its QA record.

## Other assets

The project's original eyelet and historical hook designs, scripts and documentation use the repository's [MIT license](LICENSE) unless otherwise identified. Third-party anatomical models, derivatives and renders retain their individual terms above; the MIT license does not supersede those terms. The earlier supplied hook is retained as versioned reference. The 20 original third-party meshes are included byte-for-byte in `sources/originals/` with their source-specific terms and provenance; the infant source is renamed without altering its contents.

## Complete-pelvis addition (2026-12-07)

The right hip is a further BoneHub Visible-Human-3d-Models segmentation (Alavi & Asseln, 2026, DOI 10.57967/hf/10464), pinned source and CC BY 4.0 terms as documented in [SOURCES.md](SOURCES.md). The complete-pelvis derivative combines this right hip with the previously attributed left hip and sacrum, preserving common CT registration and adding connectors and an eyelet. The adult complete skull combines the previously attributed BoneHub cranium and mandible with permanent connectors; the standalone jaw ornament eyelet is not included.

## Minimal recovery, 2026-12-09

The active infant derivative reconstructs the earlier attributed version at 1.2 times its anatomical dimensions, retaining its earlier local bridge and eyelet backing, with two small jaw connections and bore clearance cuts. It remains subject to CC BY-SA 3.0. The earlier BodyParts3D sphenoid derivative remains subject to CC BY-SA 2.1 Japan; the current UCSF-derived sphenoid is CC BY 4.0 as credited above. The combined pelvis and adult skull retain the BoneHub CC BY 4.0 attribution above. Reports, images and archives may contain these derivatives; the individual third-party terms continue to apply.
