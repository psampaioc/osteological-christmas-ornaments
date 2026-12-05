#!/usr/bin/env python3
"""Build the private ornament catalogue, validation report and downloadable ZIP."""
from __future__ import annotations

import csv
import hashlib
import json
import math
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent
LONG_BONES = {"femur", "clavicle", "tibia", "fibula"}
EXTERNAL_EXCLUSIONS = {
    "sphenoid": {
        "status": "SKIPPED_RIGHTS_UNVERIFIED",
        "reason": "The Cults listing is free, but no per-model license was visible. Cults says its default Private Use license prohibits modifying/adapting or sharing digital derivatives, so this source was not downloaded or processed.",
        "source_url": "https://cults3d.com/en/3d-model/various/bodyparts3d-sphenoid-bone-with-pterygoid-canal-and-foramen-spinosum",
        "terms_url": "https://cults3d.com/en/licenses",
    },
    "newborn_skull": {
        "status": "SKIPPED_UPSTREAM_RIGHTS_UNVERIFIED",
        "reason": "The Printables listing identifies a CC BY-NC adaptation but names a Cults source; permission for the upstream model to be modified and redistributed as digital files was not verified. No model was downloaded or processed.",
        "source_url": "https://www.printables.com/model/898169-newborn-baby-skull",
        "terms_url": "https://cults3d.com/en/licenses",
    },
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_mesh(path: Path) -> trimesh.Trimesh:
    mesh = trimesh.load(path, force="mesh", process=True)
    if not isinstance(mesh, trimesh.Trimesh) or not len(mesh.faces):
        raise ValueError(f"not a non-empty mesh: {path}")
    return mesh


def simplify_for_image(mesh: trimesh.Trimesh, face_count: int = 7000) -> trimesh.Trimesh:
    if len(mesh.faces) <= face_count:
        return mesh
    try:
        return mesh.simplify_quadric_decimation(face_count=face_count)
    except Exception:
        return mesh


def projection(mesh: trimesh.Trimesh, axes: tuple[int, int, int], *,
               center: tuple[float, float] | None = None,
               limits: tuple[float, float, float, float] | None = None,
               title: str | None = None, label: str | None = None) -> tuple:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection

    i, j, depth = axes
    display = simplify_for_image(mesh) if limits is None else mesh
    triangles = display.vertices[display.faces]
    if limits is not None:
        xlo, xhi, ylo, yhi = limits
        centroids = triangles.mean(axis=1)
        pad = 2.0
        mask = ((centroids[:, i] >= xlo - pad) & (centroids[:, i] <= xhi + pad)
                & (centroids[:, j] >= ylo - pad) & (centroids[:, j] <= yhi + pad))
        triangles = triangles[mask]
        face_normals = display.face_normals[mask]
    else:
        face_normals = display.face_normals
    if not len(triangles):
        return None
    colors = np.array([0.77, 0.70, 0.57])
    lighting = 0.56 + 0.44 * np.clip(np.abs(face_normals[:, depth]), 0., 1.)
    facecolors = np.clip(colors[None, :] * lighting[:, None] + 0.05, 0., 1.)
    depth_order = np.argsort(triangles[:, :, depth].mean(axis=1))
    polygons = triangles[depth_order][:, :, [i, j]]
    facecolors = facecolors[depth_order]
    fig, ax = plt.subplots(figsize=(3.25, 3.25), facecolor="white")
    ax.add_collection(PolyCollection(polygons, facecolors=facecolors,
                                     edgecolors="none", antialiased=True))
    if limits is None:
        points = display.vertices[:, [i, j]]
        low, high = points.min(axis=0), points.max(axis=0)
        margin = max(3., float(max(high - low)) * 0.06)
        xlo, ylo = low - margin
        xhi, yhi = high + margin
    else:
        xlo, xhi, ylo, yhi = limits
    ax.set_xlim(xlo, xhi)
    ax.set_ylim(ylo, yhi)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=11, pad=5)
    if label:
        ax.text(0.02, 0.02, label, transform=ax.transAxes, ha="left", va="bottom",
                fontsize=9, weight="bold", color="#43372e",
                bbox={"facecolor": "white", "alpha": 0.82, "edgecolor": "none", "pad": 2})
    return fig, ax


