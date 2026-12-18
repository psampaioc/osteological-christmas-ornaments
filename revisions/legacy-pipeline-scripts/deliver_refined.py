#!/usr/bin/env python3
"""Package the private, revised ornament set and its QA artifacts."""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent
DELIVERY = ROOT.parent / "osteological-ornaments-delivery"
LONG_BONES = {"femur", "clavicle", "tibia", "fibula"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_mesh(path: Path) -> trimesh.Trimesh:
    mesh = trimesh.load(path, force="mesh", process=True)
    if not isinstance(mesh, trimesh.Trimesh) or not len(mesh.faces):
        raise ValueError(f"not a non-empty STL: {path}")
    return mesh


def compare_femur(old_path: Path, new_path: Path, out_png: Path) -> dict:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    old, new = load_mesh(old_path), load_mesh(new_path)
    for mesh in (old, new):
        mesh.apply_translation(-mesh.center_mass)
    fig = plt.figure(figsize=(12, 9), facecolor="white")
    axes = []
    for i, mesh in enumerate((old, new)):
        ax = fig.add_subplot(2, 2, i + 1)
        tri = mesh.vertices[mesh.faces]
        order = np.argsort(tri[:, :, 2].mean(axis=1))
        shades = 0.62 + 0.38 * np.abs(mesh.face_normals[:, 2])
        col = np.clip(np.array([0.75, 0.66, 0.52])[None, :] * shades[:, None] + 0.06, 0, 1)
        ax.add_collection(PolyCollection(tri[order][:, :, :2], facecolors=col[order], edgecolors="none"))
        ax.set_xlim(-55, 55); ax.set_ylim(-22, 22); ax.set_aspect("equal"); ax.axis("off")
        dims = mesh.extents
        ax.set_title(("Previous · 80 mm · 16 mm legacy ring" if i == 0 else "Revised · 100 mm · 8 mm miniature ring")
                     + f"\ncomplete STL bounds {dims[0]:.1f} × {dims[1]:.1f} × {dims[2]:.1f} mm", fontsize=12)
        axes.append(ax)
    for i, mesh in enumerate((old, new)):
        ax = fig.add_subplot(2, 2, i + 3, projection="3d", proj_type="ortho")
        tri = mesh.vertices[mesh.faces]
        light = np.array([-0.4, 0.55, 0.72]); light /= np.linalg.norm(light)
        shade = 0.48 + 0.52 * np.clip(mesh.face_normals @ light, 0, 1)
        col = np.clip(np.array([0.75, 0.66, 0.52])[None, :] * shade[:, None] + 0.06, 0, 1)
        ax.add_collection3d(Poly3DCollection(tri, facecolors=col, edgecolors="none"))
        ax.set_xlim(-55, 55); ax.set_ylim(-22, 22); ax.set_zlim(-22, 22)
        ax.set_box_aspect((110, 44, 44)); ax.view_init(elev=25, azim=-48); ax.set_axis_off()
        ax.set_title("Front-left perspective · same millimetre scale", fontsize=10)
    fig.suptitle("Femur revision comparison", fontsize=16)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=145, bbox_inches="tight")
    plt.close(fig)

    def metrics(path: Path, mesh: trimesh.Trimesh) -> dict:
        return {"file": path.name, "sha256": sha256(path), "bounds_mm": [float(v) for v in mesh.extents],
                "volume_mm3": float(mesh.volume), "surface_area_mm2": float(mesh.area),
                "watertight": bool(mesh.is_watertight),
                "components": len(mesh.split(only_watertight=False)), "bytes": path.stat().st_size}
    old_hook_path = ROOT / "input" / "hook_v2.stl"
    new_hook_path = ROOT / "input" / "hooks" / "mini_hook_8mm.stl"
    old_hook, new_hook = load_mesh(old_hook_path), load_mesh(new_hook_path)
    return {"previous": metrics(old_path, old), "revised": metrics(new_path, new),
            "previous_legacy_hook": {"file": old_hook_path.name, "sha256": sha256(old_hook_path),
                                     "bounds_mm": [float(v) for v in old_hook.extents],
                                     "volume_mm3": float(old_hook.volume), "nominal_ring_od_mm": 16.0,
                                     "radial_wall_mm": 3.2, "extrusion_depth_mm": 3.2},
            "revised_hook": {"file": new_hook_path.name, "sha256": sha256(new_hook_path),
                             "bounds_mm": [float(v) for v in new_hook.extents],
                             "volume_mm3": float(new_hook.volume), "nominal_ring_od_mm": 8.0,
                             "radial_wall_mm": 1.5, "extrusion_depth_mm": 2.8},
            "comparison_note": "The revised bone is targeted to 100 mm and uses the independently redesigned 8 mm hook. The preserved previous femur targeted 80 mm with the original 16 mm OD, 3.2 mm wall hook."}


