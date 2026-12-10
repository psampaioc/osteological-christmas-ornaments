import json,zipfile,xml.etree.ElementTree as ET,re,collections,sys
from pathlib import Path
paths=sys.argv[1:]; out={}; pat=re.compile(r'([XYZEF])(-?(?:\d+(?:\.\d*)?|\.\d+))')
for path in paths:
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None
  config=json.loads(z.read('Metadata/project_settings.config'));meta=ET.fromstring(z.read('Metadata/model_settings.config'))
  objects={ob.get('id'):next((x.get('value') for x in ob.findall('metadata') if x.get('key')=='name'),None) for ob in meta.findall('object')}
  ids={}
  for item in meta.findall('.//plate/model_instance'):
   m={x.get('key'):x.get('value') for x in item.findall('metadata')};ids[m.get('identify_id')]=objects.get(m.get('object_id'))
  overrides={}
  for ob in meta.findall('object'):
   overrides[objects[ob.get('id')]]={x.get('key'):x.get('value') for x in ob.findall('metadata') if x.get('key') and x.get('key') not in ('name','extruder')}
  counts=collections.defaultdict(collections.Counter);feature='';obj='?';feed=None;mode='unknown';layer=0
  for raw in z.open('Metadata/plate_1.gcode'):
   s=raw.decode(errors='replace').strip()
   if s.startswith('; OBJECT_ID:'):obj=ids.get(s.split(':',1)[1].strip(),s);continue
   if s.startswith('; FEATURE:'):feature=s.split(':',1)[1].strip();continue
   if s.startswith('; Z_HEIGHT:'):layer+=1;continue
   if s=='M83':mode='relative'
   if not s.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
   d={k:float(v) for k,v in pat.findall(s.split(';',1)[0])}
   if 'F' in d:feed=d['F']/60
   if feed is not None and d.get('E',0)>0 and ('X' in d or 'Y' in d) and feature in ('Outer wall','Inner wall','Overhang wall','Support','Support interface'):
    counts[obj+' | '+feature][round(feed,2)]+=1
  keys=['printer_model','printer_settings_id','nozzle_diameter','filament_type','curr_bed_type','layer_height','initial_layer_print_height','wall_generator','detect_thin_wall','enable_support','support_type','support_on_build_plate_only','support_threshold_angle','support_base_pattern_spacing','support_interface_spacing','support_top_z_distance','support_bottom_z_distance','support_object_xy_distance','outer_wall_speed','inner_wall_speed','overhang_1_4_speed','overhang_2_4_speed','overhang_3_4_speed','overhang_4_4_speed','initial_layer_speed','support_speed','support_interface_speed','slow_down_for_layer_cooling','brim_type','brim_width']
  values={k:config.get(k) for k in keys}; summary={}
  for key,c in counts.items():
   n=sum(c.values());a=sorted(c.items());cum=0;median=None
   for v,k in a:
    cum+=k
    if cum>=n/2:median=v;break
   summary[key]={'segments':n,'min_mm_s':a[0][0],'median_mm_s':median,'max_mm_s':a[-1][0]}
  out[Path(path).name]={'settings':values,'objects':objects,'nonname_object_metadata':overrides,'gcode_extrusion_mode':mode,'speed_segments':summary,'limitations':'Feed rate commanded for sampled extrusion segments, not actual reached speed; firmware acceleration, runtime speed factor, arc travel and temperatures alter actual motion; not all parts independently characterized; no physical validation.'}
Path('settings_gcode_audit.json').write_text(json.dumps(out,indent=2));
for n,r in out.items():
 print('\n',n,'settings',r['settings']);
 for k,v in r['speed_segments'].items():print(k,v)
