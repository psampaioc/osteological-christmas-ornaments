#!/usr/bin/env python3
"""Render updated v4.1 exports without rerunning geometry optimization."""
import csv,json
import numpy as np
import mesh_common as mc
R=mc.ROOT
for row in csv.DictReader((R/'collection.csv').open()):
 r=json.loads((R/'qa'/'v41_pieces'/f"{row['name']}.json").read_text());m=mc.load_mesh(R/r['export']['path']);h=m.copy();h.apply_transform(np.array(r['suspension']['equilibrium_transform_4x4']))
 for kind in ('front','side','perspective','hanging'):mc.render_mesh(h if kind=='hanging' else m,r,R/'renders'/'v41'/f"{r['name']}_{kind}.png",kind)
 print(r['name'],flush=True)
