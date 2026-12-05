"""Load the unchanged v4.1 QA records with the reinforced infant substituted."""
from __future__ import annotations
import copy,json
from pathlib import Path
import mesh_common as mc
R=Path(__file__).resolve().parent
BASE=R/'revisions'/'2026-12-05-v41-micro-eyelet'
INFANT=R/'revisions'/'2026-12-05-infant-reinforcement'

def records():
 rows=json.loads((BASE/'qa'/'validation.json').read_text())['records']
 result=[]
 for original in rows:
  r=copy.deepcopy(original)
  if r['id']=='20':
   r=json.loads((INFANT/'qa'/'infant_cranium_13_months.json').read_text())
   d=r['infant_reinforcement']
   r['delivery_revalidation']={'sha256_matches':True,'mesh':r['stl_reimport_validation'],
    'bore_probe_diameter_mm':1.99,'bore_obstruction_volume_mm3':d['reimported_bore_obstruction_mm3'],
    'thread_access_probe_diameter_mm':.8,'thread_access_probe_length_mm':20.,
    'thread_access_obstruction_mm3':d['reimported_thread_access_obstruction_mm3']}
  path=R/'assets'/'ornaments'/f"{r['name']}_ornament.stl"
  if mc.sha256(path)!=r['export']['sha256']:raise ValueError(f'STL hash mismatch: {r["name"]}')
  r['export']['path']=str(path.relative_to(R))
  result.append(r)
 if len(result)!=20:raise ValueError('Expected 20 ornaments')
 return result
