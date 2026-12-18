import json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[3];sys.path.insert(0,str(R))
import trimesh,mesh_common as mc
D=R/'revisions/2026-12-08-eight-ornaments';base=R/'revisions/2026-12-07-connected-supports/ornaments';items={**{n:base/f'{n}_ornament.stl' for n in ('infant_cranium_13_months','sphenoid','axis_C2','vertebra_T6','femur','clavicle')},'adult_complete':D/'ornaments/adult_complete_reinforced.stl','pelvis_complete':R/'revisions/2026-12-07-full-pelvis/pelvis_complete_ornament.stl'}
out={}
for name,path in items.items():
 m=trimesh.load_mesh(path);s=mc.sampled_surface_thickness(m,sample_count=1600,seed=1204);out[name]={'sha256':mc.sha256(path),'sampled_chords':s,'integrity':mc.mesh_integrity(m)};print(name,json.dumps(s),flush=True)
(D/'qa/sampled_thickness.json').write_text(json.dumps(out,indent=2))
