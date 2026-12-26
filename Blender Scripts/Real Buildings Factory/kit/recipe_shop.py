"""Recipe: a street shop from its line in shops.json. Runs inside build.py"""
C = json.load(open(HERE + '/shops.json', encoding='utf-8'))[ID]; LT = json.load(open(HERE + '/shopsigns/letters.json', encoding='utf-8-sig')); LET = []; X = C.get('x', []); has = lambda k: X.count(k)
w, n, g_, UP, ST_ = C['w'], C['n'], C.get('g', 3.6), 3.4, C.get('st', 1); ZB = .15 * ST_; dz = max(0., ZB - .45); g_ += dz; f = FR(0.); L0, R0, YF, YB = 0., w, 0., 0.; roof = C.get('roof'); DEP = C.get('dp', min(16., max(9., w * .7))); up = C.get('up') or [None]
H = g_ + (n - 1) * UP + (.95 if n > 1 else C.get('par', .8)) if roof not in ('tiles', 'gable', 'slab') else g_ + (n - 1) * UP + .15; skin = C.get('skin'); sty = C.get('style', 'goods')
wall = 'wall' + C['wall'][1:]; c_ = pho(C['wall']) if not near_white(C['wall']) else C['wall']
S[wall] = clad(wall, c_, .32, .15, .05, AGE * .35, '#55565a', .2) if skin == 'panel' else scan(wall, 'k_brick', None, k=.95, bump=.8, dirt=AGE * .3, dcol='#3b362f') if skin == 'brick' else scan(wall, 'k_stone', c_, k=.8, bump=.4, dirt=AGE * .3) if skin == 'stone' else scan(wall, 'planks', c_, k=.8, bump=.6, dirt=AGE * .3) if skin == 'wood' else scan(wall, 'k_stucco', c_, dirt=AGE * .25, k=.5, bump=.55, macro=.3, size=2.2, dcol='#57524a')
side_ = 'side'; S[side_] = scan(side_, 'k_stucco', pho('#cfc8b8') if skin else c_, dirt=AGE * .35, k=.5, bump=.55, macro=.3, size=2.2, dcol='#57524a'); col_ = lambda h, r=.35, m=.1: S.get('c' + h[1:]) and 'c' + h[1:] or (S.__setitem__('c' + h[1:], clad('c' + h[1:], h, r, m, .04, .16, '#4a4a48', .25)) or 'c' + h[1:])
if C.get('frame'): S['mull'] = plain('mull', C['frame'], .4)
hi = lambda z: z + dz
# ---------------------------------------------------------------- openings of the ground floor
WG = dict(G=1., D=.85, O=1., S=1., W=.7, P=.62, B=1., A=1.); pier = .22 if skin == 'panel' else .34; tot = sum(WG[k] for k in C['fr']); x = .12; OPN = []
for k in C['fr']: q = (w - .24) * WG[k] / tot; OPN.append((k, x + pier / 2, x + q - pier / 2)); x += q
low = [hi(q[1]) for q in C['sg'] if q[1] < C.get('g', 3.6) + .5 and q[2] > .45 * w] + [hi(q[3]) - .2 for q in C['lt'] if q[3] < C.get('g', 3.6) + .5]; zt = max(ZB + 2.35, min(low + [g_ - .3]) - .08); e = next(((a + b) / 2 for k, a, b in OPN if k in 'DOA'), w / 2); po = .4 + ST_ * .32
HL = [(a, b, ZB + (.8 if k == 'B' else 0), zt) for k, a, b in OPN if k in 'GDOSBA']; UPH = []; LED = []
if roof in ('tiles', 'gable') and zt > H - .5: zt = H - .5; HL = [(a, b, c, zt) for a, b, c, _ in HL]
# ---------------------------------------------------------------- upper floors
kind = up[0]; FLZ = [g_ + UP * i for i in range(n - 1)]; hu = H - g_
def windows_(z, sw=1.55, sh=1.3, gap=2.7, a=.5, b=None, s0=1.0): b = b or w - a; m = max(1, int((b - a) / gap)); st = (b - a) / m; return [(a + st * (i + .5) - sw / 2, a + st * (i + .5) + sw / 2, z + s0, z + s0 + sh) for i in range(m)]
WN = []
if kind in ('win', 'deco'): WN = [q for z in FLZ for q in windows_(z)]
elif kind in ('winband', 'winblock'): WN = [q for z in FLZ for m in [max(2, round((w - 1.) / 1.7))] for q in [(.5 + (w - 1.) * i / m + .03, .5 + (w - 1.) * (i + 1) / m - .03, z + .95, z + 2.35) for i in range(m)]]
elif kind == 'tallwin': UPH = [(a, b, g_ + .7, H - 1.3) for m in [max(3, round(w / 3.4))] for a, b in [(w * i / m + .7, w * (i + 1) / m - .7) for i in range(m)]]
elif kind == 'glass': UPH = [(.55, w - .55, g_ + .15, H - 1.7)]
elif kind == 'shopwin': UPH = [(.8, w * .33, g_ + .6, H - 1.7), (w * .37, w * .63, g_ + .6, H - 1.7), (w * .67, w - .8, g_ + .6, H - 1.7)]
elif kind == 'glasstop': UPH = [(.3, w - .3, g_ + UP - .1, H - .8)]
elif kind == 'trends': UPH = [(w * .30, w - .3, g_ + .1, H - .6)]
elif kind == 'balcony': UPH = [(.35, w - .35, z + .02, z + 2.75) for z in FLZ]
elif C.get('mid') == 'glass': UPH = [(w * .04, w * .52, g_ + .8, g_ + 2.5), (w * .56, w * .96, g_ + .8, g_ + 2.5)]
holes = HL + UPH + WN
if kind == 'slats': S['back'] = plain('back', up[2], .5); V.face(f.quad(0, w, zt, H, -.02), 'back'); holes_ = holes + [(0, w, zt, H)]
else: holes_ = holes
if skin == 'panel': panels(V, f, lines(0, w, 1.22), lines(0, H, 1.05), wall, [tuple(h) for h in holes_], .012, .03, .003, R)
else: [V.face(f.quad(*q), wall) for q in cuts((0, w, -.05, H), holes_)]
[window_at(f, *q, wall) for q in WN]
for a, b, c, d in UPH + HL:      # depth of the openings
    for P in ([f.p(a, c, 0), f.p(a, c, -.25), f.p(a, d, -.25), f.p(a, d, 0)], [f.p(b, c, 0), f.p(b, c, -.25), f.p(b, d, -.25), f.p(b, d, 0)], [f.p(a, d, 0), f.p(b, d, 0), f.p(b, d, -.25), f.p(a, d, -.25)], [f.p(a, c, 0), f.p(b, c, 0), f.p(b, c, -.25), f.p(a, c, -.25)]): V.face(P, wall)
