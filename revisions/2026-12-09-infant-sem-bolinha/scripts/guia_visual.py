"""Illustrative diagram of key Bambu Studio support fields; not a screenshot."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Rectangle
from pathlib import Path
D=Path(__file__).resolve().parents[1];fig,ax=plt.subplots(figsize=(12,9),facecolor='#f4f6f7');ax.set_xlim(0,12);ax.set_ylim(0,9);ax.axis('off')
ax.text(.35,8.62,'Como configurar os suportes',fontsize=20,weight='bold',color='#162d33')
ax.text(.35,8.28,'Esquema ilustrativo da bandeja 2 · nomes em inglês como no seu Bambu Studio',fontsize=10,color='#52676b')
ax.add_patch(FancyBboxPatch((.35,1.8),6.65,6.1,boxstyle='round,pad=.12,rounding_size=.13',facecolor='#303434',edgecolor='#252d2d'))
ax.text(.62,7.53,'Process    Global     Objects     Advanced ✓',color='#f5f7f5',fontsize=11)
ax.text(.62,7.13,'Quality     Strength     Speed     Support     Others',color='#d9e3e1',fontsize=10);ax.plot([3.52,4.27],[7.04,7.04],color='#30d590',lw=3)
rows=[('Enable support','✓   ATIVADO'),('Type','normal(auto)   ▾'),('Style','Default   ▾'),('Threshold angle','30°'),('On build plate only','✓   ATIVADO'),('Support critical regions only','□   desativado'),('Remove small overhangs','✓   ativado')]
for i,(k,v) in enumerate(rows):
 y=6.56-i*.48;ax.text(.72,y,k,color='#eff3f2',fontsize=10,va='center');ax.add_patch(FancyBboxPatch((4.25,y-.19),2.32,.37,boxstyle='round,pad=.025',facecolor='#414747',edgecolor='#697a77',linewidth=.65));ax.text(4.38,y,v,color='#6be1ab' if '✓' in v else '#ffffff',fontsize=10,va='center')
ax.text(.72,2.88,'Role para baixo em Advanced:',color='#c2d5cf',fontsize=10,weight='bold')
for j,(k,v) in enumerate([('Top Z distance','0.24 mm'),('Bottom Z distance','0.24 mm'),('Object / Support XY distance','0.45 mm')]):
 y=2.52-j*.29;ax.text(.72,y,k,color='#eff3f2',fontsize=9);ax.text(4.35,y,v,color='#ffffff',fontsize=9)
ax.add_patch(FancyBboxPatch((7.35,4.95),4.15,2.8,boxstyle='round,pad=.16',facecolor='#ffffff',edgecolor='#c4d2ce'))
ax.text(7.58,7.38,'O que muda por bandeja',fontsize=12,weight='bold',color='#19383c')
ax.text(7.58,6.99,'01 · Infantil',fontsize=11,weight='bold',color='#164f43');ax.text(7.58,6.70,'normal(auto)  ·  ângulo 20°',fontsize=10,color='#263c3a')
ax.text(7.58,6.28,'02 · Bacia + crânio adulto',fontsize=11,weight='bold',color='#164f43');ax.text(7.58,5.99,'normal(auto)  ·  ângulo 30°',fontsize=10,color='#263c3a')
ax.text(7.58,5.56,'03 · Cinco ossos',fontsize=11,weight='bold',color='#164f43');ax.text(7.58,5.27,'tree(auto)  ·  ângulo 30°',fontsize=10,color='#263c3a')
ax.add_patch(FancyBboxPatch((7.35,1.95),4.15,2.55,boxstyle='round,pad=.16',facecolor='#ffffff',edgecolor='#c4d2ce'))
ax.text(7.58,4.15,'Antes de imprimir',fontsize=12,weight='bold',color='#19383c')
ax.text(7.58,3.75,'1. Bico 0,4 mm · camada 0,12 mm',fontsize=10,color='#263c3a');ax.text(7.58,3.35,'2. Clique em Slice plate',fontsize=10,color='#263c3a');ax.text(7.58,2.95,'3. Preview: confira os apoios',fontsize=10,color='#263c3a');ax.text(7.58,2.55,'4. Verifique avisos e 1ª camada',fontsize=10,color='#263c3a')
ax.text(.36,1.12,'Após fatiar, veja Support e Support interface no esquema “Line Type”.',fontsize=11,weight='bold',color='#203e40')
ax.text(.36,.75,'Envie a prévia antes de imprimir. A disposição de controles pode mudar entre versões.',fontsize=10,color='#52676b')
fig.savefig(D/'renders/guia_suportes_bambu.png',dpi=180,bbox_inches='tight',facecolor=fig.get_facecolor())
