"""Write editable variants for the same mesh; fatiar separately in Bambu Studio."""
import json,sys,zipfile
src,dst,variant=sys.argv[1:];changes={'angle10':{'support_threshold_angle':'10'},'critical':{'support_critical_regions_only':'1'}};assert variant in changes
with zipfile.ZipFile(src) as z,zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as out:
 for i in z.infolist():
  n=i.filename
  if n.startswith('Metadata/plate_') and (n.endswith('.gcode') or n.endswith('.gcode.md5')):continue
  b=z.read(n)
  if n=='Metadata/project_settings.config':c=json.loads(b);c.update(changes[variant]);b=json.dumps(c,indent=2).encode()
  out.writestr(i,b)
