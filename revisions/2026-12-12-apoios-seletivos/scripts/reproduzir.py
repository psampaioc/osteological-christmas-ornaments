"""Recria o projeto experimental editável a partir da bandeja ativa de 11/12.

Uso: .venv/bin/python revisions/2026-12-12-apoios-seletivos/scripts/reproduzir.py \
     BANDEJA_ORIGINAL.3mf SAIDA.3mf
Os modificadores não são imprimíveis. Fatie e inspecione; não é aprovação física.
"""
import json
import sys
import uuid
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import trimesh

source, destination = map(Path, sys.argv[1:])
qa = Path(__file__).resolve().parents[1] / 'qa' / 'pontos_marcados.json'
selected = json.loads(qa.read_text())['points']
C = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
P = 'http://schemas.microsoft.com/3dmanufacturing/production/2015/06'
B = 'http://schemas.bambulab.com/package/2021'
REL = 'http://schemas.openxmlformats.org/package/2006/relationships'
boxes = [([-9,2,20],[6,6,8]), ([9,2,20],[6,6,8]), ([0,-11.5,20],[13,2.8,8])]
first = [[-4.966,-9.338,1.415],[11.622,1.18,-32.938],[-5.56,19.118,22.079],
         [5.723,19.884,20.791],[-1.746,-18.525,21.46],[-.793,-27.002,.209]]
modifiers = [('support_blocker', c, r) for c,r in boxes]
modifiers += [('support_enforcer', c, [2.5]*3) for c in first]
modifiers += [('support_enforcer', p['center'], [3.5]*3) for p in selected]

with zipfile.ZipFile(source) as z:
    entries = {n:z.read(n) for n in z.namelist()}
meta = ET.fromstring(entries['Metadata/model_settings.config'])
root = ET.fromstring(entries['3D/3dmodel.model'])
rel = ET.fromstring(entries['3D/_rels/3dmodel.model.rels'])
obj = meta.find('object')
parts = obj.findall('part')
if len(parts) != 1 or parts[0].get('subtype') != 'normal_part':
    raise ValueError('Esperado um único objeto imprimível sem modificadores no projeto de origem')
props = {m.get('key'):m.get('value') for m in parts[0].findall('metadata')}
offset = np.array([float(props.get('source_offset_'+k,0)) for k in ('x','y','z')])
resource = next(o for o in root.findall(f'.//{{{C}}}resources/{{{C}}}object') if o.get('id') == obj.get('id'))
components = resource.find(f'{{{C}}}components')
transform = np.array(list(map(float,components.find(f'{{{C}}}component').get('transform').split())))
config = json.loads(entries['Metadata/project_settings.config'])
config.update({'support_type':'tree(manual)', 'support_style':'default', 'support_threshold_angle':'20',
               'support_on_build_plate_only':'0','tree_support_branch_distance':'7','tree_support_tip_diameter':'0.6'})
extras = []
for i,(kind,center,radii) in enumerate(modifiers):
    mesh = trimesh.creation.box(extents=np.array(radii)*2) if kind == 'support_blocker' else trimesh.creation.icosphere(subdivisions=3,radius=1.)
    if kind == 'support_enforcer':
        mesh.apply_scale(radii)
    mesh.apply_translation(center)
    mesh.vertices = (mesh.vertices-offset)@transform[:9].reshape(3,3)+transform[9:]
    ident = str(2001+i)
    path = f'3D/Objects/modificador_{i:02}.model'
    model = ET.Element(f'{{{C}}}model', {'unit':'millimeter'})
    resources = ET.SubElement(model,f'{{{C}}}resources')
    ob = ET.SubElement(resources,f'{{{C}}}object',{'id':ident,'type':'model'})
    m = ET.SubElement(ob,f'{{{C}}}mesh')
    vs = ET.SubElement(m,f'{{{C}}}vertices')
    ts = ET.SubElement(m,f'{{{C}}}triangles')
    for v in mesh.vertices:
        ET.SubElement(vs,f'{{{C}}}vertex',dict(zip(('x','y','z'),(f'{x:.9g}' for x in v))))
    for face in mesh.faces:
        ET.SubElement(ts,f'{{{C}}}triangle',dict(zip(('v1','v2','v3'),(str(x) for x in face))))
    ET.SubElement(components,f'{{{C}}}component',{f'{{{P}}}path':'/'+path,'objectid':ident,f'{{{P}}}UUID':str(uuid.uuid4()),'transform':'1 0 0 0 1 0 0 0 1 0 0 0'})
    part = ET.SubElement(obj,'part',{'id':ident,'subtype':kind})
    ET.SubElement(part,'metadata',{'key':'name','value':f'{kind} experimental {i}'})
    ET.SubElement(part,'metadata',{'key':'matrix','value':'1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1'})
    ET.SubElement(part,'mesh_stat',{'face_count':str(len(mesh.faces)),'edges_fixed':'0','degenerate_facets':'0','facets_removed':'0','facets_reversed':'0','backwards_edges':'0'})
    ET.SubElement(rel,f'{{{REL}}}Relationship',{'Target':'/'+path,'Id':f'rel-exp-{i}','Type':'http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel'})
    extras.append((path,model))
ET.register_namespace('',C)
ET.register_namespace('p',P)
ET.register_namespace('BambuStudio',B)
entries['3D/3dmodel.model'] = ET.tostring(root,encoding='utf-8',xml_declaration=True)
entries['Metadata/model_settings.config'] = ET.tostring(meta,encoding='utf-8',xml_declaration=True)
entries['Metadata/project_settings.config'] = json.dumps(config,indent=2).encode()
ET.register_namespace('',REL)
entries['3D/_rels/3dmodel.model.rels'] = ET.tostring(rel,encoding='utf-8',xml_declaration=True)
with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for name,data in entries.items():
        if name.startswith('Metadata/plate_') and (name.endswith('.gcode') or name.endswith('.gcode.md5')):
            continue
        z.writestr(name,data)
    ET.register_namespace('',C)
    for name,model in extras:
        z.writestr(name,ET.tostring(model,encoding='utf-8',xml_declaration=True))
print('Projeto experimental criado:', destination)
