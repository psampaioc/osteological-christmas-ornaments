import os
import json,math,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,trimesh
P=Path(os.environ.get('ORNAMENT_TRIAL_DIR','/tmp/ornament120'));R=Path(__file__).resolve().parents[3];BASE=P/'19_auto_fixed.3mf';PLAC=json.loads((P/'compact_search_placements.json').read_text());CORE='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';PROD='http://schemas.microsoft.com/3dmanufacturing/production/2015/06';BBL='http://schemas.bambulab.com/package/2021';REL='http://schemas.openxmlformats.org/package/2006/relationships';all_bounds=[]
with zipfile.ZipFile(BASE) as z,zipfile.ZipFile(R/'revisions/2026-12-07-compact-trials/Compact_Plate_1.3mf') as old:
 for num in (1,2,3,4):
  wanted={p['name'].removesuffix('_ornament'):p for p in PLAC if p['plate']==num};meta=ET.fromstring(z.read('Metadata/model_settings.config'));plates=meta.findall('plate');instances={}
  for plate in plates:
   for inst in plate.findall('model_instance'):
    oid=next(m.attrib['value'] for m in inst.findall('metadata') if m.attrib.get('key')=='object_id');instances[oid]=inst;plate.remove(inst)
  target=plates[0]
  for plate in plates[1:]:meta.remove(plate)
  for m in target.findall('metadata'):
   if m.attrib.get('key')=='plater_id':m.attrib['value']='1'
  items={}
  for obj in meta.findall('object'):
   name=next(m.attrib['value'] for m in obj.findall('metadata') if m.attrib.get('key')=='name').removesuffix('_scaled120_trial.stl')
   if name not in wanted:meta.remove(obj);continue
   part={m.attrib.get('key'):m.attrib.get('value') for m in obj.find('part').findall('metadata')};offset=np.array([float(part['source_offset_'+k]) for k in ('x','y','z')]);items[obj.attrib['id']]={'name':name,'offset':offset};target.append(instances[obj.attrib['id']])
   if name in ('adult_cranium','tibia'):ET.SubElement(obj,'metadata',{'key':'support_threshold_angle','value':'30'})
   if name=='adult_cranium':ET.SubElement(obj,'metadata',{'key':'support_remove_small_overhang','value':'1'})
  assert set(x['name'] for x in items.values())==set(wanted)
  model=ET.fromstring(z.read('3D/3dmodel.model'));resources=model.find(f'{{{CORE}}}resources');build=model.find(f'{{{CORE}}}build');paths=set()
  for obj in list(resources):
   if obj.tag!=f'{{{CORE}}}object':continue
   if obj.attrib['id'] not in items:resources.remove(obj);continue
   for c in obj.findall(f'.//{{{CORE}}}component'):paths.add(next(v for k,v in c.attrib.items() if k.endswith('}path')).lstrip('/'))
  for item in list(build):
   if item.tag!=f'{{{CORE}}}item':continue
   if item.attrib['objectid'] not in items:build.remove(item);continue
   obj=items[item.attrib['objectid']];p=wanted[obj['name']];th=math.radians(p['deg']);rot=np.array([[math.cos(th),-math.sin(th)],[math.sin(th),math.cos(th)]]);mesh=trimesh.load_mesh(P/'slicer_inputs'/f"{obj['name']}_scaled120_trial.stl");xy=mesh.vertices[:,:2]@rot.T;lo=xy.min(axis=0);hi=xy.max(axis=0);translation=np.array([p['x'],p['y']])-lo;ztrans=-mesh.bounds[0,2];values=[rot[0,0],rot[1,0],0,rot[0,1],rot[1,1],0,0,0,1,*translation,ztrans];item.attrib['transform']=' '.join(f'{v:.10f}' for v in values);all_bounds.append({'plate':num,'name':obj['name'],'min':[p['x'],p['y']],'max':(np.array([p['x'],p['y']])+hi-lo).tolist()})
  relations=ET.fromstring(z.read('3D/_rels/3dmodel.model.rels'))
  for rel in list(relations):
   if rel.attrib.get('Target','').lstrip('/') not in paths:relations.remove(rel)
  cfg=json.loads(old.read('Metadata/project_settings.config'));seq=json.loads(z.read('Metadata/filament_sequence.json'));seq={'plate_1':seq['plate_1']};out=P/f'plate_{num}_120_UNSLICED.3mf'
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as w:
   for info in z.infolist():
    n=info.filename
    if n.startswith('3D/Objects/') and n not in paths:continue
    if n.startswith('Metadata/plate_') or n=='Metadata/_rels/model_settings.config.rels':continue
    b=z.read(n)
    if n=='3D/3dmodel.model':ET.register_namespace('',CORE);ET.register_namespace('p',PROD);ET.register_namespace('BambuStudio',BBL);b=ET.tostring(model,encoding='utf-8',xml_declaration=True)
    elif n=='3D/_rels/3dmodel.model.rels':ET.register_namespace('',REL);b=ET.tostring(relations,encoding='utf-8',xml_declaration=True)
    elif n=='Metadata/model_settings.config':b=ET.tostring(meta,encoding='utf-8',xml_declaration=True)
    elif n=='Metadata/project_settings.config':b=json.dumps(cfg,indent=2).encode()
    elif n=='Metadata/filament_sequence.json':b=json.dumps(seq).encode()
    elif n=='Metadata/slice_info.config':b=b'<?xml version="1.0" encoding="UTF-8"?><config><header><header_item key="X-BBL-Client-Type" value="slicer"/><header_item key="X-BBL-Client-Version" value="02.09.02.62"/></header></config>'
    w.writestr(info.filename,b)
  print('created',out,'objects',len(items),flush=True)
(P/'plate_120_bounds.json').write_text(json.dumps(all_bounds,indent=2))
for num in range(1,5):
 a=[p for p in all_bounds if p['plate']==num];minimum=999
 for i,p in enumerate(a):
  for q in a[i+1:]:
   dx=max(0,p['min'][0]-q['max'][0],q['min'][0]-p['max'][0]);dy=max(0,p['min'][1]-q['max'][1],q['min'][1]-p['max'][1]);minimum=min(minimum,math.hypot(dx,dy))
 print('plate',num,'mesh bbox separation',round(minimum,2),'outside bed',sum(1 for p in a if min(p['min'])<0 or max(p['max'])>180),flush=True)
