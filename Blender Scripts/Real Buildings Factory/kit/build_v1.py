"""Kit way 3, runs inside Blender: form.json (clean plan) + the parts kit -> building and pictures. Every part is stored once and placed many times.
blender -b --python kit/build.py -- <id> [quick] [gpu]"""
import sys, os, json, math, random, glob; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT, os.path.dirname(ROOT) + '/Build']
from bk import *; from common import load, dump, WORK; from looks import *; from pieces import *; import pieces, looks
AR = sys.argv[sys.argv.index('--') + 1:]; ID = AR[0]; QUICK, GPU = 'quick' in AR, 'gpu' in AR; D = f'{WORK}/{ID}/kit'; F = load(D + '/form.json'); J = next(j for j in load(ROOT + '/jobs.json') if j['id'] == ID); A = F['answers'] or {}; MAIN = F['main']; TY = J['type']; R = random.Random(ID); pieces.R.seed(ID); looks.RN.seed(ID); looks.MT.update(load(HERE + '/mats_kit.json'))
KIT = os.path.dirname(os.path.dirname(os.path.dirname(ROOT + '/x'))) + '/assets/' if False else 'C:/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/assets/'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.context.preferences.filepaths.use_scripts_auto_execute = False
B = F['blocks']; FL = F['floor']; L0, R0 = F['left'], F['right']; W = R0 - L0; H = max(b['z1'] for b in B); fmax = max(b['f'] for b in B); fmin = min(b['f'] for b in B); YB = -fmin; YF = -fmax; DEP = YB + F['depth']; S = {}; COUNT = {}
AGE = {'new and clean': .35, 'a few stains': .6, 'many stains': .95}.get(A.get('age'), {'new and clean': .35, 'slightly dirty': .5, 'dirty and stained': .85, 'old with moss': 1.05}[MAIN['condition']]); PANEL = A.get('wall') in ('aluminium panels',) and TY == 'Mall'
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
    w, h = round(w / .05) * .05, round(h / .05) * .05; k = (w, h, tall); n = 5
    if k not in UNIT:
        UNIT[k] = []
        for i in range(n):
            M = Mesh(f'window {w:.2f} x {h:.2f} no {i + 1}'); f = Frame((-w / 2, 0), (1, 0), (0, -1)); st = dict(kind='large' if tall else KIND, grills=False, curtains=CUR if i < 4 else 'half', shade=False, old=False, panel=True, wall='wall0')
            if tall or w / max(1, round(w / (h * 1.35))) / h > 2.2 or h > 2.4 or h < .8: win(M, f, dict(b=[0, w, 0, h]), st)
            else:      # the real aluminium window of the kit, one, two or three beside each other
                m = max(1, round(w / (h * 1.35))); room(M, f, 0, w, 0, h, -.3, i == 3); y = -.24; x = R.random()
                if CUR != 'none' and i != 1: g = R.uniform(.12, .42) * w; c = 'curtain' if i % 2 else 'curtain_b'; drape(M, f, .03, g, 0, h, y, c); i != 2 and drape(M, f, w - g * R.uniform(.7, 1.), w - .03, 0, h, y, c)
            if GRILL: n_ = max(3, round(w / (.13 if w < 2.2 else .19))); [f.block(M, w * q / n_ - .006, w * q / n_ + .006, 0, h, -.05, -.038, 'grill') for q in range(1, n_)]; [f.block(M, 0, w, h * q - .008, h * q + .008, -.055, -.035, 'grill') for q in (.03, .35, .67, .97)]
            o = M.done(S); me = o.data; bpy.data.objects.remove(o); UNIT[k].append((me, 0 if tall or w / max(1, round(w / (h * 1.35))) / h > 2.2 or h > 2.4 or h < .8 else max(1, round(w / (h * 1.35)))))
    return R.choice(UNIT[k]) + (w, h)
