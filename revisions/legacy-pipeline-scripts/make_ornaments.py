#!/usr/bin/env python3
"""Scale existing BoneHub meshes and fuse the unscaled canonical hook."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent
LONG_BONES = {"femur", "clavicle", "tibia", "fibula"}
DATASET = "https://huggingface.co/datasets/BoneHub/visible-human-3d-models"
DATASET_REV = "9cdfccfc74a42ea657c2adf055513e6371239f49"
LICENSE = "CC BY 4.0"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_mesh(path: Path) -> trimesh.Trimesh:
    mesh = trimesh.load(path, force="mesh", process=True)
    if not isinstance(mesh, trimesh.Trimesh) or not len(mesh.faces):
        raise ValueError(f"not a non-empty triangle mesh: {path}")
    return mesh


def edge_integrity(mesh: trimesh.Trimesh) -> dict:
    counts = np.unique(np.sort(mesh.edges, axis=1), axis=0, return_counts=True)[1]
    return {
        "boundary_edges": int(np.count_nonzero(counts == 1)),
        "nonmanifold_edges": int(np.count_nonzero(counts > 2)),
        "non_two_face_edges": int(np.count_nonzero(counts != 2)),
    }


def mesh_integrity(mesh: trimesh.Trimesh) -> dict:
    components = mesh.split(only_watertight=False)
    finite = bool(np.isfinite(mesh.vertices).all())
    return {
        "vertices": int(len(mesh.vertices)),
        "faces": int(len(mesh.faces)),
        "finite_vertices": finite,
        "watertight": bool(mesh.is_watertight),
        "winding_consistent": bool(mesh.is_winding_consistent),
        "is_volume": bool(mesh.is_volume),
        "components": int(len(components)),
        "volume_mm3": float(mesh.volume),
        "extents_mm": [float(x) for x in mesh.extents],
        **edge_integrity(mesh),
    }


def display_pose(mesh: trimesh.Trimesh, name: str) -> tuple[trimesh.Trimesh, dict]:
    """Use PCA to lay long bones across X; retain CT superior as display +Y otherwise."""
    result = mesh.copy()
    if name in LONG_BONES:
        centered = result.vertices - result.center_mass
        covariance = (centered.T @ centered) / max(len(centered), 1)
        values, vectors = np.linalg.eigh(covariance)
        order = np.argsort(values)[::-1]
        basis = vectors[:, order]
        # Give each principal axis a repeatable sign, then keep a right-handed frame.
        for col in (0, 1):
            major = int(np.argmax(np.abs(basis[:, col])))
            if basis[major, col] < 0:
                basis[:, col] *= -1
        if np.linalg.det(basis) < 0:
            basis[:, 2] *= -1
        rotation = basis.T
        pose_note = "PCA long axis to display X; transverse axes to Y/Z"
    else:
        # CT superior (+Z) becomes display upward (+Y); determinant remains +1.
        rotation = np.array([[1., 0., 0.], [0., 0., 1.], [0., -1., 0.]])
        values = np.linalg.eigvalsh(np.cov(result.vertices.T))[::-1]
        pose_note = "preserved CT superior (+Z) as display upward (+Y)"
    transform = np.eye(4)
    transform[:3, :3] = rotation
    result.apply_transform(transform)
    result.apply_translation(-result.center_mass)
    return result, {
        "rotation_matrix": rotation.tolist(),
        "pose_method": pose_note,
        "principal_variance_mm2": [float(x) for x in values],
    }


def ray_widths(mesh: trimesh.Trimesh, candidate: tuple[float, float]) -> tuple[float, float, float] | None:
    """Return top surface Y, vertical bone depth and depth-axis thickness at X/Z."""
    x, z = candidate
    ray = mesh.ray
    y_origin = float(mesh.bounds[1, 1] + max(5.0, mesh.extents[1] * 0.1))
    y_hits = ray.intersects_location(
        np.array([[x, y_origin, z]], dtype=float), np.array([[0., -1., 0.]]), multiple_hits=True
    )[0]
    if len(y_hits) < 2:
        return None
    y_vals = np.unique(np.round(y_hits[:, 1], 4))
    if len(y_vals) < 2:
        return None
    top_y = float(y_vals.max())
    y_thickness = float(y_vals.max() - y_vals.min())
    z_origin = float(mesh.bounds[1, 2] + max(5.0, mesh.extents[2] * 0.1))
    z_hits = ray.intersects_location(
        np.array([[x, top_y - 1.5, z_origin]], dtype=float), np.array([[0., 0., -1.]]), multiple_hits=True
    )[0]
    if len(z_hits) < 2:
        return top_y, y_thickness, 0.0
    z_vals = np.unique(np.round(z_hits[:, 2], 4))
    return top_y, y_thickness, float(z_vals.max() - z_vals.min())


def attachment_candidates(mesh: trimesh.Trimesh, name: str) -> list[dict]:
    ex = mesh.extents
    if name == "femur":
        # This shaft site passed the first end-to-end boolean, balance and visual review.
        z = -0.10 * float(ex[2])
        widths = ray_widths(mesh, (0.0, z))
        if widths is not None:
            top_y, y_thick, z_thick = widths
            return [{"x": 0.0, "z": z, "top_y": top_y,
                     "vertical_thickness_mm": y_thick, "depth_thickness_mm": z_thick,
                     "score": 1000.0}]
    if name in LONG_BONES:
        xlim = min(6.0, max(2.0, float(ex[0]) * 0.06))
        zlim = min(3.0, max(1.0, float(ex[2]) * 0.10))
        offsets_x = np.linspace(-xlim, xlim, 5)
        offsets_z = np.linspace(-zlim, zlim, 3)
    else:
        # Compact bones often have a central foramen or arch. Search farther across
        # their actual footprint, including medial/anterior robust surfaces.
        xlim = min(12.0, max(3.0, float(ex[0]) * 0.30))
        zlim = min(10.0, max(2.0, float(ex[2]) * 0.30))
        offsets_x = np.linspace(-xlim, xlim, 5)
        offsets_z = np.linspace(-zlim, zlim, 5)
    possible = []
    for x in offsets_x:
        for z in offsets_z:
            widths = ray_widths(mesh, (float(x), float(z)))
            if widths is None:
                continue
            top_y, y_thick, z_thick = widths
            # Favor a broad superior root site close to the mass centroid.
            score = min(y_thick, 16.) + min(z_thick, 16.) + 0.40 * top_y - 1.8 * math.hypot(x, z)
            possible.append({
                "x": float(x), "z": float(z), "top_y": top_y,
                "vertical_thickness_mm": y_thick, "depth_thickness_mm": z_thick,
                "score": score,
            })
    return sorted(possible, key=lambda c: c["score"], reverse=True)[:4]


def translation_for(hook: trimesh.Trimesh, site: dict, depth: float) -> np.ndarray:
    lower = hook.vertices[hook.vertices[:, 1] < -0.05]
    root_x = float(lower[:, 0].mean()) if len(lower) else 0.0
    z_center = float((hook.bounds[0, 2] + hook.bounds[1, 2]) / 2.)
    return np.array([site["x"] - root_x, site["top_y"] + depth, site["z"] - z_center])


def oriented_hook(hook: trimesh.Trimesh, yaw_degrees: int) -> trimesh.Trimesh:
    result = hook.copy()
    if yaw_degrees % 360:
        z_center = float((hook.bounds[0, 2] + hook.bounds[1, 2]) / 2.)
        rotation = np.eye(4)
        rotation[:3, :3] = np.diag([-1., 1., -1.])
        rotation[2, 3] = 2. * z_center
        result.apply_transform(rotation)
    return result


def boolean_intersection(a: trimesh.Trimesh, b: trimesh.Trimesh) -> trimesh.Trimesh | None:
    out = trimesh.boolean.intersection([a, b], engine="manifold", check_volume=True)
    if out is None or not isinstance(out, trimesh.Trimesh) or not len(out.faces):
        return None
    return out


def score_placements(mesh: trimesh.Trimesh, hook: trimesh.Trimesh, name: str) -> list[dict]:
    sites = attachment_candidates(mesh, name)
    attempts = []
    hook_volume = float(hook.volume)
    site_limit = 2 if name in LONG_BONES else 4
    for site in sites[:site_limit]:
        for yaw in (0, 180):
            local_hook = oriented_hook(hook, yaw)
            for depth in (-0.5, 0.0, 0.5):
                t = translation_for(local_hook, site, depth)
                placed = local_hook.copy()
                placed.apply_translation(t)
                try:
                    overlap = boolean_intersection(mesh, placed)
                    overlap_volume = float(overlap.volume) if overlap else 0.0
                    max_local_y = (
                        float(np.max(overlap.vertices[:, 1] - t[1])) if overlap is not None else -math.inf
                    )
                    root_ok = 10.0 <= overlap_volume <= min(180.0, hook_volume * 0.35)
                    # The canonical root is the full lower stem through about Y=5.5 mm;
                    # only bone intrusion above that stem threatens to meet the open ring.
                    clear_above_root = max_local_y <= 5.0
                    score = (abs(overlap_volume - 36.0)
                             + 4.0 * math.hypot(site["x"], site["z"])
                             + 4.0 * abs(depth) + (0.25 if yaw == 180 else 0.0))
                    attempts.append({
                        "site": site, "depth_offset_mm": depth, "hook_yaw_deg": yaw,
                        "translation_mm": t.tolist(), "intersection_volume_mm3": overlap_volume,
                        "intersection_max_local_y_mm": max_local_y,
                        "root_overlap_pass": root_ok,
                        "clearance_above_root_pass": clear_above_root,
                        "score": score,
                    })
                except Exception as exc:
                    attempts.append({
                        "site": site, "depth_offset_mm": depth, "hook_yaw_deg": yaw,
                        "translation_mm": t.tolist(), "intersection_volume_mm3": None,
                        "root_overlap_pass": False, "clearance_above_root_pass": False,
                        "error": f"{type(exc).__name__}: {exc}", "score": math.inf,
                    })
    return sorted(attempts, key=lambda a: a["score"])


def contact_point(hook: trimesh.Trimesh, translation: np.ndarray) -> list[float]:
    crown = hook.vertices[hook.vertices[:, 1] >= hook.bounds[1, 1] - 0.4]
    point = crown.mean(axis=0) + translation
    return [float(x) for x in point]


def gap_intersection_volume(bone: trimesh.Trimesh, translation: np.ndarray, yaw_degrees: int = 0) -> float:
    # Conservative box around the hook's open end gap in its local XY plane.
    gap = trimesh.creation.box(extents=[4.2, 3.6, 3.8])
    gap_x = 6.2 if yaw_degrees % 360 == 0 else -6.2
    gap.apply_translation(translation + np.array([gap_x, 7.8, 1.6]))
    inter = boolean_intersection(bone, gap)
    return float(inter.volume) if inter else 0.0


def process_one(row: dict, hook: trimesh.Trimesh, acquisition: dict) -> dict:
    key = f"{row['id']}_{row['name']}"
    source_path = ROOT / "input" / "originals" / f"{key}.stl"
    qa_path = ROOT / "qa" / "pieces" / f"{row['name']}.json"
    qa_path.parent.mkdir(parents=True, exist_ok=True)
    # Remove this task's prior generated copy before rebuilding its status.
    for folder in (ROOT / "output" / "print_test", ROOT / "output" / "review"):
        (folder / f"{row['name']}_ornament.stl").unlink(missing_ok=True)
    record = {
        "id": row["id"], "name": row["name"], "source": DATASET,
        "license": LICENSE, "license_url": f"{DATASET}/blob/{DATASET_REV}/README.md",
        "dataset_revision": DATASET_REV,
        "acquisition": acquisition.get(key), "created_utc": datetime.now(timezone.utc).isoformat(),
        "status": "REVIEW", "failures": [],
    }
    if not source_path.exists():
        record["failures"].append("original source STL is not acquired")
        qa_path.write_text(json.dumps(record, indent=2))
        return record
    try:
        original = load_mesh(source_path)
        original_stats = mesh_integrity(original)
        record["input_sha256"] = sha256(source_path)
        record["source_mesh"] = original_stats
        if not (original_stats["finite_vertices"] and original_stats["watertight"]
                and original_stats["winding_consistent"] and original_stats["is_volume"]
                and original_stats["components"] == 1):
            raise ValueError("original mesh fails closed single-volume screening; no repair attempted")

        posed, pose = display_pose(original, row["name"])
        before_scale = [float(x) for x in posed.extents]
        target = float(row["target_max_mm"])
        scale = min(1.0, target / max(before_scale))
        if scale <= 0:
            raise ValueError("non-positive scale")
        posed.apply_scale(scale)
        posed.apply_translation(-posed.center_mass)
        record["pose"] = pose
        record["source_units"] = "mm from CT/Slicer physical coordinate system; native extents are adult-scale"
        record["bone_scale"] = scale
        record["bone_target_max_mm"] = target
        record["bone_only_dimensions_mm"] = [float(x) for x in posed.extents]
        record["bone_only_volume_mm3"] = float(posed.volume)

        tested_placements = score_placements(posed, hook, row["name"])
        record["placement_attempts"] = tested_placements
        placements = [p for p in tested_placements if p.get("root_overlap_pass") and p.get("clearance_above_root_pass")]
        if not placements:
            if any(p.get("root_overlap_pass") for p in tested_placements):
                record["failures"].append("root intersections were found, but every tested site intruded into the curved ring")
            else:
                record["failures"].append("no tested upper attachment gave a meaningful root intersection")
            record["status"] = "REVIEW"
            qa_path.write_text(json.dumps(record, indent=2))
            return record

        final = None
        selected = None
        for candidate in placements:
            t = np.asarray(candidate["translation_mm"], dtype=float)
            yaw = int(candidate.get("hook_yaw_deg", 0))
            local_hook = oriented_hook(hook, yaw)
            candidate_gap = gap_intersection_volume(posed, t, yaw)
            candidate["open_gap_bone_intersection_volume_mm3"] = candidate_gap
            if candidate_gap > 0.25:
                continue
            placed_hook = local_hook.copy()
            placed_hook.apply_translation(t)
            try:
                union = trimesh.boolean.union([posed, placed_hook], engine="manifold", check_volume=True)
                if union is not None and isinstance(union, trimesh.Trimesh) and len(union.faces):
                    final, selected = union, candidate
                    break
            except Exception as exc:
                candidate["union_error"] = f"{type(exc).__name__}: {exc}"
        if final is None or selected is None:
            checked_gap = [p for p in placements if "open_gap_bone_intersection_volume_mm3" in p]
            if checked_gap and all(p["open_gap_bone_intersection_volume_mm3"] > 0.25 for p in checked_gap):
                record["failures"].append("no tested hook orientation clears the open-ring gap")
            else:
                record["failures"].append("all clear-gap candidate manifold unions failed or root depth was inadequate")
            record["status"] = "REVIEW"
            qa_path.write_text(json.dumps(record, indent=2))
            return record

        t = np.asarray(selected["translation_mm"], dtype=float)
        yaw = int(selected.get("hook_yaw_deg", 0))
        local_hook = oriented_hook(hook, yaw)
        placed_hook = local_hook.copy()
        placed_hook.apply_translation(t)
        overlap = boolean_intersection(posed, placed_hook)
        overlap_volume = float(overlap.volume) if overlap is not None else 0.0
        gap_volume = gap_intersection_volume(posed, t, yaw)
        contact = contact_point(local_hook, t)
        center = [float(x) for x in final.center_mass]
        balance_offset = float(math.hypot(center[0] - contact[0], center[2] - contact[2]))
        vertical_drop = float(contact[1] - center[1])
        hanging_tilt = float(math.degrees(math.atan2(balance_offset, vertical_drop))) if vertical_drop > 0 else 180.0
        hook_extents = [float(x) for x in hook.extents]
        hook_transformed_extents = [float(x) for x in placed_hook.extents]
        union_volume_expected = float(posed.volume + hook.volume - overlap_volume)
        union_volume_error = abs(float(final.volume) - union_volume_expected)
        final_stats = mesh_integrity(final)

        record["attachment"] = {
            "root_translation_mm": [float(x) for x in t],
            "hook_yaw_deg_about_display_Y": yaw,
            "root_site_mm": [float(selected["site"]["x"]), float(selected["site"]["top_y"]), float(selected["site"]["z"])],
            "root_depth_offset_mm": float(selected["depth_offset_mm"]),
            "root_site_vertical_thickness_mm": selected["site"]["vertical_thickness_mm"],
            "root_site_depth_thickness_mm": selected["site"]["depth_thickness_mm"],
            "boolean_intersection_volume_mm3": overlap_volume,
            "intersection_max_local_y_mm": selected.get("intersection_max_local_y_mm"),
            "open_gap_bone_intersection_volume_mm3": gap_volume,
        }
        record["suspension"] = {
            "estimated_contact_point_mm": contact,
            "fused_center_of_mass_mm": center,
            "horizontal_balance_offset_mm": balance_offset,
            "center_below_contact": bool(contact[1] > center[1]),
            "estimated_hanging_tilt_deg": hanging_tilt,
            "accepted_hanging_tilt_limit_deg": 18.0,
            "estimate_note": "uniform-density mesh center of mass; contact is the hook crown. Physical hanging remains untested.",
        }
        record["hook_dimensions_before_mm"] = hook_extents
        record["hook_dimensions_after_translation_mm"] = hook_transformed_extents
        record["boolean_union"] = {
            "bone_volume_mm3": float(posed.volume), "hook_volume_mm3": float(hook.volume),
            "union_volume_mm3": float(final.volume),
            "expected_volume_mm3": union_volume_expected,
            "volume_error_mm3": union_volume_error,
        }
        record["fused_mesh"] = final_stats
        valid = (
            final_stats["finite_vertices"] and final_stats["watertight"]
            and final_stats["winding_consistent"] and final_stats["is_volume"]
            and final_stats["components"] == 1 and final_stats["non_two_face_edges"] == 0
            and overlap_volume >= 10.0 and gap_volume <= 0.25
            and union_volume_error <= max(0.1, union_volume_expected * 0.0005)
            and np.allclose(hook_extents, hook_transformed_extents, atol=1e-5, rtol=0)
            and contact[1] > center[1] and hanging_tilt <= 18.0
        )
        if not final_stats["watertight"] or final_stats["components"] != 1:
            record["failures"].append("boolean union is not one watertight component")
        if gap_volume > 0.25:
            record["failures"].append("bone intrudes into conservative open-gap clearance box")
        if hanging_tilt > 18.0:
            record["failures"].append("estimated hanging tilt exceeds 18 degrees from the intended display pose")
        if selected["site"]["vertical_thickness_mm"] < 4.0 or selected["site"]["depth_thickness_mm"] < 4.0:
            record["failures"].append("root site is thin on at least one local axis; strength requires review")
            valid = False
        if selected.get("intersection_max_local_y_mm", 0.0) > 5.0:
            record["failures"].append("bone overlaps the curved hanging ring beyond the lower attachment stem")
            valid = False

        out_dir = ROOT / "output" / ("print_test" if valid else "review")
        out_dir.mkdir(parents=True, exist_ok=True)
        out_stl = out_dir / f"{row['name']}_ornament.stl"
        final.export(out_stl, file_type="stl")
        reread = load_mesh(out_stl)
        reread_stats = mesh_integrity(reread)
        record["export"] = {
            "path": str(out_stl.relative_to(ROOT)), "sha256": sha256(out_stl),
            "bytes": out_stl.stat().st_size, "reimport_validation": reread_stats,
        }
        if not (reread_stats["finite_vertices"] and reread_stats["watertight"]
                and reread_stats["winding_consistent"] and reread_stats["is_volume"]
                and reread_stats["components"] == 1 and reread_stats["non_two_face_edges"] == 0):
            record["failures"].append("re-imported STL fails topology validation")
            valid = False
            review_path = ROOT / "output" / "review" / out_stl.name
            review_path.parent.mkdir(parents=True, exist_ok=True)
            if out_stl != review_path:
                out_stl.replace(review_path)
                record["export"]["path"] = str(review_path.relative_to(ROOT))
        record["fragility_caveat"] = (
            "Root-site ray thickness is recorded. Minimum wall thickness and physical load strength were not measured; "
            "fine distal anatomy and slicer support remain visual/physical checks."
        )
        record["status"] = "GEOMETRY_SCREEN_PASS" if valid and not record["failures"] else "REVIEW"
        record["visual"] = {"front_side_and_root_views": "pending catalogue render"}
        record["_render_parts"] = {"bone": posed, "hook": placed_hook, "root": selected["site"]}
        qa_path.write_text(json.dumps({k: v for k, v in record.items() if not k.startswith("_")}, indent=2))
        record["_qa_path"] = qa_path
        return record
    except Exception as exc:
        record["failures"].append(f"{type(exc).__name__}: {exc}")
        qa_path.write_text(json.dumps(record, indent=2))
        return record


def render_piece(record: dict, path: Path, zoom: bool = False) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection

    bone = record["_render_parts"]["bone"]
    hook = record["_render_parts"]["hook"]
    root = record["_render_parts"]["root"]
    # Decimation is strictly for the review images; exported geometry remains untouched.
    parts = []
    for mesh, base in ((bone, np.array([0.78, 0.72, 0.60])), (hook, np.array([0.72, 0.25, 0.17]))):
        display = mesh
        if len(mesh.faces) > 18000:
            try:
                display = mesh.simplify_quadric_decimation(face_count=18000)
            except Exception:
                display = mesh
        parts.append((display, base))

    fig, axs = plt.subplots(1, 2, figsize=(10, 5), facecolor="white")
    projections = [((0, 1, 2), "Front: XY"), ((0, 2, 1), "Side: XZ")]
    for ax, (axes, title) in zip(axs, projections):
        i, j, depth = axes
        polygons, colors, depths = [], [], []
        all_points = []
        for mesh, base in parts:
            tri = mesh.vertices[mesh.faces]
            normals = mesh.face_normals
            illum = 0.52 + 0.48 * np.clip(np.abs(normals[:, depth]), 0., 1.)
            facecolors = np.clip(base[None, :] * illum[:, None] + 0.08, 0, 1)
            for idx, face in enumerate(tri):
                polygons.append(face[:, [i, j]])
                colors.append(facecolors[idx])
                depths.append(float(face[:, depth].mean()))
            all_points.append(mesh.vertices)
        order = np.argsort(depths)
        polys = [polygons[k] for k in order]
        cols = np.asarray(colors)[order]
        ax.add_collection(PolyCollection(polys, facecolors=cols, edgecolors="none", antialiased=True))
        pts = np.vstack(all_points)
        lo, hi = pts[:, [i, j]].min(axis=0), pts[:, [i, j]].max(axis=0)
        if zoom:
            site3 = [root["x"], root["top_y"], root["z"]]
            site = np.array([site3[i], site3[j]])
            lo, hi = site - np.array([12., 10.]), site + np.array([12., 16.])
            ax.set_title(title + " · root detail")
        else:
            ax.set_title(title)
            margin = max(2., float(max(hi - lo)) * 0.06)
            lo, hi = lo - margin, hi + margin
        ax.set_xlim(float(lo[0]), float(hi[0]))
        ax.set_ylim(float(lo[1]), float(hi[1]))
        ax.set_aspect("equal", adjustable="box")
        ax.axis("off")
    fig.suptitle(f"{record['name']} · {record['status']}", fontsize=13)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", action="append", default=[], metavar="NAME")
    args = parser.parse_args()
    rows = list(csv.DictReader((ROOT / "collection.csv").open()))
    if args.only:
        wanted = {x.lower() for x in args.only}
        rows = [r for r in rows if r["name"].lower() in wanted]
        if {r["name"].lower() for r in rows} != wanted:
            parser.error("unknown collection name")
    acquisition_path = ROOT / "qa" / "acquisition.json"
    acquisition = json.loads(acquisition_path.read_text()) if acquisition_path.exists() else {}
    hook_path = ROOT / "input" / "hook_v2.stl"
    hook = load_mesh(hook_path)
    hook_baseline = mesh_integrity(hook)
    if not (hook_baseline["watertight"] and hook_baseline["is_volume"] and hook_baseline["components"] == 1):
        raise SystemExit("canonical hook failed baseline geometry screening")
    hook_sha = sha256(hook_path)
    if hook_sha != "0eaafbb3103561a092cb671a8d3dd783335f215798f61a885b3013d9155e3ba2":
        raise SystemExit("canonical hook hash differs from the checked-in audit")
    records = []
    for row in rows:
        if row["source"] != "BoneHub":
            continue
        item = process_one(row, hook, acquisition)
        item["_row"] = row
        records.append(item)
        print(f"{row['name']}: {item['status']} — {('; '.join(item.get('failures', [])) or 'mesh checks passed')}", flush=True)
    render_dir = ROOT / "renders"
    for item in records:
        if "_render_parts" not in item:
            continue
        front = render_dir / f"{item['name']}_front_side.png"
        root_view = render_dir / f"{item['name']}_root.png"
        render_piece(item, front, zoom=False)
        render_piece(item, root_view, zoom=True)
        item["visual"] = {"front_side_and_root_views": [str(front.relative_to(ROOT)), str(root_view.relative_to(ROOT))]}
        item["_qa_path"].write_text(json.dumps({k: v for k, v in item.items() if not k.startswith("_")}, indent=2))
    summary = [{k: v for k, v in item.items() if not k.startswith("_")} for item in records]
    (ROOT / "qa" / "validation.json").write_text(json.dumps(summary, indent=2))
    print(f"Completed {len(records)} BoneHub candidates; PASS={sum(x['status']=='GEOMETRY_SCREEN_PASS' for x in records)} REVIEW={sum(x['status']=='REVIEW' for x in records)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
