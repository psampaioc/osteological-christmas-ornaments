import os
import sys,json,time
from pathlib import Path
import numpy as np,trimesh
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import mesh_common as mc
from thread_balance import intersection
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-07-120-percent-minimal';out=[]
for f in sorted((D/'ornaments').glob('*.stl')):
 name=f.stem.removesuffix('_ornament');m=trimesh.load_mesh(f);q=json.loads(((D/'qa'/f'{name}_qa.json') if not name.startswith('infant') else (D/'qa/infant_scaled120_minimal_core_clear_qa.json')).read_text());c=np.array(q['eyelet_center_mm']);tests=[]
 for rad,L in [(.995,4.4),(.4,20)]:
  p=trimesh.creation.cylinder(radius=rad,height=L,sections=96);p.apply_translation(c);i=intersection(m,p);tests.append(i.volume if i is not None else 0)
 st=mc.mesh_integrity(m);rec={'name':name,'sha256':mc.sha256(f),'integrity':st,'bore_thread_intersection_mm3':tests};out.append(rec);print(name,'components',st['components'],'watertight',st['watertight'],'volume',st['is_volume'],'probes',tests,flush=True)
(D/'qa/reimport_checks.json').write_text(json.dumps(out,indent=2));print('count',len(out),'bad',sum(not(a['integrity']['components']==1 and a['integrity']['watertight'] and a['integrity']['is_volume'] and max(a['bore_thread_intersection_mm3'])<1e-4) for a in out),flush=True)
