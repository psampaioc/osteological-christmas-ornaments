"""Plot sampled temporary-support toolpath locations in original skull coordinates.
This projection is diagnostic only: a projected overlap does not prove a point is
inside an anatomical socket, and no depth ordering is implied in the plot.
"""
import json,re,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,trimesh,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-09-removable-supports';F=D/'plates/01_Cranio_Infantil.3mf';ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};pat=re.compile(r'([XYE])(-?\d*\.?\d+)')
with zipfile.ZipFile(F) as z:
 meta=ET.fromstring(z.read('Metadata/model_settings.config'));o=meta.find('object');part={m.attrib.get('key'):m.attrib.get('value') for m in o.find('part').findall('metadata')};off=np.array([float(part.get('source_offset_'+k,0)) for k in ('x','y','z')]);root=ET.fromstring(z.read('3D/3dmodel.model'));obj=root.find('.//m:resources/m:object',ns);ca=np.array(list(map(float,obj.find('.//m:component',ns).attrib['transform'].split())));ba=np.array(list(map(float,root.find('.//m:build/m:item',ns).attrib['transform'].split())));ic=np.linalg.inv(ca[:9].reshape(3,3));ib=np.linalg.inv(ba[:9].reshape(3,3));feature='';x=y=None;zheight=0.;points=[];seen=0
 for line in z.open('Metadata/plate_1.gcode'):
  s=line.decode(errors='replace')
  if s.startswith('; Z_HEIGHT:'):zheight=float(s.split(':',1)[1]);continue
  if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
  if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  d={k:float(v) for k,v in pat.findall(s.split(';',1)[0])};nx=d.get('X',x);ny=d.get('Y',y)
  if feature.startswith('Support') and d.get('E',0)>0 and nx is not None and ny is not None:
   seen+=1
   if seen%5==0:points.append([nx,ny,zheight])
  x,y=nx,ny
pts=np.array(points);p=((pts-ba[9:])@ib-ca[9:])@ic+off
m=trimesh.load_mesh(R/'revisions/2026-12-09-minimal-recovery/ornaments/infant_cranium_13_months.stl');m=m.simplify_quadric_decimation(face_count=30000);tri=m.vertices[m.faces];norm=m.face_normals;light=.55+.45*np.clip(abs(norm[:,2]),0,1);cols=np.clip(np.array([.88,.88,.86])[None,:]*light[:,None]+.05,0,1);order=np.argsort(tri[:,:,2].mean(axis=1));fig,axs=plt.subplots(1,2,figsize=(12,6));
for ax,cut,title in zip(axs,[np.ones(len(p),dtype=bool),p[:,2]>10],['Apoios amostrados: todas as profundidades','Apoios amostrados perto/à frente da face (Z > 10 mm)']):
 ax.add_collection(PolyCollection(tri[order][:,:,[0,1]],facecolors=cols[order],edgecolors='none'));ax.scatter(p[cut,0],p[cut,1],s=.7,c='#e66b25',alpha=.38,rasterized=True);ax.set_xlim(-26,26);ax.set_ylim(-37,37);ax.set_aspect('equal');ax.set_title(title,fontsize=10);ax.set_xlabel('largura, mm');ax.set_ylabel('altura, mm')
fig.suptitle('Trajetos de suporte sobrepostos à anatomia · amostragem',fontsize=14);fig.text(.5,.015,'Projeção em raio-X: não mostra profundidade nem comprova material dentro dos olhos. Conferir Preview por camada.',ha='center',fontsize=9);fig.tight_layout(rect=(0,.06,1,.95));fig.savefig(D/'renders/infant_suportes_face_bloqueios.png',dpi=155,bbox_inches='tight');print('support moves',seen,'sampled',len(pts),'near_or_ahead_of_face',int((p[:,2]>10).sum()),'support bounds source',p.min(0).tolist(),p.max(0).tolist())

np.savez_compressed(D/'qa/infant_support_samples_eyes_blocked.npz',xyz=p)
# Two anatomic side-sections through eye regions; points within a ±1 mm slab.
mfull=trimesh.load_mesh(R/'revisions/2026-12-09-minimal-recovery/ornaments/infant_cranium_13_months.stl');fig,axs=plt.subplots(1,2,figsize=(11,6))
for ax,xx in zip(axs,(-9.,9.)):
 section=mfull.section(plane_origin=[xx,0,0],plane_normal=[1,0,0])
 if section is not None:
  for line in section.discrete:ax.plot(line[:,2],line[:,1],lw=.7,c='#444444')
 select=abs(p[:,0]-xx)<1;ax.scatter(p[select,2],p[select,1],s=1,c='#e66b25',alpha=.38,rasterized=True);ax.set_xlim(-38,32);ax.set_ylim(-36,37);ax.set_aspect('equal');ax.set_title(f'Corte em largura x = {xx:g} mm; amostra ±1 mm');ax.set_xlabel('profundidade mm');ax.set_ylabel('altura mm');ax.grid(alpha=.12)
fig.suptitle('Cortes aproximados através das órbitas e trajetos de suporte',fontsize=13);fig.text(.5,.015,'Contornos em plano; pontos de apoio numa faixa de 2 mm. Não garante remoção física.',ha='center',fontsize=9);fig.tight_layout(rect=(0,.06,1,.95));fig.savefig(D/'renders/infant_suportes_cortes_bloqueios.png',dpi=155,bbox_inches='tight')
