"""One-piece cantilever to compare support removal. Not anatomical or load certified."""
import sys,trimesh
from pathlib import Path
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-09-removable-supports';D.mkdir(exist_ok=True)
a=trimesh.creation.box(extents=[7,8,5.3]);a.apply_translation([0,0,2.65]);b=trimesh.creation.box(extents=[24,8,2]);b.apply_translation([8.5,0,6]);m=trimesh.boolean.union([a,b],engine='manifold');assert m.is_volume and len(m.split())==1
(D/'qa').mkdir(exist_ok=True);m.export(D/'qa/support_removal_coupon.stl');print('bounds',m.extents,'volume',m.volume)
