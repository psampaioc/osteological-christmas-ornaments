"""Rotate selected 3MF object instances in world X/Y about their centers and place them on bed.
Mesh and component transforms unchanged. CLI usage: input output name=roll,pitch ...
"""
import math,re,sys,zipfile,xml.etree.ElementTree as ET
import numpy as np
src,dst,*spec=sys.argv[1:];rotations={s.rsplit('=',1)[0]:[float(x) for x in s.rsplit('=',1)[1].split(',')] for s in spec};core='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';prod='http://schemas.microsoft.com/3dmanufacturing/production/2015/06';bambu='http://schemas.bambulab.com/package/2021';ns={'m':core};vpat=re.compile(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"')
with zipfile.ZipFile(src) as z,zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as out:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));root=ET.fromstring(z.read('3D/3dmodel.model'));objs={o.get('id'):o for o in root.findall('.//m:resources/m:object',ns)};build={i.get('objectid'):i for i in root.findall('.//m:build/m:item',ns)};done=set()
 for o in meta.findall('object'):
  name=next(m.get('value') for m in o.findall('metadata') if m.get('key')=='name').removesuffix('.stl')
  if name not in rotations:continue
  component=objs[o.get('id')].find('.//m:component',ns);path=next(v for k,v in component.attrib.items() if k.endswith('}path')).lstrip('/');part=component.get('objectid');raw=z.read(path);pattern=rb'<object id="'+part.encode()+rb'"[^>]*>\s*(<mesh>.*?</mesh>)';match=re.search(pattern,raw,re.S);assert match;verts=np.array(vpat.findall(match.group(1)),dtype=float);ca=np.array(list(map(float,component.get('transform').split())));item=build[o.get('id')];ba=np.array(list(map(float,item.get('transform').split())));world=(verts@ca[:9].reshape(3,3)+ca[9:])@ba[:9].reshape(3,3)+ba[9:];center=(world.min(0)+world.max(0))/2;ax,ay=(rotations[name]+[0.,0.])[:2];cx,sx=math.cos(math.radians(ax)),math.sin(math.radians(ax));cy,sy=math.cos(math.radians(ay)),math.sin(math.radians(ay));rot=np.array([[1.,0,0],[0,cx,sx],[0,-sx,cx]])@np.array([[cy,0,-sy],[0,1.,0],[sy,0,cy]]);shifted=(world-center)@rot+center;new_b=ba[:9].reshape(3,3)@rot;new_t=(ba[9:]-center)@rot+center;new_t[2]-=shifted[:,2].min();v=np.r_[new_b.ravel(),new_t];item.set('transform',' '.join(f'{x:.12g}' for x in v));done.add(name);print(name,'rotation',rotations[name],'bounds',((shifted.min(0)-[0,0,shifted[:,2].min()]).tolist(),(shifted.max(0)-[0,0,shifted[:,2].min()]).tolist()))
 assert done==set(rotations),(done,rotations)
 ET.register_namespace('',core);ET.register_namespace('p',prod);ET.register_namespace('BambuStudio',bambu)
 for info in z.infolist():
  n=info.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  b=ET.tostring(root,encoding='utf-8',xml_declaration=True) if n=='3D/3dmodel.model' else z.read(n);out.writestr(info,b)
