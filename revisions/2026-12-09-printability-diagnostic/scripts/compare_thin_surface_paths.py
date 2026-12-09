"""Compare sampled model paths near sampled thin surface points. Heuristic, not simulation."""
import re,sys,json,zipfile,xml.etree.ElementTree as ET,math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-09-printability-diagnostic';ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};pat=re.compile(r'([XYEIJ])(-?\d*\.?\d+)')
f=Path(sys.argv[1]);out=Path(sys.argv[2]);name=sys.argv[3] if len(sys.argv)>3 else 'infant_cranium_13_months';data=np.load(D/'qa'/f'{name}_rays.npz');small=data['chord']<.4;pts=data['points'][small]
with zipfile.ZipFile(f) as z:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));ob=meta.find('object');part={m.attrib.get('key'):m.attrib.get('value') for m in ob.find('part').findall('metadata')};off=np.array([float(part.get('source_offset_'+k,0)) for k in ('x','y','z')]);root=ET.fromstring(z.read('3D/3dmodel.model'));obj=root.find('.//m:resources/m:object',ns);ca=np.array(list(map(float,obj.find('.//m:component',ns).attrib['transform'].split())));ba=np.array(list(map(float,root.find('.//m:build/m:item',ns).attrib['transform'].split())));pts=((pts-off)@ca[:9].reshape(3,3)+ca[9:])@ba[:9].reshape(3,3)+ba[9:]
 feature='';x=y=None;zheight=0.;width=.42;cloud=[];widths=[]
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
  if d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and not feature.startswith(('Support','Custom','Brim','Skirt')) and ('X' in d or 'Y' in d):
   arc=s.startswith(('G2 ','G3 ')) and ('I' in d or 'J' in d)
   if arc:
    cx=x+d.get('I',0);cy=y+d.get('J',0);r=math.hypot(x-cx,y-cy);a=math.atan2(y-cy,x-cx);b=math.atan2(ny-cy,nx-cx);delta=(b-a)%(2*math.pi) if s.startswith('G3 ') else -((a-b)%(2*math.pi));delta=delta if abs(delta)>1e-8 else 2*math.pi;steps=max(1,math.ceil(r*abs(delta)/.2));t=np.linspace(0,1,steps+1);xx=cx+r*np.cos(a+t*delta);yy=cy+r*np.sin(a+t*delta)
   else:
    steps=max(1,math.ceil(math.hypot(nx-x,ny-y)/.2));t=np.linspace(0,1,steps+1);xx=x+t*(nx-x);yy=y+t*(ny-y)
   cloud.append(np.column_stack((xx,yy,np.full(len(t),zheight*4))));widths.extend([width]*len(t))
  x,y=nx,ny
cloud=np.concatenate(cloud);widths=np.array(widths);tree=cKDTree(cloud);matches=[]
for i,pnt in enumerate(pts):
 q=pnt*np.array([1,1,4]);hits=tree.query_ball_point(q,.9);found=[]
 for j in hits:
  q2=cloud[j];dx=np.linalg.norm(q2[:2]-pnt[:2]);dz=abs(q2[2]/4-pnt[2]);
  if dz<=.13 and dx<=widths[j]/2+.10:found.append(j)
 matches.append(len(found)>0)
report={'project':str(f),'thin_surface_samples':len(pts),'matched_samples':sum(matches),'unmatched_samples':len(matches)-sum(matches),'method':'Area-sampled inward normal chord <0.4 mm; count points near model paths sampled at 0.2 mm, XY tolerance line half-width +0.10 mm, Z tolerance 0.13 mm. Heuristic only: surface coverage, centerline geometry, adjacent layers and overhangs limit accuracy; not physical extrusion or strength.','unmatched_source_xyz_mm':data['points'][small][np.logical_not(matches)].tolist()};out.write_text(json.dumps(report,indent=2));print(f.name,report['matched_samples'],'of',report['thin_surface_samples'],flush=True)
