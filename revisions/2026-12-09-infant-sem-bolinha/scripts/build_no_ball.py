"""Re-use the no-jaw-reinforcement 120% reference reconstruction; clear 5mm eyelet locally.
Build a Bambu project retaining the first-print pose and normal removable supports.
"""
from pathlib import Path
import sys,json,hashlib,zipfile,io,xml.etree.ElementTree as ET
import numpy as np,trimesh
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-09-infant-sem-bolinha';sys.path.insert(0,str(R))
import mesh_common as mc
# Restore the main source shell, deliberately discarding its ~0.9 mm³ loose source fragment.
import generate_eyelet_v41 as eye
n='infant_cranium_13_months';v41=json.loads((R/'revisions/2026-12-05-v41-micro-eyelet/qa'/f'{n}.json').read_text());first=json.loads((R/'revisions/2026-12-05-infant-reinforcement/qa'/f'{n}.json').read_text());baseline=R/'revisions/2026-12-09-minimal-recovery/qa/infant_120_baseline_without_jaw.stl';baseqa=json.loads(baseline.with_suffix('.json').read_text());assert mc.sha256(baseline)==baseqa['output_sha256']
source=R/'sources'/'originals'/f"{v41['id']}_{v41['name']}.stl"
if not source.exists():source=R/v41['source_path']
assert mc.sha256(source)==v41['source_sha256'];bone=mc.load_mesh(source);transform=np.eye(4);transform[:3,:3]=np.asarray(v41['pose']['rotation_matrix']);bone.apply_transform(transform);bone.apply_translation(-bone.center_mass);bone.apply_scale(v41['scale_factor_uniform']);bone.apply_translation(-bone.center_mass);bone.apply_scale(1.2)
parts=sorted(bone.split(only_watertight=False),key=lambda p:abs(p.volume),reverse=True);assert len(parts)==2 and .8<parts[1].volume<1.0;main=parts[0]
# Preserve original eyelet backing and 5mm ring; do not restore the ball.
base=np.array(v41['attachment']['surface_point_mm'])*1.2;normal=np.array(first['infant_reinforcement']['outward_normal_at_eyelet']);pad=trimesh.creation.icosphere(subdivisions=3,radius=1);pad.apply_scale(np.array([2.4,2.2,.9])*1.2);pad.apply_transform(trimesh.geometry.align_vectors([0,0,1],normal));pad.apply_translation((np.array(v41['attachment']['surface_point_mm'])-.6*normal)*1.2);shape=eye.make_eyelet();shape.apply_translation(base);center=base+[0,eye.CENTER_Y,0];assert np.allclose(center,baseqa['eyelet_center_mm']);m=trimesh.boolean.union([main,pad,shape],engine='manifold');cutter=trimesh.creation.cylinder(radius=1.0,height=4.4,sections=256);cutter.apply_translation(center)
touch=trimesh.boolean.intersection([m,cutter],engine='manifold');f=trimesh.boolean.difference([m,cutter],engine='manifold');assert f.is_watertight and f.is_volume and len(f.split())==1
probe=trimesh.creation.cylinder(radius=.995,height=4.35,sections=96);probe.apply_translation(center);hit=trimesh.boolean.intersection([f,probe],engine='manifold');assert not hit or abs(hit.volume)<1e-5
outstl=D/'qa/cranio_120_argola_5mm.stl';f.export(outstl)
# Place 1.2-scaled source in the same model coordinates as in the previous 3MF.
off=np.array([-.15132522583007812,.59172916412353516,-3.479008674621582])*1.2
v=f.vertices-off
buffer=io.StringIO();buffer.write('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"><resources><object id="1" p:UUID="00010000-81cb-4c03-9d28-80fed5dfa1dc" type="model"><mesh><vertices>\n')
for x,y,z in v:buffer.write(f'<vertex x="{x:.9g}" y="{y:.9g}" z="{z:.9g}"/>\n')
buffer.write('</vertices><triangles>\n')
for a,b,c in f.faces:buffer.write(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>\n')
buffer.write('</triangles></mesh></object></resources></model>');model=buffer.getvalue().encode();del buffer
src=R/'revisions/2026-12-09-referencia-120/plates/Cranio_Referencia_120_Suportes_Normais.3mf';out=D/'plates/Cranio_infantil_sem_bolinha_editavel.3mf'
speeds={'outer_wall_speed':['30'],'inner_wall_speed':['60'],'sparse_infill_speed':['80'],'internal_solid_infill_speed':['80'],'gap_infill_speed':['60'],'top_surface_speed':['40'],'initial_layer_speed':['20'],'initial_layer_infill_speed':['40'],'support_speed':['60'],'support_interface_speed':['40']}
with zipfile.ZipFile(src) as z, zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as w:
 for info in z.infolist():
  n=info.filename;b=z.read(n)
  if n=='3D/Objects/object_1.model':b=model
  elif n=='3D/3dmodel.model':
   t=b.decode(); old='-0.3590239644 -1.1450335332 0 1.1450335332 -0.3590239644 0 0 0 1.2 90 90 32.1975402';new='-0.299186637 -0.954194611 0 0.954194611 -0.299186637 0 0 0 1 90 90 32.1975402';assert old in t;b=t.replace(old,new).encode()
  elif n=='Metadata/model_settings.config':
   root=ET.fromstring(b);obj=root.find('object');part=obj.find('part')
   for node in [obj,part]:
    for x in node.findall('metadata'):
     if x.get('key')=='name':x.set('value','cranio_infantil_120_sem_bolinha.stl')
     if x.get('face_count'):x.set('face_count',str(len(f.faces)))
   stat=part.find('mesh_stat');stat.set('face_count',str(len(f.faces)))
   for node in part.findall('metadata'):
    key=node.get('key');
    if key=='source_file':node.set('value','cranio_infantil_120_sem_bolinha.stl')
    if key in ['source_offset_x','source_offset_y','source_offset_z']:node.set('value',str(off[['source_offset_x','source_offset_y','source_offset_z'].index(key)]))
    if key=='matrix':node.set('value',f'1 0 0 {off[0]} 0 1 0 {off[1]} 0 0 1 {off[2]} 0 0 0 1')
   b=ET.tostring(root,encoding='utf-8',xml_declaration=True)
  elif n=='Metadata/project_settings.config':
   j=json.loads(b);j.update(speeds);j['detect_thin_wall']='1';b=json.dumps(j,indent=2).encode()
  w.writestr(info,b)
record={'source_baseline_sha256':mc.sha256(baseline),'reference_source_sha256':baseqa['first_print_source_sha256'],'mesh_sha256':mc.sha256(outstl),'project_sha256':mc.sha256(out),'method':'1.2x main source anatomy; discard loose source fragment and both shell-bridging spheres; retain scaled backing and 5mm eyelet; clear bore locally', 'removed_source_fragment_volume_mm3':float(parts[1].volume), 'removed_source_fragment_extents_mm':parts[1].extents.tolist(),'center_mm':center.tolist(),'eyelet_outer_nominal_mm':5,'nominal_bore_mm':2,'cutter_removed_volume_mm3':float(touch.volume),'thread_probe_diameter_mm':1.99,'thread_probe_length_mm':4.35,'thread_probe_intersection_mm3':float(hit.volume) if hit else 0,'mesh_integrity':mc.mesh_integrity(f),'speed_mm_s':speeds,'note':'No full long-distance straight thread clearance or physical print/strength/removal claim.'}
(D/'qa/mesh_validation.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2),flush=True)