poster = lambda k: S.get(f'sign_po{k}') and f'po{k}' or (S.__setitem__(f'sign_po{k}', signm(f'sign_po{k}', f'{HERE}/shopsigns/poster{k}.png', .1, .35)) or f'po{k}'); PK = dict(cloth=[0, 1, 2, 3], gems=[4, 0, 4, 1], food=[5, 6, 6, 5], goods=[7, 2, 3, 1], lobby=[1, 2, 3, 7])[sty]
def hang(a, z, h, d=.04, k=None): board(G, f, a, a + h * .70, z, z + h, poster(R.choice(PK) if k is None else k), d - .03, d, .03, 'metal')
if kind in ('winband', 'winblock', 'win') and n > 1 and roof is None: [f.block(G, .02, w - .02, z - .12, z + .06, 0, .32 if kind == 'winblock' else .16, wall, .5, True) for z in FLZ]; LED += [(.02, w - .02, z, .3) for z in FLZ]
if kind == 'win' and skin != 'panel': [(f.block(G, a - .15, b + .15, d + .06, d + .13, 0, .48, 'trim', .5, True), LED.append((a - .15, b + .15, d + .1, .48))) for a, b, c, d in WN]
if kind == 'winblock': [f.block(G, .3, w - .3, z + 2.36, z + 2.95, 0, .42, col_(up[1]), .5, True) for z in FLZ]; [f.block(G, w * (i / 3) - .2, w * (i / 3) + .2, g_, H - .3, 0, .38, wall, .5, True) for i in (1, 2)]
elif kind == 'tallwin': [f.block(V, w * i / m - .28, w * i / m + .28, g_, H - .6, 0, .35, wall, .5, True) for m in [max(3, round(w / 3.4))] for i in range(m + 1) if 0 <= w * i / m <= w]
elif kind == 'deco': a, b = w * .39, w * .61; V.box(a, b, -.7, 4., g_ - .4, H + 1.7, wall); [f.block(G, s - .12, s + .12, g_ + .3, H + 1.2, .7, .95, 'trim', .5, True) for s in (a + .5, (a + b) / 2, b - .5)]; [f.block(G, a + .7 + i * (b - a - 1.4) / 2 - .02, a + .7 + (i + 1) * (b - a - 1.4) / 2 - .24, z + .6, z + 2.5, .70, .73, 'glass_f', .5, True) for z in FLZ for i in (0, 1)]; f.block(G, a - .15, b + .15, H + 1.7, H + 1.85, -4.2, .85, 'trim', .5, True); [f.block(G, 0, w, z, z + .12, 0, .22, 'trim', .5, True) for z in FLZ + [H - .5]]
elif kind == 'stripes':
    C2 = up[1:]; z0 = zt + .9; h_ = (H + .5 - z0) / len(C2)
    for i, c in enumerate(C2): f.block(G, -.15, w + .15, z0 + i * h_, z0 + (i + 1) * h_ - .02, 0, .5 + .16 * i, col_(c), .5, True)
