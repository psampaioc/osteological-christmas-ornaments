"""Rotate existing plate object only around vertical Z at its original center."""
import sys,zipfile,xml.etree.ElementTree as ET,math,numpy as np
src,dst,ang=sys.argv[1:];ang=math.radians(float(ang));c,s=math.cos(ang),math.sin(ang);rot=np.array([[c,s,0],[-s,c,0],[0,0,1.]])
with zipfile.ZipFile(src) as z, zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as out:
 for i in z.infolist():
  b=z.read(i.filename)
  if i.filename=='3D/3dmodel.model':
   root=ET.fromstring(b);ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};item=root.find('.//m:build/m:item',ns);a=np.array(list(map(float,item.attrib['transform'].split())));a[:9]=(a[:9].reshape(3,3)@rot).ravel();item.set('transform',' '.join(f'{v:.9g}' for v in a));ET.register_namespace('','http://schemas.microsoft.com/3dmanufacturing/core/2015/02');ET.register_namespace('p','http://schemas.microsoft.com/3dmanufacturing/production/2015/06');ET.register_namespace('BambuStudio','http://schemas.bambulab.com/package/2021');b=ET.tostring(root,encoding='utf-8',xml_declaration=True)
  out.writestr(i,b)
