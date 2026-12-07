#!/usr/bin/env python3
"""Rebuild three UNSLICED candidates from saved placements and prior meshes.

Example: .venv/bin/python revisions/2026-12-07-compact-trials/build_compact_candidates.py --output /tmp/compact-candidates
Open candidates in Bambu Studio, verify the nozzle/plate/material, slice and inspect.
No physical printability or universal 0.4 mm structural-thickness claim is made.
"""
import argparse
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile
import numpy as np

REV = Path(__file__).resolve().parent
ROOT = REV.parents[1]
BASE = ROOT / 'revisions/2026-12-06-extra-support-trays/Remaining_Ornaments_Extra_Support_A1Mini.3mf'
CORE = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
PROD = 'http://schemas.microsoft.com/3dmanufacturing/production/2015/06'
BBL = 'http://schemas.bambulab.com/package/2021'
REL = 'http://schemas.openxmlformats.org/package/2006/relationships'
parser = argparse.ArgumentParser()
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
placements = json.loads((REV / 'final_placements.json').read_text())
with zipfile.ZipFile(BASE) as z:
    for plate_num in (1, 2, 3):
        wanted = {p['name']: p for p in placements if p['plate'] == plate_num}
        meta = ET.fromstring(z.read('Metadata/model_settings.config'))
        plates = meta.findall('plate')
        instances = {}
        for plate in plates:
            for i in plate.findall('model_instance'):
                oid = next(m.attrib['value'] for m in i.findall('metadata') if m.attrib.get('key') == 'object_id')
                instances[oid] = i
                plate.remove(i)
        target = plates[0]
        for plate in plates[1:]:
            meta.remove(plate)
        for m in target.findall('metadata'):
            if m.attrib.get('key') == 'plater_id':
                m.attrib['value'] = '1'
        items = {}
        for obj in meta.findall('object'):
            name = next(m.attrib['value'] for m in obj.findall('metadata') if m.attrib.get('key') == 'name').removesuffix('.stl')
            if name not in wanted:
                meta.remove(obj)
                continue
            part = {m.attrib.get('key'): m.attrib.get('value') for m in obj.find('part').findall('metadata')}
            items[obj.attrib['id']] = {'name': name, 'offset': np.array([float(part['source_offset_' + k]) for k in ('x', 'y', 'z')])}
            target.append(instances[obj.attrib['id']])
            if name in ('adult_cranium_ornament', 'tibia_ornament'):
                ET.SubElement(obj, 'metadata', {'key': 'support_threshold_angle', 'value': '30'})
            if name == 'adult_cranium_ornament':
                ET.SubElement(obj, 'metadata', {'key': 'support_remove_small_overhang', 'value': '1'})
        if set(x['name'] for x in items.values()) != set(wanted):
            raise ValueError('project and placement names differ')
        model = ET.fromstring(z.read('3D/3dmodel.model'))
        resources = model.find(f'{{{CORE}}}resources')
        build = model.find(f'{{{CORE}}}build')
        paths = set()
        for obj in list(resources):
            if obj.tag != f'{{{CORE}}}object':
                continue
            if obj.attrib['id'] not in items:
                resources.remove(obj)
                continue
            for c in obj.findall(f'.//{{{CORE}}}component'):
                paths.add(next(v for k, v in c.attrib.items() if k.endswith('}path')).lstrip('/'))
        for item in list(build):
            if item.tag != f'{{{CORE}}}item':
                continue
            if item.attrib['objectid'] not in items:
                build.remove(item)
                continue
            obj = items[item.attrib['objectid']]
            p = wanted[obj['name']]
            t = math.radians(p['deg'])
            rot = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]])
            offset = np.array([p['x'] - p['minx'], p['y'] - p['miny']]) + rot @ obj['offset'][:2]
            old = list(map(float, item.attrib['transform'].split()))
            values = [rot[0, 0], rot[1, 0], 0, rot[0, 1], rot[1, 1], 0, 0, 0, 1, offset[0], offset[1], old[11]]
            item.attrib['transform'] = ' '.join(f'{v:.10f}' for v in values)
        relations = ET.fromstring(z.read('3D/_rels/3dmodel.model.rels'))
        for rel in list(relations):
            if rel.attrib.get('Target', '').lstrip('/') not in paths:
                relations.remove(rel)
        cfg = json.loads(z.read('Metadata/project_settings.config'))
        cfg.update({'wall_generator': 'arachne', 'min_bead_width': '100%', 'min_feature_size': '25%'})
        seq = json.loads(z.read('Metadata/filament_sequence.json'))
        seq = {'plate_1': seq['plate_1']}
        out = args.output / f'Compact_Plate_{plate_num}_UNSLICED.3mf'
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as w:
            for info in z.infolist():
                name = info.filename
                if name.startswith('3D/Objects/') and name not in paths:
                    continue
                if name.startswith('Metadata/plate_') or name == 'Metadata/_rels/model_settings.config.rels':
                    continue
                b = z.read(name)
                if name == '3D/3dmodel.model':
                    ET.register_namespace('', CORE); ET.register_namespace('p', PROD); ET.register_namespace('BambuStudio', BBL)
                    b = ET.tostring(model, encoding='utf-8', xml_declaration=True)
                elif name == '3D/_rels/3dmodel.model.rels':
                    ET.register_namespace('', REL)
                    b = ET.tostring(relations, encoding='utf-8', xml_declaration=True)
                elif name == 'Metadata/model_settings.config':
                    b = ET.tostring(meta, encoding='utf-8', xml_declaration=True)
                elif name == 'Metadata/project_settings.config':
                    b = json.dumps(cfg, indent=2).encode()
                elif name == 'Metadata/filament_sequence.json':
                    b = json.dumps(seq).encode()
                elif name == 'Metadata/slice_info.config':
                    b = b'<?xml version="1.0" encoding="UTF-8"?><config><header><header_item key="X-BBL-Client-Type" value="slicer"/><header_item key="X-BBL-Client-Version" value="02.09.02.62"/></header></config>'
                w.writestr(name, b)
        print(f'{out}: {len(items)} objects')
