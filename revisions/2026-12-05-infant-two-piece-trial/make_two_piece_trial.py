#!/usr/bin/env python3
"""Recreate the experimental infant split in two printable orientations.

Example: .venv/bin/python revisions/2026-12-05-infant-two-piece-trial/make_two_piece_trial.py --output /tmp/infant-split
The cut is in original-model coordinates; the source STL is never modified.
"""
import argparse
import json
from pathlib import Path
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
mesh = trimesh.load_mesh(ROOT / 'assets/ornaments/infant_cranium_13_months_ornament.stl')
cut = 10.0
metrics = {'split_original_y_mm': cut, 'source_volume_mm3': float(mesh.volume)}
for sign, name in [(1, 'upper_with_eyelet'), (-1, 'lower')]:
    box = trimesh.creation.box(extents=[100, 100, 140])
    box.apply_translation([0, cut + sign * 50, 0])
    part = trimesh.boolean.intersection([mesh, box], engine='manifold')
    components = part.split(only_watertight=False)
    cap = np.all(np.abs(part.vertices[part.faces][:, :, 1] - cut) < 1e-4, axis=1)
    area = float(part.area_faces[cap].sum())
    if len(components) != 1 or not part.is_watertight or not part.is_volume:
        raise ValueError(f'{name} failed topology validation')
    transform = trimesh.transformations.rotation_matrix(sign * np.pi / 2, [1, 0, 0])
    part.apply_transform(transform)
    part.export(args.output / f'{name}.stl')
    metrics[name] = {'volume_mm3': float(part.volume), 'components': len(components),
                     'watertight': part.is_watertight, 'cut_face_area_mm2': area,
                     'extents_mm': part.extents.tolist()}
    if sign == 1:
        probe = trimesh.creation.cylinder(radius=0.995, height=4.4, sections=256)
        probe.apply_translation([3.440796508789063, 26.7629, -5.008506088256837])
        probe.apply_transform(transform)
        obstruction = trimesh.boolean.intersection([part, probe], engine='manifold')
        obstruction_volume = 0.0 if obstruction is None or obstruction.is_empty else float(obstruction.volume)
        metrics[name]['bore_probe_intersection_mm3'] = obstruction_volume
        if obstruction_volume > 1e-4:
            raise ValueError('Eyelet bore is obstructed')
metrics['volume_error_mm3'] = sum(metrics[name]['volume_mm3'] for name in ('upper_with_eyelet', 'lower')) - mesh.volume
if abs(metrics['volume_error_mm3']) > 0.001:
    raise ValueError('Split volume mismatch')
(args.output / 'split_qa.json').write_text(json.dumps(metrics, indent=2) + '\n')
print(json.dumps(metrics, indent=2))
