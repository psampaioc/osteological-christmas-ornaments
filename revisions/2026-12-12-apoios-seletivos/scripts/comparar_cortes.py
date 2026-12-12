"""Compare sampled Bambu toolpaths at identical face depths; diagnostic, not support safety proof."""
import re,zipfile,xml.etree.ElementTree as ET,math,sys
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Ellipse
pat=re.compile(r'([XYEIJ])(-?\d*\.?\d+)');chosen=[13.,17.,21.];allgroups=[]
for src in map(Path,sys.argv[1:3]):
 with zipfile.ZipFile(src) as z:
  meta=ET.fromstring(z.read('Metadata/model_settings.config'));p={x.get('key'):x.get('value') for x in meta.find('object/part').findall('metadata')};off=np.array([float(p.get('source_offset_'+k,0)) for k in ('x','y','z')]);root=ET.fromstring(z.read('3D/3dmodel.model'));ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};ca=np.array(list(map(float,root.find('.//m:component',ns).get('transform').split())));ba=np.array(list(map(float,root.find('.//m:build/m:item',ns).get('transform').split())));ic=np.linalg.inv(ca[:9].reshape(3,3));ib=np.linalg.inv(ba[:9].reshape(3,3));feature='';x=y=None;zv=0;groups=[{'support':[],'model':[],'z':None} for _ in chosen]
  for raw in z.open('Metadata/plate_1.gcode'):
   s=raw.decode(errors='replace')
   if s.startswith('; Z_HEIGHT:'):zv=float(s.split(':',1)[1]);continue
   if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
   if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
   d={k:float(v) for k,v in pat.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
   if d.get('E',0)>0 and x is not None and y is not None and nx is not None and ny is not None and ('X'in d or 'Y'in d):
    zz=(((np.array([x,y,zv])-ba[9:])@ib-ca[9:])@ic+off)[2];idx=int(np.argmin(np.abs(np.array(chosen)-zz)))
    if abs(chosen[idx]-zz)<.059:
     typ='support' if feature.startswith('Support') else 'model' if feature not in ('Brim','Skirt','Custom') else None
     if typ:
      arc=s.startswith(('G2 ','G3 ')) and ('I'in d or 'J'in d)
      if arc:
       cx=x+d.get('I',0);cy=y+d.get('J',0);r=math.hypot(x-cx,y-cy);a=math.atan2(y-cy,x-cx);b=math.atan2(ny-cy,nx-cx);delta=(b-a)%(2*math.pi) if s.startswith('G3 ') else -((a-b)%(2*math.pi));delta=delta if abs(delta)>1e-8 else 2*math.pi;t=np.linspace(0,1,max(2,math.ceil(r*abs(delta)/.25)+1));xx=cx+r*np.cos(a+t*delta);yy=cy+r*np.sin(a+t*delta)
      else:xx=np.array([x,nx]);yy=np.array([y,ny])
      pp=np.column_stack((xx,yy,np.full(len(xx),zv)));ps=((pp-ba[9:])@ib-ca[9:])@ic+off;groups[idx][typ].append(ps[:,:2]);groups[idx]['z']=round(float(zz),2)
   x,y=nx,ny
  allgroups.append(groups)
fig,axs=plt.subplots(2,3,figsize=(14,9),sharex=True,sharey=True)
for row in range(2):
 for col in range(3):
  ax=axs[row,col];g=allgroups[row][col]
  for typ,color,width in [('support','#ef821a',.6),('model','#303c49',.8)]:ax.add_collection(LineCollection(g[typ],colors=color,linewidths=width,alpha=.9))
  for cx in [-9,9]:ax.add_patch(Ellipse((cx,2),12,12,fill=False,edgecolor='#5d86af',linewidth=.8,linestyle='--'))
  ax.add_patch(Ellipse((0,-11.5),26,5.6,fill=False,edgecolor='#ac6d9e',linewidth=.8,linestyle='--'));ax.set_xlim(-26,26);ax.set_ylim(-25,20);ax.set_aspect('equal');ax.set_title(('Atual' if row==0 else 'Experimento')+f' — profundidade anatômica {g["z"]} mm');ax.set_xlabel('Largura (mm)');ax.set_ylabel('Altura anatômica (mm)');ax.grid(alpha=.1)
fig.suptitle('Trajetos do Bambu Studio: cinza = peça; laranja = suporte',fontsize=15);fig.text(.5,.015,'Elipses tracejadas são regiões de interesse aproximadas, não limites anatômicos. Não demonstra segurança ou removibilidade.',ha='center',fontsize=9);fig.tight_layout(rect=(0,.05,1,.95));fig.savefig(sys.argv[3],dpi=150,bbox_inches='tight');print(sys.argv[3])
