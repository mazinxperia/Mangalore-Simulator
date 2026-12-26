"""The light and camera of the photo pictures (runs in the open Blender, see live.py): sky photo without its sun, one real sun lamp at the same place, air that gets thicker with distance and warmer towards the sun, camera like a real one, render that can be watched."""
import bpy, math, os, json, time, numpy as np
from mathutils import Vector
HDR = ROOT + '/assets/polyhaven/hdri/'; SUNS = ROOT + '/mapdata/photo_suns.json'; OUTP = os.path.dirname(ROOT) + '/Pictures/Photos 4K/'
SC = bpy.data.scenes.get('PHOTOS') or bpy.data.scenes.get('1 SUNSET') or bpy.context.window_manager.windows[0].scene; SC.name = 'PHOTOS'
def sunpos(img, cut):
    """direction of the sun in a sky photo and its power above the cut (measured once)"""
    J = json.load(open(SUNS)) if os.path.exists(SUNS) else {}; k = f'{img.name}@{cut:g}'
    if k not in J:
        w, h = img.size; a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(h, w, 4)[h // 2 - 8:, :, :3]; l = a.max(2); y, x = np.unravel_index(l.argmax(), l.shape); q = np.where(l > (max(cut, l.max() * .25) if l.max() > cut else l.max() * .8)); dx = (q[1] - x + w // 2) % w - w // 2; near = (abs(dx) < w // 60) & (abs(q[0] - y) < h // 30); W_ = l[q][near]; x = x + (dx[near] * W_).sum() / W_.sum(); y = (q[0][near] * W_).sum() / W_.sum() - 8
        q = np.where(l > cut); om = (2 * math.pi / w) * (math.pi / h) * np.cos(np.clip((q[0] - 8 + .5) / h * math.pi, 0, 1.57)); c = a[q]; E = ((c - np.minimum(c, cut)) * om[:, None]).sum(0) if len(c) else np.zeros(3); b = np.cos((np.arange(a.shape[0]) - 8 + .5).clip(0) / h * math.pi); m = (np.minimum(a, cut) * b[:, None, None]).mean((0, 1)); J[k] = [float((x + .5) / w), float((y + .5) / h * 180), float(l.max()), [float(v) for v in E], [float(v) for v in m]]; json.dump(J, open(SUNS, 'w'))
    return J[k]
def nodes(t):
    L = t.links
    def n(typ, ins=None, out=0, **k):
        d = t.nodes.new(typ); [setattr(d, a, b) for a, b in k.items()]
        for a, b in (ins or {}).items():
            if hasattr(b, 'is_output'): L.new(b, d.inputs[a])
            else: d.inputs[a].default_value = b
        return d.outputs[out]
    return n, L
def sky(file, az, strength=1., cut=30., sat=1., gain=(1, 1, 1), sun=None, suncol=None, angle=.53, lift=0., diffuse=1., el=None):
    """az = compass direction of the sun (0 north, 90 east); sun = strength of the lamp (None = what was cut out of the photo); el = height of the lamp (None = as in the photo); lift tilts the photo up or down (degrees)"""
    SC.view_layers[0].material_override = None; w = bpy.data.worlds.get('PHOTO SKY') or bpy.data.worlds.new('PHOTO SKY'); w.use_nodes = True; t = w.node_tree; t.nodes.clear(); n, L = nodes(t); im = bpy.data.images.load(HDR + file, check_existing=True); u, e0, pk, E, mean = sunpos(im, cut); a = math.radians(az); rot = (.5 - u) * 2 * math.pi - math.atan2(math.cos(a), math.sin(a))
    d = n('ShaderNodeTexCoord'); v = n('ShaderNodeMapping', {'Vector': d, 'Rotation': (0, 0, rot), 'Location': (0, 0, -math.sin(math.radians(lift)))}); c = n('ShaderNodeTexEnvironment', {'Vector': v}, image=im); c = n('ShaderNodeVectorMath', {0: c, 1: (cut,) * 3}, operation='MINIMUM'); c = n('ShaderNodeHueSaturation', {'Color': c, 'Saturation': sat}); c = n('ShaderNodeVectorMath', {0: c, 1: gain}, operation='MULTIPLY')
    lp = t.nodes.new('ShaderNodeLightPath'); st = n('ShaderNodeMapRange', {0: lp.outputs['Is Diffuse Ray'], 3: strength, 4: strength * diffuse}); bg = n('ShaderNodeBackground', {'Color': c, 'Strength': st}); o = t.nodes.new('ShaderNodeOutputWorld'); L.new(bg, o.inputs[0]); SC.world = w
    el = e0 + lift if el is None else el; e = math.radians(el); D = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))); l = bpy.data.objects.get('PHOTO SUN') or bpy.data.objects.new('PHOTO SUN', bpy.data.lights.new('PHOTO SUN', 'SUN'))
    if l.name not in SC.collection.objects: SC.collection.objects.link(l)
    for q in SC.objects:
        if q.type == 'LIGHT' and q.data.type == 'SUN' and q != l: q.hide_render = q.hide_viewport = True
    P = [x * strength for x in E]; p = max(P) if sun is None else sun; l.data.energy = max(p, 0.); l.data.color = suncol or (tuple(x / max(max(P), 1e-6) for x in P) if max(P) > 0 else (1, .6, .3)); l.data.angle = math.radians(angle); l.rotation_euler = D.to_track_quat('Z', 'Y').to_euler(); l.hide_render = p <= 0; SC['sun_dir'] = list(D); print('sky', file, 'photo sun height %.1f' % e0, 'peak %.0f' % pk, 'lamp %.2f' % p, [round(x, 2) for x in l.data.color], 'height %.1f' % el, 'sky mean', [round(x * strength, 2) for x in mean]); return l