elif kind == 'slats': m = int(w / .34); [f.block(G, .1 + i * (w - .2) / m, .1 + i * (w - .2) / m + .11, zt + 1.0, H + .25, .02, .30, col_(up[1]) if (i * 7) % 9 < 6 else 'metal_dark', .5, True) for i in range(m)]; [f.block(G, 0, w, z, z + .1, 0, .12, 'metal_dark', .5, True) for z in (zt + 1.05, H)]
elif kind == 'balcony':
    for z in FLZ:
        cb = col_(up[1]) if len(up) > 2 else wall; f.block(V, 0, w, z - .22, z + .02, -2., .55, cb, .5, True); q = Frame((0, 1.9), (1, 0), (0, -1)); m = max(2, round(w / 3.6)); hb = [(w * i / m + .5, w * i / m + 1.45, z, z + 2.2) for i in range(m)]; hw = [(w * i / m + 1.75, min(w * (i + 1) / m - .35, w * i / m + 3.2), z + .9, z + 2.2) for i in range(m)]; [V.face(q.quad(*k), side_) for k in cuts((0, w, z, z + UP), hb + hw)]; [window_at(q, *k, side_) for k in hw]; [q.block(G, a, b, c, d, -.12, -.06, 'wood', .5, True) for a, b, c, d in hb]; V.face([f.p(.35, z + 2.755, 0), f.p(w - .35, z + 2.755, 0), f.p(w - .35, z + 2.755, -1.9), f.p(.35, z + 2.755, -1.9)], 'soffit')
        if len(up) > 2: f.block(G, .1, w - .1, z + .02, z + .95, .40, .50, col_('#f2f0ea'), .5, True)
        else: rail(G, f, .1, w - .1, z + .02, z + 1., .48, False)
        for k in range(R.randint(1, 3)): xx = R.uniform(1, w - 2); f.block(G, xx, xx + R.uniform(.5, .9), z + .35, z + 1.02, .49, .52, R.choice(['g_red', 'g_blue', 'g_white', 'g_yellow', 'g_pink']), .5, True)
elif kind == 'glass': a, b, c, d = UPH[0]; glass_front(G, f, UPH[0], 'cloth', 1.5, 4.); frame4(G, f, a - .25, b + .25, c - .2, d + .25, .25, 0, .28, col_(up[1])); [f.block(G, s - .1, s + .1, c, d, 0, .2, col_(up[1]), .5, True) for s in [a + (b - a) * i / 4 for i in (1, 2, 3)]]
elif kind == 'clad' and C.get('mid') == 'glass': pass
elif kind == 'ship': m = int((H - zt - 1.) / .36); [f.block(G, .02, w - .02, zt + .9 + i * .36, zt + .9 + i * .36 + .33, .0, .07, wall, .5, True) for i in range(m)]
elif kind == 'banners':
    for i, z in enumerate(FLZ):
        m = max(4, round(w / 3.4)); [f.block(G, w * k / m + .06, w * (k + 1) / m - .06, z + .1, z + UP - .45, .02, .08, col_(up[1 + i % 2]), .5, True) for k in range(m)]
        for k in range(m): (k + i) % 2 == 0 and hang(w * (k + .5) / m - .95, z + .22, 2.6, .12) or f.block(G, w * k / m + .4, w * (k + 1) / m - .4, z + 1.2, z + 1.5, .08, .10, 'g_white', .5, True)
elif kind == 'trends':
    f.block(G, .1, w * .29, g_ + .1, H - .5, 0, .10, col_('#b3202c'), .5, True); hang(w * .05, g_ + .6, H - g_ - 1.8, .14, 0); [G.hexa(*[face(f, [f.p(w * .31 + i * 1.5, H - 3.2, d), f.p(w * .31 + i * 1.5 + .5, H - 3.2, d), f.p(w * .31 + i * 1.5 + 1.4, H - .4, d), f.p(w * .31 + i * 1.5 + .9, H - .4, d)]) for d in (.16, .06)], col_('#f1f0ec') if i % 2 else col_('#1b1c1e'), .5, True) for i in range(int(w * .62 / 1.5))]
elif kind == 'shopwin': [frame4(G, f, a - .14, b + .14, c - .14, d + .14, .14, 0, .12, 'g_white') for a, b, c, d in UPH]
elif kind == 'glasstop': f.block(G, .1, w - .1, g_ - .1, g_ + UP - .25, .02, .16, col_('#8d979c'), .5, True)
for q in UPH: kind in ('tallwin', 'shopwin', 'glasstop', 'trends', 'clad') and glass_front(G, f, q, 'cloth' if kind == 'shopwin' else 'lobby', 1.4, 3.8)
# ---------------------------------------------------------------- ground floor
FLO = 'in_floor' if sty in ('gems', 'lobby', 'cloth') else 'steps'
for k, a, b in OPN:
    if k in 'GDB':
        z0 = ZB + (.8 if k == 'B' else 0); glass_front(G, f, (a, b, z0, zt), sty, .95 if k == 'D' else 1.6, 5.5 if w > 7 else 4.)
        if k == 'D': m = (a + b) / 2; [tube(G, f.p(m + s * .12, ZB + .75, .07), f.p(m + s * .12, ZB + 1.55, .07), .018, 'metal', 8) for s in (-1, 1)]; frame4(G, f, a - .06, b + .06, ZB, zt + .06, .07, 0, .06, 'mull')
        if k == 'G' and C.get('tint'): f.block(G, a + .05, b - .05, ZB + .02, ZB + .55, -.055, -.05, col_(C['tint']), .5, True)
        if k == 'G' and R.random() < .35: hang(a + .15, ZB + .75, 1.15, -.05)
    elif k == 'O': shop_bay(f, a, b, zt, 'open', sty, 5., ZB)
    elif k == 'S': shop_bay(f, a, b, zt, 'shut', sty, 3., ZB)
    elif k == 'P': f.block(G, a, b, ZB + .3, zt - .1, 0, .04, 'metal', .5, True); h = min(zt - ZB - .7, (b - a - .2) / .70); hang((a + b) / 2 - h * .35, ZB + .5, h, .08)
    elif k == 'A':      # round arch with a wooden door
        arch_plate(f, a, b, ZB, zt, wall, True, .3); f.block(G, a, b, ZB, zt, -.34, -.28, 'wood', .5, True); [f.block(G, s - .02, s + .02, ZB, zt, -.28, -.26, 'dark', .5, True) for s in [a + (b - a) * i / 4 for i in range(5)]]; moulding(f, a - .3, b + .3, zt + .25, 0, 'trim', .7); [f.block(G, s - .16, s + .16, 0, zt + .2, 0, .18, 'trim', .5, True) for s in (a - .32, b + .32)]
