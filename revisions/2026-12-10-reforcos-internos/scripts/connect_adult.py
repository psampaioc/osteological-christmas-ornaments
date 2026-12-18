import json,sys,numpy as np,trimesh
from pathlib import Path
R=Path(__file__).resolve().parents[3];sys.path.insert(0,str(R));import mesh_common as mc
P=Path(sys.argv[1]);P.mkdir(parents=True,exist_ok=True);rec=json.loads((R/'revisions/2026-12-04-v4-micro-eyelet/qa/adult_cranium.json').read_text());raw=mc.load_mesh(R/'sources/originals/11_adult_cranium.stl');jaw=mc.load_mesh(R/'sources/originals/10_mandible.stl');skull=mc.load_mesh(R/'revisions/2026-12-07-120-percent-minimal/ornaments/adult_cranium_ornament.stl');jaw.vertices=(jaw.vertices-raw.center_mass)@np.array(rec['pose']['rotation_matrix']).T*(rec['scale_factor_uniform']*1.2);adultqa=json.loads((R/'revisions/2026-12-09-minimal-recovery/qa/adult_complete.json').read_text());balls=[];rows=[]
for rec in adultqa['connectors']:
 c=np.array(rec['center_mm']);c[0]-=np.sign(c[0])*1.;ball=trimesh.creation.icosphere(subdivisions=3,radius=2.0);ball.apply_translation(c);ov=[]
 for m in (skull,jaw):
  x=trimesh.boolean.intersection([m,ball],engine='manifold');ov.append(abs(float(x.volume)) if x else 0)
 balls.append(ball);rows.append({'name':rec['name'],'center':c.tolist(),'radius':2.,'overlaps':ov});print(rec['name'],ov,flush=True)
f=trimesh.boolean.union([skull,jaw,*balls],engine='manifold');f.export(P/'adult_inner_bigger.stl');print('volume',f.volume,'components',len(f.split()),'watertight',f.is_watertight);(P/'adult_bigger.json').write_text(json.dumps(rows,indent=2))