def show():
    """the picture that is being made stands on the right side of the window, as big as it fits"""
    img = next((i for i in bpy.data.images if i.type == 'RENDER_RESULT'), None); win = bpy.context.window_manager.windows[0]
    if not img: return 'no picture yet'
    for a in win.screen.areas:
        if a.type != 'IMAGE_EDITOR': continue
        a.spaces.active.image = img; a.tag_redraw()
        with bpy.context.temp_override(window=win, area=a, region=next(r for r in a.regions if r.type == 'WINDOW')):
            try: bpy.ops.image.view_all(fit_view=True)
            except Exception as e: print('fit', e)
    return 'shown'
def later():
    show(); return None
def air(warm, cool, thick=2600., start=60., top=.80, height=260., glow=.25, toward=5., glowsize=.7, thresh=2.5, streak=0., band=4., tint=(1., 1., 1.), seen=1.):
    """aerial perspective from the true place of every point: thick = metres until 63 % of the light is air; thinner high up; warm towards the sun, cool away from it"""
    # the sky itself: near the horizon it goes over into the same air colour (band = degrees), towards the sun it gets the tint
    t = SC.world.node_tree; n, L = nodes(t); bg = next(q for q in t.nodes if q.type == 'BACKGROUND'); src = bg.inputs[0].links[0].from_socket; s_ = Vector(SC['sun_dir']); sh = Vector((s_.x, s_.y, 0)).normalized(); D = n('ShaderNodeTexCoord'); ca = n('ShaderNodeVectorMath', {0: D, 1: tuple(sh)}, out=1, operation='DOT_PRODUCT'); M = lambda op, a, b=0., cl=False: n('ShaderNodeMath', {0: a, 1: b}, operation=op, use_clamp=cl); w = M('POWER', M('MULTIPLY', M('ADD', ca, 1.), .5, True), toward); z = n('ShaderNodeSeparateXYZ', {0: D}, out=2); f = M('MULTIPLY', M('EXPONENT', M('DIVIDE', M('MAXIMUM', z, 0.), -math.sin(math.radians(band)))), .93)
    mx = lambda f_, a, b: (lambda q: ([L.new(v, q.inputs[i]) if hasattr(v, 'is_output') else setattr(q.inputs[i], 'default_value', v if i == 0 else (*v, 1)) for i, v in ((0, f_), (6, a), (7, b))], q.outputs[2])[1])((lambda q: (setattr(q, 'data_type', 'RGBA'), q)[1])(t.nodes.new('ShaderNodeMix')))
    st = max(bg.inputs[1].links[0].from_node.inputs[3].default_value, 1e-6); body = n('ShaderNodeVectorMath', {0: src, 1: mx(w, (1., 1., 1.), tint)}, operation='MULTIPLY'); lp = t.nodes.new('ShaderNodeLightPath'); body = n('ShaderNodeVectorMath', {0: body, 'Scale': n('ShaderNodeMapRange', {0: lp.outputs['Is Camera Ray'], 3: 1., 4: seen})}, operation='SCALE'); L.new(mx(f, body, mx(w, tuple(x / st for x in cool), tuple(x / st for x in warm))), bg.inputs[0])
    SC['haze_color'] = [float(x) for x in cool]      # the far hills carry the air colour themselves
    vl = SC.view_layers[0]; vl.use_pass_z = True; vl.use_pass_position = True; ng = bpy.data.node_groups.get('PHOTO AIR')
    if ng: bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new('PHOTO AIR', 'CompositorNodeTree'); ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); n, L = nodes(ng); rl = ng.nodes.new('CompositorNodeRLayers'); rl.scene = SC; cam = SC.camera.matrix_world.translation; M = lambda op, a, b=0., cl=False: n('ShaderNodeMath', {0: a, 1: b}, operation=op, use_clamp=cl)
    P = rl.outputs['Position']; Z = rl.outputs['Depth']; d = n('ShaderNodeVectorMath', {0: P, 1: tuple(cam)}, operation='SUBTRACT'); r = n('ShaderNodeVectorMath', {0: d}, operation='NORMALIZE'); s = Vector(SC['sun_dir']); s = Vector((s.x, s.y, 0)).normalized(); ca = n('ShaderNodeVectorMath', {0: r, 1: tuple(s)}, out=1, operation='DOT_PRODUCT'); w = M('POWER', M('MULTIPLY', M('ADD', ca, 1.), .5, True), toward)
    hz = n('ShaderNodeSeparateXYZ', {0: P}, out=2); mid = M('MULTIPLY', M('ADD', hz, float(cam.z)), .5); den = M('EXPONENT', M('DIVIDE', M('MAXIMUM', mid, 0.), -height)); f = M('SUBTRACT', 1., M('EXPONENT', M('MULTIPLY', M('DIVIDE', M('MAXIMUM', M('SUBTRACT', Z, start), 0.), -thick), den))); f = M('MULTIPLY', M('MAXIMUM', M('MULTIPLY', f, top), M('MULTIPLY', M('DIVIDE', M('SUBTRACT', Z, 3000.), 14000., True), .93)), M('LESS_THAN', Z, 85000.))
    c = ng.nodes.new('ShaderNodeMix'); c.data_type = 'RGBA'; c.name = c.label = 'AIR COLOUR'; L.new(w, c.inputs[0]); c.inputs[6].default_value = (*cool, 1); c.inputs[7].default_value = (*warm, 1); m = ng.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; L.new(f, m.inputs[0]); L.new(rl.outputs['Image'], m.inputs[6]); L.new(c.outputs[2], m.inputs[7]); im = m.outputs[2]
    for typ, ins in ([('Fog Glow', {'Threshold': thresh, 'Strength': glow, 'Size': glowsize})] if glow else []) + ([('Streaks', {'Threshold': thresh * 4, 'Strength': streak, 'Streaks': 6, 'Streaks Angle': .2, 'Iterations': 3, 'Fade': .88})] if streak else []):
        g = ng.nodes.new('CompositorNodeGlare'); g.inputs['Type'].default_value = typ; g.inputs['Quality'].default_value = 'High'
        for k, v in ins.items(): g.inputs[k].default_value = v
        L.new(im, g.inputs['Image']); im = g.outputs['Image']
    o = ng.nodes.new('NodeGroupOutput'); L.new(im, o.inputs[0]); SC.compositing_node_group = ng; SC.render.use_compositing = True
