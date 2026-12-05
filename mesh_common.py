"""Shared, revision-neutral mesh geometry and visualization utilities."""
from __future__ import annotations
import math
from pathlib import Path
from typing import Any
import numpy as np
import trimesh
ROOT = Path(__file__).resolve().parent
LONG_BONES = {"femur", "clavicle", "tibia", "fibula", "rib_1"}
SHELL_EQUIVALENT_MM = 0.9
PLA_DENSITY_G_CM3 = 1.24
INFILL_RATIOS = (0.1, 0.2, 0.3)
import hashlib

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


def _contiguous_ray_chord(hits: np.ndarray, coordinate: float) -> float:
    # Hits from the negative axis direction pair into solid intervals for an
    # oriented closed mesh. Do not span gaps or opposite walls of hollow bone.
    if len(hits) < 2: return 0.0
    for lo, hi in zip(hits[0::2], hits[1::2]):
        if lo - 1e-4 <= coordinate <= hi + 1e-4:
            return float(hi - lo)
    return 0.0


def root_site_measurements(mesh: trimesh.Trimesh, x: float, z: float) -> dict[str, float] | None:
    b = mesh.bounds
    margin = max(3.0, float(max(mesh.extents)) * .08)
    y_hits = ray_values(mesh, np.array([x, b[1, 1] + margin, z]), np.array([0., -1., 0.]))
    if len(y_hits) < 2: return None
    top = float(y_hits[-1])
    vertical = float(y_hits[-1] - y_hits[-2])
    if vertical <= 0: return None
    probe_y = top - min(.4, max(.015, vertical * .5))
    x_hits = ray_values(mesh, np.array([b[0, 0] - margin, probe_y, z]), np.array([1., 0., 0.]))
    z_hits = ray_values(mesh, np.array([x, probe_y, b[1, 2] + margin]), np.array([0., 0., -1.]))
    return {"top_y_mm":top,"vertical_chord_mm":vertical,
            "width_x_chord_mm":_contiguous_ray_chord(x_hits,x),
            "depth_z_chord_mm":_contiguous_ray_chord(z_hits,z)}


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
            superior_bonus = (1.5 if name == "infant_cranium_13_months" else 0.05) * dims["top_y_mm"]
            sites.append({"x_mm": float(x), "z_mm": float(z), **dims,
                          "pre_score": thickness_score + superior_bonus - balance_penalty})
    return sorted(sites, key=lambda s: s["pre_score"], reverse=True)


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
        base = np.array([0.88, 0.88, 0.86])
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
        base = np.array([0.88, 0.88, 0.86])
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
        ax.view_init(elev=25, azim=-48, vertical_axis="y")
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
                base = np.array([0.88, 0.88, 0.86])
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
                base = np.array([0.88, 0.88, 0.86])
                colors = np.clip(base[None, :] * shade[:, None] + 0.05, 0., 1.)
                ax.add_collection3d(Poly3DCollection(tri, facecolors=colors, edgecolors="none"))
                c = mesh.center_mass; r = 63.0
                ax.set_xlim(c[0]-r,c[0]+r); ax.set_ylim(c[1]-r,c[1]+r); ax.set_zlim(c[2]-r,c[2]+r)
                ax.set_box_aspect((1,1,1)); ax.view_init(elev=25,azim=-48,vertical_axis="y"); ax.set_axis_off()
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
