import os
import sys,json,time,csv
from pathlib import Path
import numpy as np,trimesh
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import mesh_common as mc
import generate_eyelet_v41 as eye
from refine_eyelet_v41 import bone_from_v4
from thread_balance import intersection,thread_balance
R=Path(__file__).resolve().parents[3];P=(Path(os.environ.get('ORNAMENT_TRIAL_DIR','/tmp/ornament120'))/'collection');P.mkdir(parents=True,exist_ok=True);results=[];shape=eye.make_eyelet();rows=list(csv.DictReader((R/'collection.csv').open()))
for row in rows:
 name=row['name']
 if name=='infant_cranium_13_months':continue
 try:
  t=time.monotonic();rec=json.loads((R/'revisions/2026-12-05-v41-micro-eyelet/qa'/f'{name}.json').read_text());bone=bone_from_v4(rec);bone.apply_scale(1.2);base=np.array(rec['attachment']['surface_point_mm'])*1.2;ctr=base+[0,eye.CENTER_Y,0];hook=shape.copy();hook.apply_translation(base);touch=intersection(bone,hook);overlap=touch.volume if touch is not None else 0;f=trimesh.boolean.union([bone,hook],engine='manifold');probes=[]
  for rad,L in [(.995,4.4),(.4,20)]:
   p=trimesh.creation.cylinder(radius=rad,height=L,sections=192);p.apply_translation(ctr);a=intersection(f,p);probes.append(a.volume if a is not None else 0)
  cut=0.
  if probes[1]>1e-4 and probes[0]<1e-4:
   p=trimesh.creation.cylinder(radius=.45,height=20,sections=192);p.apply_translation(ctr);a=intersection(f,p);cut=a.volume if a else 0
   if cut<1.0:
    f=trimesh.boolean.difference([f,p],engine='manifold');p=trimesh.creation.cylinder(radius=.4,height=20,sections=192);p.apply_translation(ctr);a=intersection(f,p);probes[1]=a.volume if a else 0
  stats=mc.mesh_integrity(f);bal=thread_balance(f,ctr);result={'name':name,'extents_mm':f.extents.tolist(),'bone_max_mm':max(bone.extents),'volume_mm3':f.volume,'eyelet_center_mm':ctr.tolist(),'root_overlap_mm3':overlap,'bore_thread_intersection_mm3':probes,'corridor_material_removed_mm3':cut if cut<1.0 else 0,'corridor_cut_rejected_mm3':cut if cut>=1 else 0,'integrity':stats,'balance':bal,'source_sha256':rec['source_sha256'],'status':'EXPERIMENT_REVIEW'};results.append(result);f.export(P/f'{name}_scaled120_trial.stl');(P/f'{name}_qa.json').write_text(json.dumps(result,indent=2));print(name, 'dims',np.round(f.extents,2).tolist(),'root',round(overlap,3),'bore',np.round(probes,5).tolist(),'cut',round(cut,4),'parts',stats['components'],'longtilt',round(bal['max_long_axis_inclination_deg'],2),'seconds',round(time.monotonic()-t,1),flush=True)
 except Exception as e:print(name,'ERROR',repr(e),flush=True);results.append({'name':name,'error':repr(e)})
(P/'summary.json').write_text(json.dumps(results,indent=2))