f.block(G, 0, w, -.05, ZB, -.2, .05, 'plinth', .5, True); f.block(G, .1, w - .1, ZB - .02, ZB, -5.4, .3, FLO, .5, True)
a_, b_ = (0, w) if ST_ < 3 else (max(.3, e - max(2.2, w * .17)), min(w - .3, e + max(2.2, w * .17))); ST_ and [f.block(G, a_, b_, 0, .15 * (ST_ - i), 0, .4 + i * .32, 'steps', .5, True) for i in range(ST_)]
if ST_ >= 3:      # raised floor: walls beside the stairs and railings
    for a, b in ((0, a_), (b_, w)): b - a > .4 and (f.block(V, a, b, 0, ZB, 0, 1.6, side_, .5, True), f.block(G, a, b, ZB, ZB + .06, 0, 1.66, 'steps', .5, True), rail(G, f, a + .05, b - .05, ZB + .06, ZB + .98, 1.6, False))
    po = max(po, 1.8)
    for s in (a_ + .05, b_ - .05): p, q = f.p(s, ZB + .95, .3), f.p(s, .95, .4 + ST_ * .32); tube(G, p, q, .025, 'metal', 8); [tube(G, (p[0], p[1] + (q[1] - p[1]) * i / 3, (p[2] + (q[2] - p[2]) * i / 3) - .95), (p[0], p[1] + (q[1] - p[1]) * i / 3, p[2] + (q[2] - p[2]) * i / 3), .018, 'metal', 6) for i in range(4)]
if C.get('band'): z0 = min([hi(q[3]) for q in C['lt'] if q[3] < C.get('g', 3.6) + 1.6] + [zt + .32]) - .24; bh = C.get('bh', max([hi(q[3]) + q[5] for q in C['lt'] if q[3] < C.get('g', 3.6) + 1.2] + [z0 + .9]) + .2 - z0); f.block(G, .02, w - .02, z0, z0 + bh, 0, .20, col_(C['band']), .5, True); f.block(G, 0, w, z0 - .05, z0, 0, .24, 'metal', .5, True); BZ = (z0, z0 + bh)
else: BZ = (0, 0)
if C.get('portal'): x_ = w * C.get('px', .3); hw = max(1.4, w * .10); q = col_(C['portal']); f.block(G, x_ - hw - .45, x_ - hw, 0, zt + .9, 0, 1.1, q, .5, True); f.block(G, x_ + hw, x_ + hw + .45, 0, zt + .9, 0, 1.1, q, .5, True); f.block(G, x_ - hw, x_ + hw, zt + .35, zt + .9, 0, 1.1, q, .5, True); lamps(f, x_ - hw, x_ + hw, zt + .35, .2, 1., 1.2)
if has('awnband'): f.block(G, 0, w, zt - .02, zt + .06, 0, .9, 'g_dark', .5, True)
# ---------------------------------------------------------------- signs
FS = Frame((0, -1.30), (1, 0), (0, -1)) if roof == 'slab' else Frame((0, -1.02), (1, 0), (0, -1)) if roof == 'gable' else Frame((0, -.98), (1, 0), (0, -1)) if roof == 'tiles' else Frame((0, -.60), (1, 0), (0, -1)) if kind == 'balcony' else f      # where a roof sticks out the sign hangs in front of it
for m, z, ww, hh, bg, nm in C['sg']:
    z = hi(z); f_ = FS if (roof and (z + hh > zt + .2 or roof == 'slab') and nm != 'P184_0' or kind == 'balcony' and z + hh > FLZ[0] - .25 and z < FLZ[0] + .2) else f; z = H - .32 if roof == 'slab' and ww > .5 * w else z; S['sign_' + nm] = signm('sign_' + nm, f'{HERE}/shopsigns/{nm}.png', .10, .34); a = min(max(.02, m * w - ww / 2), w - ww - .02) if ww < w else .02; d = .34 if ww > .75 * w and z < g_ + 1 else .30 if C.get('portal') or kind in ('slats',) else .22; board(G, f_, a, a + ww, z, z + hh, nm, .0, d, .035, 'metal_dark'); f_ is not f and roof != 'slab' and [tube(G, f_.p(s, z, .0), f_.p(s, max(0, z - 2.6), -.05), .025, 'metal_dark', 6) for s in (a + .1, a + ww - .1)]; has('lights') or z < g_ + 1 and ww > 4 and [(tube(G, f_.p(s, z + hh + .02, .1), f_.p(s, z + hh + .22, .75), .014, 'metal_dark', 6), f_.block(G, s - .07, s + .07, z + hh + .14, z + hh + .24, .68, .84, 'metal_dark', .5, True)) for s in [a + ww * (i + .5) / max(2, round(ww / 2.2)) for i in range(max(2, round(ww / 2.2)))]]