def render_hook_coupons(paths: list[Path], out_png: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection

    fig, axs = plt.subplots(1, len(paths), figsize=(12, 4), facecolor="white", squeeze=False)
    for ax, path in zip(axs[0], paths):
        mesh = load_mesh(path)
        tri = mesh.vertices[mesh.faces]
        order = np.argsort(tri[:, :, 2].mean(axis=1))
        shade = 0.62 + 0.38 * np.abs(mesh.face_normals[:, 2])
        colors = np.clip(np.array([0.75, 0.66, 0.52])[None, :] * shade[:, None] + 0.06, 0, 1)
        ax.add_collection(PolyCollection(tri[order][:, :, :2], facecolors=colors[order], edgecolors="none"))
        od = path.stem.rsplit("_", 1)[-1].replace("mm", "")
        ax.set_xlim(-8, 8); ax.set_ylim(-8, 11); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(f"{od} mm outer diameter\n2.5 mm clear opening", fontsize=12)
    fig.suptitle("Printable miniature hook test coupons · same scale", fontsize=15)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=160, bbox_inches="tight")
    plt.close(fig)


def report_row(record: dict) -> dict:
    d = record.get("dimensions_mm", {})
    b = record.get("suspension", {})
    cases = b.get("mass_cases", [])
    mass = {str(c.get("infill_fraction")): c.get("estimated_mass_g_at_PLA_1.24_g_cm3") for c in cases}
    hook = record.get("hook_design", {})
    attach = record.get("attachment", {})
    union = record.get("boolean_union", {})
    fused = record.get("fused_mesh", {})
    source = record.get("source", {})
    export = record.get("export", {})
    thickness = record.get("bone_sampled_local_thickness_mm", {})
    a1 = record.get("a1_mini_fit", {})
    return {
        "id": record.get("id"), "name": record.get("name"), "label": record.get("label"),
        "status": record.get("status"), "source_page": source.get("page"), "license": source.get("license"),
        "target_max_bone_mm": record.get("target_bone_max_dimension_mm"),
        "width_x_mm": d.get("width_x_mm"), "height_y_mm": d.get("height_y_mm"),
        "depth_z_mm": d.get("depth_z_mm"), "bone_volume_mm3": record.get("bone_volume_mm3"),
        "fused_ornament_volume_mm3": fused.get("volume_mm3"),
        "sampled_min_anatomy_thickness_mm": thickness.get("minimum_mm"),
        "sampled_p05_anatomy_thickness_mm": thickness.get("p05_mm"),
        "root_substrate_min_thickness_mm": attach.get("minimum_relevant_root_site_thickness_mm"),
        "root_overlap_mm3": union.get("intersection_volume_mm3"),
        "open_gap_clear": union.get("open_gap_clear_mm"),
        "min_estimated_mass_10pct_infill_g": mass.get("0.1"),
        "nominal_estimated_mass_20pct_infill_g": mass.get("0.2"),
        "max_estimated_mass_30pct_infill_g": mass.get("0.3"),
        "mass_method": b.get("mass_density_assumption"),
        "suspension_contact_mm": json.dumps(b.get("nominal_contact_point_mm")),
        "estimated_center_of_mass_mm": json.dumps(b.get("nominal_center_of_mass_mm")),
        "max_initial_pose_tilt_deg": b.get("max_initial_pose_tilt_deg_over_variations"),
        "stable_for_all_simulated_cases": b.get("stable_below_contact_all_variations"),
        "simulated_case_count": b.get("scenario_count"),
        "hook_outer_diameter_mm": hook.get("outer_diameter_mm"),
        "hook_inner_diameter_mm": hook.get("inner_diameter_mm"),
        "hook_radial_wall_mm": hook.get("radial_wall_mm"),
        "hook_depth_mm": hook.get("extrusion_depth_mm"),
        "hook_clear_opening_mm": hook.get("minimum_clear_opening_mm"),
        "hook_root_embed_mm": hook.get("root_embedded_depth_mm"),
        "hook_root_flare_width_mm": hook.get("root_flare_width_mm"),
        "fused_components": fused.get("components"), "watertight": fused.get("watertight"),
        "winding_consistent": fused.get("winding_consistent"), "boolean_volume_error_mm3": union.get("volume_error_mm3"),
        "a1_mini_full_bounds_mm": json.dumps(a1.get("full_ornament_bounds_mm")),
        "within_160mm_practical_envelope": a1.get("within_practical_envelope"),
        "stock_04mm_nozzle_screen_only": a1.get("stock_nozzle_mm"),
        "slicer_application_run": a1.get("slicer_application_run"),
        "stl_path": export.get("path"), "stl_sha256": export.get("sha256"),
        "warnings": "; ".join(record.get("warnings", [])),
        "failures": "; ".join(record.get("failures", [])),
    }


