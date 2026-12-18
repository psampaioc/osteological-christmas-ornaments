import json,re,zipfile,xml.etree.ElementTree as ET,sys
from pathlib import Path
import numpy as np,trimesh,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
F=Path(sys.argv[1]);meshfile=Path(sys.argv[2]);name=sys.argv[3];dest=Path(sys.argv[4]);ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};pat=re.compile(r'([XYE])(-?\d*\.?\d+)')
with zipfile.ZipFile(F) as z:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));ob=next(o for o in meta.findall('object') if any(m.get('key')=='name' and m.get('value')==name for m in o.findall('metadata')));part={m.attrib.get('key'):m.attrib.get('value') for m in ob.find('part').findall('metadata')};off=np.array([float(part.get('source_offset_'+k,0)) for k in ('x','y','z')]);root=ET.fromstring(z.read('3D/3dmodel.model'));resource=next(o for o in root.findall('.//m:resources/m:object',ns) if o.get('id')==ob.get('id'));ca=np.array(list(map(float,resource.find('.//m:component',ns).get('transform').split())));ba=np.array(list(map(float,next(i for i in root.findall('.//m:build/m:item',ns) if i.get('objectid')==ob.get('id')).get('transform').split())));si=ET.fromstring(z.read('Metadata/slice_info.config'));oid=next(o.get('identify_id') for o in si.find('plate').findall('object') if o.get('name')==name);ic=np.linalg.inv(ca[:9].reshape(3,3));ib=np.linalg.inv(ba[:9].reshape(3,3));feature='';current='';x=y=None;zheight=0.;points=[];seen=0
 for line in z.open('Metadata/plate_1.gcode'):
  s=line.decode(errors='replace')
  if s.startswith('; Z_HEIGHT:'):zheight=float(s.split(':',1)[1]);continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if s.startswith('; OBJECT_ID:'):current=s.split(':',1)[1].strip();continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in pat.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if current==oid and feature.startswith('Support') and d.get('E',0)>0 and nx is not None and ny is not None:
   seen+=1
   if seen%5==0:points.append([nx,ny,zheight])
  x,y=nx,ny
pts=np.array(points);p=((pts-ba[9:])@ib-ca[9:])@ic+off
m=trimesh.load(meshfile,force='mesh');m=m.simplify_quadric_decimation(face_count=30000);tri=m.vertices[m.faces];norm=m.face_normals;fig,axs=plt.subplots(1,3,figsize=(15,5));
for ax,(a,b,depth) in zip(axs,[(0,1,2),(0,2,1),(1,2,0)]):
 order=np.argsort(tri[:,:,depth].mean(axis=1));light=.55+.4*np.clip(abs(norm[:,depth]),0,1);cols=light[:,None]*np.array([[.9,.9,.88]]);ax.add_collection(PolyCollection(tri[order][:,:,[a,b]],facecolors=cols[order],edgecolors='none'));ax.scatter(p[:,a],p[:,b],s=.7,c='#e66b25',alpha=.3,rasterized=True);ax.autoscale();ax.set_aspect('equal');ax.set_title(f'Coordenadas anatomicas {a},{b}');ax.grid(alpha=.1)
fig.suptitle(name+' — trajetos de suporte do objeto em projeção',fontsize=14);fig.text(.5,.015,'Projeção em raio-X: não mostra profundidade nem comprova material no olho ou boca; avaliar cortes e interface.',ha='center',fontsize=9);fig.tight_layout(rect=(0,.06,1,.95));fig.savefig(dest,dpi=130,bbox_inches='tight');print(name,'support moves',seen,'sampled',len(pts), 'saved',dest)
