#!/usr/bin/env python3
"""One skull from user-uploaded reference: 1.2 uniform scale; no mesh edits.
Delete stale slice and the coupon. Reference settings and skull pose retained.
"""
from pathlib import Path
import zipfile,re,hashlib,json
R=Path(__file__).resolve().parents[3]
src=R/'revisions/2026-12-05-infant-first-print/Infant_Cranium_and_Eyelet_A1_Mini.3mf'
out=R/'revisions/2026-12-09-referencia-120/plates/Cranio_Referencia_120_porcento.3mf'
expected='c414ab8d784cb490cba659e95d88abeec99f3a7a2500ddf68a90c51c3d32f4a0'
assert hashlib.sha256(src.read_bytes()).hexdigest()==expected
with zipfile.ZipFile(src) as z, zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as w:
 for info in z.infolist():
  n=info.filename
  if n in {'3D/Objects/object_2.model','Metadata/plate_1.gcode','Metadata/plate_1.gcode.md5','Metadata/plate_1.json','Metadata/slice_info.config','Metadata/filament_sequence.json'}: continue
  b=z.read(n)
  if n=='3D/3dmodel.model':
   t=b.decode(); t,nsub=re.subn(r'  <object id="4".*?</object>\s*','',t,flags=re.S);assert nsub==1
   t,nsub=re.subn(r'  <item objectid="4"[^>]*/>\s*','',t);assert nsub==1
   old='-0.299186637 -0.954194611 0 0.954194611 -0.299186637 0 0 0 1 95.3489393 101.748786 26.8312835'
   new='-0.3590239644 -1.1450335332 0 1.1450335332 -0.3590239644 0 0 0 1.2 90 90 32.1975402'
   assert t.count(old)==1;t=t.replace(old,new);b=t.encode()
  elif n=='Metadata/model_settings.config':
   t=b.decode();t,nsub=re.subn(r'  <object id="4">.*?</object>\s*','',t,flags=re.S);assert nsub==1
   t,nsub=re.subn(r'    <model_instance>\s*<metadata key="object_id" value="4"/>.*?</model_instance>\s*','',t,flags=re.S);assert nsub==1
   t=re.sub(r'    <metadata key="gcode_file"[^>]*/>\s*','',t);b=t.encode()
  elif n=='3D/_rels/3dmodel.model.rels':
   t=b.decode();t=re.sub(r'<Relationship\b[^>]*object_2\.model[^>]*/>','',t);b=t.encode()
  w.writestr(info,b)
print(out,hashlib.sha256(out.read_bytes()).hexdigest())
