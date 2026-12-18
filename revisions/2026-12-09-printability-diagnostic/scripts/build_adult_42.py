import json,sys,time
from pathlib import Path
import numpy as np,trimesh
R=Path(__file__).resolve().parents[3];sys.path.insert(0,str(R))
import mesh_common as mc
from thread_balance import intersection,thread_balance
D=R/'revisions/2026-12-09-printability-diagnostic'; D.mkdir(parents=True,exist_ok=True)
record=json.loads((R/'revisions/2026-12-04-v4-micro-eyelet/qa/adult_cranium.json').read_text());raw=mc.load_mesh(R/'sources/originals/11_adult_cranium.stl');jaw=mc.load_mesh(R/'sources/originals/10_mandible.stl');skull=mc.load_mesh(R/'revisions/2026-12-07-120-percent-minimal/ornaments/adult_cranium_ornament.stl'); rotation=np.array(record['pose']['rotation_matrix']);factor=record['scale_factor_uniform']*1.2;jaw.vertices=(jaw.vertices-raw.center_mass)@rotation.T*factor
initial=intersection(skull,jaw);assert initial is None or abs(initial.volume)<1e-5
spec=[('left',[-20.10,-14.325,5.58]),('right',[15.69,-16.85,4.34])];connectors=[];records=[]
for name,center in spec:
 ball=trimesh.creation.icosphere(subdivisions=3,radius=2.1);ball.apply_translation(center);sa=intersection(ball,skull);ja=intersection(ball,jaw);a=abs(sa.volume) if sa else 0;b=abs(ja.volume) if ja else 0;assert a>.1 and b>.1,(name,a,b);connectors.append(ball);records.append({'name':name,'center_mm':center,'diameter_mm':4.2,'skull_intersection_mm3':a,'jaw_intersection_mm3':b})
fused=trimesh.boolean.union([skull,jaw,*connectors],engine='manifold');out=D/'ornaments/adult_complete.stl';fused.export(out);fused=mc.load_mesh(out);st=mc.mesh_integrity(fused);eye=np.array(json.loads((R/'revisions/2026-12-07-120-percent-minimal/qa/adult_cranium_qa.json').read_text())['eyelet_center_mm']);probes=[]
for rad,length in [(0.995,4.4),(.4,20)]:
 p=trimesh.creation.cylinder(radius=rad,height=length,sections=96);p.apply_translation(eye);i=intersection(fused,p);probes.append(abs(i.volume) if i else 0.)
assert st['components']==1 and st['watertight'] and st['is_volume'] and st['non_two_face_edges']==0 and max(probes)<1e-4,(st,probes)
res={'source_cranium_sha256':mc.sha256(R/'sources/originals/11_adult_cranium.stl'),'source_mandible_sha256':mc.sha256(R/'sources/originals/10_mandible.stl'),'base_ornament_sha256':mc.sha256(R/'revisions/2026-12-07-120-percent-minimal/ornaments/adult_cranium_ornament.stl'),'rotation':rotation.tolist(),'scale_factor_from_common_source':factor,'origin_source_mm':raw.center_mass.tolist(),'separate_jaw_eyelet_used':False,'connectors':records,'result_integrity':st,'thread_probe_intersections_mm3':probes,'eyelet_center_mm':eye.tolist(),'thread_balance':thread_balance(fused,eye),'stl_sha256':mc.sha256(out)};(D/'qa/adult_complete.json').write_text(json.dumps(res,indent=2));print(json.dumps({k:v for k,v in res.items() if k!='thread_balance'},indent=2),flush=True)
for v in ('front','side','perspective'):mc.render_mesh(fused,{'name':'Adult cranium and mandible','status':'REVIEW - unprinted'},D/f'renders/adult_{v}.png',v)
