import sys,json,zipfile
src,out=sys.argv[1:]
with zipfile.ZipFile(src) as z,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as w:
 for info in z.infolist():
  b=z.read(info.filename)
  if info.filename=='Metadata/project_settings.config':
   a=json.loads(b);a['curr_bed_type']='Textured PEI Plate';b=json.dumps(a,indent=2).encode()
  w.writestr(info.filename,b)
