import sys,trimesh,numpy as np,json
m=trimesh.load_mesh(sys.argv[1]);bands=[(1.5,4.2,5.9),(2,3.85,6.2),(2.5,3.65,5.5),(3,3.45,5.05),(3.5,3.35,4.8),(4,3.2,4.5),(4.5,3.05,4.45),(5,2.85,4.25),(5.5,2.5,4.15),(6,2.3,3.85),(6.5,2.3,3.75),(7,2.6,3.7)];samples=[]
for z,lo,hi in bands:
 for y in np.linspace(lo+.12,hi-.12,12):samples.append([round(y,4),z])
a=np.array(samples);o=np.column_stack([np.full(len(a),-45.),a]);d=np.tile([1.,0,0],(len(a),1));loc,idx,_=m.ray.intersects_location(o,d,multiple_hits=True);rows=[]
for i,(y,z) in enumerate(a):
 xs=np.sort(loc[idx==i,0]);xs=xs[(xs>-23)&(xs<-17)];xs=xs[np.r_[True,np.diff(xs)>1e-4]] if len(xs) else xs
 if len(xs)==2:rows.append({'y':float(y),'z':float(z),'thickness':float(xs[1]-xs[0]),'xmid':float((xs[1]+xs[0])/2)})
print('samples',len(a),'valid',len(rows),'min',min(r['thickness'] for r in rows),'below .42',sum(r['thickness']<.42 for r in rows),'below .8',sum(r['thickness']<.8 for r in rows));print('thinnest',sorted(rows,key=lambda a:a['thickness'])[:12]);open(sys.argv[2],'w').write(json.dumps({'method':'Probe approx x-axis intervals in 144 selected y,z locations, exclude no-hit or multiple intervals; not minimum wall thickness across entire surface.','sample_count':len(a),'valid':len(rows),'rows':rows},indent=2))
