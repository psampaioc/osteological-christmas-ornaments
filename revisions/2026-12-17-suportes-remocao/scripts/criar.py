import json,zipfile,xml.etree.ElementTree as ET,sys
from pathlib import Path
R=Path(__file__).resolve().parents[3]; O=Path(sys.argv[1]); O.mkdir(parents=True,exist_ok=True)
files=[('01_infantil','revisions/2026-12-12-apoios-seletivos/experimental/EXPERIMENTAL_Cranio_infantil_apoios_seletivos_NAO_IMPRIMIR.3mf'),('02_bacia','revisions/2026-12-09-colecao-compacta/plates/Bandeja_02_Bacia_Cranio_Adulto.3mf'),('03_ossos','revisions/2026-12-09-colecao-compacta/plates/Bandeja_03_Femur_Clavicula_Vertebras_Esfenoide.3mf')]
C='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'; P='http://schemas.microsoft.com/3dmanufacturing/production/2015/06'; B='http://schemas.bambulab.com/package/2021'
for name,src in files:
 with zipfile.ZipFile(R/src) as z: entries={n:z.read(n) for n in z.namelist()}
 conf=json.loads(entries['Metadata/project_settings.config']); conf.update({'support_top_z_distance':'0.30','support_bottom_z_distance':'0.30','support_interface_spacing':'0.5','support_bottom_interface_spacing':'0.5','support_interface_top_layers':'2','support_interface_bottom_layers':'2','support_object_xy_distance':'0.45','support_on_build_plate_only':'1','outer_wall_speed':['25'],'inner_wall_speed':['35'],'initial_layer_speed':['20'],'wall_loops':'2','layer_height':'0.12','sparse_infill_density':'15%','tree_support_tip_diameter':'0.6','bridge_no_support':'1','brim_type':'outer_only'})
 if name=='02_bacia': conf.update({'support_type':'tree(auto)','support_threshold_angle':'30','tree_support_branch_distance':'7'})
 entries['Metadata/project_settings.config']=json.dumps(conf,indent=2).encode()
 if name=='02_bacia':
  meta=ET.fromstring(entries['Metadata/model_settings.config']);root=ET.fromstring(entries['3D/3dmodel.model']);
  for obj in meta.findall('object'):
   if obj.get('id')=='31':meta.remove(obj)
  for plate in meta.findall('plate'):
   for inst in plate.findall('model_instance'):
    if any(v.get('key')=='object_id' and v.get('value')=='31' for v in inst.findall('metadata')):plate.remove(inst)
  for asm in meta.findall('assemble'):
   for i in asm.findall('assemble_item'):
    if i.get('object_id')=='31':asm.remove(i)
  for it in root.find(f'{{{C}}}build'):
   if it.get('objectid')=='31':root.find(f'{{{C}}}build').remove(it)
  ET.register_namespace('',C);ET.register_namespace('p',P);ET.register_namespace('BambuStudio',B)
  entries['3D/3dmodel.model']=ET.tostring(root,encoding='utf-8',xml_declaration=True);entries['Metadata/model_settings.config']=ET.tostring(meta,encoding='utf-8',xml_declaration=True)
 with zipfile.ZipFile(O/(name+'.3mf'),'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
  for n,b in entries.items():
   if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
   z.writestr(n,b)
 print(name,'created')
