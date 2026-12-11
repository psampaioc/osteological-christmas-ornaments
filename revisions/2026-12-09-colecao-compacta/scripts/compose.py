"""Combine existing ornaments without modifying their geometry or print orientation.
Source 3MF part meshes, including C2's support-blocker modifier, are preserved.
Only XY translation, package IDs and common slicing parameters change.
"""
from pathlib import Path
import copy,json,re,zipfile,xml.etree.ElementTree as ET,uuid,collections
import numpy as np
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-09-colecao-compacta';P=R/'revisions/2026-12-09-tree-support-audit/plates'; S=R/'revisions/2026-12-09-removable-supports/plates'
source={'femur':P/'02_Femur_Clavicula.3mf','clavicle':P/'02_Femur_Clavicula.3mf','axis_C2':P/'03_C2_T6_Esfenoide.3mf','vertebra_T6':P/'03_C2_T6_Esfenoide.3mf','sphenoid':P/'03_C2_T6_Esfenoide.3mf','pelvis_complete':P/'04_Bacia.3mf','adult_complete':S/'05_Cranio_Adulto.3mf'}
placements={2:[('pelvis_complete',8.,10.),('adult_complete',106.,10.)],3:[('femur',10.,7.),('clavicle',10.,37.7),('axis_C2',10.,63.8),('vertebra_T6',64.3,63.8),('sphenoid',10.,126.5)]}
CORE='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';PROD='http://schemas.microsoft.com/3dmanufacturing/production/2015/06';BBL='http://schemas.bambulab.com/package/2021';REL='http://schemas.openxmlformats.org/package/2006/relationships';ns={'m':CORE};vp=re.compile(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"')
ET.register_namespace('',CORE);ET.register_namespace('p',PROD);ET.register_namespace('BambuStudio',BBL)
base=R/'revisions/2026-12-09-referencia-120-argola-5mm/plates/Cranio_infantil_120_argola_5mm_fatiado.3mf'
with zipfile.ZipFile(base) as z:basebytes={n:z.read(n) for n in z.namelist() if not (n.startswith('3D/Objects/') or n.startswith('Metadata/plate_') or n in ('3D/3dmodel.model','3D/_rels/3dmodel.model.rels','Metadata/model_settings.config','Metadata/slice_info.config','Metadata/filament_sequence.json','Metadata/_rels/model_settings.config.rels'))};settings=json.loads(z.read('Metadata/project_settings.config'));base_model=ET.fromstring(z.read('3D/3dmodel.model'));base_meta=ET.fromstring(z.read('Metadata/model_settings.config'))
settings.update({'detect_thin_wall':'1','support_type':'normal(auto)','support_threshold_angle':'30','brim_type':'outer_only','brim_width':'5'})
allreports={}
for plate,items in placements.items():
 model=copy.deepcopy(base_model);resources=model.find(f'{{{CORE}}}resources');build=model.find(f'{{{CORE}}}build');resources.clear(); build[:]=[]; meta=copy.deepcopy(base_meta)
 for o in meta.findall('object'):meta.remove(o)
 pp=meta.find('plate')
 for inst in pp.findall('model_instance'):pp.remove(inst)
 for node in list(pp.findall('metadata')):
  if node.get('key')=='gcode_file':pp.remove(node)
 objectfiles={};reports=[]
 for idx,(name,targetx,targety) in enumerate(items):
  with zipfile.ZipFile(source[name]) as z:
   sm=ET.fromstring(z.read('3D/3dmodel.model'));sc=ET.fromstring(z.read('Metadata/model_settings.config'));metaobj=next(x for x in sc.findall('object') if any(m.get('key')=='name' and m.get('value')==name+'.stl' for m in x.findall('metadata')));oldid=metaobj.get('id'); obj=next(x for x in sm.findall('.//m:resources/m:object',ns) if x.get('id')==oldid);item=next(x for x in sm.findall('.//m:build/m:item',ns) if x.get('objectid')==oldid);comps=obj.findall('.//m:component',ns);first=comps[0];oldpath=first.get(f'{{{PROD}}}path').lstrip('/');data=z.read(oldpath);oldpart=first.get('objectid');match=re.search(rb'<object id="'+oldpart.encode()+rb'"[^>]*>\s*<mesh>.*?<vertices>(.*?)</vertices>',data,re.S);assert match,name
   verts=np.array(vp.findall(match.group(1)),dtype=float);ca=np.array(list(map(float,first.get('transform').split())));ba=np.array(list(map(float,item.get('transform').split())));verts=(verts@ca[:9].reshape(3,3)+ca[9:])@ba[:9].reshape(3,3)+ba[9:];lo=verts.min(0);hi=verts.max(0);delta=np.array([targetx,targety])-lo[:2];ba[9:11]+=delta;newid=str(200+idx*10); idmap={c.get('objectid'):str(201+idx*10+j) for j,c in enumerate(comps)};newpath=f'3D/Objects/ornament_{idx+1}.model'
   for old,new in idmap.items():
    data,n=re.subn(rb'(<object id=")'+old.encode()+rb'("[^>]*>)',rb'\g<1>'+new.encode()+rb'\g<2>',data);assert n==1,(name,old,n)
   objectfiles[newpath]=data;obj=copy.deepcopy(obj);obj.set('id',newid);obj.set(f'{{{PROD}}}UUID',str(uuid.uuid5(uuid.NAMESPACE_URL,f'plate{plate}-{name}')))
   for j,c in enumerate(obj.findall('.//m:component',ns)):
    assert c.get(f'{{{PROD}}}path').lstrip('/')==oldpath
    c.set('objectid',idmap[c.get('objectid')]);c.set(f'{{{PROD}}}path','/'+newpath);c.set(f'{{{PROD}}}UUID',str(uuid.uuid5(uuid.NAMESPACE_URL,f'plate{plate}-{name}-part{j}')))
   item=copy.deepcopy(item);item.set('objectid',newid);item.set(f'{{{PROD}}}UUID',str(uuid.uuid5(uuid.NAMESPACE_URL,f'plate{plate}-{name}-item')));item.set('transform',' '.join(f'{v:.10g}' for v in ba));resources.append(obj);build.append(item)
   m=copy.deepcopy(metaobj);m.set('id',newid)
   for x in list(m.findall('metadata')):
    if x.get('key') not in ('name','extruder') and not x.get('face_count'):m.remove(x)
   for part in m.findall('part'):
    part.set('id',idmap[part.get('id')]);part.set('uuid',str(uuid.uuid5(uuid.NAMESPACE_URL,f'plate{plate}-{name}-meta-{part.get("id")}')))
   meta.insert(idx,m);inst=ET.SubElement(pp,'model_instance')
   for k,v in [('object_id',newid),('instance_id','0'),('identify_id',str(1000+idx))]:ET.SubElement(inst,'metadata',key=k,value=v)
   reports.append({'name':name,'source_project':str(source[name].relative_to(R)),'min_mm':[targetx,targety,float(lo[2])],'max_mm':[float(hi[0]+delta[0]),float(hi[1]+delta[1]),float(hi[2])],'parts':[p.get('subtype') for p in m.findall('part')]})
 rel=ET.Element(f'{{{REL}}}Relationships')
 for i,path in enumerate(objectfiles):ET.SubElement(rel,f'{{{REL}}}Relationship',Id='rel'+str(i+1),Type='http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel',Target='/'+path)
 out=D/'plates'/f'Bandeja_{plate:02}_editavel.3mf'
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as w:
  for n,b in basebytes.items():
   if n=='Metadata/project_settings.config':b=json.dumps(settings,indent=2).encode()
   w.writestr(n,b)
  w.writestr('3D/3dmodel.model',ET.tostring(model,encoding='utf-8',xml_declaration=True));w.writestr('3D/_rels/3dmodel.model.rels', ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="'+REL+'">'+''.join('<Relationship Target="/'+path+'" Id="rel-'+str(i+1)+'" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>' for i,path in enumerate(objectfiles))+'</Relationships>').encode());w.writestr('Metadata/model_settings.config',ET.tostring(meta,encoding='utf-8',xml_declaration=True))
  for n,b in objectfiles.items():w.writestr(n,b)
 allreports[plate]=reports;print('built',out, reports,flush=True)
(D/'qa/layout_initial.json').write_text(json.dumps(allreports,indent=2)+'\n')