def window_at(f, s0, s1, z0, z1, wall, sill=True):
    w, h = s1 - s0, z1 - z0; me, m, uw, uh = unit(w, h, h > 2.4); r = .17
    for P in ([f.p(s0, z0, 0), f.p(s0, z0, -r - .1), f.p(s0, z1, -r - .1), f.p(s0, z1, 0)], [f.p(s1, z0, 0), f.p(s1, z0, -r - .1), f.p(s1, z1, -r - .1), f.p(s1, z1, 0)], [f.p(s0, z1, 0), f.p(s1, z1, 0), f.p(s1, z1, -r - .1), f.p(s0, z1, -r - .1)], [f.p(s0, z0, 0), f.p(s1, z0, 0), f.p(s1, z0, -r - .1), f.p(s0, z0, -r - .1)]): V.face(P, wall)
    place(me, at(f, (s0 + s1) / 2, z0, -.02, w / uw, 1, h / uh))
    if m: k = kit('sliding window', 'blenderkit/kit_sliding_window_669d', slots=dict(esquadria=S['frame'], glass=S['glass'], vidro=S['glass'])); [place(k, at(f, s0 + w * (i + .5) / m, z0, -r, w / m / 1.5, 1., h / 1.0)) for i in range(m)]
    sill and f.block(G, s0 - .08, s1 + .08, z0 - .07, z0 + .005, -.12, .07, 'trim', .5, True)
KIND = 'sliding'; GRILL = A.get('grills') == 'yes' and TY != 'Mall'; CUR = {'light curtains': 'half', 'blinds': 'blinds', 'nothing visible': 'half'}.get(A.get('curtains'), 'half')
# ---------------------------------------------------------------- colours and materials
w_ = F.get('white') or [.8] * 3; y_ = .2126 * w_[0] + .7152 * w_[1] + .0722 * w_[2]; k_ = max(.55, min(1.6, .70 / max(.05, y_))); looks.WB[:] = [k_ * max(.86, min(1.16, y_ * t / max(.02, c))) for c, t in zip(w_, (1.02, 1., .95))]
def hs(h, s=1.12):
    """a photo in haze is paler than the paint"""
    import colorsys; r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)); a, l, q = colorsys.rgb_to_hls(r, g, b); r, g, b = colorsys.hls_to_rgb(a, l, min(1, q * s) if q > .06 else q); return '#%02x%02x%02x' % tuple(int(255 * x) for x in (r, g, b))
def near_white(h): v = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; return sum(v) / 3 > 150 and max(v) - min(v) < (50 if WHITE else 34)
WHITE = A.get('wall_colour') == 'white' or MAIN['wall_colour'].lower() > '#f0f0f0'
def paint(name, h, d=AGE, k='k_stucco', **kw):
    if name not in S: c = ('#d9d6cd' if WHITE else pho(h)) if near_white(h) else pho(hs(h)); S[name] = clad(name, c, .3, .2, .05, d * .6, '#55565a', .2) if PANEL else scan(name, k, c, **dict(dict(dirt=d * .22, k=.5, bump=.55, macro=.2, size=2.2, dcol='#57524a'), **kw))
    return name