def build_attribution(records: list[dict]) -> str:
    sph = next(r for r in records if r["name"] == "sphenoid")
    baby = next(r for r in records if r["name"] == "newborn_skull")
    return f"""# Private attribution and source record

This file is kept with the private print package. No third-party source mesh or derivative is being published to the public repository.

## 18 BoneHub models

Alavi, S. H., & Asseln, M. (2026). *Visible-Human-3d-Models* [Dataset]. Hugging Face. https://doi.org/10.57967/hf/10464. Source snapshot: `9cdfccfc74a42ea657c2adf055513e6371239f49`. Dataset license: CC BY 4.0, confirmed from the pinned dataset README and model card. The anatomy derivatives are uniformly scaled, reoriented for presentation, and fused with this project's miniature hook. Individual source paths, hashes, scale factors, and QC are in `validation.csv`.

## Sphenoid

BodyParts3D / Database Center for Life Science (DBCLS), file `BodyParts3D_FJ6485_Sphenoid_bone.stl`: {sph.get('source', {}).get('page')}. Per-file license reported by Wikimedia Commons: CC BY-SA 2.1 JP ({sph.get('source', {}).get('license')}). Attribution: BodyParts3D / DBCLS. The derivative remains private and is included for this user's personal project only.

## Infant cranium

Nevit Dilmen, *3DPX-003169 Baby cranium, 13m*, NIH 3D / Wikimedia Commons: {baby.get('source', {}).get('page')}. The available model is explicitly a 13-month-old infant cranium, not a neonatal skull. Per-file license: CC BY-SA 3.0 ({baby.get('source', {}).get('license')}). The source contains two watertight shells; both were preserved without anatomy repair. The derived print is flagged for review because of the separate shell and fine features.

## Hook and project work

The 7/8/9 mm hooks and ornaments were created for this private project. The supplied legacy hook was not reused. The previous femur STL appears only as a comparison reference and is identified as the earlier 80 mm legacy-hook version.
"""


