import sys,json,time
from pathlib import Path
import numpy as np,trimesh
sys.path.insert(0,'/workspace/osteological-christmas-ornaments')
import mesh_common as mc
from thread_balance import intersection
P=Path('/workspace/scratch/connection-audit');t=time.time();f=trimesh.load_mesh(P/'infant_liner_trial.stl');parts=f.split(only_watertight=True);main=max(parts,key=lambda x:x.volume);print('parts',len(parts),'max volume',main.volume,'all positive',[(x.volume,len(x.faces)) for x in parts if x.volume>.01],flush=True);main.export(P/'infant_liner_clean.stl');m=trimesh.load_mesh(P/'infant_reinforced_120.stl');out=trimesh.load_mesh(P/'infant_liner_clean.stl');st=mc.mesh_integrity(out);print('reimport',st,flush=True);removed=trimesh.boolean.difference([m,out],engine='manifold');loss=abs(float(removed.volume)) if removed is not None and not removed.is_empty else 0;eye=np.array([4.128955810546875,31.75548,-6.010207305908204]);probes=[]
for r,L in [(.995,4.4),(.4,20)]:
 p=trimesh.creation.cylinder(radius=r,height=L,sections=192);p.apply_translation(eye);i=intersection(out,p);probes.append(abs(float(i.volume)) if i is not None else 0)
j={'source_volume_mm3':m.volume,'result_volume_mm3':out.volume,'added_mm3':out.volume-m.volume,'source_removed_mm3':loss,'probes_mm3':probes,'integrity':st,'method':'Keep the largest positive watertight shell, discarding a disconnected 0.385 mm3 positive shard and filling tiny enclosed negative cavities totaling under 0.01 mm3; then reimport and compare original geometry.','elapsed':time.time()-t};(P/'infant_liner_clean_qa.json').write_text(json.dumps(j,indent=2));print(json.dumps(j,indent=2),flush=True)
