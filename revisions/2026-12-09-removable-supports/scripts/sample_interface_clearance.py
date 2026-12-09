"""Ray sample upward from support interface centers to model; digital estimate only.
G-code line centers sampled every eighth segment; ignores deposition width, thermal
fusion, other objects, arcs, support extrusion deformation, and edge effects.
"""
import json,sys,zipfile,xml.etree.ElementTree as ET,re
from pathlib import Path
import numpy as np,trimesh
R=Path(__file__).resolve().parents[3];name=sys.argv[3] if len(sys.argv)>3 else 'infant_cranium_13_months';src=R/'revisions/2026-12-09-minimal-recovery/ornaments'/f'{name}.stl';f=Path(sys.argv[1]);out=Path(sys.argv[2]);ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};pat=re.compile(r'([XYE])(-?\d*\.?\d+)')
with zipfile.ZipFile(f) as z:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));ob=meta.find('object');part={m.attrib.get('key'):m.attrib.get('value') for m in ob.find('part').findall('metadata')};off=np.array([float(part.get('source_offset_'+k,0)) for k in ('x','y','z')]);root=ET.fromstring(z.read('3D/3dmodel.model'));obj=root.find('.//m:resources/m:object',ns);ca=np.array(list(map(float,obj.find('.//m:component',ns).attrib['transform'].split())));ba=np.array(list(map(float,root.find('.//m:build/m:item',ns).attrib['transform'].split())));ic=np.linalg.inv(ca[:9].reshape(3,3));ib=np.linalg.inv(ba[:9].reshape(3,3));feature='';x=y=None;zheight=0.;points=[];seen=0
 for raw in z.open('Metadata/plate_1.gcode'):
  s=raw.decode(errors='replace')
  if s.startswith('; Z_HEIGHT:'):zheight=float(s.split(':',1)[1]);continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in pat.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if feature=='Support interface' and s.startswith('G1 ') and d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and ('X' in d or 'Y' in d):
   seen+=1
   if seen%8==0:points.append([(x+nx)/2,(y+ny)/2,zheight+.001])
  x,y=nx,ny
pts=np.array(points);orig=((pts-ba[9:])@ib-ca[9:])@ic+off;axis=np.array([0.,0.,1.])@ib@ic;axis/=np.linalg.norm(axis);dirs=np.tile(axis,(len(orig),1));m=trimesh.load_mesh(src);loc,ids,_=m.ray.intersects_location(orig,dirs,multiple_hits=True);dist=np.einsum('ij,ij->i',loc-orig[ids],dirs[ids]);d=np.full(len(orig),np.inf);valid=(dist>.0001);np.minimum.at(d,ids[valid],dist[valid]);near=d[np.isfinite(d)&(d<1.0)];allhit=int(np.isfinite(d).sum());bins=[0.,.06,.12,.18,.24,.3,.36,.48,.6,.75,1.0];counts,_=np.histogram(near,bins=bins)
r={'project':str(f),'total_interface_segments':seen,'sampled_midpoints':len(pts),'ray_hits_anywhere_above':allhit,'ray_hits_under_1mm':len(near),'nominal_vertical_clearance_mm_quantiles':{str(k):float(np.quantile(near,k)) for k in [0,.05,.25,.5,.75,.95,1]} if len(near) else {},'histogram_mm':{'edges':bins,'counts':counts.tolist()},'method':'Every 8th straight support-interface centerline midpoint; upward ray to first intersection with original mesh, after inverse project transform, using nozzle Z position. Midpoints can be near edges or hit unrelated surfaces. This is a geometric indication only, not a physical air gap, strength, removability, or complete coverage certificate; no arc lines, extrusion width, heat or deformation.'};out.write_text(json.dumps(r,indent=2));print(f.name,json.dumps(r),flush=True)
