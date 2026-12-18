"""Flexible-thread suspension and volumetric intersection utilities."""
import math
import numpy as np
import trimesh
import mesh_common as mc

def intersection(a,b):
 m=trimesh.boolean.intersection([a,b],engine='manifold',check_volume=True)
 return m if isinstance(m,trimesh.Trimesh) and len(m.faces) else None


def thread_balance(mesh,center):
 cases=mc.estimated_mass_cases(mesh);scenarios=[]
 for case in cases:
  com=np.array(case['estimated_center_of_mass_mm'])
  for xoff in (-.10,0.,.10):
   for zoff in (-.4,0.,.4):
    point=np.array([center[0]+xoff,center[1]+math.sqrt(max(0,1-xoff*xoff)),center[2]+zoff])
    d=com-point;drop=-d[1]
    angle=math.degrees(math.atan2(float(np.linalg.norm(d[[0,2]])),drop)) if drop>0 else 180.
    pitch=math.degrees(math.atan2(abs(d[0]),drop)) if drop>0 else 180.
    scenarios.append({'infill':case['infill_fraction'],'contact_mm':point.tolist(),'center_of_mass_mm':com.tolist(),'display_rotation_3d_deg':angle,'long_axis_inclination_deg':pitch,'vertical_drop_mm':drop})
 nominal=next(s for s in scenarios if s['infill']==.2 and abs(s['contact_mm'][0]-center[0])<1e-6 and abs(s['contact_mm'][2]-center[2])<1e-6)
 p=np.array(nominal['contact_mm']);d=np.array(nominal['center_of_mass_mm'])-p
 transform=np.eye(4)
 # A free flexible thread permits a stable equilibrium with COM below contact,
 # including cases whose starting orientation was initially top-heavy.
 if np.linalg.norm(d)>1e-8:
  a=trimesh.geometry.align_vectors(d/np.linalg.norm(d),[0,-1,0]);rot=a[:3,:3]
  transform[:3,:3]=rot;transform[:3,3]=p-rot@p
 return {'model':'0.4–0.8 mm flexible thread, contact on top of inner bore; no rigid branch','thread_diameter_mm':[.4,.8],
  'contact_variations_x_mm':[-.1,0.,.1],'contact_variations_z_mm':[-.4,0.,.4],
  'infill_fractions':[.1,.2,.3],'mass_cases':cases,'nominal_contact_point_mm':nominal['contact_mm'],
  'nominal_center_of_mass_mm':nominal['center_of_mass_mm'],'nominal_initial_3d_rotation_deg':nominal['display_rotation_3d_deg'],
  'max_3d_rotation_deg':max(s['display_rotation_3d_deg'] for s in scenarios),
  'max_long_axis_inclination_deg':max(s['long_axis_inclination_deg'] for s in scenarios),
  'minimum_initial_vertical_drop_mm':min(s['vertical_drop_mm'] for s in scenarios),
  'scenarios':len(scenarios),'equilibrium_transform_4x4':transform.tolist(),
  'assumptions':'Single flexible-thread support at inner upper bore; ±0.1 mm lateral, ±0.4 mm through-hole contact; shell-equivalent + 10–30% infill; no friction, knot, supports, or material distortion modelled.'}