sk_ = dict(stripes=.5 + .16 * (len(up) - 1), slats=.32, ship=.09, banners=.14, trends=.18, glasstop=.18)
for k, (t, c, m, z, ww, hh, _, _2) in enumerate(C['lt']):
    z = hi(z); d = .21 if BZ[0] - .1 < z < BZ[1] else .5 + .16 * min(len(up) - 2, int((z + hh - (zt + .9)) / ((H + .5 - zt - .9) / (len(up) - 1)))) + .02 if kind == 'stripes' and z > zt + .8 else sk_.get(kind, .05) if z > zt + .8 else .05; f'{ID}_{k}' in LT and LET.append((f'{ID}_{k}', FS if roof and (z + hh > H - .1 if roof == 'slab' else z + hh > zt + .1) else f, m * w - ww / 2, z, ww, hh, d, c))
if C.get('logo'):
    q, c, m, z, r = C['logo']; z = hi(z); x_ = m * w; mt = col_(c); d = .21 if BZ[0] - .1 < z < BZ[1] else sk_.get(kind, .05) if z > zt + .8 else .05; el = lambda cx, cz, a, b, t=0., k=20: [(cx + a * math.cos(T2 * i / k) * math.cos(t) - b * math.sin(T2 * i / k) * math.sin(t), cz + a * math.cos(T2 * i / k) * math.sin(t) + b * math.sin(T2 * i / k) * math.cos(t)) for i in range(k)]
    if q == 'fan': [flat(f, 'logo', el(x_ + r * .52 * math.sin(t), z + r * .52 * math.cos(t), r * .13, r * .32, -t), [], d, d + .08, mt) for t in [math.radians(a) for a in (-78, -52, -26, 0, 26, 52, 78)]]
    elif q == 'oval': flat(f, 'logo', el(x_, z, r, r * .58, .12, 32), [el(x_, z, r * .86, r * .44, .12, 32)], d, d + .08, mt); [flat(f, 'logo', [(x_ + s * r * .34 - .05 * r, z - r * .34), (x_ + s * r * .34 + .08 * r, z - r * .34), (x_ + s * r * .22 + .08 * r, z + r * .34), (x_ + s * r * .22 - .05 * r, z + r * .34)], [], d, d + .08, mt) for s in (-1, 1)]
    elif q == 'star': flat(f, 'logo', [(x_ + (r if i % 2 else r * .55) * math.cos(T2 * i / 16), z + (r if i % 2 else r * .55) * math.sin(T2 * i / 16)) for i in range(16)], [], d, d + .08, mt)
    elif q == 'leaf': flat(f, 'logo', el(x_, z, r, r, 0, 36), [el(x_, z, r * .86, r * .86, 0, 36)], d, d + .08, mt); [flat(f, 'logo', el(x_ + s * r * .24, z + r * .06, r * .18, r * .52, -s * .5), [], d, d + .08, mt) for s in (-1, 1)]
    elif q == 'bear': [flat(f, 'logo', el(x_ + a * r, z + b * r, c2 * r, d2 * r), [], d, d + .08, mt) for a, b, c2, d2 in ((0, 0, .6, .55), (-.45, .5, .2, .2), (.45, .5, .2, .2), (0, -.62, .42, .3))]
    else: flat(f, 'logo', [(x_ - r * .6, z - r * .4), (x_ + r * .6, z - r * .4), (x_ + r * .75, z + r * .35), (x_ + r * .32, z), (x_, z + r * .55), (x_ - r * .32, z), (x_ - r * .75, z + r * .35)], [], d, d + .06, mt)
# ---------------------------------------------------------------- the other walls and the roof
for x, u, nn, k in ((0, (0, 1), (-1, 0), 0), (w, (0, 1), (1, 0), 1)):
    q = Frame((x, 0), u, nn); wr = [dict(z0=z + 1., z1=z + 2.3, w=[[DEP * (i + .5) / m - .7, DEP * (i + .5) / m + .7] for i in range(m)]) for z in FLZ for m in [max(1, int(DEP / 4.2))]] if kind in ('win', 'winband', 'winblock', 'balcony', 'tallwin', 'deco') else []; facade(q, 0, DEP, H, wr, side_, None, False)
