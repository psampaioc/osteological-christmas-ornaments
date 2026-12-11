"""Compare nominal slicer path features, not physical removability/strength."""
import collections,json,re,zipfile,sys
from pathlib import Path
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-09-tree-support-audit';P=R/'revisions/2026-12-09-removable-supports/plates';T=Path('/workspace/scratch/tree-support-audit');rx=re.compile(r'(?:^|\s)E(-?\d*\.?\d+)')
def scan(p):
 sums=collections.Counter();counts=collections.Counter();feat='';mode=None
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  for raw in z.open('Metadata/plate_1.gcode'):
   s=raw.decode(errors='replace')
   if s.startswith('; FEATURE:'):feat=s.split(':',1)[1].strip();counts[feat]+=1;continue
   if s.startswith('M83'):mode='relative'
   if s.startswith('M82'):mode='absolute'
   if s.startswith(('G1 ','G2 ','G3 ')):
    m=rx.search(s.split(';',1)[0])
    if m and float(m.group(1))>0:
     assert mode=='relative';sums[feat]+=float(m.group(1))
 return {'support_filament_mm':sums['Support'],'interface_filament_mm':sums['Support interface'],'all_support_features_mm':sum(v for k,v in sums.items() if k.startswith('Support')),'feature_counts':dict(counts)}
res={}
for n in ('02','03','04'):
 a=next(P.glob(n+'_*.3mf'));b=T/n/'sanitized.3mf';tree=scan(a);norm=scan(b);res[n]={'tree':tree,'normal':norm};print(n,'tree',round(tree['all_support_features_mm']),round(tree['interface_filament_mm']),'normal',round(norm['all_support_features_mm']),round(norm['interface_filament_mm']),flush=True)
(D/'qa/path_comparison.json').write_text(json.dumps({'method':'Sum relative E for support and interface features. Extruded amounts do not directly determine bonding, removability or sufficiency of support.','plates':res},indent=2))
