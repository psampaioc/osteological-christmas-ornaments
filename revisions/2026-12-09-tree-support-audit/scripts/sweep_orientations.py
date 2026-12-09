"""Screen small print-pose rotations for first-layer section and downward-facing area.
Heuristic only: neither metric establishes support need, bed adhesion, support removal,
nozzle clearance or actual print success. Every chosen pose must be re-sliced.
"""
import json,sys,zipfile,xml.etree.ElementTree as ET,math,time
from pathlib import Path
import numpy as np,trimesh
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-09-tree-support-audit';P=R/'revisions/2026-12-09-removable-supports/plates';O=R/'revisions/2026-12-09-minimal-recovery/ornaments';n=sys.argv[1];f=next(((D/'plates') if n in ('02','03','04') else P).glob(n+'_*.3mf'));ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};meshes={}
with zipfile.ZipFile(f) as z:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));root=ET.fromstring(z.read('3D/3dmodel.model'));objs={o.get('id'):o for o in root.findall('.//m:resources/m:object',ns)};build={i.get('objectid'):i for i in root.findall('.//m:build/m:item',ns)}
 for o in meta.findall('object'):
  name=next(m.get('value') for m in o.findall('metadata') if m.get('key')=='name').removesuffix('.stl');part={m.get('key'):m.get('value') for m in o.find('part').findall('metadata')};off=np.array([float(part.get('source_offset_'+k,0)) for k in ('x','y','z')]);comp=objs[o.get('id')].find('.//m:component',ns);ca=np.array(list(map(float,comp.get('transform').split())));ba=np.array(list(map(float,build[o.get('id')].get('transform').split())));mesh=trimesh.load_mesh(O/(name+'.stl'));mesh.vertices=((mesh.vertices-off)@ca[:9].reshape(3,3)+ca[9:])@ba[:9].reshape(3,3)+ba[9:];meshes[name]=mesh
bounds={k:m.bounds.copy() for k,m in meshes.items()};results={};ang=(-30.,-15.,0.,15.,30.)
for name,mesh in meshes.items():
 center=mesh.bounds.mean(0);norm=mesh.face_normals.copy();areas=mesh.area_faces.copy();trials=[]
 for ax in ang:
  for ay in ang:
   rx=trimesh.transformations.rotation_matrix(math.radians(ax),[1,0,0],point=center);ry=trimesh.transformations.rotation_matrix(math.radians(ay),[0,1,0],point=center);mat=ry@rx;m=mesh.copy();m.apply_transform(mat);m.apply_translation([0,0,-m.bounds[0,2]]);box=m.bounds;other_conflicts=[]
   for other,b in bounds.items():
    if other==name:continue
    if box[0,0]<b[1,0]+4 and box[1,0]>b[0,0]-4 and box[0,1]<b[1,1]+4 and box[1,1]>b[0,1]-4:other_conflicts.append(other)
   within=bool(np.all(box[0]>=-.001) and np.all(box[1]<=180.001));normal=norm@mat[:3,:3].T;z=normal[:,2];sel=z<-.70710678;down=float(np.sum(areas[sel]));project=float(np.sum(areas[sel]*(-z[sel])));section=m.section(plane_origin=[0,0,.1],plane_normal=[0,0,1]);area=length=0.;error=None
   if section:
    try:
     p,_=section.to_2D();area=float(sum(p.area for p in p.polygons_full));length=float(section.length)
    except Exception as e:error=str(e)
   trials.append({'extra_roll_x_deg':ax,'extra_pitch_y_deg':ay,'section_area_at_0_1mm_mm2':area,'section_perimeter_mm':length,'downward_face_area_below_45deg_mm2':down,'downward_projected_area_mm2':project,'bounds_mm':box.tolist(),'within_180mm':within,'bbox_margin_4mm_conflicts':other_conflicts,'section_error':error})
  print(name,'roll',ax,'completed',flush=True)
 results[name]={'trials':trials};print(name,'finished',flush=True);(D/'qa'/f'{n}_orientation_sweep.json').write_text(json.dumps({'project':str(f),'method':'Each object independently rotated at 25 small roll/pitch combinations around its bbox center then lowered to minimum z=0. Section at z=.1 is a geometric proxy for first 0.2mm layer, not actual contact/bed adhesion. Face areas count downward normals below 45deg, not actual required support. Bounding-box neighbor clearance is approximate and assumes the other objects remain in place. Does not check supports, toolpaths, bridges, eyelets, brim or physical removal.','objects':results},indent=2))