for i, b in enumerate(B): b['wall'] = paint('wall' + b['col'][1:], b['col'])
FC = {'white': '#dcdcd6', 'brown': '#4a2f20', 'black': '#1d2023', 'silver': '#9ea3a6', 'blue': '#1f4b8f', 'green': '#2f5d45'}[A.get('frames') or 'white']; GT = dict(clear='#aebab8', dark='#59636a', green='#7fae9e', blue='#6f9cba', mirror='#7d939c')[A.get('glass') or 'dark']; S['glass'] = pane('glass', GT); S['glass_f'] = pane('glass_f', '#8fb0c4' if A.get('glass') in ('blue', 'mirror') else GT, .04)
S['trim'] = scan('trim', 'k_stucco', '#d3cfc5', dirt=AGE * .4, k=.5, macro=.2, dcol='#3f3b32'); S['coping'] = scan('coping', 'k_slab', '#8f8b82', dirt=.7); S['roof'] = scan('roof', 'k_roof', '#7d776c', dirt=.8); S['slab'] = scan('slab', 'k_slab', '#a29d92', dirt=.6); S['plinth'] = scan('plinth', 'k_granite', '#4b4a49', k=.8, gloss=.35); S['steps'] = scan('steps', 'granite', '#77736d', k=.7); S['pavers'] = scan('pavers', 'k_pave', '#8d857a', dirt=.55, k=.9); S['road'] = scan('road', 'asphalt', '#4c4a49', bump=.6); S['grass'] = scan('grass', 'k_grass', None, bump=.8); S['soil'] = scan('soil', 'asphalt_worn', '#6f6351'); S['kerb'] = scan('kerb', 'concrete', '#97938a', dirt=.7); S['shutter'] = scan('shutter', 'shutter', '#7f868c', dirt=.45); S['steel'] = scan('steel', 'steel', None, metal=.6); S['rooftiles'] = scan('rooftiles', 'rooftiles', None, dirt=.7, dcol='#2b2a22', bump=.8); S['in_floor'] = scan('in_floor', 'terrazzo', '#a8a297', k=.8, gloss=.25, bump=.05); S['wood'] = scan('wood', 'wood_dark', '#5c3822', k=1., gloss=.4); S['spandrel'] = clad('spandrel', '#7f98a4', .06, .1, .08, .25, '#4d5a58', 1.)
for n, c, r, k in (('frame', FC, .38, dict(metal=.15)), ('dark', '#0e1012', .6, {}), ('mull', '#34383b', .32, dict(metal=.7)), ('metal', '#9aa0a4', .3, dict(metal=.9)), ('metal_dark', '#2a2c2f', .4, dict(metal=.6)), ('grill', '#d5d3cc' if FC != '#4a2f20' else '#3a2a20', .45, {}), ('alu_grey', '#8d9196', .35, dict(metal=.6)), ('room_a', '#6a6458', .9, dict(vary=.3, scale=1)), ('room_b', '#48545a', .9, dict(vary=.3, scale=1)), ('room_c', '#786c59', .9, dict(vary=.3, scale=1)), ('room_floor', '#4a4540', .7, {}), ('room_ceil', '#8a8780', .9, {}), ('curtain', '#d2ccbd', .9, dict(vary=.25, scale=5)), ('curtain_b', '#9aa6a2', .9, dict(vary=.3, scale=5)), ('blind', '#c8c4b8', .7, {}), ('stone', '#cfcdc5', .7, dict(vary=.25, scale=3)), ('ac', '#d2d1ca', .5, dict(vary=.25)), ('pipe', '#b5b1a6', .45, dict(vary=.3)), ('tank', '#141516', .45, {}), ('soffit', '#c9c7bf', .6, dict(vary=.15)), ('white', '#e6e5e0', .45, {}), ('yellow', '#d9a91c', .55, dict(vary=.35)), ('line', '#cfcdc4', .7, dict(vary=.45, scale=6)), ('column', '#8b9094', .3, dict(metal=.6)), ('cable', '#141414', .6, {}), ('in_wall', '#cfcabd', .8, {}), ('in_ceil', '#cfccc4', .9, {}), ('in_accent', '#7a4a32', .5, {}), ('in_seat', '#3d4a57', .5, {}), ('in_shelf', '#b9b5ab', .5, {}), ('cross', '#4a2a22', .5, {}), ('g_red', '#a8261f', .5, {}), ('g_yellow', '#d9a72a', .5, {}), ('g_blue', '#2a4f8f', .5, {}), ('g_green', '#2f7a4a', .5, {}), ('g_white', '#d9d7d0', .5, {}), ('g_orange', '#c9601f', .5, {}), ('g_dark', '#25282c', .5, {}), ('g_pink', '#b8577a', .5, {})): S[n] = plain(n, c, r, **k)
S['lamp'] = plain('lamp', '#fff1da', .5, emit=9.); S['menu'] = picm('menu', ROOT + '/menu.png', 1.6); S['st_top'] = stainm('st_top', 'leak_top', min(1., .35 + .6 * AGE)); S['st_sill'] = stainm('st_sill', 'leak_top', min(1., .25 + .5 * AGE)); S['st_base'] = stainm('st_base', 'leak_base', min(1., .30 + .5 * AGE), '#4a4032')
# ---------------------------------------------------------------- building
def covered(b, a, c, z): return any(o is not b and o['f'] > b['f'] + .5 and o['x0'] - .2 < (a + c) / 2 < o['x1'] + .2 and z < o['z1'] for o in B)
SIDE = {}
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
    gr = [grow(h, .06) for h in holes]
    if not PANEL:
        for a, c, z0, z, _, _ in [(h[0], h[1], h[2], h[3], 0, 0) for h in holes if h not in gl]:      # rain runs down below every window sill
            if R.random() < .35 + .6 * AGE: stain(Z, f, a - .05, c + .05, z0 - .07, R.uniform(.5, 1.25) * (.6 + .7 * AGE), gr, 'st_sill', .016, step=max(.8, c - a))
        stain(Z, f, x0, x1, z1 - .06, min(2.6, z1 * .3) * (.55 + .6 * AGE), gr, 'st_top', .017); stain(Z, f, x0, x1, .02, 1.2 * (.5 + .7 * AGE), gr, 'st_base', .017, up=True)
    if b and (b['bands'] or b['fields']) and main:
        for q in b['fields']: n = paint('paint' + q[4][1:], q[4]); [f.block(V, *r, 0, .010, n) for r in cuts((max(x0, q[0]), min(x1, q[1]), max(0, q[2]), min(z1, q[3])), holes)]
    if b:
        for q in b['bands']: n = paint('paint' + q[2][1:], q[2]); [f.block(V, *r, 0, .014, n) for r in cuts((x0, x1, q[0], min(z1, q[1])), holes)]
    if A.get('shades') == 'yes' or TY in ('Hospital', 'College', 'School') and A.get('floor_ledges') != 'yes' and not (b and b.get('ribs')) and len(rows) < 6: 
        for z in sorted({round(h[3], 2) for h in holes if h not in gl and h[3] - h[2] < 2.4}):
            q = []
            for a, c in sorted((h[0] - .18, h[1] + .18) for h in holes if h not in gl and round(h[3], 2) == z):
                if q and a < q[-1][1] + .12: q[-1][1] = max(q[-1][1], c)
                else: q.append([a, c])
            [f.block(G, max(x0, a), min(x1, c), z + .06, z + .13, 0, .48, 'trim', .5, True) for a, c in q]
    return holes