V.face([(0, DEP, -.1), (w, DEP, -.1), (w, DEP, H), (0, DEP, H)][::-1], side_); WET.append(dict(f=f, x0=0, x1=w, z1=H, holes=holes_ + ([(0, w, 0, zt)] if skin else []), led=LED + [(q[0] * w - q[2] / 2, q[0] * w + q[2] / 2, hi(q[1]), .3) for q in C['sg']], b=None))
if roof == 'tiles': hip(0, w, 0, DEP, H, .50, .95, top=3.6)
elif roof == 'gable': pitched(0, w, 0, DEP, H, min(3.4, DEP * .28), 'rooftiles', .9, 'x'); [V.face(P, side_) for P in ([(0, 0, H), (0, DEP, H), (0, DEP / 2, H + min(3.4, DEP * .28))], [(w, 0, H), (w, DEP, H), (w, DEP / 2, H + min(3.4, DEP * .28))][::-1])]
elif roof == 'slab': G.box(-.4, w + .4, -1.3, DEP + .3, H, H + .24, 'coping', .5); G.box(-.44, w + .44, -1.34, -1.2, H - .1, H + .30, col_(C['two']) if C.get('two') else 'trim'); [column(x_, -1.05, ZB if ST_ >= 3 else 0, .15, H - (ZB if ST_ >= 3 else 0), 'trim', 'square') for x_ in [.2 + (w - .4) * i / max(2, round(w / 4.5)) for i in range(max(2, round(w / 4.5)) + 1)] if not (ST_ >= 3 and a_ < x_ < b_)]
else:
    zr = H - (.9 if n > 1 else .6); V.face([(0, 0, zr), (w, 0, zr), (w, DEP, zr), (0, DEP, zr)], 'roof'); t = .2; [V.face(P, side_) for P in ([(0, t, zr), (w, t, zr), (w, t, H), (0, t, H)][::-1], [(t, 0, zr), (t, DEP, zr), (t, DEP, H), (t, 0, H)], [(w - t, 0, zr), (w - t, DEP, zr), (w - t, DEP, H), (w - t, 0, H)][::-1], [(0, DEP - t, zr), (w, DEP - t, zr), (w, DEP - t, H), (0, DEP - t, H)])]; EG = col_(C['edge']) if C.get('edge') else 'coping'; bg_ = .5 if C.get('edge') else .06; [G.box(*q, H - (.3 if C.get('edge') else .02), H + .07, EG) for q in ((-bg_, w + bg_, -bg_, t + .04), (-.05, w + .05, DEP - t, DEP + .05), (-.05, t, 0, DEP), (w - t, w + .05, 0, DEP))]
    if w > 6: tk = kit('water tank', 'lib/tank_black.blend', height=1.6); G.box(w * .6, w * .6 + 1.5, DEP * .6, DEP * .6 + 1.5, zr, zr + 1.1, 'slab'); place(tk, Matrix.Translation((w * .6 + .75, DEP * .6 + .75, zr + 1.1))); place(kit('dish', 'lib/dish1.blend', height=1.3), Matrix.Translation((w * .25, DEP * .3, zr)) @ Matrix.Rotation(-.5, 4, 'Z')); n > 1 and (V.box(w * .1, w * .1 + 2.8, DEP - 4.2, DEP - .6, zr, zr + 2.5, side_), G.box(w * .1 - .2, w * .1 + 3., DEP - 4.4, DEP - .4, zr + 2.5, zr + 2.63, 'coping'))
