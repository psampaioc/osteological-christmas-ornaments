"""Sparse support/model toolpath scatter, two projections. Not exact 3D preview."""
import collections,re,sys,zipfile
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(sys.argv[1]);out=Path(sys.argv[2]);reg=re.compile(r'([XYE])(-?\d*\.?\d+)');feature='';x=y=None;zheight=0.;seen=collections.Counter();points=collections.defaultdict(list)
with zipfile.ZipFile(p) as z:
 for line in z.open('Metadata/plate_1.gcode'):
  s=line.decode(errors='replace')
  if s.startswith('; Z_HEIGHT:'):zheight=float(s.split(':',1)[1]);continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in reg.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if d.get('E',0)>0 and nx is not None and ny is not None and ('X' in d or 'Y' in d):
   typ='Suporte' if feature.startswith('Support') else 'Modelo e outros';seen[typ]+=1
   if seen[typ]%16==0:points[typ].append((nx,ny,zheight))
  x,y=nx,ny
fig,ax=plt.subplots(1,2,figsize=(11,5));colors={'Modelo e outros':'#6d7178','Suporte':'#df7b26'}
for typ in ('Modelo e outros','Suporte'):
 pts=points[typ]
 if pts:
  xx,yy,zz=zip(*pts);ax[0].scatter(xx,yy,s=.20,c=colors[typ],alpha=.3,rasterized=True,label=typ);ax[1].scatter(xx,zz,s=.20,c=colors[typ],alpha=.3,rasterized=True,label=typ)
ax[0].set(xlabel='X (mm)',ylabel='Y (mm)',title='Vista superior');ax[0].set_aspect('equal');ax[1].set(xlabel='X (mm)',ylabel='Z (mm)',title='Vista lateral projetada');ax[1].set_aspect('equal')
fig.legend(loc='lower center',ncol=2,markerscale=8);fig.suptitle(p.name+' · amostra de trajetórias do G-code');fig.text(.5,.015,'Projeções atravessam objetos e omitem grande parte dos trajetos. Use Preview por camada para avaliar.',ha='center',fontsize=8);fig.tight_layout(rect=(0,.08,1,.95));fig.savefig(out,dpi=150,bbox_inches='tight');print(p,dict(seen),flush=True)
