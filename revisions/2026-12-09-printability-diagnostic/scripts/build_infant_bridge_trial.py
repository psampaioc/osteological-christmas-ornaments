"""Reconstruct first-tested infant geometry enlarged 20%, excluding later hub/struts/liner.
Requires original v4.1 QA, source STL and the pre-existing local eyelet backing and shell bridge.
Writes only this versioned revision and does not change older STLs.
"""
import json,sys
from pathlib import Path
import numpy as np,trimesh
R=Path(__file__).resolve().parents[3];sys.path.insert(0,str(R))
import mesh_common as mc
import generate_eyelet_v41 as eye
from refine_eyelet_v41 import bone_from_v4
from thread_balance import intersection,thread_balance
D=R/'revisions/2026-12-09-printability-diagnostic';n='infant_cranium_13_months';v41=json.loads((R/'revisions/2026-12-05-v41-micro-eyelet/qa'/f'{n}.json').read_text());first=json.loads((R/'revisions/2026-12-05-infant-reinforcement/qa'/f'{n}.json').read_text());old=R/'assets/ornaments'/f'{n}_ornament.stl';assert mc.sha256(old)==first['export']['sha256']
S=1.2;bone=bone_from_v4(v41);bone.apply_scale(S);base=np.array(v41['attachment']['surface_point_mm'])*S;normal=np.array(first['infant_reinforcement']['outward_normal_at_eyelet']);bridge=trimesh.creation.icosphere(subdivisions=3,radius=1.85*S);bridge.apply_translation(np.array(v41['infant_shell_connection']['bridge_center_mm'])*S);pad=trimesh.creation.icosphere(subdivisions=3,radius=1);pad.apply_scale(np.array([2.4,2.2,.9])*S);pad.apply_transform(trimesh.geometry.align_vectors([0,0,1],normal));pad.apply_translation((np.array(v41['attachment']['surface_point_mm'])-.6*normal)*S)
pre=trimesh.boolean.union([bone,bridge,pad],engine='manifold');shape=eye.make_eyelet();shape.apply_translation(base);touch=intersection(pre,shape);print('baseline reconstructed pre eyelet',len(pre.split()),'root overlap',touch.volume if touch else 0,flush=True);f=trimesh.boolean.union([pre,shape],engine='manifold');center=base+[0,eye.CENTER_Y,0];stats=mc.mesh_integrity(f);probes=[]
for rad,length in [(0.995,4.4),(.4,20)]:
 p=trimesh.creation.cylinder(radius=rad,height=length,sections=96);p.apply_translation(center);q=intersection(f,p);probes.append(abs(q.volume) if q else 0.)
out=D/'qa/infant_120_baseline_without_jaw.stl';f.export(out);rec={'first_print_source_sha256':mc.sha256(old),'v41_source_sha256':v41['source_sha256'],'factor_anatomy':S,'method':'reconstruct source, the first-print local shell bridge and eyelet backing, all scaled by 1.2, and add separate unscaled v4.1 eyelet; no later central hub, six struts, inward liner, or seven-joint iteration','eyelet_center_mm':center.tolist(),'eyelet_overlap_mm3':touch.volume if touch else 0,'before_jaw_reinforcement':stats,'bore_thread_intersection_mm3':probes,'output_sha256':mc.sha256(out)};(D/'qa/infant_120_baseline_without_jaw.json').write_text(json.dumps(rec,indent=2));print(json.dumps(rec,indent=2),flush=True)
