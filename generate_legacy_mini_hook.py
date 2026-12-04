#!/usr/bin/env python3
"""Independent 7 mm hook: legacy bottom stem and lower-right gap."""
from pathlib import Path
import json, math
import numpy as np
import trimesh
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

ROOT=Path(__file__).resolve().parent
OD=7.; WALL=1.5; INNER=4.; DEPTH=2.8; GAP=2.5; STEM=0.75; EMBED=3.0
R=(OD-WALL)/2
CY=OD/2+STEM
GAP_ANGLE=math.degrees(2*math.asin((GAP+WALL)/(2*R)))
# Arc starts at the free right endpoint and goes anticlockwise over the crown,
# ending at the bottom endpoint, to which the root and stem are attached.
START=270+GAP_ANGLE; END=630
pts=[(R*math.cos(math.radians(a)),CY+R*math.sin(math.radians(a))) for a in np.linspace(START,END,500)]
arc=LineString(pts).buffer(WALL/2,cap_style='round',join_style='round',quad_segs=24)
stem=LineString([(0,CY-R),(0,-.45)]).buffer(WALL/2,cap_style='round',join_style='round',quad_segs=24)
flare=LineString([(0,-.45),(0,STEM-EMBED+1.2)]).buffer(1.2,cap_style='round',join_style='round',quad_segs=24)
profile=unary_union([arc,stem,flare])

def build(coupon=False):
 shape=profile
 if coupon:
  shape=unary_union([shape,box(-6,STEM-EMBED-4,6,STEM-EMBED+.2).buffer(.45,join_style='round')])
 mesh=trimesh.creation.extrude_polygon(shape,DEPTH,engine='earcut')
 mesh.apply_translation([0,0,-DEPTH/2])
 return mesh

def main():
 out=ROOT/'output'/'hook_v3'; out.mkdir(parents=True,exist_ok=True)
 m=build(); coupon=build(True)
 # A 2 mm branch travels along the radial gap centerline into the empty ring.
 mid=math.radians(270+GAP_ANGLE/2)
 ray=LineString([(0,CY),(8*math.cos(mid),CY+8*math.sin(mid))]).buffer(1.0,cap_style='round',quad_segs=32)
 path_collision=ray.intersection(profile).area
 top_wall=Point(0,CY+2.5).within(arc)
 gap=2*R*math.sin(math.radians(GAP_ANGLE/2))-WALL
 checks={'outer_diameter_mm':OD,'inner_diameter_mm':INNER,'wall_mm':WALL,'extrusion_mm':DEPTH,'clear_opening_mm':gap,'gap_mid_angle_deg':270+GAP_ANGLE/2,'root_embed_mm':EMBED,'exposed_stem_mm':STEM,'upper_arc_continuous':bool(top_wall),'branch_2mm_insertion_path_intersection_area_mm2':path_collision,'hook_watertight':bool(m.is_watertight),'hook_components':len(m.split()),'coupon_watertight':bool(coupon.is_watertight),'coupon_components':len(coupon.split())}
 if not (checks['upper_arc_continuous'] and path_collision<1e-5 and m.is_volume and coupon.is_volume and checks['hook_components']==1 and checks['coupon_components']==1 and gap>=GAP-1e-9):raise RuntimeError(checks)
 m.export(out/'hook_7mm_lower_right.stl'); coupon.export(out/'hook_coupon_7mm_lower_right.stl')
 (out/'canonical_validation.json').write_text(json.dumps(checks,indent=2))
 print(json.dumps(checks,indent=2))
if __name__=='__main__':main()
