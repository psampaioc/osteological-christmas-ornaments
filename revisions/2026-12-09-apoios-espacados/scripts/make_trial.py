"""Make an editable trial 3MF from the user-saved project; slice and review it.

Usage: python make_trial.py INPUT OUTPUT {infantil,bacia_adulto,ossos}
Input projects must be the three user uploads identified in README.md.
"""
import json
import sys
import zipfile

src, dst, variant = sys.argv[1:]
assert variant in {'infantil', 'bacia_adulto', 'ossos'}
speeds = {'outer_wall_speed':['30'], 'inner_wall_speed':['60'],
          'sparse_infill_speed':['80'], 'internal_solid_infill_speed':['80'],
          'gap_infill_speed':['60'], 'top_surface_speed':['40'],
          'initial_layer_speed':['20'], 'initial_layer_infill_speed':['40'],
          'support_speed':['60'], 'support_interface_speed':['40']}
common = {'enable_support':'1', 'detect_thin_wall':'1',
          'support_top_z_distance':'0.24', 'support_bottom_z_distance':'0.24',
          'support_object_xy_distance':'0.45'}
changes = {
 'infantil': {'support_type':'normal(auto)', 'support_on_build_plate_only':'0',
              'support_threshold_angle':'10', 'support_base_pattern_spacing':'3.2',
              'support_interface_spacing':'0.7'},
 'bacia_adulto': {'support_type':'normal(auto)', 'support_on_build_plate_only':'1',
                  'support_threshold_angle':'30', 'support_base_pattern_spacing':'3.2',
                  'support_interface_spacing':'0.7'},
 'ossos': {'support_type':'tree(auto)', 'support_on_build_plate_only':'1',
           'support_threshold_angle':'30', 'tree_support_branch_distance':'7',
           'tree_support_tip_diameter':'0.6', 'brim_type':'outer_only', 'brim_width':'5'}
}
with zipfile.ZipFile(src) as z, zipfile.ZipFile(dst, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=5) as w:
    for info in z.infolist():
        name = info.filename
        if name.startswith('Metadata/plate_') and (name.endswith('.gcode') or name.endswith('.gcode.md5')):
            continue
        data = z.read(name)
        if name == 'Metadata/project_settings.config':
            config = json.loads(data)
            config.update(common)
            config.update(speeds)
            config.update(changes[variant])
            data = json.dumps(config, indent=2).encode()
        w.writestr(info, data)
print('created', dst, 'variant', variant)
