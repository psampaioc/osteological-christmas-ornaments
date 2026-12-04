# Osteological ornaments

Automated preparation of anatomical miniature ornaments from existing 3D meshes, using a fixed-size open-ring hook fused to a scaled bone. The initial candidate list contains 20 bones; exact source labels, rights and geometry must be verified before use.

- `collection.csv`: target dimensions and attachment preferences.
- `SOURCES.md`: source and attribution register.
- `fetch_atlas.py`: strict lookup and download helper for BoneHub candidates.
- `input/hook_v2.stl`: canonical hook; do not scale it with the bone.
- `input/hook_v2_test_coupon.stl`: print-test coupon.
- `input/hook_v2.scad`: editable parametric source.
- `qa/hook_mesh_audit.json`: baseline geometric validation of the hook and coupon, not a physical test.
- `AGENTS.md`: full implementation and acceptance criteria.

Run from this directory after installing the root requirements: `python fetch_atlas.py`. The final fusion pipeline remains to be implemented and run. No final fused anatomical ornament STLs are included.