def camera(pos, to, lens=35., name='PHOTO CAM', blur=0., focus=None, shift=0.):
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, bpy.data.cameras.new(name)); o.name in SC.collection.objects or SC.collection.objects.link(o); u, v = Vector(pos), Vector(to); o.location = u; o.rotation_euler = (v - u).to_track_quat('-Z', 'Y').to_euler(); d = o.data; d.lens = lens; d.clip_start = .05; d.clip_end = 120000; d.shift_y = shift; d.dof.use_dof = blur > 0; d.dof.aperture_fstop = blur or 8.; d.dof.focus_distance = focus or (v - u).length; SC.camera = o; bpy.context.view_layer.update(); return o
def film(expo, look='AgX - Medium High Contrast', temp=None):
    v = SC.view_settings; v.view_transform = 'AgX'; v.look = look; v.exposure = expo; v.gamma = 1.; v.use_white_balance = bool(temp)
    if temp: v.white_balance_temperature = temp
p_ = bpy.context.preferences.addons['cycles'].preferences; p_.compute_device_type = 'OPTIX'; p_.get_devices_for_type('OPTIX')
for d_ in p_.devices: d_.use = d_.type == 'OPTIX'
bpy.context.preferences.use_preferences_save = False      # nothing of this changes the settings of the user
DONE = {}
def ready(*a): DONE['t'] = time.time(); bpy.app.timers.register(later, first_interval=.2)
def stopped(*a): DONE['stop'] = 1
for h, f in ((bpy.app.handlers.render_complete, ready), (bpy.app.handlers.render_cancel, stopped)):
    [h.remove(q) for q in list(h) if q.__name__ == f.__name__]; bpy.app.handlers.persistent(f); h.append(f)
