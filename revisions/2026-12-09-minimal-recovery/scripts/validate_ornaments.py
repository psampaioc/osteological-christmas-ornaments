import json,sys
from pathlib import Path
import numpy as np,trimesh
R=Path(__file__).resolve().parents[3];sys.path.insert(0,str(R))
import mesh_common as mc
from thread_balance import intersection,thread_balance
D=R/'revisions/2026-12-09-minimal-recovery';out=[]
for f in sorted((D/'ornaments').glob('*.stl')):
 name=f.stem;m=mc.load_mesh(f)
 if name=='infant_cranium_13_months':q=json.loads((D/'qa/infant_jaw_r0_80.json').read_text());ctr=q['eyelet_center_mm']
 elif name=='adult_complete':q=json.loads((D/'qa/adult_complete.json').read_text());ctr=q['eyelet_center_mm']
 elif name=='pelvis_complete':q=json.loads((D/'qa/pelvis.json').read_text());ctr=q['eyelet_center_mm']
 else:q=json.loads((R/'revisions/2026-12-07-120-percent-minimal/qa'/f'{name}_qa.json').read_text());ctr=q['eyelet_center_mm']
 tests=[]
 for rad,h in ((.995,4.4),(.4,20)):
  p=trimesh.creation.cylinder(radius=rad,height=h,sections=96);p.apply_translation(ctr);z=intersection(m,p);tests.append(abs(z.volume) if z else 0.)
 stats=mc.mesh_integrity(m);bal=thread_balance(m,np.array(ctr));rec={'name':name,'sha256':mc.sha256(f),'integrity':stats,'eyelet_center_mm':ctr,'bore_thread_intersection_mm3':tests,'balance':bal};out.append(rec);print(name,'bounds',np.round(m.extents,2).tolist(),'parts',stats['components'],'probes',tests,flush=True);assert stats['components']==1 and stats['watertight'] and stats['is_volume'] and stats['non_two_face_edges']==0 and max(tests)<1e-4
(D/'qa/ornaments_validation.json').write_text(json.dumps(out,indent=2));assert len(out)==8
