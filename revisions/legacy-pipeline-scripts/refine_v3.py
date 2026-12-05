#!/usr/bin/env python3
"""Refine all 20 anatomical ornaments with a newly designed miniature hook."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import trimesh
from scipy.spatial.transform import Rotation

from generate_legacy_mini_hook import build as build_v3, OD, INNER, WALL, DEPTH, GAP, STEM, EMBED, GAP_ANGLE, CY
from shapely.geometry import LineString
EXPOSED_STEM_MM, EXTRUSION_DEPTH_MM, MIN_CLEAR_OPENING_MM = STEM, DEPTH, GAP
RADIAL_WALL_MM, ROOT_EMBED_MM = WALL, EMBED

def build_hook(_diameter):
    return build_v3(), {"outer_diameter_mm": OD, "inner_diameter_mm": INNER,
                        "calculated_tip_clearance_mm": GAP}


ROOT = Path(__file__).resolve().parent
LONG_BONES = {"femur", "clavicle", "tibia", "fibula", "rib_1"}
PRINTER_LIMIT_MM = np.array([180.0, 180.0, 180.0])
PRINTER_SAFE_LIMIT_MM = np.array([160.0, 160.0, 160.0])
PLA_DENSITY_G_CM3 = 1.24
SHELL_EQUIVALENT_MM = 0.90
CONTACT_X_VARIANTS = (-0.10, 0.0, 0.10)
CONTACT_Z_VARIANTS = (0.0,)
BRANCH_DIAMETERS_MM = (1.0, 1.5, 2.0)
INFILL_RATIOS = (0.10, 0.20, 0.30)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def source_file(row: dict[str, str]) -> Path:
    name = row["name"]
    if row["id"] in {"19", "20"}:
        return ROOT / "input" / "originals" / f"{row['id']}_{name}.stl"
    return ROOT / "input" / "originals" / f"{row['id']}_{name}.stl"


def load_mesh(path: Path) -> trimesh.Trimesh:
    mesh = trimesh.load(path, force="mesh", process=True)
    if not isinstance(mesh, trimesh.Trimesh) or not len(mesh.faces):
        raise ValueError(f"not a non-empty triangle mesh: {path}")
    return mesh


def edge_integrity(mesh: trimesh.Trimesh) -> dict[str, int]:
    counts = np.unique(np.sort(mesh.edges, axis=1), axis=0, return_counts=True)[1]
    return {
        "boundary_edges": int(np.count_nonzero(counts == 1)),
        "nonmanifold_edges": int(np.count_nonzero(counts > 2)),
        "non_two_face_edges": int(np.count_nonzero(counts != 2)),
    }


def mesh_integrity(mesh: trimesh.Trimesh) -> dict[str, Any]:
    return {
        "vertices": int(len(mesh.vertices)),
        "faces": int(len(mesh.faces)),
        "finite_vertices": bool(np.isfinite(mesh.vertices).all()),
        "watertight": bool(mesh.is_watertight),
        "winding_consistent": bool(mesh.is_winding_consistent),
        "is_volume": bool(mesh.is_volume),
        "components": int(len(mesh.split(only_watertight=False))),
        "volume_mm3": float(mesh.volume),
        "surface_area_mm2": float(mesh.area),
        "extents_mm": [float(v) for v in mesh.extents],
        **edge_integrity(mesh),
    }


def display_pose(source: trimesh.Trimesh, name: str) -> tuple[trimesh.Trimesh, dict[str, Any]]:
    mesh = source.copy()
    if name in LONG_BONES:
        centered = mesh.vertices - mesh.center_mass
        covariance = (centered.T @ centered) / max(len(centered), 1)
        values, vectors = np.linalg.eigh(covariance)
        basis = vectors[:, np.argsort(values)[::-1]]
        for col in (0, 1):
            major = int(np.argmax(np.abs(basis[:, col])))
            if basis[major, col] < 0:
                basis[:, col] *= -1
        if np.linalg.det(basis) < 0:
            basis[:, 2] *= -1
        rotation = basis.T
        note = "PCA long axis to display X; superior cross section to display Y"
    else:
        # Source CT/BodyParts3D +Z is superior. This is a proper rotation.
        rotation = np.array([[1., 0., 0.], [0., 0., 1.], [0., -1., 0.]])
        values = np.linalg.eigvalsh(np.cov(mesh.vertices.T))[::-1]
        note = "preserved source superior +Z as display-up +Y"
    transform = np.eye(4)
    transform[:3, :3] = rotation
    mesh.apply_transform(transform)
    mesh.apply_translation(-mesh.center_mass)
    return mesh, {"rotation_matrix": rotation.tolist(), "method": note,
                  "principal_variance_mm2": [float(v) for v in values]}


def ray_values(mesh: trimesh.Trimesh, origin: np.ndarray, direction: np.ndarray) -> np.ndarray:
    locations = mesh.ray.intersects_location(
        np.asarray([origin], dtype=float), np.asarray([direction], dtype=float), multiple_hits=True
    )[0]
    if not len(locations):
        return np.empty(0, dtype=float)
    axis = int(np.argmax(np.abs(direction)))
    return np.unique(np.round(locations[:, axis], 4))


def root_site_measurements(mesh: trimesh.Trimesh, x: float, z: float) -> dict[str, float] | None:
    b = mesh.bounds
    margin = max(3.0, float(max(mesh.extents)) * 0.08)
    y_hits = ray_values(mesh, np.array([x, b[1, 1] + margin, z]), np.array([0., -1., 0.]))
    if len(y_hits) < 2:
        return None
    top, bottom = float(y_hits.max()), float(y_hits.min())
    probe_y = top - min(1.2, max(0.35, (top - bottom) * 0.20))
    x_hits = ray_values(mesh, np.array([b[0, 0] - margin, probe_y, z]), np.array([1., 0., 0.]))
    z_hits = ray_values(mesh, np.array([x, probe_y, b[1, 2] + margin]), np.array([0., 0., -1.]))
    return {
        "top_y_mm": top,
        "vertical_chord_mm": float(top - bottom),
        "width_x_chord_mm": float(x_hits.max() - x_hits.min()) if len(x_hits) >= 2 else 0.0,
        "depth_z_chord_mm": float(z_hits.max() - z_hits.min()) if len(z_hits) >= 2 else 0.0,
    }


def candidate_sites(mesh: trimesh.Trimesh, name: str) -> list[dict[str, Any]]:
    ex = mesh.extents
    shell_center = surface_centroid(mesh)
    estimated_center = np.mean([np.asarray(c["estimated_center_of_mass_mm"])
                                 for c in estimated_mass_cases(mesh)], axis=0)
    if name in LONG_BONES:
        xs = sorted(set([float(estimated_center[0] + d) for d in (-4., -2., -1., -0.5, 0., 0.5, 1., 2., 4.)]
                        + [0.0, -0.10 * ex[0], 0.10 * ex[0]]))
        zs = sorted(set([float(estimated_center[2] + d) for d in (-2., -1., -0.9, -0.8, -0.7, -0.6, -0.5, 0., 0.5, 1., 2.)]
                        + [0.0, -0.06 * ex[2], 0.06 * ex[2]]))
    else:
        xs = sorted(set(np.linspace(-0.28 * ex[0], 0.28 * ex[0], 7).tolist()
                        + [float(estimated_center[0]), float(shell_center[0])]))
        zs = sorted(set(np.linspace(-0.28 * ex[2], 0.28 * ex[2], 7).tolist()
                        + [float(estimated_center[2]), float(shell_center[2])]))
    sites: list[dict[str, Any]] = []
    for x in xs:
        for z in zs:
            dims = root_site_measurements(mesh, float(x), float(z))
            if not dims:
                continue
            thickness_score = min(dims["vertical_chord_mm"], 7.0)
            thickness_score += 0.8 * min(dims["depth_z_chord_mm"], 6.0)
            thickness_score += 0.35 * min(dims["width_x_chord_mm"], 6.0)
            if name in LONG_BONES:
                balance_penalty = 1.0 * math.hypot(float(x) - float(estimated_center[0]),
                                                    float(z) - float(estimated_center[2]))
            else:
                balance_penalty = 0.60 * math.hypot(float(x) - float(estimated_center[0]),
                                                    float(z) - float(estimated_center[2]))
            # The NIH infant cranium has a broad, very strong crown and a
            # lower facial/occipital region whose locally robust points can
            # otherwise outrank the anatomically correct top suspension.
            # Bias its site search toward the superior crown so the support
            # stays above the skull's center of mass.
            superior_bonus = (1.5 if name == "newborn_skull" else 0.05) * dims["top_y_mm"]
            sites.append({"x_mm": float(x), "z_mm": float(z), **dims,
                          "pre_score": thickness_score + superior_bonus - balance_penalty})
    return sorted(sites, key=lambda s: s["pre_score"], reverse=True)


def rotate_hook(hook: trimesh.Trimesh, yaw_degrees: int) -> tuple[trimesh.Trimesh, np.ndarray]:
    rot = Rotation.from_euler("y", yaw_degrees, degrees=True).as_matrix()
    out = hook.copy()
    t = np.eye(4)
    t[:3, :3] = rot
    out.apply_transform(t)
    return out, rot


def placed_hook(hook: trimesh.Trimesh, site: dict[str, Any], yaw: int) -> tuple[trimesh.Trimesh, np.ndarray, np.ndarray]:
    out, rot = rotate_hook(hook, yaw)
    translation = np.array([site["x_mm"], site["top_y_mm"] - EXPOSED_STEM_MM, site["z_mm"]])
    out.apply_translation(translation)
    return out, translation, rot


def boolean_intersection(a: trimesh.Trimesh, b: trimesh.Trimesh) -> trimesh.Trimesh | None:
    out = trimesh.boolean.intersection([a, b], engine="manifold", check_volume=True)
    if out is None or not isinstance(out, trimesh.Trimesh) or not len(out.faces):
        return None
    return out


def check_open_gap(bone: trimesh.Trimesh, site: dict[str, Any], yaw: int, rotation: np.ndarray) -> float:
    hook, t, _ = placed_hook(build_hook(8.0)[0], site, yaw)
    # This empty prism spans the open mouth above the ring terminals. It catches
    # bone peaks that would block a 1-2 mm metallic branch from entering.
    params = build_hook(8.0)[1]
    del hook
    cy = 8.0 / 2.0 + EXPOSED_STEM_MM
    gap = trimesh.creation.box(extents=[5.6, 2.0, EXTRUSION_DEPTH_MM + 0.6])
    gap_center = rotation @ np.array([0.0, cy + 3.1, 0.0]) + t
    gap.apply_translation(gap_center)
    inter = boolean_intersection(bone, gap)
    return float(inter.volume) if inter else 0.0


def sampled_surface_thickness(mesh: trimesh.Trimesh, sample_count: int = 1600, seed: int = 1204) -> dict[str, Any]:
    """Measure inward-normal chords at deterministic surface samples, without altering geometry."""
    rng = np.random.default_rng(seed)
    points, face_index = trimesh.sample.sample_surface(mesh, sample_count, seed=rng)
    normals = mesh.face_normals[face_index]
    magnitudes = np.linalg.norm(normals, axis=1)
    good = magnitudes > 1e-9
    points, normals = points[good], normals[good] / magnitudes[good, None]
    origins = points - normals * 0.02
    directions = -normals
    locations, ray_ids, _ = mesh.ray.intersects_location(origins, directions, multiple_hits=True)
    if len(locations) == 0:
        return {"sample_count": int(sample_count), "valid_rays": 0, "minimum_mm": None,
                "p05_mm": None, "median_mm": None, "method": "inward normal ray chords"}
    dist = np.einsum("ij,ij->i", locations - origins[ray_ids], directions[ray_ids])
    valid = (dist > 0.05) & (dist < max(mesh.extents) * 1.05)
    per_ray = np.full(len(origins), np.inf)
    np.minimum.at(per_ray, ray_ids[valid], dist[valid])
    thickness = per_ray[np.isfinite(per_ray)]
    if not len(thickness):
        values = {"minimum_mm": None, "p05_mm": None, "median_mm": None}
    else:
        values = {"minimum_mm": float(thickness.min()), "p05_mm": float(np.percentile(thickness, 5)),
                  "median_mm": float(np.median(thickness))}
    return {"sample_count": int(sample_count), "valid_rays": int(len(thickness)),
            **values, "method": "minimum inward-normal chord per uniformly sampled surface point; sampled, not exhaustive"}


def surface_centroid(mesh: trimesh.Trimesh) -> np.ndarray:
    return np.average(mesh.triangles_center, axis=0, weights=mesh.area_faces)


def estimated_mass_cases(mesh: trimesh.Trimesh) -> list[dict[str, Any]]:
    vol = max(float(mesh.volume), 0.0)
    shell_v = min(vol, float(mesh.area) * SHELL_EQUIVALENT_MM)
    shell_com = surface_centroid(mesh)
    volume_com = mesh.center_mass
    interior = max(vol - shell_v, 0.0)
    cases = []
    for fill in INFILL_RATIOS:
        fill_v = fill * interior
        total_v = shell_v + fill_v
        com = (shell_v * shell_com + fill_v * volume_com) / max(total_v, 1e-12)
        cases.append({"infill_fraction": fill, "shell_equivalent_volume_mm3": shell_v,
                      "infill_equivalent_volume_mm3": fill_v,
                      "estimated_mass_g_at_PLA_1.24_g_cm3": total_v / 1000.0 * PLA_DENSITY_G_CM3,
                      "estimated_center_of_mass_mm": [float(v) for v in com]})
    return cases


def ring_contact_points(site: dict[str, Any], translation: np.ndarray, rotation: np.ndarray) -> list[dict[str, Any]]:
    inner_r = INNER / 2.0
    center_y = CY
    points = []
    for diameter in BRANCH_DIAMETERS_MM:
        for xoff in CONTACT_X_VARIANTS:
            for zoff in CONTACT_Z_VARIANTS:
                # The rod's center remains inside the clear opening; contact is
                # reported at the actual inner wall location under that rod.
                xlocal = float(xoff)
                if abs(xlocal) >= inner_r:
                    continue
                ylocal = center_y + math.sqrt(max(inner_r ** 2 - xlocal ** 2, 0.0))
                # The branch can slide along the extrusion direction. That
                # direction is a contact line; the actual support point is
                # selected on that line by each estimated mass centre below.
                local_touch = np.array([xlocal, ylocal, 0.0])
                world = rotation @ local_touch + translation
                points.append({"branch_diameter_mm": diameter, "contact_x_offset_mm": xoff,
                               "contact_z_offset_mm": zoff,
                               "hook_inner_wall_contact_point_mm": [float(v) for v in world]})
    return points


def simulate_balance(final: trimesh.Trimesh, translation: np.ndarray, rotation: np.ndarray,
                     name: str) -> dict[str, Any]:
    mass_cases = estimated_mass_cases(final)
    contacts = ring_contact_points({}, translation, rotation)
    all_scenarios = []
    for mass_case in mass_cases:
        com = np.asarray(mass_case["estimated_center_of_mass_mm"])
        for contact in contacts:
            point0 = np.asarray(contact["hook_inner_wall_contact_point_mm"])
            branch_axis = rotation @ np.array([0.0, 0.0, 1.0])
            branch_axis /= np.linalg.norm(branch_axis)
            branch_radius = contact["branch_diameter_mm"] / 2.0
            available_slide = max(0.0, EXTRUSION_DEPTH_MM / 2.0 - branch_radius)
            preferred_slide = float(np.dot(com - point0, branch_axis))
            slide = float(np.clip(preferred_slide + contact["contact_z_offset_mm"],
                                  -available_slide, available_slide))
            point = point0 + branch_axis * slide
            delta = com - point
            drop = float(-delta[1])  # display +Y is up, so a stable centre is below contact
            lateral = float(np.linalg.norm(delta[[0, 2]]))
            angle = float(math.degrees(math.atan2(lateral, drop))) if drop > 0 else 180.0
            all_scenarios.append({**contact, "infill_fraction": mass_case["infill_fraction"],
                                  "sliding_support_contact_point_mm": point.tolist(),
                                  "branch_axis_sliding_mm": slide,
                                  "center_of_mass_mm": com.tolist(), "vertical_drop_mm": drop,
                                  "lateral_offset_3d_mm": lateral, "initial_pose_tilt_deg": angle,
                                  "stable_below_contact": drop > 0})
    sorted_angles = sorted(s["initial_pose_tilt_deg"] for s in all_scenarios)
    nominal = min(all_scenarios, key=lambda s: (abs(s["branch_diameter_mm"] - 1.5)
                                               + abs(s["contact_x_offset_mm"])
                                               + abs(s["contact_z_offset_mm"])
                                               + abs(s["infill_fraction"] - 0.2)))
    nominal_point = np.asarray(nominal["sliding_support_contact_point_mm"])
    nominal_com = np.asarray(nominal["center_of_mass_mm"])
    d = nominal_com - nominal_point
    if np.linalg.norm(d) > 1e-9 and d[1] < 0:
        align = trimesh.geometry.align_vectors(d / np.linalg.norm(d), [0.0, -1.0, 0.0])
        align_r = align[:3, :3] if align.shape == (4, 4) else align
        hanging_mesh = final.copy()
        hanging_mesh.vertices = (hanging_mesh.vertices - nominal_point) @ align_r.T + nominal_point
        hanging_pose = "nominal branch center point; rotate COM below contact in 3D"
    else:
        hanging_mesh = final.copy()
        hanging_pose = "not stable below contact in nominal display pose; no corrective geometry rotation"
    span = final.extents
    return {
        "support_model": "single tree-branch contact point on the upper inner hook wall",
        "branch_diameters_mm": list(BRANCH_DIAMETERS_MM),
        "contact_variations_x_mm": list(CONTACT_X_VARIANTS),
        "contact_variations_z_mm": list(CONTACT_Z_VARIANTS),
        "infill_fractions": list(INFILL_RATIOS),
        "mass_density_assumption": f"PLA {PLA_DENSITY_G_CM3} g/cm3; two 0.45 mm perimeter lines approximated by {SHELL_EQUIVALENT_MM} mm shell; interior fill varied",
        "mass_cases": mass_cases,
        "nominal_hook_inner_wall_touch_point_mm": nominal["hook_inner_wall_contact_point_mm"],
        "nominal_contact_point_mm": nominal["sliding_support_contact_point_mm"],
        "nominal_center_of_mass_mm": nominal["center_of_mass_mm"],
        "nominal_initial_pose_tilt_deg": nominal["initial_pose_tilt_deg"],
        "max_initial_pose_tilt_deg_over_variations": max(sorted_angles),
        "p95_initial_pose_tilt_deg_over_variations": float(np.percentile(sorted_angles, 95)),
        "minimum_vertical_drop_mm_over_variations": float(min(s["vertical_drop_mm"] for s in all_scenarios)),
        "stable_below_contact_all_variations": bool(all(s["stable_below_contact"] for s in all_scenarios)),
        "scenario_count": len(all_scenarios),
        "worst_case_scenario": max(all_scenarios, key=lambda s: s["initial_pose_tilt_deg"]),
        "best_case_scenario": min(all_scenarios, key=lambda s: s["initial_pose_tilt_deg"]),
        "nominal_equilibrium_pose": hanging_pose,
        "_hanging_mesh": hanging_mesh,
        "_balance_scenarios": all_scenarios,
    }


def capture_open_gap_probe(hook: trimesh.Trimesh, bone: trimesh.Trimesh,
                           translation: np.ndarray, rotation: np.ndarray) -> float:
    # Swept 2 mm branch cylinder: centerline travels from the ring center
    # outward through the lower-right gap. Check full prism against anatomy.
    a = math.radians(270.0 + GAP_ANGLE / 2.0)
    xmid, ymid = 2.75 * math.cos(a), CY + 2.75 * math.sin(a)
    path = LineString([(0.0, CY), (xmid, ymid), (8.0, ymid + 1.0)]).buffer(1.0, cap_style="round", quad_segs=24)
    probe = trimesh.creation.extrude_polygon(path, EXTRUSION_DEPTH_MM + 0.6, engine="earcut")
    probe.apply_translation([0, 0, -(EXTRUSION_DEPTH_MM + 0.6) / 2])
    transform = np.eye(4); transform[:3, :3] = rotation; transform[:3, 3] = translation
    probe.apply_transform(transform)
    inter = boolean_intersection(bone, probe)
    return float(inter.volume) if inter else 0.0


def thickness_for_orientation(site: dict[str, Any], yaw: int) -> float:
    if yaw % 180 == 0:
        return min(site["vertical_chord_mm"], site["depth_z_chord_mm"])
    return min(site["vertical_chord_mm"], site["width_x_chord_mm"])


def source_metadata(row: dict[str, str], path: Path, external: dict[str, Any]) -> dict[str, Any]:
    if row["id"] == "19":
        return external["sphenoid"]
    if row["id"] == "20":
        return external["newborn_skull"]
    acq_path = ROOT / "qa" / "acquisition.json"
    if not acq_path.exists(): acq_path = ROOT / "provenance" / "bonehub-acquisition.json"
    acquisition = json.loads(acq_path.read_text())
    key = f"{row['id']}_{row['name']}"
    return acquisition.get(key, {})


def render_mesh(mesh: trimesh.Trimesh, record: dict[str, Any], out: Path, kind: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    from matplotlib.collections import PolyCollection

    display = mesh
    if len(mesh.faces) > 16000:
        try:
            display = mesh.simplify_quadric_decimation(face_count=16000)
        except Exception:
            display = mesh
    fig = plt.figure(figsize=(5.0, 5.0), facecolor="white")
    if kind in {"front", "side"}:
        ax = fig.add_subplot(111)
        if kind == "front":
            i, j, depth = 0, 1, 2
        elif record["name"] in LONG_BONES:
            i, j, depth = 0, 2, 1
        else:
            i, j, depth = 2, 1, 0
        triangles = display.vertices[display.faces]
        normals = display.face_normals
        light = 0.56 + 0.44 * np.clip(np.abs(normals[:, depth]), 0.0, 1.0)
        base = np.array([0.78, 0.72, 0.60])
        colors = np.clip(base[None, :] * light[:, None] + 0.06, 0.0, 1.0)
        order = np.argsort(triangles[:, :, depth].mean(axis=1))
        polygons = triangles[order][:, :, [i, j]]
        ax.add_collection(PolyCollection(polygons, facecolors=colors[order], edgecolors="none", antialiased=True))
        projected = display.vertices[:, [i, j]]
        lo, hi = projected.min(axis=0), projected.max(axis=0)
        margin = max(2.5, float(max(hi - lo)) * 0.08)
        ax.set_xlim(lo[0] - margin, hi[0] + margin)
        ax.set_ylim(lo[1] - margin, hi[1] + margin)
        ax.set_aspect("equal", adjustable="box")
        ax.axis("off")
        ax.set_title("Frontal view" if kind == "front" else "Lateral view", fontsize=12)
    else:
        ax = fig.add_subplot(111, projection="3d", proj_type="ortho")
        tris = display.vertices[display.faces]
        normals = display.face_normals
        lightdir = np.array([-0.40, 0.55, 0.72])
        lightdir /= np.linalg.norm(lightdir)
        illum = 0.48 + 0.52 * np.clip(normals @ lightdir, 0.0, 1.0)
        base = np.array([0.78, 0.72, 0.60])
        colors = np.clip(base[None, :] * illum[:, None] + 0.05, 0.0, 1.0)
        poly = Poly3DCollection(tris, facecolors=colors, edgecolors="none", linewidths=0.0)
        ax.add_collection3d(poly)
        bounds = mesh.bounds
        center = mesh.center_mass
        radius = max(mesh.extents) * 0.58
        ax.set_xlim(center[0] - radius, center[0] + radius)
        ax.set_ylim(center[1] - radius, center[1] + radius)
        ax.set_zlim(center[2] - radius, center[2] + radius)
        ax.set_box_aspect((1, 1, 1))
        ax.view_init(elev=25, azim=-48)
        ax.set_axis_off()
        del bounds
        ax.set_title("Simulated hanging · 3D" if kind == "hanging" else "Perspective view", fontsize=12)
    fig.suptitle(f"{record['name']} · {record.get('status', 'GEOMETRY_SCREEN')}", fontsize=13)
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=135, bbox_inches="tight")
    plt.close(fig)


def render_catalogue(records: list[dict[str, Any]], catalogue: Path) -> list[Path]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    catalogue.mkdir(parents=True, exist_ok=True)
    outputs = []
    for kind in ("front", "side", "perspective", "hanging"):
        fig = plt.figure(figsize=(16, 20), facecolor="white")
        rows, cols = 5, 4
        for index, record in enumerate(records):
            mesh = load_mesh(ROOT / record["export"]["path"])
            if kind == "hanging":
                transform = np.asarray(record["suspension"]["equilibrium_transform_4x4"])
                mesh.apply_transform(transform)
            if len(mesh.faces) > 9000:
                try:
                    mesh = mesh.simplify_quadric_decimation(face_count=9000)
                except Exception:
                    pass
            ax = fig.add_subplot(rows, cols, index + 1, projection="3d" if kind in {"perspective", "hanging"} else None)
            if kind in {"front", "side"}:
                i, j, depth = (0, 1, 2) if kind == "front" else ((0, 2, 1) if record["name"] in LONG_BONES else (2, 1, 0))
                tri = mesh.vertices[mesh.faces]
                norm = mesh.face_normals
                illum = 0.55 + 0.45 * np.clip(np.abs(norm[:, depth]), 0., 1.)
                base = np.array([0.78, 0.72, 0.60])
                color = np.clip(base[None, :] * illum[:, None] + 0.05, 0., 1.)
                order = np.argsort(tri[:, :, depth].mean(axis=1))
                ax.add_collection(PolyCollection(tri[order][:, :, [i, j]], facecolors=color[order], edgecolors="none"))
                lo, hi = mesh.vertices[:, [i, j]].min(axis=0), mesh.vertices[:, [i, j]].max(axis=0)
                scale = 60.0  # one image unit represents the same physical mm in every tile
                ax.set_xlim(-scale, scale)
                ax.set_ylim(-scale, scale)
                ax.set_aspect("equal", adjustable="box")
                ax.axis("off")
            else:
                tri = mesh.vertices[mesh.faces]
                lightdir = np.array([-0.40, 0.55, 0.72]); lightdir /= np.linalg.norm(lightdir)
                shade = 0.48 + 0.52 * np.clip(mesh.face_normals @ lightdir, 0., 1.)
                base = np.array([0.78, 0.72, 0.60])
                colors = np.clip(base[None, :] * shade[:, None] + 0.05, 0., 1.)
                ax.add_collection3d(Poly3DCollection(tri, facecolors=colors, edgecolors="none"))
                c = mesh.center_mass; r = 63.0
                ax.set_xlim(c[0]-r,c[0]+r); ax.set_ylim(c[1]-r,c[1]+r); ax.set_zlim(c[2]-r,c[2]+r)
                ax.set_box_aspect((1,1,1)); ax.view_init(elev=25,azim=-48); ax.set_axis_off()
            dims = record["dimensions_mm"]
            ax.set_title(f"{record['name']} · {dims['max_mm']:.0f} mm", fontsize=9, pad=2)
            label = record["status"]
            color = "#1d6b3b" if label.startswith("PASS") else "#9b3429"
            if kind in {"perspective", "hanging"}:
                ax.text2D(0.02, 0.02, label, transform=ax.transAxes, fontsize=6, color=color)
            else:
                ax.text(0.02, 0.02, label, transform=ax.transAxes, fontsize=6, color=color)
        fig.suptitle({"front":"Front catalogue · same physical scale",
                      "side":"Lateral catalogue · same physical scale",
                      "perspective":"Perspective catalogue · same physical scale",
                      "hanging":"Simulated hanging catalogue · same physical scale"}[kind],fontsize=18)
        fig.tight_layout(rect=(0,0,1,0.98))
        dest=catalogue/f"catalogue_{kind}.png"
        fig.savefig(dest,dpi=130,bbox_inches="tight")
        plt.close(fig); outputs.append(dest)
    return outputs


def process_record(row: dict[str, str], hook: trimesh.Trimesh,
                   external: dict[str, Any]) -> dict[str, Any]:
    name = row["name"]
    src = source_file(row)
    qa_path = ROOT / "qa" / "v3_pieces" / f"{name}.json"
    qa_path.parent.mkdir(parents=True, exist_ok=True)
    for folder in ("v3_final", "v3_review"):
        (ROOT / "output" / folder / f"{name}_ornament.stl").unlink(missing_ok=True)
    record: dict[str, Any] = {
        "id": row["id"], "name": name, "source_category": row["source"],
        "created_utc": datetime.now(timezone.utc).isoformat(), "status": "REVIEW",
        "source_path": str(src.relative_to(ROOT)), "failures": [], "warnings": [],
    }
    if not src.exists():
        record["failures"].append("existing source mesh was not acquired")
        qa_path.write_text(json.dumps(record, indent=2))
        return record
    try:
        meta = source_metadata(row, src, external)
        original = load_mesh(src)
        original_stats = mesh_integrity(original)
        record["source"] = {
            "page": meta.get("source_page") or meta.get("license_url"),
            "source_sha256": sha256(src), "bytes": src.stat().st_size,
            "license": meta.get("license", "CC BY 4.0"), "dataset_path": meta.get("path"),
            "original_mesh": original_stats,
        }
        if not (original_stats["finite_vertices"] and original_stats["watertight"]
                and original_stats["winding_consistent"] and original_stats["is_volume"]):
            raise ValueError("source is not a finite, oriented, watertight volume; no repair attempted")
        posed, pose = display_pose(original, name)
        source_dims = [float(v) for v in posed.extents]
        target = float(row["target_max_mm"])
        scale = target / max(source_dims)
        posed.apply_scale(scale)
        posed.apply_translation(-posed.center_mass)
        bone_stats = mesh_integrity(posed)
        local_thickness = sampled_surface_thickness(posed, sample_count=1600,
                                                     seed=int(row["id"]) + 1204)
        record["pose"] = pose
        record["scale_factor_uniform"] = scale
        record["target_bone_max_dimension_mm"] = target
        record["source_dimensions_mm_after_pose"] = source_dims
        record["dimensions_mm"] = {
            "width_x_mm": float(posed.extents[0]), "height_y_mm": float(posed.extents[1]),
            "depth_z_mm": float(posed.extents[2]), "max_mm": float(max(posed.extents)),
        }
        record["bone_volume_mm3"] = float(posed.volume)
        record["bone_surface_area_mm2"] = float(posed.area)
        record["bone_topology_before_hook"] = bone_stats
        record["bone_sampled_local_thickness_mm"] = local_thickness
        if local_thickness.get("p05_mm") is not None and local_thickness["p05_mm"] < 0.8:
            record["warnings"].append("at least 5% of sampled inward-normal chords are below 0.8 mm; 0.4 mm nozzle may render these as one or two walls")
        if local_thickness.get("minimum_mm") is not None and local_thickness["minimum_mm"] < 0.4:
            record["warnings"].append("a sampled sub-0.4 mm anatomical feature may be lost with the stock nozzle")

        site_list = candidate_sites(posed, name)
        if not site_list:
            record["failures"].append("no reachable superior surface point for a hook root")
            qa_path.write_text(json.dumps(record, indent=2))
            return record
        # Test the most centered geometrically robust sites first. A small grid
        # search makes mandible and fibula attachments less brittle than a fixed point.
        estimated_com = np.asarray(estimated_mass_cases(posed)[1]["estimated_center_of_mass_mm"])
        def approximate_tilt(site):
            dy = site["top_y_mm"] - EXPOSED_STEM_MM + CY + INNER / 2.0 - estimated_com[1]
            dx = abs(site["x_mm"] - estimated_com[0])
            dz = max(0.0, abs(site["z_mm"] - estimated_com[2]) - 0.4)
            return math.degrees(math.atan2(math.hypot(dx, dz), max(dy, .01)))
        balanced_sites = sorted(site_list, key=approximate_tilt)
        candidates = []
        for site in balanced_sites[:18] + site_list[:5]:
            if site not in candidates:
                candidates.append(site)
        default_lifts = {"clavicle": 1.5, "scapula": 0.75, "sternum": 0.75, "sphenoid": 1.5}
        lift = float(os.environ.get("ORNAMENT_ROOT_LIFT_MM", default_lifts.get(name, 0)))
        if lift:
            # Relocate the unchanged hook upward by a small, documented amount.
            # This trades embedded root depth for additional insertion clearance.
            candidates = [{**site, "surface_y_mm": site["top_y_mm"],
                           "top_y_mm": site["top_y_mm"] + lift,
                           "root_lift_mm": lift} for site in candidates]
        attempts: list[dict[str, Any]] = []
        viable: list[tuple[float, dict[str, Any], int, trimesh.Trimesh, np.ndarray, np.ndarray, trimesh.Trimesh]] = []
        hook_volume = float(hook.volume)
        for site in candidates:
            for yaw in (0,):
                p_hook, trans, rot = placed_hook(hook, site, yaw)
                try:
                    overlap = boolean_intersection(posed, p_hook)
                    overlap_vol = float(overlap.volume) if overlap is not None else 0.0
                    gap_vol = capture_open_gap_probe(hook, posed, trans, rot)
                    if overlap_vol < 2.0 or overlap_vol > hook_volume * 0.85 or gap_vol > 0.05:
                        attempts.append({"site_mm": [site["x_mm"], site["top_y_mm"], site["z_mm"]],
                                         "yaw_deg": yaw, "overlap_mm3": overlap_vol, "open_gap_overlap_mm3": gap_vol,
                                         "rejected": "root overlap too small/large or gap obstructed"})
                        continue
                    union = trimesh.boolean.union([posed, p_hook], engine="manifold", check_volume=True)
                    if union is None or not isinstance(union, trimesh.Trimesh) or not len(union.faces):
                        attempts.append({"site_mm": [site["x_mm"], site["top_y_mm"], site["z_mm"]],
                                         "yaw_deg": yaw, "overlap_mm3": overlap_vol, "open_gap_overlap_mm3": gap_vol,
                                         "rejected": "Manifold3D union returned no mesh"})
                        continue
                    um = mesh_integrity(union)
                    if not (um["finite_vertices"] and um["watertight"] and um["winding_consistent"]
                            and um["is_volume"] and um["non_two_face_edges"] == 0):
                        attempts.append({"site_mm": [site["x_mm"], site["top_y_mm"], site["z_mm"]],
                                         "yaw_deg": yaw, "overlap_mm3": overlap_vol,
                                         "open_gap_overlap_mm3": gap_vol, "rejected": "union topology failed"})
                        continue
                    balance = simulate_balance(union, trans, rot, name)
                    min_root_axis = thickness_for_orientation(site, yaw)
                    angle = balance["max_initial_pose_tilt_deg_over_variations"]
                    aim = 2.0 if name in LONG_BONES else 16.0
                    thickness_penalty = max(0.0, 2.0 - min_root_axis) * 6.0
                    score = angle + thickness_penalty + max(0.0, 6.0 - overlap_vol) * 1.2
                    attempts.append({"site_mm": [site["x_mm"], site["top_y_mm"], site["z_mm"]],
                                     "yaw_deg": yaw, "overlap_mm3": overlap_vol,
                                     "open_gap_overlap_mm3": gap_vol,
                                     "root_site_axis_thickness_mm": min_root_axis,
                                     "worst_hanging_tilt_deg": angle, "preference_limit_deg": aim,
                                     "candidate_score": score, "union_topology": um})
                    viable.append((score, site, yaw, p_hook, trans, rot, union))
                except Exception as exc:
                    attempts.append({"site_mm": [site["x_mm"], site["top_y_mm"], site["z_mm"]],
                                     "yaw_deg": yaw, "error": f"{type(exc).__name__}: {exc}"})
        record["attachment_attempts"] = attempts
        if not viable:
            record["failures"].append("all tested hook sites failed intersection, clear-opening or boolean-union checks")
            qa_path.write_text(json.dumps(record, indent=2))
            return record
        viable.sort(key=lambda v: v[0])
        score, site, chosen_yaw, p_hook, trans, rot, final = viable[0]
        overlap = boolean_intersection(posed, p_hook)
        overlap_vol = float(overlap.volume) if overlap is not None else 0.0
        gap_vol = capture_open_gap_probe(hook, posed, trans, rot)
        final_stats = mesh_integrity(final)
        expected = float(posed.volume + hook.volume - overlap_vol)
        volume_error = abs(float(final.volume) - expected)
        contact_data = simulate_balance(final, trans, rot, name)
        hanging_mesh = contact_data.pop("_hanging_mesh")
        balance_scenarios = contact_data.pop("_balance_scenarios")
        nominal_point = np.asarray(contact_data["nominal_contact_point_mm"])
        nominal_com = np.asarray(contact_data["nominal_center_of_mass_mm"])
        d = nominal_com - nominal_point
        if np.linalg.norm(d) > 1e-9 and d[1] < 0:
            align = trimesh.geometry.align_vectors(d / np.linalg.norm(d), [0.0, -1.0, 0.0])
            align_r = align[:3, :3] if align.shape == (4, 4) else align
            rot4 = np.eye(4); rot4[:3, :3] = align_r
            rot4[:3, 3] = nominal_point - align_r @ nominal_point
        else:
            rot4 = np.eye(4)
        root_thickness = thickness_for_orientation(site, int(round(np.rad2deg(math.acos(np.clip(rot[0,0],-1,1))) / 90)) * 90)
        root_metrics = {
            "site_mm": [site["x_mm"], site["top_y_mm"], site["z_mm"]],
            "site_vertical_chord_mm": site["vertical_chord_mm"],
            "site_width_x_chord_mm": site["width_x_chord_mm"],
            "site_depth_z_chord_mm": site["depth_z_chord_mm"],
            "minimum_relevant_root_site_thickness_mm": float(root_thickness),
            "nominal_root_embedded_depth_mm": ROOT_EMBED_MM - float(site.get("root_lift_mm", 0)),
            "nominal_exposed_stem_mm": EXPOSED_STEM_MM + float(site.get("root_lift_mm", 0)),
            "root_lift_above_sampled_surface_mm": float(site.get("root_lift_mm", 0)),
            "root_overlap_volume_mm3": overlap_vol,
            "open_gap_bone_intersection_volume_mm3": gap_vol,
            "hook_yaw_about_display_Y_deg": chosen_yaw,
            "root_translation_mm": [float(v) for v in trans],
        }
        union_data = {"bone_volume_mm3": float(posed.volume), "hook_volume_mm3": float(hook.volume),
                      "union_volume_mm3": float(final.volume), "expected_union_volume_mm3": expected,
                      "volume_error_mm3": volume_error}
        full_bounds_dims = [float(v) for v in final.extents]
        within_build = bool(np.all(np.asarray(full_bounds_dims) <= PRINTER_SAFE_LIMIT_MM))
        hook_dims_after = [float(v) for v in p_hook.extents]
        ring_actual = build_hook(8.0)[1]
        valid = (
            final_stats["finite_vertices"] and final_stats["watertight"] and final_stats["winding_consistent"]
            and final_stats["is_volume"] and final_stats["non_two_face_edges"] == 0
            and overlap_vol >= 2.0 and gap_vol <= 0.05
            and volume_error <= max(0.1, expected * 0.0005)
            and within_build and contact_data["stable_below_contact_all_variations"]
            and final_stats["components"] == 1
        )
        long_bone_tilt_limit = 2.0 if name in LONG_BONES else 16.0
        if contact_data["max_initial_pose_tilt_deg_over_variations"] > long_bone_tilt_limit:
            record["warnings"].append(f"initial-pose tilt under the stated contact/infill variants exceeds {long_bone_tilt_limit:g} degrees")
            valid = False
        if root_thickness < 1.5:
            record["failures"].append("attachment site does not provide 1.5 mm local bone chord for the root")
            valid = False
        if final_stats["components"] != 1:
            record["warnings"].append(f"fused STL has {final_stats['components']} components; source model contained {bone_stats['components']} separate shell(s)")
            valid = False
        if not within_build:
            record["failures"].append("full ornament exceeds the 160 mm practical A1 mini envelope")
            valid = False
        if not contact_data["stable_below_contact_all_variations"]:
            record["failures"].append("center of mass is not below the support point for every mass/contact case")
            valid = False
        if volume_error > max(0.1, expected * 0.0005):
            record["failures"].append("union volume differs materially from bone + hook - intersection")
            valid = False

        outdir = ROOT / "output" / ("v3_final" if valid else "v3_review")
        outdir.mkdir(parents=True, exist_ok=True)
        out = outdir / f"{name}_ornament.stl"
        final.export(out, file_type="stl")
        reread = load_mesh(out)
        reread_stats = mesh_integrity(reread)
        reread_ok = (reread_stats["finite_vertices"] and reread_stats["watertight"]
                     and reread_stats["winding_consistent"] and reread_stats["is_volume"]
                     and reread_stats["non_two_face_edges"] == 0)
        if not reread_ok:
            valid = False
            record["failures"].append("re-imported STL failed mesh-integrity checks")
            review_out = ROOT / "output" / "v3_review" / out.name
            review_out.parent.mkdir(parents=True, exist_ok=True)
            if out != review_out:
                out.replace(review_out); out = review_out

        record["attachment"] = root_metrics
        record["hook_design"] = {
            "outer_diameter_mm": ring_actual["outer_diameter_mm"],
            "inner_diameter_mm": ring_actual["inner_diameter_mm"],
            "radial_wall_mm": RADIAL_WALL_MM, "extrusion_depth_mm": EXTRUSION_DEPTH_MM,
            "minimum_clear_opening_mm": MIN_CLEAR_OPENING_MM,
            "exposed_stem_mm": EXPOSED_STEM_MM + float(site.get("root_lift_mm", 0)),
            "root_embedded_depth_mm": ROOT_EMBED_MM - float(site.get("root_lift_mm", 0)),
            "root_flare_width_mm": 2.4,
            "dimensions_after_placement_mm": hook_dims_after,
        }
        record["boolean_union"] = {**union_data, "intersection_volume_mm3": overlap_vol,
                                   "open_gap_clear_mm": gap_vol <= 0.05}
        record["fused_mesh"] = final_stats
        record["stl_reimport_validation"] = reread_stats
        record["a1_mini_fit"] = {
            "build_volume_mm": PRINTER_LIMIT_MM.tolist(), "safety_envelope_mm": PRINTER_SAFE_LIMIT_MM.tolist(),
            "full_ornament_bounds_mm": full_bounds_dims,
            "within_practical_envelope": within_build,
            "stock_nozzle_mm": 0.4, "hook_radial_wall_to_nozzle_ratio": RADIAL_WALL_MM / 0.4,
            "hook_depth_to_0.2_layer_height_layers": EXTRUSION_DEPTH_MM / 0.2,
            "slicer_application_run": False,
            "fit_note": "All axes are checked against 160 mm practical envelope; features are assessed against Bambu's included 0.4 mm nozzle, not a Bambu Studio slice.",
        }
        record["suspension"] = {
            **contact_data,
            "equilibrium_transform_4x4": rot4.tolist(),
            "contact_assumptions": "1-2 mm branch seated at inner upper arc; contact varied ±0.10 mm in the hook plane; branch-line sliding is projected within the available 2.8 mm channel clearance; shell-equivalent plus 10-30% infill mass.",
        }
        record["export"] = {"path": str(out.relative_to(ROOT)), "sha256": sha256(out),
                            "bytes": out.stat().st_size, "reimport_pass": reread_ok}
        record["status"] = "PASS" if valid else "REVIEW"
        record["visual"] = {}
        record["_mesh"] = final
        record["_hanging_mesh"] = hanging_mesh
        record["_bone"] = posed
        record["_hook"] = p_hook
        qa_path.write_text(json.dumps({k:v for k,v in record.items() if not k.startswith("_")},indent=2))
        record["_qa_path"] = qa_path
        print(f"{name}: {record['status']} overlap={overlap_vol:.2f} mm3 tilt={contact_data['max_initial_pose_tilt_deg_over_variations']:.2f}°", flush=True)
        return record
    except Exception as exc:
        record["failures"].append(f"{type(exc).__name__}: {exc}")
        qa_path.write_text(json.dumps(record, indent=2))
        print(f"{name}: REVIEW — {record['failures'][-1]}", flush=True)
        return record


def process_one(row: dict[str, str], hook: trimesh.Trimesh, external: dict[str, Any]) -> dict[str, Any]:
    return process_record(row, hook, external)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", action="append", default=[])
    args = parser.parse_args()
    rows = list(csv.DictReader((ROOT / "collection.csv").open()))
    if args.only:
        wanted = {name.lower() for name in args.only}
        rows = [row for row in rows if row["name"].lower() in wanted]
        if {row["name"].lower() for row in rows} != wanted:
            parser.error("unknown collection name")
    external_path = ROOT / "qa" / "external_sources" / "acquisition.json"
    if not external_path.exists(): external_path = ROOT / "provenance" / "external-acquisition.json"
    external = json.loads(external_path.read_text())
    hook, hook_meta = build_hook(8.0)
    if not hook.is_watertight or hook_meta["calculated_tip_clearance_mm"] < MIN_CLEAR_OPENING_MM - 1e-6:
        raise SystemExit("mini hook failed geometry/opening screening")
    records = []
    for row in rows:
        record = process_one(row, hook, external)
        records.append(record)
        if "_mesh" not in record:
            continue
        name = record["name"]
        render_dir = ROOT / "renders" / "v3"
        paths = {}
        for kind in ("front", "side", "perspective", "hanging"):
            render_mesh(record["_hanging_mesh"] if kind == "hanging" else record["_mesh"], record,
                        render_dir / f"{name}_{kind}.png", kind)
            paths[kind] = str((render_dir / f"{name}_{kind}.png").relative_to(ROOT))
        record["visual"] = paths
        record["_qa_path"].write_text(json.dumps({k:v for k,v in record.items() if not k.startswith("_")},indent=2))
    # Refresh aggregate JSON for a full run; partial runs retain other pieces.
    qa_root = ROOT / "qa" / "v3_pieces"
    records_json=[]
    for row in csv.DictReader((ROOT/"collection.csv").open()):
        p=qa_root/f"{row['name']}.json"
        if p.exists(): records_json.append(json.loads(p.read_text()))
    (ROOT/"qa"/"v3_validation.json").write_text(json.dumps(records_json,indent=2))
    good=sum(r.get("status")=="PASS" for r in records)
    review=len(records)-good
    print(f"Completed {len(records)} requested ornaments; PASS={good} REVIEW={review}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