def shot(path, w=960, h=540, samples=40, noisy=.05, final=False, part=None):
    """starts a picture in the window (to be watched); the step ends at once, the file comes when it is ready"""
    r, c = SC.render, SC.cycles; SC.render.engine = 'CYCLES'; c.device = 'GPU'; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = noisy; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = not final; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.use_auto_tile = True; c.tile_size = 1280; r.use_persistent_data = not final; c.sample_clamp_indirect = 8.; c.sample_clamp_direct = 0.
    r.use_border = r.use_crop_to_border = bool(part)      # part = only this piece of the picture (left, right, bottom, top), to look at it in full size
    if part: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = part
    r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '16' if final else '8'; r.filepath = path; DONE.clear(); win = bpy.context.window_manager.windows[0]
    with bpy.context.temp_override(window=win, scene=SC): bpy.ops.render.render('INVOKE_DEFAULT', write_still=True, scene=SC.name)
    for w_ in (.3, 2., 6.): bpy.app.timers.register(later, first_interval=w_)      # the picture only exists after the start
def windows():
    """left: the home through the camera; right: the picture that is being made"""
    win = bpy.context.window_manager.windows[0]; win.scene = SC; bpy.context.preferences.view.render_display_type = 'NONE'; sc = win.screen; A = [a for a in sc.areas if a.type == 'VIEW_3D']; I = [a for a in sc.areas if a.type == 'IMAGE_EDITOR']
    if A and not I:
        a = max(A, key=lambda q: q.width * q.height)
        with bpy.context.temp_override(window=win, area=a, region=next(r for r in a.regions if r.type == 'WINDOW')): bpy.ops.screen.area_split(direction='VERTICAL', factor=.42)
        b = max([q for q in sc.areas if q.type == 'VIEW_3D'], key=lambda q: q.width); b.type = 'IMAGE_EDITOR'; I = [b]
    for a in sc.areas:
        if a.type == 'VIEW_3D': sp = a.spaces.active; sp.shading.type = 'SOLID'; sp.shading.color_type = 'TEXTURE'; sp.region_3d.view_perspective = 'CAMERA'; sp.overlay.show_overlays = False; sp.clip_end = 20000
    img = bpy.data.images.get('Render Result')
    if img and I: I[0].spaces.active.image = img
def tell(t): bpy.context.window_manager.windows[0].workspace.status_text_set(t)
print('rig ready', SC.name)
def grey(name, w=1920, h=1080, samples=48):
    """the same view as plain grey models (block mode): one grey surface on everything, soft even light. Workbench would need more than ten minutes for all the leaves, Cycles does it quickly. Call it last: the next picture sets sky, air and film again"""
    m = bpy.data.materials.get('PLAIN GREY') or bpy.data.materials.new('PLAIN GREY'); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.36, .36, .37, 1); b.inputs['Roughness'].default_value = .75; b.inputs['Specular IOR Level'].default_value = .2
    wd = bpy.data.worlds.get('PLAIN GREY') or bpy.data.worlds.new('PLAIN GREY'); wd.use_nodes = True; t = wd.node_tree; t.nodes.clear(); n, L = nodes(t); lp = t.nodes.new('ShaderNodeLightPath'); bg = n('ShaderNodeBackground', {'Color': (1, 1, 1, 1), 'Strength': n('ShaderNodeMapRange', {0: lp.outputs['Is Camera Ray'], 3: .75, 4: .045})}); o = t.nodes.new('ShaderNodeOutputWorld'); L.new(bg, o.inputs[0]); SC.world = wd
    l = bpy.data.objects['PHOTO SUN']; c = SC.camera.matrix_world.to_3x3(); l.rotation_euler = (c @ Vector((-.55, .62, .56))).to_track_quat('Z', 'Y').to_euler(); l.data.energy = 1.6; l.data.color = (1, 1, 1); l.data.angle = .12; l.hide_render = False; SC.compositing_node_group = None; SC.render.use_compositing = False; SC.view_layers[0].material_override = m; SC.view_settings.view_transform = 'AgX'; SC.view_settings.look = 'None'; SC.view_settings.exposure = .35; SC.view_settings.use_white_balance = False
    shot(OUTP + 'Grey models/' + name + '.png', w, h, samples, .04)
