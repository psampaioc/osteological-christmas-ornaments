import os
import sys,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np,trimesh
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from refine_eyelet_v41 import bone_from_v4
R=Path(__file__).resolve().parents[3];P=Path(os.environ.get('ORNAMENT_TRIAL_DIR','/tmp/ornament120'));j=json.loads((R/'revisions/2026-12-05-v41-micro-eyelet/qa/infant_cranium_13_months.json').read_text());a=bone_from_v4(j);a.apply_scale(1.2);b=trimesh.load_mesh(P/'infant_scaled120_minimal_core_clear_trial.stl');fig,axs=plt.subplots(1,2,figsize=(11,6),sharex=True,sharey=True)
for ax,m,title in zip(axs,[a,b],['120% source anatomy','120% + six internal braces']):
 sec=m.section(plane_origin=[0,0,-2.4],plane_normal=[0,0,1]);
 for l in sec.discrete:ax.plot(l[:,0],l[:,1],color='#5c5e65',linewidth=.65)
 ax.set_title(title);ax.set_aspect('equal');ax.set_xlabel('x (mm)');ax.set_ylabel('y (mm)');ax.grid(alpha=.15)
fig.suptitle('Infant cranium: cross section through brace hub (z = −2.4 mm)');fig.text(.5,.015,'Geometric illustration only; this does not verify how unsupported internal struts will print.',ha='center');fig.tight_layout(rect=(0,.03,1,.95));fig.savefig(P/'internal_braces_minimal_cross_section.png',dpi=150)
