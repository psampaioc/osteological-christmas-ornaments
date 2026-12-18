"""Change slicer settings only; preserve geometry, orientation, support modifiers."""
import sys,json,zipfile
src,dst=sys.argv[1:]
with zipfile.ZipFile(src) as z, zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as w:
 for info in z.infolist():
  n=info.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  b=z.read(n)
  if n=='Metadata/project_settings.config':
   j=json.loads(b);j['wall_generator']='arachne';b=json.dumps(j,indent=2).encode()
  w.writestr(info,b)
