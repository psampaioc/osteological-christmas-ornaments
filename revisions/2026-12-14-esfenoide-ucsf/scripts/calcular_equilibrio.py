import json,zipfile,xml.etree.ElementTree as ET,re,math,collections,sys
from pathlib import Path
import numpy as np,trimesh
R=Path(__file__).resolve().parents[3]; sys.path.insert(0,str(R))
import mesh_common as mc
project=R/'revisions/2026-12-09-colecao-compacta/plates/Bandeja_03_Femur_Clavicula_Vertebras_Esfenoide.3mf'
mesh=trimesh.load(R/'revisions/2026-12-14-esfenoide-ucsf/ornaments/esfenoide_ucsf_argola.stl',force='mesh');center=np.array(json.loads((R/'revisions/2026-12-14-esfenoide-ucsf/qa/argola.json').read_text())['eyelet_center']); pat=re.compile(r'([XYEIJ])(-?\d*\.?\d+)')
with zipfile.ZipFile(project) as z:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));ob=next(o for o in meta.findall('object') if any(x.get('value')=='sphenoid.stl' for x in o.findall('metadata')));root=ET.fromstring(z.read('3D/3dmodel.model'));res=next(x for x in root.findall('.//{*}resources/{*}object') if x.get('id')==ob.get('id'));comp=res.find('.//{*}component');ca=np.array(list(map(float,comp.get('transform').split())));ba=np.array(list(map(float,next(x for x in root.findall('.//{*}build/{*}item') if x.get('objectid')==ob.get('id')).get('transform').split())));oid=next(x.get('identify_id') for x in ET.fromstring(z.read('Metadata/slice_info.config')).find('plate').findall('object') if x.get('name')=='sphenoid.stl')
 P='{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}';xml=z.read(comp.get(P+'path').lstrip('/'));seg=re.search(rb'<object\s+id="'+comp.get('objectid').encode()+rb'"[^>]*>.*?</object>',xml,re.S).group(0);v=np.array(re.findall(rb'<vertex x="([^\"]+)" y="([^\"]+)" z="([^\"]+)"',seg),float);diff=mesh.vertices-v;off=np.median(diff,axis=0);err=np.linalg.norm(diff-off,axis=1).max();assert len(v)==len(mesh.vertices) and err<.00001
 feature='';obj=None;x=y=None;zheight=0.;relative=False;total=0.;weighted=np.zeros(3);counts=collections.Counter();totals=collections.Counter()
 for raw in z.open('Metadata/plate_1.gcode'):
  s=raw.decode('utf-8','replace')
  if s.startswith('; Z_HEIGHT:'):zheight=float(s.split(':',1)[1]);continue
  if s.startswith('; OBJECT_ID:'):obj=s.split(':',1)[1].strip();continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if s.startswith('G90'):relative=False;continue
  if s.startswith('G91'):relative=True;continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in pat.findall(s.split(';',1)[0])};nx=(x+d['X'] if relative and x is not None else d['X']) if 'X'in d else x;ny=(y+d['Y'] if relative and y is not None else d['Y']) if 'Y'in d else y
  if obj==oid and not feature.startswith('Support') and feature not in ('Brim','Skirt','Custom') and d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and ('X'in d or 'Y'in d):
   arc=s.startswith(('G2 ','G3 ')) and ('I'in d or 'J'in d)
   if arc:
    cx=x+d.get('I',0);cy=y+d.get('J',0);r=math.hypot(x-cx,y-cy);a=math.atan2(y-cy,x-cx);b=math.atan2(ny-cy,nx-cx);delta=(b-a)%(2*math.pi) if s.startswith('G3 ') else -((a-b)%(2*math.pi));delta=delta if abs(delta)>1e-8 else (2*math.pi if s.startswith('G3 ') else -2*math.pi);mid=np.array([cx+r*(math.sin(a+delta)-math.sin(a))/delta,cy+r*(math.cos(a)-math.cos(a+delta))/delta,zheight])
   else:mid=np.array([(x+nx)/2,(y+ny)/2,zheight])
   e=d['E'];weighted+=mid*e;total+=e;counts[feature]+=1;totals[feature]+=e
  x,y=nx,ny
world=weighted/total;com=((world-ba[9:])@np.linalg.inv(ba[:9].reshape(3,3))-ca[9:])@np.linalg.inv(ca[:9].reshape(3,3))+off
cases=mc.estimated_mass_cases(mesh);radius=1.2;scenarios=[]
for case in cases:
 c=np.array(case['estimated_center_of_mass_mm'])
 for dx in [-.1,0.,.1]:
  for dz in [-.4,0.,.4]:
   point=center+np.array([dx,math.sqrt(radius**2-dx**2),dz]);d=c-point;drop=-d[1];scenarios.append({'infill':case['infill_fraction'],'contact_mm':point.tolist(),'com_mm':c.tolist(),'inclination_deg':math.degrees(math.atan2(abs(d[0]),drop)),'tilt_3d_deg':math.degrees(math.atan2(np.hypot(d[0],d[2]),drop))})
point=center+np.array([0.,radius,0.]);d=com-point;nominal={'contact_mm':point.tolist(),'com_mm':com.tolist(),'inclination_deg':math.degrees(math.atan2(abs(d[0]),-d[1])),'tilt_3d_deg':math.degrees(math.atan2(np.hypot(d[0],d[2]),-d[1])),'x_difference_mm':float(d[0]),'z_difference_mm':float(d[2])}
out={'method':'Nominal midpoint of positive deposited extrusion E for this model only, weighted by E, G2/G3 using arc mean; excluding supports, brim and travel. Approximate center after removal; excludes density changes, physical inaccuracies and non-model extra material. Source offset inferred from stored mesh vertices, not stale source_offset. Uniform shell+10–30% infill cases are same estimator as other ornaments. Thread idealized 0.4–0.8mm, central top bore contact, +/-0.1mm x +/-0.4mm depth; no friction or knots. Not measured physical balance.','offset_mm':off.tolist(),'offset_error_max_mm':float(err),'eyelet_center_mm':center.tolist(),'ring_outer_mm':6,'hole_diameter_mm':2.4,'extruded_model_E_mm':total,'features_mm':dict(totals),'gcode_nominal':nominal,'mass_cases':cases,'scenarios':scenarios,'max_model_inclination_deg':max(s['inclination_deg'] for s in scenarios),'max_model_tilt_3d_deg':max(s['tilt_3d_deg'] for s in scenarios)}

contacts=[]
for dx in [-.1,0.,.1]:
 for dz in [-.4,0.,.4]:
  q=center+np.array([dx,math.sqrt(radius**2-dx**2),dz]);v=com-q;contacts.append({'dx_mm':dx,'dz_mm':dz,'long_axis_deg':math.degrees(math.atan2(abs(v[0]),-v[1])),'tilt_3d_deg':math.degrees(math.atan2(np.hypot(v[0],v[2]),-v[1]))})
out['gcode_contact_scenarios']=contacts;out['gcode_range_long_axis_deg']=[min(s['long_axis_deg'] for s in contacts),max(s['long_axis_deg'] for s in contacts)];out['gcode_range_tilt_3d_deg']=[min(s['tilt_3d_deg'] for s in contacts),max(s['tilt_3d_deg'] for s in contacts)]
Path(sys.argv[1] if len(sys.argv)>1 else R/'revisions/2026-12-14-esfenoide-ucsf/qa/equilibrio_pendurado.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k not in ['scenarios','features_mm']},indent=2))
