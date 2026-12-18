"""Package the selected candidate slices; no generated experimental STL is included."""
import zipfile,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];D=R/'revisions/2026-12-09-printability-diagnostic';S=R/'revisions/2026-12-09-minimal-recovery';out=R/'deliverables';out.mkdir(exist_ok=True)
plates=[D/'plates/01_Infantil_Paredes_Finas_Teste.3mf',S/'plates/02_Femur_Clavicula.3mf',S/'plates/03_C2_T6_Esfenoide.3mf',S/'plates/04_Bacia.3mf',D/'plates/05_Adulto_Paredes_Finas_Teste.3mf']
for n,ps in [('PAREDES_FINAS_01_Infantil.zip',plates[:1]),('PAREDES_FINAS_Cinco_Bandejas.zip',plates)]:
 p=out/n
 with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
  for f in ps:z.write(f,'plates/'+f.name)
  for f in (D/'README.md',R/'ATTRIBUTION.md',R/'SOURCES.md'):z.write(f,f.name)
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  assert len([n for n in z.namelist() if n.endswith('.3mf')])==len(ps)
 print(n,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
 assert p.stat().st_size<100*1024*1024
