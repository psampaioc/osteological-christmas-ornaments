import json,sys
from pathlib import Path
import numpy as np,trimesh
sys.path.insert(0,'/workspace/osteological-christmas-ornaments')
import mesh_common as mc
from thread_balance import intersection
R=Path('/workspace/osteological-christmas-ornaments');D=R/'revisions/2026-12-07-connected-supports';BASE=R/'revisions/2026-12-07-120-percent-minimal/qa';out=[]
for f in sorted((D/'ornaments').glob('*.stl')):
 name=f.stem.removesuffix('_ornament');m=trimesh.load_mesh(f);q=json.loads(((BASE/f'{name}_qa.json') if not name.startswith('infant') else (BASE/'infant_scaled120_minimal_core_clear_qa.json')).read_text());c=np.array(q['eyelet_center_mm']);tests=[]
 for rad,L in [(.995,4.4),(.4,20)]:
  p=trimesh.creation.cylinder(radius=rad,height=L,sections=96);p.apply_translation(c);i=intersection(m,p);tests.append(abs(float(i.volume)) if i is not None else 0)
 st=mc.mesh_integrity(m);rec={'name':name,'sha256':mc.sha256(f),'integrity':st,'bore_thread_intersection_mm3':tests};out.append(rec);print(name,'components',st['components'],'watertight',st['watertight'],'volume',st['is_volume'],'probes',tests,flush=True)
(D/'qa/reimport_checks.json').write_text(json.dumps(out,indent=2));bad=[a['name'] for a in out if not(a['integrity']['components']==1 and a['integrity']['watertight'] and a['integrity']['is_volume'] and a['integrity']['finite_vertices'] and a['integrity']['non_two_face_edges']==0 and max(a['bore_thread_intersection_mm3'])<1e-4)];print('count',len(out),'bad',bad,flush=True);assert len(out)==20 and not bad
