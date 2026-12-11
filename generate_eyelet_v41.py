#!/usr/bin/env python3
"""Micro Eyelet v4.1: existing broad foot, thinner ring with rounded faces."""
from pathlib import Path
import json, math
import numpy as np
import trimesh
from shapely.geometry import LinearRing, box
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parent
OD=5.0
ID=2.0
RADIAL_WALL=1.5
DEPTH=2.0
FILLET=0.35
EMBED=0.7
CENTER_Y=OD/2-EMBED
FOOT_WIDTH=4.1

def rounded_annulus():
 ri,ro=ID/2,OD/2; z=DEPTH/2;f=FILLET
 pts=[(ri,-z+f),(ri,z-f)]
 def arc(cx,cy,start,stop):
  for a in np.linspace(start,stop,17)[1:]:
   yield (cx+f*math.cos(a),cy+f*math.sin(a))
 pts += list(arc(ri+f,z-f,math.pi,math.pi/2))
 pts.append((ro-f,z))
 pts += list(arc(ro-f,z-f,math.pi/2,0))
 pts.append((ro,-z+f))
 pts += list(arc(ro-f,-z+f,0,-math.pi/2))
 pts.append((ri+f,-z))
 pts += list(arc(ri+f,-z+f,-math.pi/2,-math.pi))
 if not np.allclose(pts[0],pts[-1]):pts.append(pts[0])
 if not LinearRing(pts).is_ccw:pts=list(reversed(pts))
 m=trimesh.creation.revolve(pts,sections=256)
 m.apply_translation([0,CENTER_Y,0])
 return m

def make_eyelet(coupon=False):
 ring=rounded_annulus()
 # The root retains the original 4.1 mm-wide rounded foot. The slightly lower
 # upper edge leaves the widened filleted bore unobstructed at both faces.
 foot=box(-1.85,-.48,1.85,.18).buffer(.20,join_style='round',quad_segs=24)
 if coupon:foot=unary_union([foot,box(-7,-5.5,7,0.).buffer(.4,join_style='round',quad_segs=16)])
 f=trimesh.creation.extrude_polygon(foot,DEPTH,engine='earcut');f.apply_translation([0,0,-DEPTH/2])
 result=trimesh.boolean.union([ring,f],engine='manifold',check_volume=True)
 if not isinstance(result,trimesh.Trimesh) or not result.is_volume or len(result.split())!=1:raise RuntimeError('eyelet or coupon union not a single watertight solid')
 return result

def main():
 out=ROOT/'output'/'v41_eyelet';out.mkdir(parents=True,exist_ok=True)
 e=make_eyelet();c=make_eyelet(True)
 probe=trimesh.creation.cylinder(radius=.995,height=DEPTH+2,sections=256);probe.apply_translation([0,CENTER_Y,0])
 def obstruction(m):
  x=trimesh.boolean.intersection([m,probe],engine='manifold')
  return abs(float(x.volume)) if x is not None and len(x.faces) else 0.
 qa={'design':'Micro Eyelet v4.1','outer_diameter_mm':OD,'minimum_inner_diameter_mm':ID,
     'radial_wall_at_midplane_mm':RADIAL_WALL,'extrusion_depth_mm':DEPTH,'fillet_radius_mm':FILLET,
     'nominal_embedment_mm':EMBED,'root_width_mm':FOOT_WIDTH,'exposed_stem_mm':0,
     'nominal_face_opening_mm':ID+2*FILLET,'nominal_radial_land_at_face_mm':RADIAL_WALL-2*FILLET,'eyelet_bounds_mm':e.extents.tolist(),
     'eyelet_watertight':e.is_watertight,'eyelet_components':len(e.split()),
     'coupon_watertight':c.is_watertight,'coupon_components':len(c.split()),
     'eyelet_probe_1_99mm_intersection_mm3':obstruction(e),'coupon_probe_1_99mm_intersection_mm3':obstruction(c),
     'note':'The 2 mm bore, 5 mm OD and 1.5 mm radial wall apply at the unfilleted midplane. A 0.35 mm fillet on both inner and outer edges leaves a 0.8 mm radial flat at each face; the entrances widen to 2.7 mm. Inspect toolpaths and physical fit.'}
 if not(e.is_volume and c.is_volume and qa['eyelet_components']==qa['coupon_components']==1 and qa['eyelet_probe_1_99mm_intersection_mm3']<1e-5 and qa['coupon_probe_1_99mm_intersection_mm3']<1e-5):raise RuntimeError(qa)
 e.export(out/'micro_eyelet_5mm_v41.stl');c.export(out/'micro_eyelet_5mm_v41_coupon.stl')
 (out/'canonical_validation.json').write_text(json.dumps(qa,indent=2));print(json.dumps(qa,indent=2))
if __name__=='__main__':main()
