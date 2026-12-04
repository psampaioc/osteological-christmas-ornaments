#!/usr/bin/env python3
"""Generate the private miniature FDM hook family and three print coupons."""
from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import LineString, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent
RADIAL_WALL_MM = 1.5
EXTRUSION_DEPTH_MM = 2.8
MIN_CLEAR_OPENING_MM = 2.5
EXPOSED_STEM_MM = 0.75
ROOT_EMBED_MM = 3.0
ROOT_FLARE_WIDTH_MM = 2.4


def build_hook(outer_diameter_mm: float, *, coupon: bool = False) -> tuple[trimesh.Trimesh, dict]:
    outer_r = outer_diameter_mm / 2.0
    inner_r = outer_r - RADIAL_WALL_MM
    center_r = (outer_r + inner_r) / 2.0
    if inner_r <= 1.0:
        raise ValueError("hook inner opening is too small")
    chord_between_centerline_tips = MIN_CLEAR_OPENING_MM + RADIAL_WALL_MM
    half_gap = math.degrees(math.asin(chord_between_centerline_tips / (2.0 * center_r)))
    gap_angle = 2.0 * half_gap
    center_y = outer_r + EXPOSED_STEM_MM
    start, stop = 90.0 + half_gap, 450.0 - half_gap
    angles = np.linspace(start, stop, max(160, int((360.0 - gap_angle) * 1.25)) + 1)
    arc_points = [
        (center_r * math.cos(math.radians(a)), center_y + center_r * math.sin(math.radians(a)))
        for a in angles
    ]
    arc = LineString(arc_points).buffer(
        RADIAL_WALL_MM / 2.0, cap_style="round", join_style="round", quad_segs=12
    )

    # A short exposed neck joins the lower ring to a rounded, flared root.
    # The flare's furthest point sits ROOT_EMBED_MM below the target surface
    # after placement; it is wider only inside the bone.
    ring_bottom_center = center_y - center_r
    neck = LineString([(0.0, ring_bottom_center), (0.0, -0.45)]).buffer(
        RADIAL_WALL_MM / 2.0, cap_style="round", join_style="round", quad_segs=12
    )
    root_r = ROOT_FLARE_WIDTH_MM / 2.0
    root_tip_local_y = EXPOSED_STEM_MM - ROOT_EMBED_MM
    root_tip_center_y = root_tip_local_y + root_r
    flare = LineString([(0.0, -0.45), (0.0, root_tip_center_y)]).buffer(
        root_r, cap_style="round", join_style="round", quad_segs=12
    )
    pieces = [arc, neck, flare]
    if coupon:
        # A small flat tab makes the three hooks self-standing print and load
        # checks. It is not part of any ornament hook.
        tab = box(-6.0, root_tip_local_y - 4.0, 6.0, root_tip_local_y + 0.2).buffer(
            0.45, join_style="round", quad_segs=8
        )
        pieces.append(tab)
    shape = unary_union(pieces)
    mesh = trimesh.creation.extrude_polygon(shape, EXTRUSION_DEPTH_MM, engine="earcut")
    mesh.apply_translation([0.0, 0.0, -EXTRUSION_DEPTH_MM / 2.0])
    mesh.remove_unreferenced_vertices()
    if not (mesh.is_watertight and mesh.is_winding_consistent and mesh.is_volume
            and len(mesh.split(only_watertight=False)) == 1):
        raise ValueError(f"generated {outer_diameter_mm:g} mm hook failed closed-volume QA")

    measured_ring_od = max(arc.bounds[2] - arc.bounds[0], arc.bounds[3] - arc.bounds[1])
    metadata = {
        "outer_diameter_mm": outer_diameter_mm,
        "inner_diameter_mm": 2.0 * inner_r,
        "radial_wall_mm": RADIAL_WALL_MM,
        "extrusion_depth_mm": EXTRUSION_DEPTH_MM,
        "minimum_clear_opening_mm": MIN_CLEAR_OPENING_MM,
        "calculated_tip_clearance_mm": 2.0 * center_r * math.sin(math.radians(half_gap)) - RADIAL_WALL_MM,
        "opening_angle_deg": gap_angle,
        "exposed_stem_mm": EXPOSED_STEM_MM,
        "root_embedded_depth_mm": ROOT_EMBED_MM,
        "root_flare_width_mm": ROOT_FLARE_WIDTH_MM,
        "coupon_tab": coupon,
        "mesh_extents_mm": [float(v) for v in mesh.extents],
        "mesh_volume_mm3": float(mesh.volume),
        "watertight": bool(mesh.is_watertight),
        "components": len(mesh.split(only_watertight=False)),
        "faces": int(len(mesh.faces)),
    }
    metadata["measured_ring_od_mm"] = float(measured_ring_od)
    return mesh, metadata


def main() -> None:
    mini_dir = ROOT / "input" / "hooks"
    coupon_dir = ROOT / "output" / "hook_test_coupons"
    mini_dir.mkdir(parents=True, exist_ok=True)
    coupon_dir.mkdir(parents=True, exist_ok=True)
    records = {"generated_utc": datetime.now(timezone.utc).isoformat(), "hooks": []}
    for od in (7.0, 8.0, 9.0):
        mesh, meta = build_hook(od, coupon=False)
        if od == 8.0:
            mesh.export(mini_dir / "mini_hook_8mm.stl")
        coupon_mesh, coupon_meta = build_hook(od, coupon=True)
        coupon_path = coupon_dir / f"mini_hook_test_{int(od)}mm.stl"
        coupon_mesh.export(coupon_path)
        meta["coupon"] = {**coupon_meta, "path": str(coupon_path.relative_to(ROOT))}
        records["hooks"].append(meta)
    (ROOT / "qa" / "mini_hook_geometry.json").write_text(json.dumps(records, indent=2))
    print(f"Generated three coupons; default hook: {mini_dir / 'mini_hook_8mm.stl'}")


if __name__ == "__main__":
    main()
