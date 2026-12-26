"""Kit way 3, runs inside Blender: form.json (clean plan) + the parts kit -> building and pictures. Every part is stored once and placed many times.
blender -b --python kit/build.py -- <id> [quick] [gpu]"""
import sys, os, json, math, random, glob; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT, os.path.dirname(ROOT) + '/Build']
from bk import *; from common import load, dump, WORK; from looks import *; from pieces import *; import pieces, looks, rain, numpy as np
AR = sys.argv[sys.argv.index('--') + 1:]; ID = AR[0]; QUICK, GPU = 'quick' in AR, 'gpu' in AR; D = f'{WORK}/{ID}/kit'; F = load(D + '/form.json'); J = next(j for j in load(ROOT + '/jobs.json') if j['id'] == ID); A = F['answers'] or {}; MAIN = F['main']; TY = J['type']; R = random.Random(ID); pieces.R.seed(ID); looks.RN.seed(ID); looks.MT.update(load(HERE + '/mats_kit.json'))
KIT = os.path.dirname(os.path.dirname(os.path.dirname(ROOT + '/x'))) + '/assets/' if False else 'C:/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/assets/'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.context.preferences.filepaths.use_scripts_auto_execute = False
B = F['blocks']; FL = F['floor']; L0, R0 = F['left'], F['right']; W = R0 - L0; H = max(b['z1'] for b in B); fmax = max(b['f'] for b in B); fmin = min(b['f'] for b in B); YB = -fmin; YF = -fmax; DEP = YB + F['depth']; S = {}; COUNT = {}
AGE = {'new and clean': .34, 'a few stains': .52, 'many stains': .76}.get(A.get('age'), {'new and clean': .32, 'slightly dirty': .45, 'dirty and stained': .66, 'old with moss': .82}[MAIN['condition']]); HINT = F.get('hint') or {}; ROOFT, BRICK, ARCH = HINT.get('roof') == 'tiles', bool(HINT.get('brick')), bool(HINT.get('arch')); PANEL = bool(HINT.get('panel')); SIGND = f"{WORK}/{ID}/m{F.get('photo')}/signs" if F.get('photo') is not None and os.path.exists(f"{WORK}/{ID}/m{F.get('photo')}/signs") else f'{WORK}/{ID}/signs'
V, G, Z = Mesh('walls'), Mesh('trim'), Mesh('dirt')
# ---------------------------------------------------------------- the kit: every part once
LIB = {}
def kit(key, path, height=None, turn=0., only=None, width=None, slots=None, faces=None):
    """a downloaded part as one mesh: stands on the ground, middle at x = y = 0, front to -y"""
    if key in LIB: return LIB[key]
    f = KIT + path; f = f if f.endswith('.blend') else glob.glob(f + '/*.blend')[0]
    with bpy.data.libraries.load(f) as (a, b): b.objects = a.objects
    O = [o for o in b.objects if o]; tmp = bpy.data.collections.new('t'); sc.collection.children.link(tmp); [tmp.objects.link(o) for o in O]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); vs, fs, mi, uv, mats = [], [], [], [], []
    for o in O:
        if o.type != 'MESH' or only and not only(o): continue
        e = o.evaluated_get(dg); me = e.to_mesh(); mw = o.matrix_world; k = len(vs); vs += [mw @ v.co for v in me.vertices]; ul = me.uv_layers.active; ms = []
        for s in o.material_slots:
            if s.material not in mats: mats.append(s.material)
            ms.append(mats.index(s.material))
        for p in me.polygons: fs.append([k + v for v in p.vertices]); mi.append(ms[min(p.material_index, len(ms) - 1)] if ms else 0); uv += [tuple(ul.data[l].uv) if ul else (0, 0) for l in p.loop_indices]
        e.to_mesh_clear()
    lo = [min(v[i] for v in vs) for i in range(3)]; hi = [max(v[i] for v in vs) for i in range(3)]; T = Matrix.Rotation(turn, 4, 'Z') @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])); k = height / (hi[2] - lo[2]) if height else width / (hi[0] - lo[0]) if width else 1.
    one = [o for o in O if o.type == 'MESH' and (not only or only(o))]
    if len(one) == 1 and not one[0].modifiers and not slots: m = one[0].data.copy(); m.name = 'kit ' + key; m.transform(Matrix.Scale(k, 4) @ T @ one[0].matrix_world); [bpy.data.objects.remove(o) for o in O]; bpy.data.collections.remove(tmp); LIB[key] = m; return m
    m = bpy.data.meshes.new('kit ' + key); m.from_pydata([(T @ v) * k for v in vs], [], fs); [m.materials.append((slots or {}).get(next((s for s in (slots or {}) if x and s in x.name.lower()), None), x)) for x in mats]; m.polygons.foreach_set('material_index', mi); u = m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', [c for q in uv for c in q]); m.polygons.foreach_set('use_smooth', [False] * len(fs)); m.validate()
    [bpy.data.objects.remove(o) for o in O]; bpy.data.collections.remove(tmp)
    if faces and len(m.polygons) > faces: o = bpy.data.objects.new('d', m); sc.collection.objects.link(o); q = o.modifiers.new('d', 'DECIMATE'); q.ratio = faces / len(m.polygons); bpy.context.view_layer.update(); n = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); n.name = 'kit ' + key; m = n
    LIB[key] = m; return m
