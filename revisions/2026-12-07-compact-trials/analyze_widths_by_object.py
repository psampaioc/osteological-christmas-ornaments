import json,re,sys,collections,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
project=Path(sys.argv[1]);out=Path(sys.argv[2]);pat=re.compile(r'(?:^|\s)E(-?\d*\.?\d+)');report={}
with zipfile.ZipFile(project) as z:
 r=ET.fromstring(z.read('Metadata/slice_info.config'))
 for plate in r.findall('plate'):
  pid=int(next(x.attrib['value'] for x in plate.findall('metadata') if x.attrib.get('key')=='index'));g=f'Metadata/plate_{pid}.gcode'
  if g not in z.namelist():continue
  names={o.attrib['identify_id']:o.attrib['name'] for o in plate.findall('object')};feature='';obj=None;width=None;layer=False;stats=collections.defaultdict(lambda:{'segments':0,'nominal_width_min_mm':None,'lt_04_segments':0,'lt_04_filament_mm':0.})
  for line in z.open(g):
   line=line.decode('utf-8','replace')
   if line.startswith('; layer num/total_layer_count:'):layer=True;continue
   if line.startswith('; FEATURE:'):feature=line.split(':',1)[1].strip();continue
   if line.startswith('; OBJECT_ID:'):obj=line.split(':',1)[1].strip();continue
   if line.startswith('; LINE_WIDTH:'):
    try:width=float(line.split(':',1)[1].split()[0])
    except:width=None
    continue
   if layer and width is not None and line.startswith(('G1 ','G2 ','G3 ')):
    m=pat.search(line.split(';',1)[0])
    if m and float(m.group(1))>0 and ('X' in line or 'Y' in line):
     e=float(m.group(1));s=stats[(names.get(obj,'unlabelled'),feature)];s['segments']+=1;s['nominal_width_min_mm']=min(s['nominal_width_min_mm'] if s['nominal_width_min_mm'] is not None else width,width)
     if width<.3999:s['lt_04_segments']+=1;s['lt_04_filament_mm']+=e
  report[str(pid)]=[{'name':k[0],'feature':k[1],**v} for k,v in stats.items()]
  print('plate',pid,[(k[0].removesuffix('_ornament.stl'),k[1],round(v['nominal_width_min_mm'],3),v['lt_04_segments']) for k,v in stats.items() if k[1] in ('Outer wall','Inner wall','Overhang wall') and v['lt_04_segments']],flush=True)
out.write_text(json.dumps({'method':'slicer nominal line-width comments by current object and feature; <0.3999 mm flagged; not a physical wall-thickness measurement','plates':report},indent=2))
