import json,sys,zipfile,xml.etree.ElementTree as ET,re
from pathlib import Path
import numpy as np
src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
CORE='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';PROD='http://schemas.microsoft.com/3dmanufacturing/production/2015/06';BBL='http://schemas.bambulab.com/package/2021';ET.register_namespace('',CORE);ET.register_namespace('p',PROD);ET.register_namespace('BambuStudio',BBL);ns={'m':CORE};pat=re.compile(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"')
with zipfile.ZipFile(src) as z:
 entries={n:z.read(n) for n in z.namelist()};model=ET.fromstring(entries['3D/3dmodel.model']);meta=ET.fromstring(entries['Metadata/model_settings.config']);ob=next(o for o in meta.findall('object') if any(m.get('key')=='name' and m.get('value')=='pelvis_complete.stl' for m in o.findall('metadata')));oid=ob.get('id');resource=next(o for o in model.findall('.//m:resources/m:object',ns) if o.get('id')==oid);comp=resource.find('.//m:component',ns);ca=np.array(list(map(float,comp.get('transform').split())));verts=np.array(pat.findall(entries[comp.get(f'{{{PROD}}}path').lstrip('/')]),dtype=float);item=next(b for b in model.findall('.//m:build/m:item',ns) if b.get('objectid')==oid);ba=np.array(list(map(float,item.get('transform').split())));world=(verts@ca[:9].reshape(3,3)+ca[9:])@ba[:9].reshape(3,3)+ba[9:];lo=world.min(0);hi=world.max(0);center=(lo+hi)/2;tip=np.array([.33,-21.059,-18.99]);tipworld=(tip@ca[:9].reshape(3,3)+ca[9:])@ba[:9].reshape(3,3)+ba[9:];report={'baseline':{'min':lo.tolist(),'max':hi.tolist(),'tip_estimate':tipworld.tolist()}}
 for label,signs in [('flip_x',[1,-1,-1]),('flip_y',[-1,1,-1])]:
  R=np.diag(signs);new=ba.copy();new[:9]=(ba[:9].reshape(3,3)@R).ravel();new[9:]=(ba[9:]-center)@R+center;w=(verts@ca[:9].reshape(3,3)+ca[9:])@new[:9].reshape(3,3)+new[9:];shift=np.array([lo[0]-w[:,0].min(),lo[1]-w[:,1].min(),-w[:,2].min()]);new[9:]+=shift;w+=shift;tp=(tip@ca[:9].reshape(3,3)+ca[9:])@new[:9].reshape(3,3)+new[9:];item.set('transform',' '.join(f'{v:.12g}' for v in new));dest=out/(label+'.3mf')
  with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as wzip:
   for name,data in entries.items():
    if name.startswith('Metadata/plate_') and (name.endswith('.gcode') or name.endswith('.gcode.md5')):continue
    if name=='3D/3dmodel.model':data=ET.tostring(model,encoding='utf-8',xml_declaration=True)
    wzip.writestr(name,data)
  report[label]={'min':w.min(0).tolist(),'max':w.max(0).tolist(),'tip_estimate':tp.tolist(),'transform':new.tolist()}
(out/'orientacoes.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
