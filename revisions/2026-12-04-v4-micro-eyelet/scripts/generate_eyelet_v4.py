#!/usr/bin/env python3
"""Micro Eyelet v4: one closed 5 mm ring with integrated rounded foot."""
from pathlib import Path
import json
import numpy as np
import trimesh
from shapely.geometry import Point,box
from shapely.ops import unary_union

ROOT=Path(__file__).resolve().parent
OD=5.0
ID=2.0
DEPTH=2.4
RADIAL_WALL=1.5
EMBED=0.7
CENTER_Y=OD/2-EMBED
# The exact circular annulus has 0.7 mm nominal embedment. A low rounded
# pad broadens its connection without rising into the circular aperture.
outer=Point(0,CENTER_Y).buffer(OD/2,quad_segs=96)
hole=Point(0,CENTER_Y).buffer(ID/2,quad_segs=96)
annulus=outer.difference(hole)
foot=box(-1.85,-0.48,1.85,0.42).buffer(0.20,join_style='round',quad_segs=24)
profile=unary_union([annulus,foot]).difference(hole)

def make_eyelet(coupon=False):
 shape=profile
 if coupon:
  # Coupon's broad tab is below the surface (Y=0), preserving the full hole.
  tab=box(-7,-5.5,7,0.0).buffer(.4,join_style='round',quad_segs=16)
  shape=unary_union([shape,tab]).difference(hole)
 mesh=trimesh.creation.extrude_polygon(shape,DEPTH,engine='earcut')
 mesh.apply_translation([0,0,-DEPTH/2])
 return mesh

def main():
 out=ROOT/'output'/'v4_eyelet';out.mkdir(parents=True,exist_ok=True)
 eyelet=make_eyelet();coupon=make_eyelet(True)
 # Intersect a 1.99 mm cylinder with the exported solid (avoid coincident
 # polygon boundaries while checking the actual through-path).
 cyl=trimesh.creation.cylinder(radius=.995,height=DEPTH+2,sections=256)
 cyl.apply_translation([0,CENTER_Y,0])
 def obstruction(m):
  x=trimesh.boolean.intersection([m,cyl],engine='manifold')
  return abs(float(x.volume)) if x is not None and len(x.faces) else 0.
 values={'design':'Micro Eyelet v4','outer_diameter_mm':OD,'inner_diameter_mm':ID,
         'radial_wall_mm':RADIAL_WALL,'extrusion_depth_mm':DEPTH,'ring_embedment_mm':EMBED,
         'foot_width_mm':4.1,'foot_lowest_y_mm':-.68,'foot_top_y_mm':.62,
         'exposed_stem_mm':0,'eyelet_components':len(eyelet.split()),'coupon_components':len(coupon.split()),
         'eyelet_watertight':eyelet.is_watertight,'coupon_watertight':coupon.is_watertight,
         'eyelet_hole_probe_1_99mm_intersection_mm3':obstruction(eyelet),
         'coupon_hole_probe_1_99mm_intersection_mm3':obstruction(coupon),
         'note':'Polygonal circular approximations; nominal 2 mm opening. Inspect actual toolpaths and physical clearance.'}
 if not (eyelet.is_volume and coupon.is_volume and values['eyelet_components']==values['coupon_components']==1 and values['eyelet_hole_probe_1_99mm_intersection_mm3']<1e-5 and values['coupon_hole_probe_1_99mm_intersection_mm3']<1e-5):raise RuntimeError(values)
 eyelet.export(out/'micro_eyelet_5mm.stl');coupon.export(out/'micro_eyelet_5mm_coupon.stl')
 (out/'canonical_validation.json').write_text(json.dumps(values,indent=2)); print(json.dumps(values,indent=2))
if __name__=='__main__':main()
