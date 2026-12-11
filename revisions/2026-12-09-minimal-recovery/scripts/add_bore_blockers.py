import sys,json,uuid,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,trimesh
src,dst,*targets=sys.argv[1:];R=Path(__file__).resolve().parents[3];CORE='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';PROD='http://schemas.microsoft.com/3dmanufacturing/production/2015/06';BBL='http://schemas.bambulab.com/package/2021';REL='http://schemas.openxmlformats.org/package/2006/relationships';ns={'m':CORE}
with zipfile.ZipFile(src) as z, zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as w:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));root=ET.fromstring(z.read('3D/3dmodel.model'));rel=ET.fromstring(z.read('3D/_rels/3dmodel.model.rels'));paths=[];counter=1001
 for obj in meta.findall('object'):
  name=next(m.attrib.get('value') for m in obj.findall('metadata') if m.attrib.get('key')=='name').removesuffix('_scaled120_trial.stl').removesuffix('_ornament.stl').removesuffix('.stl')
  if name not in targets:continue
  if name=='pelvis_complete':q=json.loads((R/'revisions/2026-12-07-full-pelvis/qa/pelvis.json').read_text())
  else:q=json.loads((R/'revisions/2026-12-07-120-percent-minimal/qa'/f'{name}_qa.json').read_text())
  center=np.array(q['eyelet_center_mm']);part=obj.find('part');p={m.attrib.get('key'):m.attrib.get('value') for m in part.findall('metadata')};off=np.array([float(p.get('source_offset_'+k,0)) for k in ('x','y','z')]);robj=next(o for o in root.findall(f'.//{{{CORE}}}resources/{{{CORE}}}object') if o.attrib['id']==obj.attrib['id']);original=robj.find(f'{{{CORE}}}components/{{{CORE}}}component');ca=np.array(list(map(float,original.attrib['transform'].split())));axis=np.array([0.,0.,1.])@ca[:9].reshape(3,3);center=(center-off)@ca[:9].reshape(3,3)+ca[9:]
  cylinder=trimesh.creation.cylinder(radius=1.15,height=4.4,sections=64);cylinder.apply_transform(trimesh.geometry.align_vectors([0,0,1],axis));cylinder.apply_translation(center);objid=str(counter);counter+=1;path=f'3D/Objects/bore_blocker_{objid}.model';rid=f'rel-block-{objid}';model=ET.Element(f'{{{CORE}}}model',{'unit':'millimeter'});res=ET.SubElement(model,f'{{{CORE}}}resources');o=ET.SubElement(res,f'{{{CORE}}}object',{'id':objid,'type':'model'});mesh=ET.SubElement(o,f'{{{CORE}}}mesh');vs=ET.SubElement(mesh,f'{{{CORE}}}vertices');ts=ET.SubElement(mesh,f'{{{CORE}}}triangles')
  for v in cylinder.vertices:ET.SubElement(vs,f'{{{CORE}}}vertex',{'x':f'{v[0]:.9g}','y':f'{v[1]:.9g}','z':f'{v[2]:.9g}'})
  for t in cylinder.faces:ET.SubElement(ts,f'{{{CORE}}}triangle',{'v1':str(t[0]),'v2':str(t[1]),'v3':str(t[2])})
  robj=next(o for o in root.findall(f'.//{{{CORE}}}resources/{{{CORE}}}object') if o.attrib['id']==obj.attrib['id']);cs=robj.find(f'{{{CORE}}}components');ET.SubElement(cs,f'{{{CORE}}}component',{f'{{{PROD}}}path':'/'+path,'objectid':objid,f'{{{PROD}}}UUID':str(uuid.uuid4()),'transform':'1 0 0 0 1 0 0 0 1 0 0 0'});block=ET.SubElement(obj,'part',{'id':objid,'subtype':'support_blocker'});ET.SubElement(block,'metadata',{'key':'name','value':'eyelet support blocker'});ET.SubElement(block,'metadata',{'key':'matrix','value':'1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1'});ET.SubElement(block,'mesh_stat',{'face_count':str(len(cylinder.faces)),'edges_fixed':'0','degenerate_facets':'0','facets_removed':'0','facets_reversed':'0','backwards_edges':'0'});ET.SubElement(rel,f'{{{REL}}}Relationship',{'Target':'/'+path,'Id':rid,'Type':'http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel'});paths.append((path,model));print(name,center.tolist(),path,flush=True)
 for info in z.infolist():
  n=info.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  if n=='3D/3dmodel.model':ET.register_namespace('',CORE);ET.register_namespace('p',PROD);ET.register_namespace('BambuStudio',BBL);b=ET.tostring(root,encoding='utf-8',xml_declaration=True)
  elif n=='Metadata/model_settings.config':b=ET.tostring(meta,encoding='utf-8',xml_declaration=True)
  elif n=='3D/_rels/3dmodel.model.rels':ET.register_namespace('',REL);b=ET.tostring(rel,encoding='utf-8',xml_declaration=True)
  else:b=z.read(n)
  w.writestr(n,b)
 ET.register_namespace('',CORE)
 for path,model in paths:w.writestr(path,ET.tostring(model,encoding='utf-8',xml_declaration=True))
assert len(paths)==len(targets)
