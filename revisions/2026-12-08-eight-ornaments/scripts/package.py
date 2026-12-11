import hashlib,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-08-eight-ornaments';OUT=R/'deliverables';plates=sorted((D/'plates').glob('*.3mf'));stls=sorted((D/'ornaments').glob('*.stl'));assert len(plates)==5 and len(stls)==8
common=[(D/'PRINT_README.md','LEIA-ME.md'),(D/'README.md','RELATORIO.md'),(R/'ATTRIBUTION.md','ATTRIBUTION.md'),(R/'SOURCES.md','SOURCES.md'),(D/'renders/catalogo_frontal.png','catalogo.png')]
def make(name,ps,ss):
 f=OUT/name
 with zipfile.ZipFile(f,'w',allowZip64=True) as z:
  for p,n in common:z.write(p,n,compress_type=zipfile.ZIP_DEFLATED)
  for p in ps:z.write(p,'Bandejas_3MF/'+p.name,compress_type=zipfile.ZIP_STORED)
  for p in ss:z.write(p,'STLs/'+p.name,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 with zipfile.ZipFile(f) as z:assert z.testzip() is None
 print(name,f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
make('EIGHT_COMPLETE_TRIAL.zip',plates,stls)
make('EIGHT_PLATES_01_03_TRIAL.zip',plates[:3],[])
make('EIGHT_PLATES_04_05_TRIAL.zip',plates[3:],[])
make('EIGHT_STLS_TRIAL.zip',[],stls)
