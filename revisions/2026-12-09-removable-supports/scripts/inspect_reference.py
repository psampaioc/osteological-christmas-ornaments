"""Read settings and model metadata from a user-supplied Bambu project or ZIP.
Usage: python inspect_reference.py <project.3mf | bundle.zip> <result.json>
An STL has no printer/support settings; this does not establish a file was the
one physically sent to the printer if the UI was re-sliced or changed later.
"""
import io,json,sys,zipfile,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
p=Path(sys.argv[1]);out=Path(sys.argv[2]);raw=p.read_bytes();z=zipfile.ZipFile(io.BytesIO(raw));nested=None
if 'Metadata/project_settings.config' not in z.namelist():
 candidates=[s for s in z.namelist() if s.lower().endswith('.3mf')]
 if len(candidates)!=1:raise ValueError(f'Expected exactly one 3MF in ZIP; found: {candidates}')
 nested=candidates[0];raw=z.read(nested);z=zipfile.ZipFile(io.BytesIO(raw))
assert z.testzip() is None
c=json.loads(z.read('Metadata/project_settings.config'));m=ET.fromstring(z.read('Metadata/model_settings.config'));names=[next((x.get('value') for x in o.findall('metadata') if x.get('key')=='name'),None) for o in m.findall('object')]
keys=('printer_model','curr_bed_type','nozzle_diameter','layer_height','support_type','enable_support','support_on_build_plate_only','support_threshold_angle','support_top_z_distance','support_bottom_z_distance','support_object_xy_distance','support_interface_top_layers','support_interface_bottom_layers','support_interface_spacing','tree_support_tip_diameter','tree_support_branch_diameter','tree_support_branch_distance','wall_generator','detect_thin_wall','outer_wall_speed','inner_wall_speed','filament_type','nozzle_temperature','nozzle_temperature_initial_layer','filament_colour')
res={'input':str(p),'nested_project':nested,'project_sha256':hashlib.sha256(raw).hexdigest(),'objects':names,'settings':{k:c.get(k) for k in keys},'has_embedded_gcode':any(n.endswith('.gcode') for n in z.namelist()),'limitation':'File settings may not be the settings finally used if changed in slicer or on printer.'};out.write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
