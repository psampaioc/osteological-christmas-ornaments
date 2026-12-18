"""Add two nonprinting localized orbit support blockers to the current infant 3MF.
Cylinder coordinates are in anatomical model space; they do not alter STL mesh.
They suppress supports and may leave overhangs; inspect and physically test.
"""
import sys,uuid,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,trimesh
src,dst=sys.argv[1:];CORE='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';PROD='http://schemas.microsoft.com/3dmanufacturing/production/2015/06';BBL='http://schemas.bambulab.com/package/2021';REL='http://schemas.openxmlformats.org/package/2006/relationships';ns={'m':CORE}
with zipfile.ZipFile(src) as z,zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as w:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));root=ET.fromstring(z.read('3D/3dmodel.model'));rel=ET.fromstring(z.read('3D/_rels/3dmodel.model.rels'));obj=next(x for x in meta.findall('object') if any(m.attrib.get('key')=='name' and 'infant_cranium_13_months' in m.attrib.get('value','') for m in x.findall('metadata')));part={m.attrib.get('key'):m.attrib.get('value') for m in obj.find('part').findall('metadata')};off=np.array([float(part.get('source_offset_'+k,0)) for k in ('x','y','z')]);robj=next(o for o in root.findall(f'.//{{{CORE}}}resources/{{{CORE}}}object') if o.attrib['id']==obj.attrib['id']);cs=robj.find(f'{{{CORE}}}components');orig=cs.find(f'{{{CORE}}}component');ca=np.array(list(map(float,orig.attrib['transform'].split())));new=[]
 for index,x in enumerate((-9.,9.)):
  cylinder=trimesh.creation.cylinder(radius=1.,height=24.,sections=64);cylinder.apply_scale([4.5,4.,1.]);cylinder.apply_translation([x,3.8,17.]);cylinder.vertices=(cylinder.vertices-off)@ca[:9].reshape(3,3)+ca[9:];id=str(1101+index);path=f'3D/Objects/orbit_blocker_{id}.model';model=ET.Element(f'{{{CORE}}}model',{'unit':'millimeter'});res=ET.SubElement(model,f'{{{CORE}}}resources');o=ET.SubElement(res,f'{{{CORE}}}object',{'id':id,'type':'model'});mesh=ET.SubElement(o,f'{{{CORE}}}mesh');vs=ET.SubElement(mesh,f'{{{CORE}}}vertices');ts=ET.SubElement(mesh,f'{{{CORE}}}triangles')
  for v in cylinder.vertices:ET.SubElement(vs,f'{{{CORE}}}vertex',{'x':f'{v[0]:.9g}','y':f'{v[1]:.9g}','z':f'{v[2]:.9g}'})
  for t in cylinder.faces:ET.SubElement(ts,f'{{{CORE}}}triangle',{'v1':str(t[0]),'v2':str(t[1]),'v3':str(t[2])})
  ET.SubElement(cs,f'{{{CORE}}}component',{f'{{{PROD}}}path':'/'+path,'objectid':id,f'{{{PROD}}}UUID':str(uuid.uuid4()),'transform':'1 0 0 0 1 0 0 0 1 0 0 0'});block=ET.SubElement(obj,'part',{'id':id,'subtype':'support_blocker'});ET.SubElement(block,'metadata',{'key':'name','value':'orbit support blocker '+str(index+1)});ET.SubElement(block,'metadata',{'key':'matrix','value':'1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1'});ET.SubElement(block,'mesh_stat',{'face_count':str(len(cylinder.faces)),'edges_fixed':'0','degenerate_facets':'0','facets_removed':'0','facets_reversed':'0','backwards_edges':'0'});ET.SubElement(rel,f'{{{REL}}}Relationship',{'Target':'/'+path,'Id':'rel-orbit-'+id,'Type':'http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel'});new.append((path,model))
 for info in z.infolist():
  n=info.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  if n=='3D/3dmodel.model':ET.register_namespace('',CORE);ET.register_namespace('p',PROD);ET.register_namespace('BambuStudio',BBL);b=ET.tostring(root,encoding='utf-8',xml_declaration=True)
  elif n=='Metadata/model_settings.config':b=ET.tostring(meta,encoding='utf-8',xml_declaration=True)
  elif n=='3D/_rels/3dmodel.model.rels':ET.register_namespace('',REL);b=ET.tostring(rel,encoding='utf-8',xml_declaration=True)
  else:b=z.read(n)
  w.writestr(n,b)
 ET.register_namespace('',CORE)
 for path,model in new:w.writestr(path,ET.tostring(model,encoding='utf-8',xml_declaration=True))
print('Added two 9x8x24mm nonprinting support blocker volumes in eye regions; reslice and inspect')
