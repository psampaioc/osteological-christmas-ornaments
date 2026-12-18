"""Approximate sampled support proximity under downward-facing anatomical surfaces.
Not a slicer simulation of successful bridges, adhesion, support accessibility, or
thermal fusion. Assumes deposited material around sampled G-code centerlines.
"""
import collections,json,math,re,sys,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,trimesh
from scipy.spatial import cKDTree
R=Path(__file__).resolve().parents[3];src=R/'revisions/2026-12-09-minimal-recovery/ornaments';project=Path(sys.argv[1]);out=Path(sys.argv[2]);seed=20261209
ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};pat=re.compile(r'([XYEIJ])(-?\d*\.?\d+)')
with zipfile.ZipFile(project) as z:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));root=ET.fromstring(z.read('3D/3dmodel.model'));objs={o.get('id'):o for o in root.findall('.//m:resources/m:object',ns)};build={i.get('objectid'):i for i in root.findall('.//m:build/m:item',ns)};trans={}
 for o in meta.findall('object'):
  name=next(m.get('value') for m in o.findall('metadata') if m.get('key')=='name').removesuffix('.stl');part={m.get('key'):m.get('value') for m in o.find('part').findall('metadata')};off=np.array([float(part.get('source_offset_'+k,0)) for k in ('x','y','z')]);comp=objs[o.get('id')].find('.//m:component',ns);ca=np.array(list(map(float,comp.get('transform').split())));ba=np.array(list(map(float,build[o.get('id')].get('transform').split())));trans[name]=(off,ca,ba)
 feature='';x=y=None;zheight=0.;width=.42;cloud=[];widths=[];seen=0
 for raw in z.open('Metadata/plate_1.gcode'):
  s=raw.decode(errors='replace')
  if s.startswith('; Z_HEIGHT:'):zheight=float(s.split(':',1)[1]);continue
  if s.startswith('; LINE_WIDTH:'):
   try:width=float(s.split(':',1)[1].split()[0])
   except ValueError:pass
   continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in pat.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if feature.startswith('Support') and d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and ('X' in d or 'Y' in d):
   seen+=1;arc=s.startswith(('G2 ','G3 ')) and ('I' in d or 'J' in d)
   if arc:
    cx=x+d.get('I',0);cy=y+d.get('J',0);r=math.hypot(x-cx,y-cy);a=math.atan2(y-cy,x-cx);b=math.atan2(ny-cy,nx-cx);delta=(b-a)%(2*math.pi) if s.startswith('G3 ') else -((a-b)%(2*math.pi));delta=delta if abs(delta)>1e-8 else 2*math.pi;steps=max(1,math.ceil(r*abs(delta)/.25));t=np.linspace(0,1,steps+1);xx=cx+r*np.cos(a+t*delta);yy=cy+r*np.sin(a+t*delta)
   else:
    steps=max(1,math.ceil(math.hypot(nx-x,ny-y)/.25));t=np.linspace(0,1,steps+1);xx=x+t*(nx-x);yy=y+t*(ny-y)
   cloud.append(np.column_stack((xx,yy,np.full(len(t),zheight*4))));widths.extend([width]*len(t))
  x,y=nx,ny
cloud=np.concatenate(cloud);widths=np.array(widths);tree=cKDTree(cloud);res={}
for name,(off,ca,ba) in trans.items():
 p=src/(name+'.stl');mesh=trimesh.load_mesh(p);points,face=trimesh.sample.sample_surface(mesh,6000,seed=np.random.default_rng(seed));norm=mesh.face_normals[face];direction=np.array([0.,0.,-1.])@np.linalg.inv(ba[:9].reshape(3,3))@np.linalg.inv(ca[:9].reshape(3,3));direction/=np.linalg.norm(direction);world_norm=norm@ca[:9].reshape(3,3)@ba[:9].reshape(3,3);world=((points-off)@ca[:9].reshape(3,3)+ca[9:])@ba[:9].reshape(3,3)+ba[9:];is_down=(world_norm[:,2]<-.7071)&(world[:,2]>1.0);ids0=np.flatnonzero(is_down);p0=points[ids0];dirs=np.tile(direction,(len(p0),1));loc,ray,_=mesh.ray.intersects_location(p0+dirs*.005,dirs,multiple_hits=True);dist=np.einsum('ij,ij->i',loc-(p0+dirs*.005)[ray],dirs[ray]);nearest=np.full(len(p0),np.inf);valid=dist>.005;np.minimum.at(nearest,ray[valid],dist[valid]);# Only surfaces without solid immediately below, but sample is still not an exact overhang requirement.
 selected=ids0[nearest>1.0];matches=[];dropped=[]
 for idx in selected:
  pnt=world[idx];q=pnt*np.array([1.,1.,4.]);q[2]-=1.6;hits=tree.query_ball_point(q,2.0);found=False
  for j in hits:
   dx=np.linalg.norm(cloud[j,:2]-pnt[:2]);dz=pnt[2]-cloud[j,2]/4
   if -.03<=dz<=.90 and dx<=widths[j]/2+.15:found=True;break
  matches.append(found)
  if not found:dropped.append(points[idx].tolist())
 res[name]={'surface_samples':len(points),'downward_45deg_above_1mm':int(is_down.sum()),'selected_with_no_model_within_1mm_below':len(selected),'near_support_segments':sum(matches),'without_near_support_segments':len(matches)-sum(matches),'percent_near':round(100*sum(matches)/len(matches),2) if matches else None,'unmatched_source_points':dropped};print(project.name,name,len(selected),sum(matches),flush=True)
out.write_text(json.dumps({'project':str(project),'method':'6000 area-sampled surface points per object; face normal below -0.707 Z; height >1mm; discard samples with a same-mesh ray hit within 1mm below. Count if support centerline sampled every <=0.25mm lies below by <=0.9mm and within half nominal width +0.15mm horizontally. Includes support-body, interface and transitions; adjacent objects may contribute; excludes bridging strength, contacts, true layer thickness, thermal physics and physical forces. Unmatched points are NOT necessarily defects. Matched points do NOT prove successful support.','objects':res},indent=2))
