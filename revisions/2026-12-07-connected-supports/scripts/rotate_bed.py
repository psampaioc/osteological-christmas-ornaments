import sys,json,zipfile,xml.etree.ElementTree as ET
import numpy as np
src,out,platenum,*targets=sys.argv[1:];platenum=int(platenum);bounds=json.load(open('/workspace/scratch/scaled-trials/plate_120_bounds.json'));CORE='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';PROD='http://schemas.microsoft.com/3dmanufacturing/production/2015/06';BBL='http://schemas.bambulab.com/package/2021'
with zipfile.ZipFile(src) as z,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as w:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));ids={}
 for o in meta.findall('object'):
  name=next(m.attrib.get('value') for m in o.findall('metadata') if m.attrib.get('key')=='name').removesuffix('_scaled120_trial.stl')
  if name in targets:ids[o.attrib['id']]=next(a for a in bounds if a['plate']==platenum and a['name']==name)
 model=ET.fromstring(z.read('3D/3dmodel.model'))
 for it in model.findall(f'.//{{{CORE}}}build/{{{CORE}}}item'):
  if it.attrib['objectid'] not in ids:continue
  q=ids[it.attrib['objectid']];center=(np.array(q['min'])+np.array(q['max']))/2;v=np.array(list(map(float,it.attrib['transform'].split())));v[[0,1,3,4]]*=-1;v[9:11]=2*center-v[9:11];it.attrib['transform']=' '.join(f'{x:.10f}' for x in v);print('rotated',q['name'],'around',center.tolist())
 for info in z.infolist():
  if info.filename=='3D/3dmodel.model':ET.register_namespace('',CORE);ET.register_namespace('p',PROD);ET.register_namespace('BambuStudio',BBL);b=ET.tostring(model,encoding='utf-8',xml_declaration=True)
  else:b=z.read(info.filename)
  w.writestr(info.filename,b)