# ---------------------------------------------------------------- life in front of the shop
yo = -(po + .5) if ST_ < 3 else -2.1; AS = {}; get = lambda k, q: AS.setdefault(q, asset(k, q)); fr2 = lambda q, x, y, z=0., t=0., s=1.: put(get('free', q), x, y, z, t, s); car = lambda q, x, y, z=0., t=0.: put(get('car', q), x, y, z, t); r = R.uniform; free_x = [q for q in [w * (i + .5) / max(3, int(w / 1.1)) for i in range(max(3, int(w / 1.1)))] if abs(q - e) > 1.3]
def spot(): return free_x.pop(R.randrange(len(free_x))) if free_x else r(.4, w - .4)
if has('ac'): u_ = kit('ac unit', 'polyhaven/models/exterior_aircon_unit', width=.9, only=lambda o: 'rust' not in o.name.lower()); [place(u_, at(f, s, z, .26 if s != -1 else .3)) for z in (FLZ[:1] or [H - 1.4]) for s in ([w * .12 + 1.2, w * .12 + 2.4][:1 + (w > 9)]) if not any(q[0] * w - q[2] / 2 < s < q[0] * w + q[2] / 2 and hi(q[1]) < z + .6 and hi(q[1]) + q[3] > z for q in C['sg'])] if kind not in ('balcony', 'clad', 'slats', 'stripes') else None
if has('plants'): [fr2(R.choice(['areca_pot', 'aloe_pot', 'arrowhead_pot', 'banana_pot']), spot(), yo + .3, 0 if ST_ < 3 else 0, r(0, 6), r(.8, 1.15)) for _ in range(3 * has('plants') + int(w / 6))]
if has('pots') or has('planters'): [(G.box(x_ - .3, x_ + .3, yo + .05, yo + .65, 0, .5, 'steps'), fr2('bush_leafy_a', x_, yo + .35, .45, r(0, 6), .4)) for x_ in [spot() for _ in range(3 + int(w / 6))]]
if has('hedge'): [(G.box(a, b, yo - .1, yo + .5, 0, .42, 'plinth'), [fr2(R.choice(['bush_leafy_a', 'bush_leafy_b']), a + .35 + i * .6, yo + .2, .35, r(0, 6), .42) for i in range(int((b - a - .3) / .6))]) for a, b in ((.2, a_ - .4 if ST_ >= 3 else e - 2.2), (b_ + .4 if ST_ >= 3 else e + 2.2, w - .2)) if b - a > 1.]
if has('hedge2'): [(f.block(V, a, b, 0, 1.0, 1.6, 1.8, wall, .5, True), f.block(G, a, b, 1.0, 1.08, 1.55, 1.85, 'steps', .5, True), [fr2('bush_leafy_b', a + .3 + i * .55, -1.45, .55, r(0, 6), .62) for i in range(int((b - a) / .55))]) for a, b in ((0, e - 1.3), (e + 1.3, w))]; po = max(po, 2.)
if has('signtower'): V.box(w * .84 - 1.4, w * .84 + 1.4, .3, 2.6, H - .2, H + 2.9, 'wood')
if has('tables'): [(lambda x_, y_: (turned(G, (x_, y_, 0), [(.22, 0), (.22, .02), (.03, .04), (.03, .70)], 'metal_dark', 12), turned(G, (x_, y_, .70), [(0, 0), (.36, 0), (.36, .03), (0, .03)], 'wood', 18), [fr2('chair_plastic_white', x_ + .62 * math.cos(a), y_ + .62 * math.sin(a), 0, a + math.pi / 2 + r(-.2, .2)) for a in (r(0, 1), r(2.6, 3.6))]))(spot(), yo - .2) for _ in range(2 + int(w / 8))]
if has('fridge'): [place(kit('fridge', 'blenderkit/kit_glass_door_shop_fridge_747e', height=1.95), Matrix.Translation((x_, .55 if zt > 2.2 else -.4, ZB))) for x_ in ([a + .5 for k, a, b in OPN if k == 'O'] + [w * .15, w * .85])[:has('fridge')]]
if has('fruits') or has('crates'): [fr2(R.choice(['apple_boxes', 'box_pears', 'bananas_bunch', 'box_strawberries', 'carton_a', 'apple_boxes']), .5 + i * .62, -.55 - (i % 2) * .1, ZB, r(-.1, .1)) for i in range(int((w - 1) / .62)) if abs(.5 + i * .62 - e) > .8]; [f.block(G, .3 + i * .62, .3 + i * .62 + .56, 0, .5, .3, .9, R.choice(['g_blue', 'g_green', 'g_orange', 'g_red']), .5, True) for i in range(int((w - 1) / .62)) if abs(.5 + i * .62 - e) > .8]
if has('trolley'): [fr2('carton_b', w * .1 + i * .7, yo + .2, 0, r(-.3, .3)) for i in range(3)]
if has('awning'): awning(f, .1, w - .1, zt + .15, 1.7, .6, ('in_accent', 'g_white'))
if has('clothes'): [Q.face(face(f, [f.p(x_, zt - .75 - R.random() * .2, .75), f.p(x_ + .5, zt - .75, .75), f.p(x_ + .5, zt - .02, .75), f.p(x_, zt - .02, .75)]), R.choice(['g_red', 'g_pink', 'g_yellow', 'g_blue', 'g_green', 'g_orange'])) for x_ in [.3 + i * .55 for i in range(int((w - .6) / .55))]]
if has('garland'): [[turned(Q, f.p(x0_ + 1.2 * t, zt + .02 - .42 * 4 * t * (1 - t), .12), [(0, -.05), (.05, 0), (0, .05)], R.choice(['g_orange', 'g_yellow', 'g_orange']), 7) for t in [i / 13 for i in range(13)]] for x0_ in [.2 + i * 1.2 for i in range(int((w - .4) / 1.2))]]
if has('lanterns'): [(turned(Q, f.p(e + s * 1.7, zt - .75, .45), [(.05, 0), (.2, .08), (.24, .22), (.2, .36), (.05, .44)], 'g_red', 14), tube(G, f.p(e + s * 1.7, zt - .3, .45), f.p(e + s * 1.7, zt + .1, .45), .008, 'metal_dark', 5)) for s in (-1, 1)]
if has('standee'): x_ = spot(); f.block(G, x_ - .35, x_ + .35, 0, .08, po + .1, po + .5, 'metal_dark', .5, True); board(G, f, x_ - .4, x_ + .4, .08, 1.7, poster(R.choice(PK)), po + .26, po + .30, .02, 'metal')
if has('posters'): [hang(x_, H - 3.1 if kind == 'clad' else zt + .1, 2.4 if kind == 'clad' else .01, .06) for x_ in (w * .06, w * .90 - .6) if kind == 'clad']; [hang(a + .2, ZB + .5, min(1.7, zt - ZB - .7), .05) for k, a, b in OPN if k == 'W']
if has('poster_l'): hang(.5, g_ + 2.2, 4.6, .08)
if has('poster_up'): [hang((a + b) / 2 - .9, c + .2, min(2.5, d - c - .4), -.05) for a, b, c, d in UPH[1:2]]
if has('posters_band'): [hang(w * s, g_ + .05, UP - .5, .24) for s in (.05, .22, .66, .84)]
if has('car') or has('car2'): car('swift', w * .28, 3., ZB, .5); has('car2') and car('etios', w * .72, 3.1, ZB, -.4)
if has('bikes'): [car(R.choice(['pulsar', 'scooter_v', 'scooter_y', 'vespa', 'pulsar']), w * .1 + i * .82, -(max(po, 1.) + 1.5), 0, math.pi / 2 + r(-.12, .12)) for i in range(max(2, int(w / 3.4)))]
if has('carpet'): f.block(G, e - 1., e + 1., 0, .012, po, po + 2.4, 'g_red', .5, True)
if has('rails') and ST_ < 3: rail(G, f, .1, e - 1.2, ZB, ZB + .95, po + .3, False); rail(G, f, e + 1.2, w - .1, ZB, ZB + .95, po + .3, False)
if has('umbrella') or has('umbrella_red'): [(tube(G, (x_, yo - .3, 0), (x_, yo - .3, 2.5), .025, 'metal', 8), turned(Q, (x_, yo - .3, 2.05), [(1.35, 0), (.75, .28), (0, .5)], 'g_red' if has('umbrella_red') else 'g_pink', 8)) for x_ in (e - 1.6, e + 1.6)]
if has('tarp'): Q.face([(0.2, -.2, 2.5), (3.6, -.2, 2.6), (3.4, -2.6, 2.0), (.4, -2.5, 1.9)], 'g_blue'); [tube(G, (x_, -2.5, 0), (x_, -2.5, 1.95), .02, 'metal', 6) for x_ in (.45, 3.35)]
if has('wall_old'): S['cw'] = scan('cw', 'k_laterite', '#b9a98a', k=.8, bump=.9, dirt=.8); [(G.box(a, b, -4.4, -4.15, 0, 1.7, 'cw'), G.box(a - .05, b + .05, -4.45, -4.1, 1.7, 1.8, 'coping')) for a, b in ((-1., e - 1.6), (e + 1.6, w + 1.))]; po = 3.6
if has('gate_oval'): [(column(x_, -4., 0, .24, 3.3, 'trim', 'old')) for x_ in (e - 2.2, e + 2.2)]; tube(G, (e - 2.2, -4., 3.35), (e + 2.2, -4., 3.35), .05, 'metal_dark', 10); nm = ID + '_oval'; S['ov'] = signm('ov', f'{HERE}/shopsigns/{nm}.png', .1, .4); el = [(1.15 * math.cos(T2 * i / 36), .78 * math.sin(T2 * i / 36)) for i in range(36)]; Q.face([(e + a, -4.06, 2.45 + b) for a, b in el], 'ov', .5, [(.5 + a / 2.56, .5 + b / 1.8) for a, b in el]); Q.face([(e + a, -3.94, 2.45 + b) for a, b in el][::-1], 'wood'); [Q.face([(e + a[0], -4.06, 2.45 + a[1]), (e + a[0], -3.94, 2.45 + a[1]), (e + b[0], -3.94, 2.45 + b[1]), (e + b[0], -4.06, 2.45 + b[1])], 'wood') for a, b in zip(el, el[1:] + el[:1])]; [tube(G, (e + s * .7, -4., 3.05), (e + s * .7, -4., 3.35), .012, 'metal_dark', 5) for s in (-1, 1)]; po = 3.2
if has('whitebrick'): S['wb'] = scan('wb', 'k_brick', '#e4e3dc', k=.8, bump=.8); f.block(G, .05, w - .05, .15, .95, .0, .07, 'wb', .5, True)
if has('porch'): f.block(V, e - 3., e + 3., 3.35, 3.7, 0, 3.4, wall, .5, True); [column(e + s * 2.5, -2.9, 0, .22, 3.35, wall, 'plain') for s in (-1, 1)]; lamps(f, e - 2.6, e + 2.6, 3.35, .5, 3.); po = 3.6
if has('lattice'): [f.block(G, w * .82 + i * .16, w * .82 + i * .16 + .03, .3, zt + .2, .15, .18, 'wood', .5, True) for i in range(10)]; [f.block(G, w * .82, w * .82 + 1.5, .3 + i * .16, .33 + i * .16, .18, .21, 'wood', .5, True) for i in range(int(zt / .16))]
if has('blade'): f.block(G, w * .72, w * .72 + .10, zt + .5, zt + 1.5, .2, 1.1, 'metal_dark', .5, True)
if has('fence_white'): [f.block(G, .2 + i * .14, .2 + i * .14 + .05, .05, .95, po + 1.6, po + 1.63, 'white', .5, True) for i in range(int((w - .4) / .14)) if abs(.2 + i * .14 - e) > 1.]; [f.block(G, a, b, z, z + .06, po + 1.63, po + 1.66, 'white', .5, True) for a, b in ((.2, e - 1.), (e + 1., w - .2)) for z in (.2, .85)]; po += 1.6
if has('tilefloor'): [G.box(i * .6, i * .6 + .6, -k * .6 - .6, -k * .6, -.004, .004, 'g_red' if (i + k) % 2 else 'kerb') for i in range(int(w / .6)) for k in range(int(3.4 / .6))]
if has('pots_steel'): [turned(Q, (.8 + i * .9, .35, ZB + .95), [(.0, 0), (.28, .02), (.34, .22), (.36, .24), (.0, .25)], 'steel', 18) for i in range(int((w - 1.4) / .9))]
SILL = []; [monsoon(k, q) for k, q in enumerate(q for q in WET if (q['x1'] - q['x0']) * q['z1'] > 12)]
