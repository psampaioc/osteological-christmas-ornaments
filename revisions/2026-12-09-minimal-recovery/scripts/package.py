"""Package the exact validated projects; small test zip and full set for convenience."""
from pathlib import Path
import zipfile, hashlib, json
R=Path(__file__).resolve().parents[3]; D=R/'revisions/2026-12-09-minimal-recovery'; out=R/'deliverables'; out.mkdir(exist_ok=True)
plates=sorted((D/'plates').glob('*.3mf')); assert len(plates)==5
for name,selected in [('RECUPERACAO_01_Cranio_Infantil.zip',plates[:1]),('RECUPERACAO_5_Bandejas.zip',plates)]:
 path=out/name
 with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as z:
  for p in selected:z.write(p,'bandejas/'+p.name)
  for p in [D/'README.md',R/'ATTRIBUTION.md',R/'SOURCES.md']:z.write(p,p.name)
 with zipfile.ZipFile(path) as z:assert z.testzip() is None
 print(name,path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest())
 assert path.stat().st_size<100*1024*1024