def make_catalogue(approved: list[dict], catalogue_dir: Path) -> dict[str, Path]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from math import ceil

    catalogue_dir.mkdir(parents=True, exist_ok=True)
    meshes = {r["name"]: load_mesh(ROOT / r["export"]["path"]) for r in approved}
    files = {
        "front": catalogue_dir / "catalogue_front.png",
        "side": catalogue_dir / "catalogue_side.png",
        "root_front": catalogue_dir / "catalogue_root_front.png",
        "root_side": catalogue_dir / "catalogue_root_side.png",
    }
    columns = 4
    rows = ceil(len(approved) / columns)
    common_limit = 60.0  # one physical millimetre maps to the same image scale everywhere
    for kind in ("front", "side"):
        fig, axs = plt.subplots(rows, columns, figsize=(columns * 3.35, rows * 3.35),
                               facecolor="white", squeeze=False)
        for idx, record in enumerate(approved):
            ax = axs[idx // columns][idx % columns]
            mesh = meshes[record["name"]]
            if kind == "front":
                axes = (0, 1, 2)
                limits = (-common_limit, common_limit, -common_limit, common_limit)
            elif record["name"] in LONG_BONES:
                axes = (0, 2, 1)
                limits = (-common_limit, common_limit, -common_limit, common_limit)
            else:
                axes = (1, 2, 0)
                limits = (-common_limit, common_limit, -common_limit, common_limit)
            tri = simplify_for_image(mesh)
            draw_contact_panel(ax, tri, axes, limits,
                               f"{record['name']} · {record.get('bone_target_max_mm', '')} mm", "PASS")
        for idx in range(len(approved), rows * columns):
            fig.delaxes(axs[idx // columns][idx % columns])
        fig.suptitle("Osteological Christmas Ornaments · geometry screened", fontsize=16)
        fig.tight_layout(rect=(0, 0, 1, 0.98))
        fig.savefig(files[kind], dpi=150, bbox_inches="tight")
        plt.close(fig)

    for kind in ("root_front", "root_side"):
        fig, axs = plt.subplots(rows, columns, figsize=(columns * 3.35, rows * 3.35),
                               facecolor="white", squeeze=False)
        for idx, record in enumerate(approved):
            name = record["name"]
            mesh = meshes[name]
            att = record.get("attachment", {})
            t = att.get("root_translation_mm", [0., 0., 0.])
            x, y, z = [float(v) for v in t]
            if kind == "root_front":
                axes = (0, 1, 2)
                limits = (x - 12., x + 12., y - 10., y + 16.)
            elif name in LONG_BONES:
                axes = (0, 2, 1)
                limits = (x - 12., x + 12., z - 8., z + 8.)
            else:
                axes = (1, 2, 0)
                limits = (y - 10., y + 16., z - 8., z + 8.)
            draw_contact_panel(axs[idx // columns][idx % columns], mesh, axes, limits,
                               name, "root · actual exported STL")
        for idx in range(len(approved), rows * columns):
            fig.delaxes(axs[idx // columns][idx % columns])
        fig.suptitle("Root close-ups · actual exported meshes · 1:1 mm scale", fontsize=16)
        fig.tight_layout(rect=(0, 0, 1, 0.98))
        fig.savefig(files[kind], dpi=150, bbox_inches="tight")
        plt.close(fig)
    return files


def draw_contact_panel(ax, mesh: trimesh.Trimesh, axes: tuple[int, int, int],
                       limits: tuple[float, float, float, float], title: str, label: str) -> None:
    from matplotlib.collections import PolyCollection

    i, j, depth = axes
    triangles = mesh.vertices[mesh.faces]
    xlo, xhi, ylo, yhi = limits
    centroids = triangles.mean(axis=1)
    pad = 2.0
    mask = ((centroids[:, i] >= xlo - pad) & (centroids[:, i] <= xhi + pad)
            & (centroids[:, j] >= ylo - pad) & (centroids[:, j] <= yhi + pad))
    triangles = triangles[mask]
    normals = mesh.face_normals[mask]
    if len(triangles):
        base = np.array([0.77, 0.70, 0.57])
        light = 0.56 + 0.44 * np.clip(np.abs(normals[:, depth]), 0., 1.)
        colors = np.clip(base[None, :] * light[:, None] + 0.05, 0., 1.)
        order = np.argsort(triangles[:, :, depth].mean(axis=1))
        ax.add_collection(PolyCollection(triangles[order][:, :, [i, j]],
                                         facecolors=colors[order], edgecolors="none",
                                         antialiased=True))
    ax.set_xlim(xlo, xhi)
    ax.set_ylim(ylo, yhi)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    ax.set_title(title, fontsize=10, pad=4)
    ax.text(0.02, 0.02, label, transform=ax.transAxes, ha="left", va="bottom",
            fontsize=8, weight="bold", color="#43372e",
            bbox={"facecolor": "white", "alpha": 0.82, "edgecolor": "none", "pad": 2})


def main() -> int:
    collection = list(csv.DictReader((ROOT / "collection.csv").open()))
    pieces = []
    for row in collection:
        path = ROOT / "qa" / "pieces" / f"{row['name']}.json"
        if path.exists():
            pieces.append(json.loads(path.read_text()))
        elif row["name"] in EXTERNAL_EXCLUSIONS:
            pieces.append({"id": row["id"], "name": row["name"],
                           **EXTERNAL_EXCLUSIONS[row["name"]], "failures": []})
        else:
            pieces.append({"id": row["id"], "name": row["name"], "status": "NOT_PROCESSED",
                           "failures": ["no source mesh acquired or processing record"]})
    order = {row["name"]: i for i, row in enumerate(collection)}
    pieces.sort(key=lambda r: order.get(r["name"], 999))

    # Re-open every approved STL and verify the actual delivered binary again.
    approved, review = [], []
    for record in pieces:
        if record.get("status") != "GEOMETRY_SCREEN_PASS":
            if record.get("status") == "REVIEW":
                review.append(record)
            continue
        export = record.get("export", {})
        stl = ROOT / export.get("path", "missing.stl")
        if not stl.exists() or sha256(stl) != export.get("sha256"):
            record["status"] = "REVIEW"
            record.setdefault("failures", []).append("final delivery file missing or changed since mesh QA")
            review.append(record)
            continue
        mesh = load_mesh(stl)
        components = mesh.split(only_watertight=False)
        integrity_ok = (mesh.is_watertight and mesh.is_winding_consistent and mesh.is_volume
                        and len(components) == 1 and np.isfinite(mesh.vertices).all())
        if not integrity_ok:
            record["status"] = "REVIEW"
            record.setdefault("failures", []).append("final ZIP re-read failed integrity checks")
            review.append(record)
            continue
        record["delivery_revalidation"] = {
            "sha256_matches": True, "watertight": bool(mesh.is_watertight),
            "winding_consistent": bool(mesh.is_winding_consistent), "is_volume": bool(mesh.is_volume),
            "components": len(components), "volume_mm3": float(mesh.volume),
            "extents_mm": [float(x) for x in mesh.extents],
        }
        approved.append(record)

    now = datetime.now(timezone.utc).isoformat()
    summary = {
        "generated_utc": now,
        "source_counts": {"BoneHub_acquired": 18, "approved": len(approved),
                          "review": len(review), "skipped_external_rights": 2},
        "notes": [
            "Geometry-screen pass is not slicer or physical print validation.",
            "The supplied hook kept its original dimensions; only orientation and translation changed.",
            "Bone dimensions are scaled uniformly to the target maximum without enlarging smaller source models.",
            "External candidates were excluded when digital adaptation/redistribution rights were not verified.",
        ],
        "pieces": pieces,
    }
    qa = ROOT / "qa"
    qa.mkdir(exist_ok=True)
    (qa / "validation.json").write_text(json.dumps(summary, indent=2))

    csv_path = qa / "validation.csv"
    columns = ["id", "name", "source", "status", "source_path", "source_sha256",
               "license", "bone_scale", "bone_dimensions_mm", "hook_dimensions_mm",
               "root_intersection_mm3", "open_gap_intersection_mm3", "components",
               "watertight", "union_volume_mm3", "contact_point_mm", "center_of_mass_mm",
               "balance_offset_mm", "hanging_tilt_deg", "stl_path", "stl_sha256", "failures"]
    with csv_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for record in pieces:
            acq = record.get("acquisition") or {}
            attach = record.get("attachment") or {}
            suspend = record.get("suspension") or {}
            union = record.get("boolean_union") or {}
            fused = record.get("fused_mesh") or {}
            export = record.get("export") or {}
            writer.writerow({
                "id": record.get("id"), "name": record.get("name"), "source": record.get("source", "external"),
                "status": record.get("status"), "source_path": acq.get("path"),
                "source_sha256": record.get("input_sha256") or acq.get("sha256"),
                "license": record.get("license") or acq.get("license"), "bone_scale": record.get("bone_scale"),
                "bone_dimensions_mm": json.dumps(record.get("bone_only_dimensions_mm")),
                "hook_dimensions_mm": json.dumps(record.get("hook_dimensions_before_mm")),
                "root_intersection_mm3": attach.get("boolean_intersection_volume_mm3"),
                "open_gap_intersection_mm3": attach.get("open_gap_bone_intersection_volume_mm3"),
                "components": fused.get("components"), "watertight": fused.get("watertight"),
                "union_volume_mm3": union.get("union_volume_mm3"),
                "contact_point_mm": json.dumps(suspend.get("estimated_contact_point_mm")),
                "center_of_mass_mm": json.dumps(suspend.get("fused_center_of_mass_mm")),
                "balance_offset_mm": suspend.get("horizontal_balance_offset_mm"),
                "hanging_tilt_deg": suspend.get("estimated_hanging_tilt_deg"),
                "stl_path": export.get("path"), "stl_sha256": export.get("sha256"),
                "failures": "; ".join(record.get("failures", [])) or record.get("reason", ""),
            })

    catalog_files = make_catalogue(approved, ROOT / "output" / "catalogue")
    attribution = """# Attribution and source terms\n\n## Included BoneHub anatomy\n\nAlavi, S. H., & Asseln, M. (2026). *Visible-Human-3d-Models* [Dataset]. Hugging Face. https://doi.org/10.57967/hf/10464 . Dataset release pinned to commit `9cdfccfc74a42ea657c2adf055513e6371239f49`. License: CC BY 4.0.\n\nAndreassen, T. E., Hume, D. R., Hamilton, L. D., Walker, K. E., Higinbotham, S. E., & Shelburne, K. B. (2023). Three Dimensional Lower Extremity Musculoskeletal Geometry of the Visible Human Female and Male. *Scientific Data*, 10, 34. https://doi.org/10.1038/s41597-022-01905-2 .\n\nThe included STLs are adapted from the individual BoneHub CT meshes. Changes: uniform scaling to each CSV target size (never enlarging a smaller source), display reorientation, and fusion with the supplied fixed-size project hook. Source path, SHA-256, license and per-piece validation are listed in `validation.csv`. The BoneHub attribution/license does not apply to the separately supplied hook or project code.\n\n## Excluded candidates\n\nThe sphenoid and newborn-skull candidates are not included. Their source rights for adapted digital files were not verified. No cyclopia model or display stand was used.\n"""
    readme = f"""Osteological Christmas Ornaments\n\n{len(approved)} individual STL ornaments passed geometry screening. `femur_ornament.stl` is the first end-to-end checked piece. Import the individual STL into a slicer and inspect orientation, supports and layer settings before printing. Geometry screening does not establish slicer acceptance, print strength or physical hanging performance.\n\nThe supplied open hook retains its original 19.19467 x 25.60 x 3.20 mm dimensions. Each bone is uniformly scaled to its target maximum dimension. Only approved BoneHub derivatives are included. Review pieces and skipped external models are documented in `validation.csv`.\n\nContents: individual STLs, the supplied hook test coupon, a fixed-scale front/side catalogue, root close-ups, attribution and the per-piece validation table.\n"""
    (ROOT / "output" / "ATTRIBUTION.md").write_text(attribution)
    (ROOT / "output" / "README.txt").write_text(readme)
    (ROOT / "output" / "validation.csv").write_text(csv_path.read_text())

    review_dir = ROOT / "output" / "review"
    review_dir.mkdir(parents=True, exist_ok=True)
    review_lines = ["# Review pieces", "", "These are excluded from the print-test ZIP pending a geometry/strength review.", ""]
    for record in review:
        review_lines.append(f"- **{record.get('name')}**: {'; '.join(record.get('failures', [])) or record.get('reason', 'review required')}")
    (review_dir / "README.md").write_text("\n".join(review_lines) + "\n")
    report_lines = [
        "# Ornament validation report", "",
        f"Generated (UTC): {now}", "",
        f"- Approved geometry-screened STL files: {len(approved)} of 18 BoneHub candidates.",
        f"- Review pieces: {len(review)}.",
        "- External candidates skipped due to unverified adaptation/redistribution rights: sphenoid and newborn skull.",
        "- The archive includes the canonical hook test coupon.",
        "- No slicer run, physical print, load test, or real hanging test was performed.", "",
        "## Approved pieces", "",
    ]
    report_lines += [f"- {r['name']}: {r['export']['path']} ({r['bone_target_max_mm']} mm bone target; tilt {r.get('suspension', {}).get('estimated_hanging_tilt_deg', 'n/a')}°)." for r in approved]
    report_lines += ["", "## Review pieces", ""]
    report_lines += [f"- {r.get('name')}: {'; '.join(r.get('failures', [])) or r.get('reason', 'review required')}." for r in review]
    report_lines += ["", "Per-piece source hashes, license, transforms, boolean intersection, union volume, topology, dimensions, suspension point, estimated hanging tilt and caveats are in `validation.csv` and `qa/pieces/*.json`."]
    (qa / "report.md").write_text("\n".join(report_lines) + "\n")

    coupon = ROOT / "input" / "hook_v2_test_coupon.stl"
    archive = ROOT / "output" / "Osteological_Ornaments.zip"
    archive.parent.mkdir(parents=True, exist_ok=True)
    expected_names = [Path(r["export"]["path"]).name for r in approved]
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for record in approved:
            p = ROOT / record["export"]["path"]
            zf.write(p, f"STL/{p.name}")
        zf.write(coupon, "hook_v2_test_coupon.stl")
        zf.write(ROOT / "output" / "README.txt", "README.txt")
        zf.write(ROOT / "output" / "ATTRIBUTION.md", "ATTRIBUTION.md")
        zf.write(csv_path, "validation.csv")
        for p in catalog_files.values():
            zf.write(p, f"catalogue/{p.name}")
    with zipfile.ZipFile(archive) as zf:
        bad = zf.testzip()
        zip_stls = [n for n in zf.namelist() if n.startswith("STL/") and n.lower().endswith(".stl")]
        if bad or sorted(Path(n).name for n in zip_stls) != sorted(expected_names):
            raise SystemExit(f"ZIP verification failed: bad={bad}, stls={len(zip_stls)}, expected={len(expected_names)}")
        if any("originals" in n or "cyclopia" in n.lower() or "stand" in n.lower() for n in zf.namelist()):
            raise SystemExit("ZIP contains a source mesh, cyclopia model or display stand")
    print(f"Approved={len(approved)} Review={len(review)} ZIP={archive} bytes={archive.stat().st_size}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
