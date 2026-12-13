"""Add nonprinting support-enforcer spheres to a named object; do not modify solids."""
import json,sys,uuid,zipfile,xml.etree.ElementTree as ET
import numpy as np,trimesh
src,dst,name,points=sys.argv[1:];C='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';P='http://schemas.microsoft.com/3dmanufacturing/production/2015/06';B='http://schemas.bambulab.com/package/2021';REL='http://schemas.openxmlformats.org/package/2006/relationships'
with zipfile.ZipFile(src) as z:entries={n:z.read(n) for n in z.namelist()}
meta=ET.fromstring(entries['Metadata/model_settings.config']);root=ET.fromstring(entries['3D/3dmodel.model']);rel=ET.fromstring(entries['3D/_rels/3dmodel.model.rels']);obj=next(o for o in meta.findall('object') if any(m.get('key')=='name' and m.get('value')==name for m in o.findall('metadata')));part={m.get('key'):m.get('value') for m in obj.find('part').findall('metadata')};off=np.array([float(part.get('source_offset_'+k,0)) for k in ('x','y','z')]);robj=next(o for o in root.findall(f'.//{{{C}}}resources/{{{C}}}object') if o.get('id')==obj.get('id'));cs=robj.find(f'{{{C}}}components');ca=np.array(list(map(float,cs.find(f'{{{C}}}component').get('transform').split())));extra=[]
for i,t in enumerate(json.load(open(points))['points']):
 sphere=trimesh.creation.icosphere(subdivisions=2,radius=1);sphere.apply_scale(t['radii']);sphere.apply_translation(t['center']);sphere.vertices=(sphere.vertices-off)@ca[:9].reshape(3,3)+ca[9:];tag=name.removesuffix('.stl');prefix=20001 if tag=='pelvis_complete' else 30001 if tag=='vertebra_T6' else 40001;id=str(prefix+i);path=f'3D/Objects/{tag}_selective_enforcer_{i}.model';model=ET.Element(f'{{{C}}}model',{'unit':'millimeter'});res=ET.SubElement(model,f'{{{C}}}resources');o=ET.SubElement(res,f'{{{C}}}object',{'id':id,'type':'model'});mesh=ET.SubElement(o,f'{{{C}}}mesh');vs=ET.SubElement(mesh,f'{{{C}}}vertices');ts=ET.SubElement(mesh,f'{{{C}}}triangles')
 for v in sphere.vertices:ET.SubElement(vs,f'{{{C}}}vertex',dict(zip(('x','y','z'),(f'{x:.9g}' for x in v))))
 for f in sphere.faces:ET.SubElement(ts,f'{{{C}}}triangle',dict(zip(('v1','v2','v3'),(str(x) for x in f))))
 ET.SubElement(cs,f'{{{C}}}component',{f'{{{P}}}path':'/'+path,'objectid':id,f'{{{P}}}UUID':str(uuid.uuid4()),'transform':'1 0 0 0 1 0 0 0 1 0 0 0'});p=ET.SubElement(obj,'part',{'id':id,'subtype':'support_enforcer'});ET.SubElement(p,'metadata',{'key':'name','value':f'local removable support {i+1}'});ET.SubElement(p,'metadata',{'key':'matrix','value':'1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1'});ET.SubElement(p,'mesh_stat',{'face_count':str(len(sphere.faces)),'edges_fixed':'0','degenerate_facets':'0','facets_removed':'0','facets_reversed':'0','backwards_edges':'0'});ET.SubElement(rel,f'{{{REL}}}Relationship',{'Target':'/'+path,'Id':f'rel-exp-{tag}-{i}','Type':'http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel'});extra.append((path,model))
ET.register_namespace('',C);ET.register_namespace('p',P);ET.register_namespace('BambuStudio',B);entries['3D/3dmodel.model']=ET.tostring(root,encoding='utf-8',xml_declaration=True);entries['Metadata/model_settings.config']=ET.tostring(meta,encoding='utf-8',xml_declaration=True);ET.register_namespace('',REL);entries['3D/_rels/3dmodel.model.rels']=ET.tostring(rel,encoding='utf-8',xml_declaration=True)
with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for n,b in entries.items():
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  z.writestr(n,b)
 ET.register_namespace('',C)
 for n,model in extra:z.writestr(n,ET.tostring(model,encoding='utf-8',xml_declaration=True))
print('Added nonprinting enforcers:',len(extra),'to',name)