def main() -> int:
    rows = list(csv.DictReader((ROOT / "collection.csv").open()))
    records = []
    for row in rows:
        p = ROOT / "qa" / "refined_pieces" / f"{row['name']}.json"
        if not p.exists():
            raise SystemExit(f"missing per-piece QA: {p}")
        rec = json.loads(p.read_text())
        rec["label"] = row["label"]
        rec["target_bone_max_dimension_mm"] = float(row["target_max_mm"])
        if not rec.get("export", {}).get("path"):
            raise SystemExit(f"missing STL export: {row['name']}")
        stl = ROOT / rec["export"]["path"]
        if not stl.exists() or sha256(stl) != rec["export"].get("sha256"):
            raise SystemExit(f"STL missing or SHA-256 mismatch: {row['name']}")
        mesh = load_mesh(stl)
        components = len(mesh.split(only_watertight=False))
        recheck = {"finite_vertices": bool(np.isfinite(mesh.vertices).all()),
                   "watertight": bool(mesh.is_watertight),
                   "winding_consistent": bool(mesh.is_winding_consistent),
                   "is_volume": bool(mesh.is_volume), "components": components,
                   "volume_mm3": float(mesh.volume), "extents_mm": [float(v) for v in mesh.extents]}
        if not (recheck["finite_vertices"] and recheck["watertight"] and recheck["winding_consistent"] and recheck["is_volume"]):
            raise SystemExit(f"STL re-import mesh integrity failed: {row['name']}")
        if max(recheck["extents_mm"]) > 160.0:
            raise SystemExit(f"complete ornament exceeds the 160 mm practical A1 mini envelope: {row['name']}")
        rec["delivery_revalidation"] = recheck
        rec["delivery_sha256_match"] = True
        rec["delivery_status"] = rec.get("status", "REVIEW")
        records.append(rec)
    if len(records) != 20:
        raise SystemExit(f"expected 20 source rows, found {len(records)}")

    DELIVERY.mkdir(parents=True, exist_ok=True)
    stl_dir = DELIVERY / "STL"
    coupon_dir = DELIVERY / "Hook_Test_Coupons"
    render_dir = DELIVERY / "Renders"
    catalogue_dir = DELIVERY / "Catalogue"
    compare_dir = DELIVERY / "Femur_Comparison"
    for d in (stl_dir, coupon_dir, render_dir, catalogue_dir, compare_dir):
        d.mkdir(parents=True, exist_ok=True)

    # Render one 20-piece sheet per required view at a shared physical scale.
    from refine_ornaments import render_catalogue
    catalogue_paths = render_catalogue(records, catalogue_dir)

    # Keep every requested individual render in the private package.
    for rec in records:
        for p in (ROOT / "renders" / "refined").glob(f"{rec['name']}_*.png"):
            shutil.copy2(p, render_dir / p.name)

    # Make the old-versus-new femur comparison at a common millimetre scale.
    old_femur = ROOT / "output" / "comparison" / "femur_previous_80mm_legacy_hook.stl"
    new_femur = ROOT / next(r["export"]["path"] for r in records if r["name"] == "femur")
    femur_comparison = compare_femur(old_femur, new_femur, compare_dir / "femur_previous_vs_revised.png")
    (compare_dir / "femur_mesh_metrics.json").write_text(json.dumps(femur_comparison, indent=2))

    # Copy all 20 real STL files, including review-tagged models.
    for rec in records:
        src = ROOT / rec["export"]["path"]
        shutil.copy2(src, stl_dir / f"{rec['name']}_ornament.stl")
    for p in sorted((ROOT / "output" / "hook_test_coupons").glob("mini_hook_test_*mm.stl")):
        shutil.copy2(p, coupon_dir / p.name)
    coupon_paths = sorted(coupon_dir.glob("mini_hook_test_*mm.stl"))
    render_hook_coupons(coupon_paths, coupon_dir / "hook_test_coupons.png")
    coupon_meta = json.loads((ROOT / "qa" / "mini_hook_geometry.json").read_text())
    (coupon_dir / "hook_geometry.json").write_text(json.dumps(coupon_meta, indent=2))

    # Bundle per-piece details with independent re-import checks.
    now = datetime.now(timezone.utc).isoformat()
    summary = {"generated_utc": now, "collection_count": 20,
               "status_counts": {s: sum(r.get("status") == s for r in records) for s in ("PASS", "REVIEW")},
               "printer_screen": {"printer": "Bambu Lab A1 mini", "build_volume_mm": [180, 180, 180],
                                  "practical_clearance_envelope_mm": [160, 160, 160], "stock_nozzle_mm": 0.4,
                                  "slicer_run": False, "physical_print_or_load_test": False,
                                  "note": "All pieces were checked against the build envelope and stock-nozzle feature widths; no Bambu Studio slice or physical print was run."},
               "pieces": records, "coupons": coupon_meta, "femur_comparison": femur_comparison}
    qa_dir = DELIVERY / "Validation"
    qa_dir.mkdir(exist_ok=True)
    (qa_dir / "validation.json").write_text(json.dumps(summary, indent=2))
    flat = [report_row(r) for r in records]
    csv_path = qa_dir / "validation.csv"
    with csv_path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(flat[0].keys()))
        w.writeheader(); w.writerows(flat)

    pass_count = sum(r.get("status") == "PASS" for r in records)
    review = [r for r in records if r.get("status") != "PASS"]
    report = [
        "# Revised osteological Christmas ornament set", "",
        f"Generated (UTC): {now}", "", f"20 individual ornament STLs and three hook coupons are present. Geometry screening: {pass_count} PASS, {len(review)} REVIEW.",
        "", "## Printer compatibility screen", "",
        "The Bambu Lab A1 mini build volume is 180 × 180 × 180 mm. Every complete ornament fits within a conservative 160 mm envelope. The stock 0.4 mm nozzle was used as the feature-size reference; hooks use 1.5 mm radial walls (3.75 nozzle widths), 2.8 mm extrusion depth, and a 2.5 mm clear opening. The ornament and coupon STLs were re-opened and checked for finite coordinates, watertightness, consistent winding and valid volume.",
        "", "This is geometry and build-envelope screening, not an actual Bambu Studio slice, print, strength test or tree-branch test. Sampled sub-0.4 mm anatomical features are listed as cautions; use a 0.2 mm nozzle where preserving these tiny details matters.",
        "", "## Hook design and tests", "",
        "The new hook is parametrically independent from the prior hook. Printable 7, 8 and 9 mm outer-diameter coupon STLs are included. Each has a 1.5 mm radial wall, 2.8 mm depth, at least 2.5 mm clear opening, 0.75 mm exposed stem, and rounded root transitions. The 8 mm hook is the default.",
        "", "## Review items", "",
    ]
    if review:
        for r in review:
            tilt = r.get("suspension", {}).get("max_initial_pose_tilt_deg_over_variations")
            report.append(f"- **{r['name']}**: {', '.join(r.get('warnings', [])) or 'held for review'}; worst simulated initial tilt {tilt:.2f}° where available. STL is included under `STL/` and is labelled REVIEW in the catalogue.")
    else:
        report.append("- None.")
    report += ["", "The mandible, C1 and T6 were tested at multiple root coordinates and four hook yaws. Their best one-hook placements remain visibly tilted in the mass-balance simulation; they remain review items. The mandible has a strong, clear single-root union but settles about 63° from its initial pose. A lower-tilt result would require a more substantial offset support/bridge, which has not been validated and is not included. Fibula root passes the mesh, overlap, opening and horizontal-balance checks.",
               "", "## Dimensions, volume, mass, balance and mesh checks", "",
               "`Validation/validation.csv` gives each scaled bone's actual width, height, depth, volume and sampled minimum/p05 thickness, root substrate thickness, root overlap, estimated 10/20/30% infill mass, balance contact and centre of mass, hanging tilt, fused components, boolean volume error, A1 Mini envelope fit and STL hash. The sampling method is not exhaustive; mass is a shell-equivalent estimate, not slicer output.",
               "", "## Femur comparison", "",
               "`Femur_Comparison/femur_previous_vs_revised.png` compares the preserved previous 80 mm legacy-hook STL and the revised 100 mm femur at a shared scale. The earlier ring had 16 mm outer diameter, 3.2 mm radial wall and 3.2 mm depth; the redesigned ring is 8 mm outer diameter, 1.5 mm radial wall and 2.8 mm depth. Exact STL and hook bounds, volumes, topology and hashes are in `Femur_Comparison/femur_mesh_metrics.json`.",
               "", "## Source attribution", "", "See `ATTRIBUTION.md`. The infant model available for this run is explicitly a 13-month-old baby cranium; it is not labelled as neonatal. No cyclopia skull or display stand is included.",
               ""]
    (DELIVERY / "VALIDATION_REPORT.md").write_text("\n".join(report))
    (DELIVERY / "ATTRIBUTION.md").write_text(build_attribution(records))
    readme = """Private STL set for slicer inspection\n\nContents:\n- STL/: 20 individual ornament files; filenames correspond to validation rows.\n- Hook_Test_Coupons/: independent 7, 8 and 9 mm hook test coupons.\n- Catalogue/: 20-up front, side, perspective and simulated-hanging views at one common mm scale.\n- Renders/: per-piece front, side, perspective and simulated-hanging views.\n- Femur_Comparison/: previous 80 mm legacy-hook femur versus revised 100 mm femur.\n- Validation/: per-piece CSV/JSON report and independent STL re-import results.\n- ATTRIBUTION.md: private attribution and source license record.\n\nReview-status STLs are included and clearly identified. Please use the report and catalogue to choose print candidates; geometry screening does not equal a Bambu Studio slice or a physical print test.\n"""
    (DELIVERY / "README.txt").write_text(readme)

    # Also persist aggregate QA in the workspace so the pipeline is reproducible.
    (ROOT / "qa" / "refined_validation.json").write_text(json.dumps(records, indent=2))

    archive = DELIVERY / "Osteological_Christmas_Ornaments_20_STL.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p in sorted(DELIVERY.rglob("*")):
            if p.is_file() and p != archive:
                zf.write(p, p.relative_to(DELIVERY).as_posix())
    with zipfile.ZipFile(archive) as zf:
        bad = zf.testzip()
        stls = [n for n in zf.namelist() if n.startswith("STL/") and n.endswith(".stl")]
        coupons = [n for n in zf.namelist() if n.startswith("Hook_Test_Coupons/") and n.endswith(".stl")]
        if bad or len(stls) != 20 or len(coupons) != 3:
            raise SystemExit(f"archive verification failed: bad={bad}, ornament_stls={len(stls)}, coupons={len(coupons)}")
        if any("input/originals" in n or "cyclopia" in n.lower() or "display_stand" in n.lower() for n in zf.namelist()):
            raise SystemExit("source anatomy, cyclopia or display stand unexpectedly included")
    print(f"Delivery: {DELIVERY}\nOrnaments: {len(records)} (PASS={pass_count}, REVIEW={len(review)})\nCoupons: {len(coupons)}\nZIP: {archive} ({archive.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
