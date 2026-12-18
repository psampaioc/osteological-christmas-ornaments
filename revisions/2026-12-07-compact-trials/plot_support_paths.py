import re,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from mpl_toolkits.mplot3d import Axes3D
from collections import defaultdict
from pathlib import Path
D=defaultdict(list);first=defaultdict(list);f='';layer=-1;z=x=y=None;count=0
pattern=re.compile(r'([XYE])(-?\d*\.?\d+)')
with open(sys.argv[1]) as file:
 for line in file:
  if line.startswith('; Z_HEIGHT:'): z=float(line.split(':',1)[1]);continue
  if line.startswith('; layer num/total_layer_count:'):layer=int(line.split(':',1)[1].split('/')[0]);continue
  if line.startswith('; FEATURE:'):f=line.split(':',1)[1].strip();continue
  if layer<1 or not line.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in pattern.findall(line.split(';',1)[0])}; nx=d.get('X',x);ny=d.get('Y',y)
  if nx is not None and ny is not None and d.get('E',0)>0 and ('X' in d or 'Y' in d):
   kind='Support' if 'Support' in f else 'Model and brim'
   if layer==1 and x is not None and y is not None:first[kind].append(((x,y),(nx,ny)))
   count+=1
   if count%30==0:D[kind].append((nx,ny,z))
  x,y=nx,ny
colors={'Support':'#e17a1e','Model and brim':'#3971a0'}
fig=plt.figure(figsize=(13,6),facecolor='white');a=fig.add_subplot(121); b=fig.add_subplot(122,projection='3d')
from matplotlib.collections import LineCollection
for kind,lines in first.items(): a.add_collection(LineCollection(lines,colors=colors[kind],linewidths=.55,label=kind))
a.autoscale();a.set_aspect('equal');a.set_xlabel('X (mm)');a.set_ylabel('Y (mm)');a.set_title('First-layer extrusion paths (top view)');a.grid(alpha=.2)
for kind,pts in D.items():
 if pts:
  xx,yy,zz=zip(*pts);b.scatter(xx,yy,zz,s=.11,alpha=.35,c=colors[kind],rasterized=True)
b.set_xlabel('X (mm)');b.set_ylabel('Y (mm)');b.set_zlabel('Height (mm)');b.set_title('Sampled extrusion points (3D)');b.set_box_aspect((1,1,.65));b.view_init(elev=25,azim=-55)
fig.legend(handles=[Line2D([0],[0],color=colors[k],lw=3,label=k) for k in ('Support','Model and brim')],loc='lower center',bbox_to_anchor=(0.5, 0.045),ncol=2)
fig.suptitle(sys.argv[3] if len(sys.argv)>3 else 'Slicer toolpaths',fontweight='bold');fig.text(.5,.01,'Simplified sampled visualization; use Bambu Studio Preview for exact paths.',ha='center',fontsize=9);fig.tight_layout(rect=(0,.13,1,.95));fig.savefig(sys.argv[2],dpi=150)
print('first-layer segments', {k:len(v) for k,v in first.items()},'sampled points',{k:len(v) for k,v in D.items()})
