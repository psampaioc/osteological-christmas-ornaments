import sys,numpy as np,trimesh,json
sys.path.insert(0,'/workspace/osteological-christmas-ornaments');from generate_eyelet_v41 import make_eyelet
p='/workspace/scratch/esfenoide-ucsf-1412/';m=trimesh.load(p+'osso_posicionado.stl',force='mesh');old=json.load(open('/workspace/osteological-christmas-ornaments/revisions/2026-12-14-esfenoide-ucsf/qa/argola.json'));root=np.array(old['root']);ring=make_eyelet();ring.apply_translation(root);center=root+[0,1.8,0];probe=trimesh.creation.cylinder(radius=.995,height=4.4,sections=192);probe.apply_translation(center)
def vol(a):return float(abs(a.volume)) if a is not None and len(a.faces) else 0.
overlap=vol(trimesh.boolean.intersection([m,ring],engine='manifold'));obstruction=vol(trimesh.boolean.intersection([m,probe],engine='manifold'));print('root',root.tolist(),'center',center.tolist(),'overlap',overlap,'bore',obstruction,flush=True)
assert overlap>1 and obstruction<.0001
f=trimesh.boolean.union([m,ring],engine='manifold');assert f.is_volume and len(f.split())==1
f.export('/workspace/scratch/esfenoide-equilibrio-1412/esfenoide_argola_5.stl');qa={'root':root.tolist(),'eyelet_center':center.tolist(),'eyelet_outer_diameter_mm':5.,'eyelet_bore_diameter_mm':2.,'bone_eyelet_intersection_mm3':overlap,'bone_bore_intersection_mm3':obstruction,'local_vertical_chord_mm':old['local_vertical_chord_mm'],'mesh_faces':len(f.faces),'mesh_watertight':f.is_watertight,'mesh_components':len(f.split())};open('/workspace/scratch/esfenoide-equilibrio-1412/argola_5.json','w').write(json.dumps(qa,indent=2));print(json.dumps(qa,indent=2))
