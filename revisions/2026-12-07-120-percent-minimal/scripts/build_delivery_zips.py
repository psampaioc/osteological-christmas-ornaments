import os
import zipfile,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];rev=R/'revisions/2026-12-07-120-percent-minimal';D=R/'deliverables';D.mkdir(exist_ok=True)
plates=sorted((rev/'plate_trials').glob('*.3mf'));stls=sorted((rev/'ornaments').glob('*.stl'));assert len(plates)==5 and len(stls)==20
common=[(rev/'PRINT_README.md','LEIA-ME.md'),(rev/'README.md','RELATORIO.md'),(R/'ATTRIBUTION.md','ATTRIBUTION.md'),(rev/'renders/catalogue_120_front_trial.png','catalogue.png'),(rev/'renders/internal_braces_minimal_cross_section.png','infant_cross_section.png')]
def make(name,ps,ss):
 out=D/name
 with zipfile.ZipFile(out,'w',allowZip64=True) as z:
  for f,n in common:z.write(f,n,compress_type=zipfile.ZIP_DEFLATED)
  for f in ps:z.write(f,'Bandejas_3MF/'+f.name,compress_type=zipfile.ZIP_STORED)
  for f in ss:z.write(f,'STLs/'+f.name,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 with zipfile.ZipFile(out) as z:assert z.testzip() is None
 print(name,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest(),flush=True)
make('120_PERCENT_5_PLATES_COMPLETE_TRIAL.zip',plates,stls)
make('120_PERCENT_PLATES_01_02_TRIAL.zip',plates[:2],[])
make('120_PERCENT_PLATES_03_04_05_TRIAL.zip',plates[2:],[])
make('120_PERCENT_20_INDIVIDUAL_STLS_TRIAL.zip',[],stls)
