"""Pictures of a model. blender -b <file> --python shots.py -- <out> <width> <samples> <sky turn deg> <strength> name=camera[:step] ..."""
import bpy, sys, math, os, time; sys.path.insert(0, r'D:\AI Models'); from status import say
a = sys.argv[sys.argv.index('--') + 1:]; out, wd, sm, turn, st = a[0], int(a[1]), int(a[2]), float(a[3]), float(a[4]); sc = bpy.context.scene; os.makedirs(out, exist_ok=True)
sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; sc.cycles.device = 'GPU'; sc.cycles.samples = sm; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPTIX'; sc.cycles.max_bounces = 7; sc.cycles.transparent_max_bounces = 12; sc.cycles.sample_clamp_indirect = 6
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; nt = sc.world.node_tree; nt.nodes['turn'].inputs['Rotation'].default_value[2] = math.radians(turn); next(n for n in nt.nodes if n.type == 'BACKGROUND').inputs[1].default_value = st; sc.view_settings.exposure = float(next((x[4:] for x in a[5:] if x.startswith('exp=')), .3)); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
for x in a[5:]:
    if x.startswith('sky='): next(n for n in nt.nodes if n.type == 'TEX_ENVIRONMENT').image = bpy.data.images.load(r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Blender Models\assets\polyhaven\hdri' + '\\' + x[4:])
if 'night=1' in a:
    for n, e in (('street_lamp', 40), ('room_warm', 1.6)): next(q for q in bpy.data.materials[n].node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = e
    for m in bpy.data.materials:
        if m.name.startswith('sign_') or m.name.startswith(('cc_red', 'l_white', 'l_yellow', 'kn_')): b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); i = b.inputs['Base Color'].links; i and nt and m.node_tree.links.new(i[0].from_socket, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .9
STEP = {'1': ('volumes', 'ground', 'neighbours'), '2': ('volumes', 'ground', 'neighbours', 'glass front', 'blue walls'), '3': ('volumes', 'ground', 'neighbours', 'glass front', 'blue walls', 'sign tower', 'penthouse', 'entrance')}
for q in [x for x in a[5:] if not x.startswith(('sky', 'exp', 'night'))]:
    n, c = q.split('='); c, _, k = c.partition(':'); t = time.time(); c = bpy.data.objects[c]; sc.camera = c; w, h = c['wh']; sc.render.resolution_x = wd; sc.render.resolution_y = int(wd * h / w); sc.render.resolution_percentage = 100
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = bool(k) and o.name not in STEP[k]
    sc.render.filepath = f'{out}/{n}.jpg'; bpy.ops.render.render(write_still=True); say('Blender', 'working', 'picture ' + n, .7, sc.render.filepath); print('PIC', n, round(time.time() - t), 's', flush=True)
