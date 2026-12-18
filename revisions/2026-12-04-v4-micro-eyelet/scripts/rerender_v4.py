#!/usr/bin/env python3
"""Regenerate v4 perspective and free-thread equilibrium views from exports."""
import csv,json
import numpy as np
import mesh_common as mc
R=mc.ROOT
for row in csv.DictReader((R/'collection.csv').open()):
 p=R/'qa'/'v4_pieces'/f"{row['name']}.json";r=json.loads(p.read_text());m=mc.load_mesh(R/r['export']['path']);h=m.copy();h.apply_transform(np.array(r['suspension']['equilibrium_transform_4x4']))
 for kind in ('perspective','hanging'):mc.render_mesh(h if kind=='hanging' else m,r,R/'renders'/'v4'/f"{r['name']}_{kind}.png",kind)
 print(r['name'],flush=True)