def place(me, mw): o = bpy.data.objects.new(me.name, me); sc.collection.objects.link(o); o.matrix_world = mw; COUNT[me.name] = COUNT.get(me.name, 0) + 1; return o
def at(f, s, z, d=0., sx=1., sy=1., sz=1.):
    """place on a wall: x along the wall, -y away from it"""
    p = f.p(s, z, d); u = Vector((f.du.x, f.du.y, 0)); n = Vector((f.nn.x, f.nn.y, 0)); return Matrix.Translation(p) @ Matrix((u if u.cross(-n).z > 0 else -u, -n, Vector((0, 0, 1)))).transposed().to_4x4() @ Matrix.Diagonal((sx, sy, sz, 1))
UNIT = {}
def unit(w, h, tall=False):
    """a window with its room behind it; a few versions of every size (curtains, lamps, open sash)"""
    w, h = round(w / .05) * .05, round(h / .05) * .05; k = (w, h, tall); n = 8
    if k not in UNIT:
        UNIT[k] = []
        for i in range(n):
            M = Mesh(f'window {w:.2f} x {h:.2f} no {i + 1}'); f = Frame((-w / 2, 0), (1, 0), (0, -1)); st = dict(kind='large' if tall else KIND, grills=False, curtains=CUR if i % 4 else 'half', shade=False, old=False, panel=True, wall='wall0')
            if tall or w / max(1, round(w / (h * 1.35))) / h > 2.2 or h > 2.4 or h < .8: win(M, f, dict(b=[0, w, 0, h]), st)
            else:      # the real aluminium window of the kit, one, two or three beside each other
                m = max(1, round(w / (h * 1.35))); room(M, f, 0, w, 0, h, -.3, i == 3); y = -.24; x = R.random()
                c = ('curtain', 'curtain_b', 'curtain', 'curtain_c', 'curtain', 'curtain_d', 'curtain_b', 'curtain')[i]; g = (.2, 0, .36, .30, .5, .24, .14, .48)[i] * w
                if g: drape(M, f, .03, g, 0, h, y, c); i not in (2, 6) and drape(M, f, w - g * R.uniform(.7, 1.), w - .03, 0, h, y, c)
                if i == 1: [M.face(face(f, [f.p(.05, h - .08 - q * .06, y), f.p(w - .05, h - .08 - q * .06, y), f.p(w - .05, h - .035 - q * .06, y - .03), f.p(.05, h - .035 - q * .06, y - .03)]), 'blind') for q in range(int(h * .7 / .06))]
                if i == 6: f.block(M, w * .55, w * .93, .04, h * .42, -.2, -.195, 'paper', .5, True)
            if GRILL: n_ = max(3, round(w / (.13 if w < 2.2 else .19))); [f.block(M, w * q / n_ - .006, w * q / n_ + .006, 0, h, -.05, -.038, 'grill') for q in range(1, n_)]; [f.block(M, 0, w, h * q - .008, h * q + .008, -.055, -.035, 'grill') for q in (.03, .35, .67, .97)]
            o = M.done(S); me = o.data; bpy.data.objects.remove(o); UNIT[k].append((me, 0 if tall or w / max(1, round(w / (h * 1.35))) / h > 2.2 or h > 2.4 or h < .8 else max(1, round(w / (h * 1.35)))))
    return R.choice(UNIT[k]) + (w, h)
