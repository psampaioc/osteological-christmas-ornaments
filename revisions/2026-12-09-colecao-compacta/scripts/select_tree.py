"""Select localized tree supports for compact five-ornament candidate; reslice afterward."""
import json,sys,zipfile
src,dst=sys.argv[1:]
with zipfile.ZipFile(src) as z, zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as out:
 for info in z.infolist():
  n=info.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  b=z.read(n)
  if n=='Metadata/project_settings.config':
   j=json.loads(b);j['support_type']='tree(auto)';j['tree_support_tip_diameter']='0.6';b=json.dumps(j,indent=2).encode()
  out.writestr(info,b)
