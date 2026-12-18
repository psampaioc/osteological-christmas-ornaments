import trimesh,numpy as np,zipfile,xml.etree.ElementTree as ET,sys
from pathlib import Path
R=Path(__file__).resolve().parents[3];ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};f=next((R/'revisions/2026-12-09-removable-supports/plates').glob(sys.argv[1]+'_*.3mf'))
with zipfile.ZipFile(f) as z:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));root=ET.fromstring(z.read('3D/3dmodel.model'));objs={o.get('id'):o for o in root.findall('.//m:resources/m:object',ns)};build={i.get('objectid'):i for i in root.findall('.//m:build/m:item',ns)}
 for o in meta.findall('object'):
  name=next(m.get('value') for m in o.findall('metadata') if m.get('key')=='name').removesuffix('.stl');part={m.get('key'):m.get('value') for m in o.find('part').findall('metadata')};off=np.array([float(part.get('source_offset_'+k,0)) for k in ('x','y','z')]);comp=objs[o.get('id')].find('.//m:component',ns);ca=np.array(list(map(float,comp.get('transform').split())));ba=np.array(list(map(float,build[o.get('id')].get('transform').split())));mesh=trimesh.load_mesh(R/'revisions/2026-12-09-minimal-recovery/ornaments'/f'{name}.stl');mesh.vertices=((mesh.vertices-off)@ca[:9].reshape(3,3)+ca[9:])@ba[:9].reshape(3,3)+ba[9:];origin=mesh.bounds.mean(axis=0)
  for ax in (0,-15,15,-30,30,-45,45,-60,60,-90,90):
   t=trimesh.transformations.rotation_matrix(np.deg2rad(ax),[0,1,0],point=origin);m=mesh.copy();m.apply_transform(t);m.apply_translation([0,0,-m.bounds[0,2]]);section=m.section(plane_origin=[0,0,.1],plane_normal=[0,0,1]);
   if section:
    sec,_=section.to_2D();area=sum(p.area for p in sec.polygons_full);length=section.length
   else:area=length=0
   print(name,ax,'area',round(area,3),'perimeter',round(length,3),'height',round(m.extents[2],2),flush=True)