def arch_plate(f, s0, s1, z0, z1, wall, ring=True, dp=.27):
    """rounds the top of an opening"""
    rx = (s1 - s0) / 2; rz = min(rx, .5 * (z1 - z0)); zs, m, n = z1 - rz, (s0 + s1) / 2, 16; Q = [(m - rx * math.cos(math.pi * i / n), zs + rz * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for P in (Q[:n // 2 + 1] + [(s0, z1)], Q[n // 2:] + [(s1, z1)]): V.face(face(f, [f.p(s, z, .001) for s, z in P]), wall)
    for (a, b), (c, d) in zip(Q, Q[1:]): V.face(face(f, [f.p(a, b, 0), f.p(c, d, 0), f.p(c, d, -dp), f.p(a, b, -dp)])[::-1], wall)
    if ring:
        k = 1 + .13 / rx; k2 = 1 + .13 / rz; O = [(m + (s - m) * k, zs + (z - zs) * k2) for s, z in Q]
        for i in range(n): A_ = face(f, [f.p(*Q[i], .06), f.p(*Q[i + 1], .06), f.p(*O[i + 1], .06), f.p(*O[i], .06)][::-1]); B_ = face(f, [f.p(*Q[i], 0), f.p(*Q[i + 1], 0), f.p(*O[i + 1], 0), f.p(*O[i], 0)][::-1]); G.hexa(A_, B_, 'trim', .5)
        f.block(G, m - .09, m + .09, z1 - .02, z1 + .24, 0, .10, 'trim', .5, True); [f.block(G, s - .13 if s < m else s, s if s < m else s + .13, z0, zs, 0, .06, 'trim', .5, True) for s in (s0, s1)]
def window_at(f, s0, s1, z0, z1, wall, sill=True):
    w, h = s1 - s0, z1 - z0; me, m, uw, uh = unit(w, h, h > 2.4); r = .17
    for P in ([f.p(s0, z0, 0), f.p(s0, z0, -r - .1), f.p(s0, z1, -r - .1), f.p(s0, z1, 0)], [f.p(s1, z0, 0), f.p(s1, z0, -r - .1), f.p(s1, z1, -r - .1), f.p(s1, z1, 0)], [f.p(s0, z1, 0), f.p(s1, z1, 0), f.p(s1, z1, -r - .1), f.p(s0, z1, -r - .1)], [f.p(s0, z0, 0), f.p(s1, z0, 0), f.p(s1, z0, -r - .1), f.p(s0, z0, -r - .1)]): V.face(P, wall)
    place(me, at(f, (s0 + s1) / 2, z0, -.02, w / uw, 1, h / uh))
    if m: k = kit('sliding window', 'blenderkit/kit_sliding_window_669d', slots=dict(esquadria=S['frame'], glass=S['glass'], vidro=S['glass'])); [place(k, at(f, s0 + w * (i + .5) / m, z0, -r, w / m / 1.5, 1., h / 1.0)) for i in range(m)]
    if ARCH and w < 1.7 * h and h > .8: arch_plate(f, s0, s1, z0, z1, wall)
    sill and f.block(G, s0 - .08, s1 + .08, z0 - .07, z0 + .005, -.12, .07, 'trim', .5, True)
KIND = 'sliding'; GRILL = A.get('grills') == 'yes' and TY != 'Mall'; CUR = {'light curtains': 'half', 'blinds': 'blinds', 'nothing visible': 'half'}.get(A.get('curtains'), 'half')
# ---------------------------------------------------------------- colours and materials
w_ = F.get('white') or [.8] * 3; y_ = .2126 * w_[0] + .7152 * w_[1] + .0722 * w_[2]; k_ = max(.55, min(1.6, .70 / max(.05, y_))); looks.WB[:] = [k_ * max(.86, min(1.16, y_ * t / max(.02, c))) for c, t in zip(w_, (1.02, 1., .95))]
def hs(h, s=1.12):
    """a photo in haze is paler than the paint"""
    import colorsys; r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)); a, l, q = colorsys.rgb_to_hls(r, g, b); r, g, b = colorsys.hls_to_rgb(a, l, min(1, q * s) if q > .06 else q); return '#%02x%02x%02x' % tuple(int(255 * x) for x in (r, g, b))
def near_white(h): v = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; return sum(v) / 3 > 150 and max(v) - min(v) < (50 if WHITE else 34)
WHITE = A.get('wall_colour') == 'white' if A else MAIN['wall_colour'].lower() > '#f0f0f0'
def gained(c, h):
    """correction from the comparison with the photo"""
    g = (F.get('gain') or {}).get(h)
    if not g: return c
    v = [max(.012, (int(c[i:i + 2], 16) / 255) ** 2.2 * k) for i, k in zip((1, 3, 5), g)]; t = min(1., .82 / max(v)); v = [x * t for x in v]; return '#%02x%02x%02x' % tuple(int(255 * x ** (1 / 2.2)) for x in v)
def tiles_(name, key, size=None, dirt=.75, k=1.):
    """roof covering laid out along every slope (needs uv in metres)"""
    a = looks.MT[key]; q = Nodes(name); s = size or a['size']; v = q.n('Mapping', {'Vector': q.n('TexCoord').outputs['UV'], 'Scale': (1 / s,) * 3}).outputs[0]; T = lambda p, nc: q.n('TexImage', {'Vector': v}, image=pic(p, nc)).outputs[0]; c = T(a['color'], False); c = q.mix(1., c, q.ramp(q.noise(.22, detail=4), (.3, .70), (.7, 1.08)), 'MULTIPLY'); c = q.mix(q.math('MULTIPLY', q.ramp(q.noise(.5, (1, 1, 1), 6), (.52, 0), (.74, 1)), dirt), c, lin('#2c2a22')); q.set(Base_Color=c, Roughness=.86); q.put(q.b.inputs['Normal'], q.n('Bump', {'Height': T(a['disp'], True), 'Strength': .9, 'Distance': .03}).outputs[0]); return q.m
def mirror(name, kind):
    """glass of office fronts: a good part mirror in its own tint, behind it one sees only a little"""
    rf, tr_, gl_ = dict(mirror=(.50, '#2b3338', '#a9b6bf'), blue=(.36, '#2e6f9e', '#8fc0e6'), green=(.32, '#3f7f6c', '#9fd3c0'), dark=(.26, '#4a5358', '#c2cbd0'), clear=(.12, '#aebab8', '#ffffff'), bronze=(.36, '#4d3a2c', '#c9a98c'), black=(.30, '#14181b', '#8d979d'))[kind]; s = Nodes(name); n = s.n('Bump', {'Height': s.noise(.55, detail=1), 'Strength': .06, 'Distance': .05}).outputs[0]; g = s.n('BsdfGlossy', {'Color': lin(gl_), 'Roughness': .02, 'Normal': n}); t = s.n('BsdfTransparent', {'Color': lin(tr_)}); fr = s.n('Fresnel', {'IOR': 1.52, 'Normal': n}).outputs[0]; m = s.n('MixShader', {0: s.math('ADD', s.math('MULTIPLY', fr, 1 - rf), rf)}); s.t.links.new(t.outputs[0], m.inputs[1]); s.t.links.new(g.outputs[0], m.inputs[2]); d = s.n('BsdfDiffuse', {'Color': lin('#8f8a80')}); m2 = s.n('MixShader', {0: s.ramp(s.noise(1.3, (1, 1, .4), 5), (.45, 0), (.8, .09))}); s.t.links.new(m.outputs[0], m2.inputs[1]); s.t.links.new(d.outputs[0], m2.inputs[2]); o = next(x for x in s.t.nodes if x.type == 'OUTPUT_MATERIAL'); s.t.links.new(m2.outputs[0], o.inputs[0]); return s.m
def slope(P, mat, M=None):
    """a roof face with its tiles running down the slope"""
    a = Vector(P[0]); n = (Vector(P[1]) - a).cross(Vector(P[2]) - a).normalized(); n = n if n.z > 0 else -n; u = Vector((0, 0, 1)).cross(n); u = u.normalized() if u.length > .01 else Vector((1, 0, 0)); v = n.cross(u); (M or V).face(P, mat, .5, [((Vector(p) - a).dot(u), (Vector(p) - a).dot(v)) for p in P])
def paint(name, h, d=AGE, k='k_stucco', **kw):
    if name not in S: c = ('#d9d6cd' if WHITE else pho(h)) if near_white(h) and WHITE else pho(hs(h), .74 if near_white(h) else 1.); c = gained(c, h); S[name] = clad(name, c, .3, .2, .05, d * .6, '#55565a', .2) if PANEL else scan(name, 'k_laterite' if HINT.get('brick') == 2 else 'k_brick', None if HINT.get('brick') == 1 and not HINT.get('wall') else c, k=.95, bump=.8, dirt=d * .3, dcol='#3b362f') if BRICK and name.startswith('wall') else scan(name, k, c, **dict(dict(dirt=d * .22, k=.5, bump=.55, macro=.3, size=2.2, dcol='#57524a'), **kw))
    return name
for i, b in enumerate(B): b['wall'] = paint('wall' + b['col'][1:], b['col'])
FC = {'white': '#dcdcd6', 'brown': '#4a2f20', 'black': '#1d2023', 'silver': '#9ea3a6', 'blue': '#1f4b8f', 'green': '#2f5d45'}[A.get('frames') or 'white']; GT = dict(clear='#aebab8', dark='#59636a', green='#7fae9e', blue='#6f9cba', mirror='#7d939c').get(A.get('glass') or 'dark', '#4a5358'); GK = HINT.get('gl') or A.get('glass') or 'dark'; S['glass'] = pane('glass', GT); S['glass_f'] = mirror('glass_f', GK); S['glass_s'] = pane('glass_s', '#c3cbc9', .02)
S['trim'] = scan('trim', 'k_stucco', '#d3cfc5', dirt=AGE * .4, k=.5, macro=.2, dcol='#3f3b32'); S['coping'] = scan('coping', 'k_slab', '#8f8b82', dirt=.7); S['roof'] = scan('roof', 'k_roof', '#7d776c', dirt=.8); S['slab'] = scan('slab', 'k_slab', '#a29d92', dirt=.6); S['plinth'] = scan('plinth', 'k_granite', '#4b4a49', k=.8, gloss=.35); S['steps'] = scan('steps', 'granite', '#77736d', k=.7); S['pavers'] = scan('pavers', 'k_pave', '#8d857a', dirt=.55, k=.9); S['road'] = scan('road', 'asphalt', '#4c4a49', bump=.6); S['grass'] = scan('grass', 'k_grass', '#5b7034', k=.9, bump=.8, tint=.25, macro=.35); S['soil'] = scan('soil', 'asphalt_worn', '#85573d', macro=.3); S['kerb'] = scan('kerb', 'concrete', '#97938a', dirt=.7); S['shutter'] = scan('shutter', 'shutter', '#7f868c', dirt=.45); S['steel'] = scan('steel', 'steel', None, metal=.6); S['rooftiles'] = tiles_('rooftiles', 'k_tiles'); S['in_floor'] = scan('in_floor', 'terrazzo', '#a8a297', k=.8, gloss=.25, bump=.05); S['wood'] = scan('wood', 'wood_dark', '#5c3822', k=1., gloss=.4); S['spandrel'] = clad('spandrel', '#7f98a4', .06, .1, .08, .25, '#4d5a58', 1.)
for n, c, r, k in (('frame', FC, .38, dict(metal=.15)), ('dark', '#0e1012', .6, {}), ('joint', '#1a1c1e', .7, {}), ('mull', '#34383b', .32, dict(metal=.7)), ('metal', '#9aa0a4', .3, dict(metal=.9)), ('metal_dark', '#2a2c2f', .4, dict(metal=.6)), ('grill', '#d5d3cc' if FC != '#4a2f20' else '#3a2a20', .45, {}), ('alu_grey', '#8d9196', .35, dict(metal=.6)), ('room_a', '#6a6458', .9, dict(vary=.3, scale=1)), ('room_b', '#48545a', .9, dict(vary=.3, scale=1)), ('room_c', '#786c59', .9, dict(vary=.3, scale=1)), ('room_floor', '#4a4540', .7, {}), ('room_ceil', '#8a8780', .9, {}), ('curtain', '#d2ccbd', .9, dict(vary=.25, scale=5)), ('curtain_b', '#9aa6a2', .9, dict(vary=.3, scale=5)), ('blind', '#c8c4b8', .7, {}), ('curtain_c', '#5f7a8c', .9, dict(vary=.3, scale=5)), ('curtain_d', '#8a4a3c', .9, dict(vary=.3, scale=5)), ('paper', '#b9ae92', .9, dict(vary=.35, scale=14)), ('stone', '#cfcdc5', .7, dict(vary=.25, scale=3)), ('ac', '#d2d1ca', .5, dict(vary=.25)), ('pipe', '#b5b1a6', .45, dict(vary=.3)), ('tank', '#141516', .45, {}), ('soffit', '#c9c7bf', .6, dict(vary=.15)), ('white', '#e6e5e0', .45, {}), ('yellow', '#d9a91c', .55, dict(vary=.35)), ('line', '#cfcdc4', .7, dict(vary=.45, scale=6)), ('column', '#8b9094', .3, dict(metal=.6)), ('cable', '#141414', .6, {}), ('in_wall', '#cfcabd', .8, {}), ('in_ceil', '#cfccc4', .9, {}), ('in_accent', '#7a4a32', .5, {}), ('in_seat', '#3d4a57', .5, {}), ('in_shelf', '#b9b5ab', .5, {}), ('cross', '#4a2a22', .5, {}), ('g_red', '#a8261f', .5, {}), ('g_yellow', '#d9a72a', .5, {}), ('g_blue', '#2a4f8f', .5, {}), ('g_green', '#2f7a4a', .5, {}), ('g_white', '#d9d7d0', .5, {}), ('g_orange', '#c9601f', .5, {}), ('g_dark', '#25282c', .5, {}), ('g_pink', '#b8577a', .5, {})): S[n] = plain(n, c, r, **k)
S['lamp'] = plain('lamp', '#fff1da', .5, emit=9.); S['menu'] = picm('menu', ROOT + '/menu.png', 1.6); S['st_top'] = stainm('st_top', 'leak_top', min(1., .35 + .6 * AGE)); S['st_sill'] = stainm('st_sill', 'leak_top', min(1., .25 + .5 * AGE)); S['st_base'] = stainm('st_base', 'leak_base', min(1., .30 + .5 * AGE), '#4a4032')
# ---------------------------------------------------------------- building
def covered(b, a, c, z): return any(o is not b and o['f'] > b['f'] + .5 and o['x0'] - .2 < (a + c) / 2 < o['x1'] + .2 and z < o['z1'] for o in B)
SIDE = {}; SCREEN = []
def facade(f, x0, x1, z1, rows, wall, b=None, main=False):
    """one wall with everything on it; x0..x1 along the frame"""
    holes, wins = [], []
    for r in rows:
        if r.get('ribbon') and len(r['w']) > 1: a, c = r['w'][0][0], r['w'][-1][1]; holes.append((a, c, r['z0'], r['z1'])); n = len(r['w']); wins += [(a + (c - a) * i / n + (.04 if i else 0), a + (c - a) * (i + 1) / n - (.04 if i < n - 1 else 0), r['z0'], r['z1']) for i in range(n)]
        else: holes += [(w[0], w[1], r['z0'], r['z1']) for w in r['w']]; wins += [(w[0], w[1], r['z0'], r['z1']) for w in r['w']]
    gl = [tuple(g) for g in (b or {}).get('glass', [])] if main else []; wins = [w for w in wins if not any(min(w[1], g[1]) > max(w[0], g[0]) and min(w[3], g[3]) > max(w[2], g[2]) for g in gl + DOORS.get(id(b), []))]; holes = [h for h in holes if any(h[0] <= w[0] + .05 and w[1] <= h[1] + .05 and abs(h[2] - w[2]) < .01 for w in wins)] + gl + DOORS.get(id(b), []) * main
    for q in cuts((x0, x1, -.3, z1), holes): V.face(f.quad(*q), wall)
    for i, w in enumerate(wins): window_at(f, *w, wall, sill=not PANEL)
    for r in rows:      # posts between the windows of a band
        if r.get('ribbon') and len(r['w']) > 1: a, c, n = r['w'][0][0], r['w'][-1][1], len(r['w']); [f.block(G, a + (c - a) * i / n - .045, a + (c - a) * i / n + .045, r['z0'], r['z1'], -.27, -.03, wall, .5, True) for i in range(1, n)]
    for g in gl: glass_front(G, f, g, 'lobby', 1.25, 4.5, 'spandrel' if g[3] - g[2] > 7 else None); frame4(G, f, g[0] - .12, g[1] + .12, g[2] - .02, g[3] + .12, .12, -.02, .10, 'trim')
    if PANEL: panel_lines(f, x0, x1, z1, holes)
    if True:
        WET.append(dict(f=f, x0=x0, x1=x1, z1=z1, holes=holes, led=[], b=b if main else None))
    if b and (b['bands'] or b['fields']) and main:
        for q in b['fields']: n = paint('paint' + q[4][1:], q[4]); [f.block(V, *r, 0, .010, n) for r in cuts((max(x0, q[0]), min(x1, q[1]), max(0, q[2]), min(z1, q[3])), holes)]
    if b:
        for q in b['bands']: n = paint('paint' + q[2][1:], q[2]); [f.block(V, *r, 0, .014, n) for r in cuts((x0, x1, q[0], min(z1, q[1])), holes)]
    if not (b and b.get('ledges')) and (A.get('shades') == 'yes' or TY in ('Hospital', 'College', 'School') and A.get('floor_ledges') != 'yes' and not (b and b.get('ribs')) and len(rows) < 6): 
        for z in sorted({round(h[3], 2) for h in holes if h not in gl and h[3] - h[2] < 2.4}):
            q = []
            for a, c in sorted((h[0] - .18, h[1] + .18) for h in holes if h not in gl and round(h[3], 2) == z):
                if q and a < q[-1][1] + .12: q[-1][1] = max(q[-1][1], c)
                else: q.append([a, c])
            [(f.block(G, max(x0, a), min(x1, c), z + .06, z + .13, 0, .48, 'trim', .5, True), WET[-1]['led'].append((a, c, z + .1, .48))) for a, c in q]
    return holes
def hip(x0, x1, y0, y1, z, pitch=.44, ov=.8, mat='rooftiles', top=4.6):
    """clay tile roof with eaves, ridge tiles and rafter ends"""
    X0, X1, Y0, Y1 = x0 - ov, x1 + ov, y0 - ov, y1 + ov; hf = min(X1 - X0, Y1 - Y0) / 2; ri = min(top, hf * pitch); zb = z - ov * pitch * .55; zt = zb + ri; wd = X1 - X0 >= Y1 - Y0; xm, ym = (X0 + X1) / 2, (Y0 + Y1) / 2; A_, B_ = ((X0 + hf, ym, zt), (X1 - hf, ym, zt)) if wd else ((xm, Y0 + hf, zt), (xm, Y1 - hf, zt)); C_ = [(X0, Y0, zb), (X1, Y0, zb), (X1, Y1, zb), (X0, Y1, zb)]
    for q in (([C_[0], C_[1], B_, A_], [C_[1], C_[2], B_], [C_[2], C_[3], A_, B_], [C_[3], C_[0], A_]) if wd else ([C_[0], C_[1], A_], [C_[1], C_[2], B_, A_], [C_[2], C_[3], B_], [C_[3], C_[0], A_, B_])): slope(q, mat)
    V.face([(X0, Y0, zb - .02), (X0, Y1, zb - .02), (X1, Y1, zb - .02), (X1, Y0, zb - .02)], 'soffit'); [G.box(*q, zb - .16, zb + .03, 'wood', .5) for q in ((X0, X1, Y0 - .03, Y0 + .02), (X0, X1, Y1 - .02, Y1 + .03), (X0 - .03, X0 + .02, Y0, Y1), (X1 - .02, X1 + .03, Y0, Y1))]
    [tube(G, p, q, .11, mat, 8) for p, q in ((A_, B_), (C_[0], A_), (C_[1], B_ if wd else A_), (C_[2], B_), (C_[3], A_ if wd else B_)) if (Vector(p) - Vector(q)).length > .3]; [G.box(x - .04, x + .04, Y0 + .02, y0, zb - .13, zb - .02, 'wood', .5) for x in [X0 + .4 + i * .85 for i in range(int((X1 - X0 - .6) / .85))]]; return zt
def panel_lines(f, x0, x1, z1, holes, sx=1.22, sz=1.25):
    """joints of the aluminium panels"""
    for i in range(1, int((x1 - x0) / sx) + 1): x = x0 + i * sx; x < x1 - .2 and [f.block(G, q[0], q[1], q[2], q[3], 0, .004, 'joint', .5) for q in cuts((x - .008, x + .008, 0, z1), holes)]
    for i in range(1, int(z1 / sz) + 1): z = i * sz; z < z1 - .2 and [f.block(G, q[0], q[1], q[2], q[3], 0, .004, 'joint', .5) for q in cuts((x0, x1, z - .008, z + .008), holes)]
WET = []
def monsoon(n, q):
    """the dirt of one wall as a see-through picture just in front of it"""
    f, x0, x1, z1 = q['f'], q['x0'], q['x1'], q['z1']; w = x1 - x0; b = q['b']; led = [(a - x0, c - x0, z, d) for a, c, z, d in q['led']]; hs = [(max(0, h[0] - x0), min(w, h[1] - x0), max(0, h[2]), min(z1, h[3])) for h in q['holes']]
    a = rain.rain(w, z1, hs, led, AGE * (.45 if PANEL else 1.), n * 7 + len(ID)); im = bpy.data.images.new(f'rain {n}', a.shape[1], a.shape[0], alpha=True); im.pixels.foreach_set(a[::-1].reshape(-1)); im.filepath_raw = f'{D}/rain_{n}.png'; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im); m = f'rain{n}'; s = Nodes(m); t = s.n('TexImage', {'Vector': s.n('TexCoord').outputs['UV']}, image=pic(f'{D}/rain_{n}.png')); s.set(Base_Color=t.outputs[0], Roughness=.93, Alpha=t.outputs[1]); S[m] = s.m; cov = [(o['x0'], o['x1'], 0, o['z1']) for o in B if b and o['f'] > b['f'] + .5]
    for r in cuts((x0, x1, 0, z1 - .02), [grow(h, .012) for h in q['holes']] + cov): P = f.quad(*r, .0185); u = lambda s_: (s_ - x0) / w; v = lambda z: z / z1; k = [(u(r[0]), v(r[2])), (u(r[1]), v(r[2])), (u(r[1]), v(r[3])), (u(r[0]), v(r[3]))]; Z.face(P, m, .5, k if f.du.x * f.nn.y - f.du.y * f.nn.x < 0 else [k[1], k[0], k[3], k[2]])
DOORS = {}
def lift(b):
    """floors below the lowest one that was seen"""
    if len(b['rows']) < 2: return
    b['rows'].sort(key=lambda r: r['z0']); lo = b['rows'][0]; h = lo['z1'] - lo['z0']; z = lo['z0'] - FL
    while z > .45: b['rows'].insert(0, dict(lo, z0=z, z1=z + h, w=[list(w) for w in lo['w']])); z -= FL
# ---------------------------------------------------------------- names in real letters
def words(t, f, s, z, w, h, d, col, name='name letters'):
    """real 3D letters: middle at s, lower edge z, not wider than w, not higher than h"""
    c = bpy.data.curves.new(name, 'FONT'); c.body = t; c.font = FO; c.size = 1.; c.extrude = .04; c.align_x = 'CENTER'; o = bpy.data.objects.new(name, c); sc.collection.objects.link(o); bpy.context.view_layer.update(); k = min(w / max(.1, o.dimensions.x), h / .73); n = 'let' + col[1:]; n in S or S.__setitem__(n, plain(n, col, .4, vary=.05)); c.materials.append(S[n]); o.matrix_world = at(f, s, z + (h - .73 * k) / 2, d) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Scale(k, 4); return k * .73
FO = bpy.data.fonts.load(r'C:\Windows\Fonts\arialbd.ttf'); NM = J['name'].split(',')[0].split('(')[0].split('/')[0].replace('Government ', 'Govt. ').strip().upper(); NAMED = False
