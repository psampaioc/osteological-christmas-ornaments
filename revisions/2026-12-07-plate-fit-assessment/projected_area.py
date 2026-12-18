import trimesh,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[2]/'assets/ornaments'; files=sorted(root.glob('*.stl'));scale=5.;total=0
for p in files:
 m=trimesh.load_mesh(p,process=False)
 if p.name=='adult_cranium_ornament.stl':
  R=np.array([[-0.169501028,-0.0480052919,0.984360144],[-0.0480052919,0.998029495,0.0404056901],[-0.984360144,-0.0404056901,-0.171471534]])
  m.vertices=m.vertices @ R.T
 xy=m.vertices[:,:2];mi=xy.min(axis=0);xy=(xy-mi)*scale+2;mx=np.ceil(xy.max(axis=0)+3).astype(int);im=Image.new('1',(int(mx[0]),int(mx[1])),0);draw=ImageDraw.Draw(im)
 triangles=xy[m.faces]
 for tri in triangles:draw.polygon([(round(v[0]),round(v[1])) for v in tri],fill=1)
 area=np.count_nonzero(np.array(im))/scale**2;total+=area;print(p.stem,round(area,1),flush=True)
print('sum_projection_mm2',round(total,1),'bed_area_mm2',180*180,flush=True)