DOORS = {}
def lift(b):
    """floors below the lowest one that was seen"""
    if len(b['rows']) < 2: return
    b['rows'].sort(key=lambda r: r['z0']); lo = b['rows'][0]; h = lo['z1'] - lo['z0']; z = lo['z0'] - FL
    while z > .45: b['rows'].insert(0, dict(lo, z0=z, z1=z + h, w=[list(w) for w in lo['w']])); z -= FL
for b in B: lift(b)
RB = [b for b in B if b.get('ribs')]
for b in RB:
    if b['x1'] - b['x0'] < 9: b['ribs'] = None
    else: b['ribs']['z0'] = min(q['ribs']['z0'] for q in RB if q['ribs'] and q['x1'] - q['x0'] >= 9); b['ribs']['col'] = b['ribs']['col'] or next((q['ribs']['col'] for q in RB if q['ribs'] and q['ribs']['col'] and q['lev'] == b['lev']), None)
SB = lambda b: [grow(s['b'], .1) for s in F['signs'] if s['lay'] == b['lev']]
CO1 = sorted((b for b in RB if b['ribs'] and b['ribs']['col']), key=lambda b: -(b['x1'] - b['x0']))
for b in CO1: b['ribs']['col'] = CO1[0]['ribs']['col']
SZ = sorted((w[1] - w[0], r['z1'] - r['z0']) for b in B for r in b['rows'] for w in r['w']); SZ = SZ[len(SZ) // 2] if SZ else (1.5, 1.4)
for b in B:      # a big empty wall: nobody saw its windows (tree, shade), a real house has some
    wd = b['x1'] - b['x0']
    if b['rows'] or b['glass'] or wd < 5 or b['z1'] < 5.5 or any(s['lay'] == b['lev'] and b['x0'] < (s['b'][0] + s['b'][1]) / 2 < b['x1'] for s in F['signs']): continue
    st = max(SZ[0] * 1.8, 2.9); n = int((wd - 1.) / st); h = min(SZ[1], 1.6); m = int((b['z1'] - 1.) / FL); b['rows'] = [dict(z0=FL * i + 1., z1=FL * i + 1. + h, ribbon=False, w=[[b['x0'] + wd / 2 + (k - (n - 1) / 2) * st - SZ[0] / 2, b['x0'] + wd / 2 + (k - (n - 1) / 2) * st + SZ[0] / 2] for k in range(n)]) for i in range(max(1, m))] if n else []
main = max(B, key=lambda b: (b['x1'] - b['x0']) * b['z1'])
# entrance: where the photo shows a roof over the door or a door, otherwise in the middle of the front
CN = [q for q in F['seen']['canopy'] if q['b'][1] - q['b'][0] > 2.4 and 2.2 < q['b'][3] < 11]; DR = [q for q in F['seen']['door'] if q['b'][2] < 2.5]; cn = max(CN, key=lambda q: (q['b'][1] - q['b'][0]), default=None); e = (cn['b'][0] + cn['b'][1]) / 2 if cn else (DR[0]['b'][0] + DR[0]['b'][1]) / 2 if DR else (main['x0'] + main['x1']) / 2; PT = [b for b in B if 4 < b['x1'] - b['x0'] < .3 * W and L0 + 4 < b['x0'] and b['x1'] < R0 - 4 and b['z1'] > main['z1'] + .8]; e = (PT[0]['x0'] + PT[0]['x1']) / 2 if PT and not cn else e; e = min(max(e, L0 + 3.), R0 - 3.); eb = max((b for b in B if b['x0'] < e < b['x1']), key=lambda b: b['f'], default=main); ew = min(eb['x1'] - eb['x0'] - 1., 5.2); e = min(max(e, eb['x0'] + ew / 2 + .4), eb['x1'] - ew / 2 - .4); top = min(3.1, FL - .5)
if not eb['glass']: DOORS[id(eb)] = [(e - ew / 2, e + ew / 2, 0., top)]
for b in B:
    f = Frame((0, -b['f']), (1, 0), (0, -1)); x0, x1, z1 = b['x0'], b['x1'], b['z1']; y0 = -b['f']; back = DEP if b['f'] <= fmin + .8 else YB + .3; rw = [dict(r, w=[w for w in r['w'] if not covered(b, *w, r['z0'] + .2)]) for r in b['rows'] if r['z1'] < z1 - .15]; rw = [r for r in rw if r['w']]; sw = rw or [dict(r) for r in main['rows'] if r['z1'] < z1 - .5]; holes = facade(f, x0, x1, z1, rw, b['wall'], b, True); par = .95 if z1 > 5 else .5; zr = z1 - par
    # sides: the same floors, windows in an even step; only where the side is free
    for x, u, n in ((x0, (0, 1), (-1, 0)), (x1, (0, 1), (1, 0))):
        g = Frame((x, y0), u, n); L = back - y0; o = [q for q in B if q is not b and abs((q['x1'] if n[0] < 0 else q['x0']) - x) < .6 and q['z1'] >= z1 - .5 and q['f'] >= b['f'] - .6]; wd = sorted(w[1] - w[0] for r in sw for w in r['w'])[len([w for r in sw for w in r['w']]) // 2] if sw else 1.5; wd = min(wd, 2.4); st = max(wd * 1.9, 3.); k = int((L - 1.2) / st)
        if L < 1.: continue
        sr = [dict(z0=r['z0'], z1=r['z1'], w=[[L / 2 + (i - (k - 1) / 2) * st - wd / 2, L / 2 + (i - (k - 1) / 2) * st + wd / 2] for i in range(k)]) for r in sw] if k and L > 4.5 and not o and not PANEL else []; hs_ = facade(g, 0, L, z1, sr, b['wall'], dict(b, fields=[], glass=[], ribs=None))
        if L > 8 and not PANEL: [tube(G, g.p(s, .1, .09), g.p(s, z1 - .4, .09), .055, 'pipe', 8) for s in (.35, L - .5)]
        for h in hs_:
            if R.random() < .10 and TY not in ('Church', 'Temple') and h[2] > 1.4: place(kit('ac unit', 'polyhaven/models/exterior_aircon_unit', width=.9, only=lambda o: 'rust' not in o.name.lower()), at(g, h[0] + .5, h[2] - .95, .26)); [g.block(G, h[0] + .5 + q - .02, h[0] + .5 + q + .02, h[2] - .72, h[2] - .68, 0, .45, 'metal_dark', .5, True) for q in (-.3, .3)]
    V.face([(x0, back, -.3), (x1, back, -.3), (x1, back, z1), (x0, back, z1)][::-1], b['wall']); V.face([(x0, y0, zr), (x1, y0, zr), (x1, back, zr), (x0, back, zr)], 'roof')
    t = .22; [V.face(p, b['wall']) for p in ([(x0, y0 + t, zr), (x1, y0 + t, zr), (x1, y0 + t, z1), (x0, y0 + t, z1)][::-1], [(x0 + t, y0, zr), (x0 + t, back, zr), (x0 + t, back, z1), (x0 + t, y0, z1)], [(x1 - t, y0, zr), (x1 - t, back, zr), (x1 - t, back, z1), (x1 - t, y0, z1)][::-1], [(x0, back - t, zr), (x1, back - t, zr), (x1, back - t, z1), (x0, back - t, z1)])]
    big = A.get('roof_edge') == 'thick slab that sticks out like a roof edge' or any(q['z1'] - q['z0'] > .5 for q in []); ov = .55 if big and b is main else .07; [G.box(*q, z1 - (.02 if not big else .16), z1 + (.07 if not big else .10), 'trim' if big and b is main else 'coping', .5) for q in ((x0 - ov, x1 + ov, y0 - ov, y0 + t + .05), (x0 - ov, x1 + ov, back - t - .05, back + ov), (x0 - ov, x0 + t + .05, y0, back), (x1 - t - .05, x1 + ov, y0, back))]
    if A.get('floor_ledges') == 'yes' or len(rw) > 5 and not b['ribs']:      # slab edges, they give the front depth
        for r in rw: z = r['z0'] - .32; z > 1 and [f.block(G, q[0], q[1], z - .07, z + .07, 0, .30, b['wall'], .5, True) for q in cuts((x0, x1, z - .07, z + .07), [(o['x0'], o['x1'], 0, o['z1']) for o in B if o['f'] > b['f'] + .5])]
    if b['ribs']:
        q = b['ribs']; n = paint('ribs' + (q['col'] or b['col'])[1:], q['col'] or b['col']) if q['col'] and TY != 'x' else b['wall']; dp = .22 if q['w'] > .55 else .5
        for x in q['x']: [f.block(V, x - q['w'] / 2, x + q['w'] / 2, c[2], c[3], 0, dp, n, .5, True) for c in cuts((x - .05, x + .05, max(0, q['z0']), min(z1 - .02, q['z1'])), [(o['x0'], o['x1'], 0, o['z1'] - .05) for o in B if o['f'] > b['f'] + .5] + DOORS.get(id(b), []) + SB(b))]
        if q['w'] < .75 and len(rw) > 3 and not q['col']:      # ribs and slab edges together: deep boxes around the windows
            for r in rw: [f.block(G, c[0], c[1], c[2], c[3], 0, .42, b['wall'], .5, True) for z in (r['z0'] - .14, r['z1'] + .30) for c in cuts((x0, x1, z - .06, z + .06), [(o['x0'], o['x1'], 0, o['z1']) for o in B if o['f'] > b['f'] + .5]) if z > q['z0'] - .5]
    if z1 > 6 and not PANEL and not b['glass']: [f.block(G, q[0], q[1], .0, .55, 0, .035, 'plinth', .5, True) for q in cuts((x0, x1, 0., .55), holes)]
    zz = z1 + .05
    for q in F['seen']['railing']:      # railing on the terrace of a lower block
        if abs(q['b'][2] - z1) < 1.1 and q['b'][1] > x0 and q['b'][0] < x1 and b['f'] > fmin + 1: rail(G, f, max(x0 + .1, q['b'][0]), min(x1 - .1, q['b'][1]), zz, zz + .9, -.05, False)
    b['zr'] = zr; b['back'] = back
for b in B:      # air conditioners where the photo shows them (one under a window each)
    f = Frame((0, -b['f']), (1, 0), (0, -1)); seen = [q for q in F['seen']['ac'] if q['lay'] == b['lev'] and b['x0'] < q['b'][0] < b['x1'] and q['b'][2] < b['z1'] - 1]
    for q in seen[:14]: w = min(((abs((w[0] + w[1]) / 2 - q['b'][0]) + abs(r['z0'] - q['b'][3]), w, r) for r in b['rows'] for w in r['w']), default=None, key=lambda t: t[0]); s, z = (w[1][0] + .5, w[2]['z0'] - .95) if w and w[0] < 3 else (q['b'][0], q['b'][2]); covered(b, s, s, z) or (place(kit('ac unit', 'polyhaven/models/exterior_aircon_unit', width=.9, only=lambda o: 'rust' not in o.name.lower()), at(f, s, z, .26)), [f.block(G, s + q - .02, s + q + .02, z + .23, z + .27, 0, .45, 'metal_dark', .5, True) for q in (-.3, .3)], tube(G, f.p(s + .45, z + .3, .05), f.p(s + .45, z - 2.2, .03), .018, 'white', 6))
# entrance: glass doors, roof on pillars, steps
f = Frame((0, -eb['f']), (1, 0), (0, -1)); fr = eb['f']; po = 4.2 if W > 18 else 2.6; pw = ew / 2 + (1.6 if W > 18 else .5); ct = min(max(top + .55, 3.55), eb['z1'] - .6) if eb['z1'] > 4.6 else eb['z1'] - .1
if id(eb) in DOORS: glass_front(G, f, DOORS[id(eb)][0], 'lobby', 1.3, 5.)
cc = paint('porch' + main['col'][1:], main['col'], AGE * .8); x0_, x1_ = max(L0 - 1, e - pw), min(R0 + 1, e + pw); f.block(V, x0_, x1_, ct, ct + .55, 0, po, cc, .5, True); f.block(G, x0_ - .06, x1_ + .06, ct + .52, ct + .60, -.02, po + .06, 'trim', .5, True); V.face([f.p(x0_, ct - .001, 0), f.p(x1_, ct - .001, 0), f.p(x1_, ct - .001, po), f.p(x0_, ct - .001, po)], 'soffit'); stain(Z, f, x0_, x1_, ct + .52, .30, [], 'st_top', po + .004)
for x in (x0_ + .45, x1_ - .45): f.block(V, x - .22, x + .22, 0, ct, po - .75, po - .31, cc, .5, True); f.block(G, x - .25, x + .25, 0, .5, po - .78, po - .28, 'plinth', .5, True)
[f.block(G, x - .28, x + .28, ct - .02, ct - .005, po * .45, po * .45 + .56, 'lamp') for x in (e - pw * .45, e + pw * .45)]; [f.block(G, x0_ - .1, x1_ + .1, 0 if not i else .0, .15 * (3 - i), 0, po - .1 + i * .32, 'steps', .5, True) for i in range(3)]; place(kit('camera', 'polyhaven/models/security_camera_01', height=.24), at(f, x0_ + .9, ct - .3, po + .16))
# signs as real boards or letters
def words(t, f, s, z, w, h, d, col, name='name letters'):
    """real 3D letters: middle at s, lower edge z, not wider than w, not higher than h"""
    c = bpy.data.curves.new(name, 'FONT'); c.body = t; c.font = FO; c.size = 1.; c.extrude = .04; c.align_x = 'CENTER'; o = bpy.data.objects.new(name, c); sc.collection.objects.link(o); bpy.context.view_layer.update(); k = min(w / max(.1, o.dimensions.x), h / .73); n = 'let' + col[1:]; n in S or S.__setitem__(n, plain(n, col, .4, vary=.05)); c.materials.append(S[n]); o.matrix_world = at(f, s, z + (h - .73 * k) / 2, d) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Scale(k, 4); return k * .73
FO = bpy.data.fonts.load(r'C:\Windows\Fonts\arialbd.ttf'); NM = J['name'].split(',')[0].split('(')[0].split('/')[0].replace('Government ', 'Govt. ').strip().upper(); NAMED = False; BIG = max((s for s in F['signs'] if not s['logo'] and (s['b'][1] - s['b'][0]) > 2.6 * (s['b'][3] - s['b'][2]) and (s['b'][1] - s['b'][0]) > 4), key=lambda s: (s['b'][1] - s['b'][0]) * (s['b'][3] - s['b'][2]), default=None)
LT = {}; q_ = f'{WORK}/{ID}/signs/letters.json'; LT = json.load(open(q_, encoding='utf-8-sig')) if os.path.exists(q_) else {}; LET = []
for s in F['signs']:
    b = next((b for b in sorted(B, key=lambda b: -b['f']) if b['lev'] == s['lay'] and b['x0'] - .5 < (s['b'][0] + s['b'][1]) / 2 < b['x1'] + .5), None)
    if not b or s['b'][3] > b['z1'] + 1 or s['kind'] == 'not a sign': continue
    g = Frame((0, -b['f']), (1, 0), (0, -1)); s0, s1, z0, z1 = s['b']; w, h = s1 - s0, z1 - z0
    if s is BIG:      # the big board carries the name
        bg = s['bg'] or '#23407c'; S['sg_big'] = clad('sg_big', pho(bg), .35, 0, .02, .15, '#3a3a3a', .3); g.block(G, s0, s1, z0, z1, .02, .2, 'metal_dark', .5, True); g.block(G, s0 + .05, s1 - .05, z0 + .05, z1 - .05, .19, .215, 'sg_big', .5, True); words(NM, g, (s0 + s1) / 2, z0 + h * .2, w * .9, h * .6, .24, '#f2f2ee' if lum(bg) < 150 else '#1d3f77'); NAMED = True; continue
    if s['kind'] == 'letters' and s['lines'] and LT.get(f"{s['n']}_0"):
        for i, l in enumerate(s['lines']): x = l['box'] if l['box'][2] - l['box'][0] > 60 and l['box'][3] - l['box'][1] > 60 else [60, 100, 940, 900]; LT.get(f"{s['n']}_{i}") and LET.append((f"{s['n']}_{i}", g, s0 + w * x[0] / 1000, z1 - h * x[3] / 1000, w * (x[2] - x[0]) / 1000, h * (x[3] - x[1]) / 1000, .06, l['colour']))
    elif os.path.exists(f"{WORK}/{ID}/signs/{s['n']}.png"): n = f"sign_{s['n']}"; S[n] = signm(n, f"{WORK}/{ID}/signs/{s['n']}.png", 0., .45); board(G, g, s0, s1, z0, z1, str(s['n']), .02, .2, min(.05, h * .05), 'metal_dark')
NAMED or words(NM, f, e, ct + .09, x1_ - x0_ - .4, .34, po + .04, '#1d3f77' if near_white(main['col']) else '#5a2417')
# what stands on Indian roofs
rb = max(B, key=lambda b: (b['x1'] - b['x0']) * (b['back'] + b['f'])); x0, x1, y0, y1, zr = rb['x0'], rb['x1'], -rb['f'], rb['back'], rb['zr']
if x1 - x0 > 12 and y1 - y0 > 7 and TY not in ('Church', 'Temple', 'Mosque'):
    sx, sy = x0 + (x1 - x0) * R.uniform(.55, .7), y0 + (y1 - y0) * .5; V.box(sx, sx + 5, sy, min(y1 - .5, sy + 4.5), zr, zr + 3., rb['wall']); G.box(sx - .25, sx + 5.25, sy - .25, min(y1 - .3, sy + 4.7), zr + 3., zr + 3.15, 'coping'); stain(Z, Frame((sx, sy), (1, 0), (0, -1)), 0, 5, 3. + zr, 2., [], 'st_top', .01); stain(Z, Frame((sx, sy), (0, 1), (-1, 0)), 0, 3.5, 3. + zr, 2., [], 'st_top', .01)
    tk = kit('water tank', 'lib/tank_black.blend', height=1.75); [(G.box(sx - 2.2 - i * 1.7, sx - .8 - i * 1.7, sy + .4, sy + 1.8, zr, zr + 1.3, 'slab'), place(tk, Matrix.Translation((sx - 1.5 - i * 1.7, sy + 1.1, zr + 1.3)) @ Matrix.Rotation(R.uniform(0, 6), 4, 'Z'))) for i in range(2 + (W > 40) * 2)]; place(kit('dish', 'lib/dish1.blend', height=1.5), Matrix.Translation((sx + 2, sy + 1.4, zr + 3.15)) @ Matrix.Rotation(-.5, 4, 'Z'))
    if W > 24: sp = kit('solar', 'blenderkit/kit_3_6kw_solar_panels_structure_1b40'); [place(sp, Matrix.Translation((x0 + (x1 - x0) * .16 + i * 6.6, y0 + (y1 - y0) * .55, zr))) for i in range(int((x1 - x0) * .3 / 6.6))]
place(kit('power box', 'polyhaven/models/utility_box_02', height=1.3), Matrix.Translation((R0 - 1.6, -eb['f'] - 1.2 if eb['x1'] > R0 - 3 else YB - 1.5, 0)))
# ---------------------------------------------------------------- finish
[M.done(S) for M in (V, G, Z) if M.f]; finish_sheets(S); lm = {}
for k, g, s0, z0, w, h, d, c in LET:
    X_ = [p[0] for l in LT[k] for p in l]; Y_ = [p[1] for l in LT[k] for p in l]; r = (max(X_) - min(X_)) / max(1e-6, max(Y_) - min(Y_)); w1 = min(w, h * r); c in lm or lm.__setitem__(c, plain('let_' + c, alb(c, .85), .35, vary=.04)); letters('letters', LT[k], lm[c], S['alu_grey'], g, s0 + (w - w1) / 2, z0 + (h - w1 / r) / 2, w=w1, thick=.07, d=d)
ST = dict(placed=len(bpy.data.objects), stored=len({o.data.name for o in bpy.data.objects if o.type == 'MESH'}), faces=sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), own=sum(len(m.polygons) for m in {o.data for o in bpy.data.objects if o.type == 'MESH'}), kit={k: v for k, v in COUNT.items() if k.startswith('kit')}); print('RESULT', json.dumps(ST)); dump(ST, D + '/built.json')
col = bpy.data.collections.new('building'); sc.collection.children.link(col); [(sc.collection.objects.unlink(o), col.objects.link(o)) for o in list(sc.collection.objects)]
if not QUICK: bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f'{D}/model.blend', compress=True)
import scene; P = dict(camera=F['camera'], size=F['size'], fence=F.get('fence')); scene.make(dict(P=P, S=S, EXT=(L0, R0, H, DEP), YF=YF - po, R=R, PETROL=False, SHOP=False, QUICK=QUICK, GPU=GPU, PLANT=[], Q=[dict(k='door', b=[e - 2, e + 2, 0, 3])], D=D, ROOT=ROOT, H=H))
