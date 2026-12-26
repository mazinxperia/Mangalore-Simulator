"""Shapes for all recipes: columns, roofs, porches, shop fronts, gables, domes, temple towers. Runs inside build.py after core.py"""
Q = Mesh('round')      # round things, smooth in the end
P_ = lambda h, d=AGE: paint('p' + h[1:], h, d)
FR = lambda y=0.: Frame((0, y), (1, 0), (0, -1))      # front wall at depth y
# ---------------------------------------------------------------- jewellers and watch shops: glass counters with gold in them
_interior = interior
def interior(M, f, s0, s1, z0, z1, style, dp=5.5, empty=False):
    if style != 'gems': return _interior(M, f, s0, s1, z0, z1, style, dp, empty)
    _interior(M, f, s0, s1, z0, z1, 'lobby', dp, True); n = max(1, int((s1 - s0) / 1.6)); f.block(M, s0 + .2, s1 - .2, z0 + 1.1, min(z1 - .2, z0 + 2.4), -dp + .02, -dp + .06, 'in_accent', .5, True)
    for i in range(n):
        for d in (-1.5, -3.2)[:1 if dp < 4.5 else 2]: a = s0 + (s1 - s0) * i / n + .12; b = s0 + (s1 - s0) * (i + 1) / n - .12; f.block(M, a, b, z0, z0 + .72, d - .28, d + .28, 'in_wall', .5, True); f.block(M, a, b, z0 + .72, z0 + 1.02, d - .28, d + .28, 'glass_s', .5, True); [f.block(M, a + .1 + q * .2, a + .18 + q * .2, z0 + .74, z0 + .80, d - .15, d + .1, 'gold', .5, True) for q in range(int((b - a - .2) / .2))]; f.block(M, a, b, z0 + 1.0, z0 + 1.03, d - .29, d + .29, 'metal', .5, True)
# ---------------------------------------------------------------- glass fronts (upper floors nearly dark, few lamps, some blinds)
def glass_front(M, f, b, style, step=None, dp=5.5, sp=None):
    s0, s1, z0, z1 = b; w, h = s1 - s0, z1 - z0; nx = max(2, round(w / (step or 1.3))) if w > 1.6 else 1; fl = max(1, round(h / (FL if h > 1.5 * FL else 3.7))); H_ = h / fl; Z_ = [z0]
    for i in range(fl): Z_ += ([z0 + H_ * i + min(.95, H_ * .32)] if H_ > 2.3 else []) + ([z0 + H_ * (i + 1) - .55] if fl > 1 else []) + [z0 + H_ * (i + 1)]
    for i in range(nx + 1): s = s0 + w * i / nx; f.block(M, max(s0, s - .03), min(s1, s + .03), z0, z1, -.17, .025, 'mull', .5, True)
    for z in Z_: f.block(M, s0, s1, max(z0, z - .026), min(z1, z + .026), -.17, .015, 'mull', .5, True)
    for a, c in zip(Z_, Z_[1:]):
        for i in range(nx): t, t2 = R.uniform(-.006, .006), R.uniform(-.005, .005); u, v = s0 + w * i / nx, s0 + w * (i + 1) / nx; M.face(face(f, [f.p(u, a, -.07), f.p(v, a, -.07 + t), f.p(v, c, -.07 + t + t2), f.p(u, c, -.07 + t2)]), 'glass_s' if style in ('food', 'goods', 'cloth') and a < z0 + 3 else 'glass_f', R.random())
    for i in range(fl):
        a, c = z0 + H_ * i, z0 + H_ * (i + 1)
        if i == 0 and z0 < 1.2 or style in ('goods', 'cloth'): interior(M, f, s0, s1, a, c - (.5 if fl > 1 else 0), style, dp)
        else:      # a floor high up: ceiling, back wall, now and then a lamp or a blind
            e = -min(dp, 3.6); q = R.choice(['room_a', 'room_b', 'room_c']); M.face(f.quad(s0, s1, a, c, e), q); M.face([f.p(s0, a + .02, -.2), f.p(s1, a + .02, -.2), f.p(s1, a + .02, e), f.p(s0, a + .02, e)], 'room_floor'); M.face([f.p(s0, c - .5, -.2), f.p(s1, c - .5, -.2), f.p(s1, c - .5, e), f.p(s0, c - .5, e)], 'room_ceil'); [M.face([f.p(s, a, -.2), f.p(s, a, e), f.p(s, c, e), f.p(s, c, -.2)], q) for s in (s0, s1)]
            lit = R.random() < .3; [f.block(M, s0 + w * (k + .5) / n_ - .3, s0 + w * (k + .5) / n_ + .3, c - .54, c - .51, -1.9, -1.75, 'lamp') for n_ in [max(1, int(w / 2.6))] for k in range(n_) if lit and R.random() < .5]
            for k in range(nx):
                if R.random() < .16: u, v = s0 + w * k / nx + .03, s0 + w * (k + 1) / nx - .03; M.face(f.quad(u, v, c - .5 - (c - a - .5) * R.choice([.35, .6, 1.]), c - .5, -.24), R.choice(['blind', 'curtain', 'blind']))
        fl > 1 and f.block(M, s0, s1, c - .5, c - .02, -min(dp, 3.6), -.19, 'slab', .5, True)
# ---------------------------------------------------------------- open corridors of schools
def corridor(f, x0, x1, z1, wall, n, arch=False, two=None, dp=2.4, par=.9, rl='solid', base=0, pc=None):
    """floors with an open corridor in front of the rooms; returns nothing, stands instead of the front wall"""
    fl = max(1, round((z1 - par) / FL)); H_ = (z1 - par) / fl; pw = .5 if arch else .36; c2 = two or wall; c3 = pc or wall; f.block(V, x0, x1, z1 - par, z1, -.25, 0, wall, .5, True); [V.face([f.p(x, 0, -dp - .1), f.p(x, 0, -.3), f.p(x, z1 - .02, -.3), f.p(x, z1 - .02, -dp - .1)], wall) for x in (x0 + .02, x1 - .02)]; w = (x1 - x0) / n
    for k in range(fl):
        a, c = k * H_, (k + 1) * H_; f.block(V, x0, x1, c - .30, c + .02, -dp, .10, wall, .5, True); V.face([f.p(x0, c - .305, -dp), f.p(x1, c - .305, -dp), f.p(x1, c - .305, 0), f.p(x0, c - .305, 0)], 'soffit')
        if arch: arcade(f, x0, x1, a, c - .29, n, wall, -.36, 0, pw, True)
        else: [f.block(V, max(x0, x0 + w * i - pw / 2), min(x1, x0 + w * i + pw / 2), a, c - .29, -.36, .04, c2, .5, True) for i in range(n + 1)]
        if k or base:
            if rl == 'solid': [f.block(V, x0 + w * i + pw / 2, x0 + w * (i + 1) - pw / 2, a, a + .92, -.22, -.06, c3, .5, True) for i in range(n)]; f.block(G, x0, x1, a + .92, a + 1.0, -.26, -.02, 'trim', .5, True)
            elif rl == 'old': [rail(G, f, x0 + w * i + pw / 2, x0 + w * (i + 1) - pw / 2, a + .02, a + .98, -.03, True) for i in range(n)]
            else: [rail(G, f, x0 + w * i + pw / 2, x0 + w * (i + 1) - pw / 2, a + .02, a + 1.0, -.06, False) for i in range(n)]
    b_ = Frame(tuple(f.o + f.nn * -dp), tuple(f.du), tuple(f.nn)); m = max(1, round((x1 - x0) / 7.)); st = (x1 - x0) / m; rw = [dict(z0=k * H_ + .95, z1=k * H_ + 2.35, w=[[x0 + st * i + q, x0 + st * i + q + 1.6] for i in range(m) for q in (st * .40, st * .70)]) for k in range(fl)]; dr = [(x0 + st * i + .7, x0 + st * i + 1.75, k * H_, k * H_ + 2.2) for i in range(m) for k in range(fl)]; hs_ = [(a, c, r['z0'], r['z1']) for r in rw for a, c in r['w']]
    for q in cuts((x0, x1, 0, z1 - par), hs_ + dr): V.face(b_.quad(*q), wall)
    [window_at(b_, a, c, z, t, wall) for a, c, z, t in hs_]
    for a, c, z, t in dr: b_.block(G, a, c, z, t, -.12, -.06, 'wood', .5, True); frame4(G, b_, a - .06, c + .06, z, t + .06, .06, -.1, .03, 'trim'); b_.block(G, (a + c) / 2 - .008, (a + c) / 2 + .008, z, t, -.06, -.05, 'dark')
    [f.block(G, x0 + st * (i + .5) - .5, x0 + st * (i + .5) + .5, (k + 1) * H_ - .36, (k + 1) * H_ - .32, -dp * .6, -dp * .6 + .08, 'white') for i in range(m) for k in range(fl)]
# ---------------------------------------------------------------- columns
def column(x, y, z, r, h, mat, kind='plain', n=22):
    if kind == 'doric': turned(Q, (x, y, z), [(r * 1.38, 0), (r * 1.38, h * .022), (r * 1.22, h * .03), (r * 1.25, h * .045), (r * 1.02, h * .06), (r * 1.03, h * .34), (r * .88, h * .90), (r * .95, h * .905), (r * .95, h * .915), (r * .88, h * .92), (r * .9, h * .935), (r * 1.18, h * .962)], mat, n); G.box(x - r * 1.3, x + r * 1.3, y - r * 1.3, y + r * 1.3, z + h * .96, z + h, mat)
    elif kind == 'old': turned(Q, (x, y, z), [(r * 1.3, h * .10), (r * 1.35, h * .12), (r * 1.05, h * .14), (r, h * .16), (r * .92, h * .86), (r * 1.15, h * .88), (r * .95, h * .9), (r * 1.3, h * .95)], mat, n); G.box(x - r * 1.45, x + r * 1.45, y - r * 1.45, y + r * 1.45, z, z + h * .10, mat); G.box(x - r * 1.4, x + r * 1.4, y - r * 1.4, y + r * 1.4, z + h * .95, z + h, mat)
    elif kind == 'square': G.box(x - r, x + r, y - r, y + r, z, z + h, mat); G.box(x - r * 1.18, x + r * 1.18, y - r * 1.18, y + r * 1.18, z, z + min(.5, h * .12), 'plinth'); G.box(x - r * 1.15, x + r * 1.15, y - r * 1.15, y + r * 1.15, z + h - .22, z + h, mat)
    else: turned(Q, (x, y, z), [(r, 0), (r, h)], mat, n); turned(Q, (x, y, z), [(r * 1.12, 0), (r * 1.12, .35), (r, .37)], 'plinth', n)
# ---------------------------------------------------------------- roofs
def pitched(x0, x1, y0, y1, z, h, mat='rooftiles', ov=.7, along='y', under='soffit'):
    """two sloping sides; the ridge runs into the building (y) or along the front (x)"""
    if along == 'y': m = (x0 + x1) / 2; e = ov * h / ((x1 - x0) / 2); A_ = [[(x0 - ov, y0 - ov, z - e), (m, y0 - ov, z + h), (m, y1 + ov, z + h), (x0 - ov, y1 + ov, z - e)], [(m, y0 - ov, z + h), (x1 + ov, y0 - ov, z - e), (x1 + ov, y1 + ov, z - e), (m, y1 + ov, z + h)]]; r0, r1 = (m, y0 - ov, z + h), (m, y1 + ov, z + h)
    else: m = (y0 + y1) / 2; e = ov * h / ((y1 - y0) / 2); A_ = [[(x0 - ov, y0 - ov, z - e), (x1 + ov, y0 - ov, z - e), (x1 + ov, m, z + h), (x0 - ov, m, z + h)], [(x0 - ov, m, z + h), (x1 + ov, m, z + h), (x1 + ov, y1 + ov, z - e), (x0 - ov, y1 + ov, z - e)]]; r0, r1 = (x0 - ov, m, z + h), (x1 + ov, m, z + h)
    for a in A_: slope(a, mat); V.face([(p[0], p[1], p[2] - .12) for p in a][::-1], under); [V.face([a[i], a[(i + 1) % 4], tuple(Vector(a[(i + 1) % 4]) - Vector((0, 0, .12))), tuple(Vector(a[i]) - Vector((0, 0, .12)))], 'wood') for i in range(4)]
    mat == 'rooftiles' and tube(G, r0, r1, .12, mat, 8)
def dome(x, y, z, r, mat, h=None, n=36, onion=False, top='gold', rib=None):
    h = h or r; k = 14; pr = [(r * (1.02 if onion else 1.) * math.cos(math.pi / 2 * i / k) * (1 + (.10 * math.sin(math.pi * min(1, i / k * 2.2)) if onion else 0)), h * math.sin(math.pi / 2 * i / k) ** (1. if not onion else .95) * (1 + (.18 * (i / k) ** 5 if onion else 0))) for i in range(k + 1)]; turned(Q, (x, y, z), pr, mat, n)
    for i in range(rib or 0): a = T2 * i / rib; [tube(Q, (x + p[0] * 1.01 * math.cos(a), y + p[0] * 1.01 * math.sin(a), z + p[1]), (x + q[0] * 1.01 * math.cos(a), y + q[0] * 1.01 * math.sin(a), z + q[1]), r * .018, mat, 6) for p, q in zip(pr, pr[1:-1])]
    t = z + pr[-1][1]; turned(Q, (x, y, t - .02), [(r * .10, 0), (r * .05, r * .08), (r * .09, r * .15), (r * .03, r * .24), (r * .055, r * .30), (r * .012, r * .42), (0, r * .55)], top, 12); return t + r * .55
def crescent(x, y, z, r, mat='gold'): tube(Q, (x, y, z - r * 1.6), (x, y, z - r), r * .08, mat, 6); P0 = [(x + r * math.cos(a), z + r * math.sin(a)) for a in [math.radians(110 + i * 20) for i in range(17)]]; [tube(Q, (a[0], y, a[1]), (b[0], y, b[1]), r * .10, mat, 6) for a, b in zip(P0, P0[1:])]
def crossing(x, y, z, h, mat='cross'): w = h * .055; G.box(x - w, x + w, y - w, y + w, z, z + h, mat); G.box(x - h * .3, x + h * .3, y - w, y + w, z + h * .62, z + h * .62 + 2 * w, mat)
def vault(x0, x1, y, z, r, mat, n=18, lift=1.15):
    """barrel roof along the front, horseshoe ends"""
    P0 = [(y + r * (1.06 if 0 < i < n else 1.) * math.cos(math.pi - math.pi * i / n), z + r * lift * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]
    for a, b in zip(P0, P0[1:]): Q.face([(x0, *a), (x1, *a), (x1, *b), (x0, *b)], mat)
    for x in (x0, x1): Q.face([(x, *p) for p in (P0 if x == x0 else P0[::-1])], mat)
S['granite_old'] = scan('granite_old', 'k_temple', '#8b8780', k=.9, bump=.9, dirt=.5); S['gold'] = plain('gold', '#c9962e', .28, metal=.85, vary=.25, scale=5)
# ---------------------------------------------------------------- walls of any outline
def sheet(f, outer, holes, d0, d1, wall, name='gable'): flat(f, name, outer, holes, d0, d1, wall)
def arcade(f, s0, s1, z0, z1, n, wall, d0=-.4, d1=0., pier=.55, arch=True, ring='trim', inner=None):
    """wall with a row of arched openings"""
    w = (s1 - s0) / n; H_ = [loop((s0 + w * i + pier / 2, s0 + w * (i + 1) - pier / 2, z0, z1 - .55), arch, 18) for i in range(n)]; sheet(f, [(s0, z0 - .02), (s1, z0 - .02), (s1, z1), (s0, z1)], [[(x, max(z, z0 + .001)) for x, z in h] for h in H_], d0, d1, wall, 'arcade')
    for h in H_:
        if ring: P0 = h[2:]; [G.hexa(*[face(f, [f.p(*a, d), f.p(*b, d), f.p(m_[0] + (b[0] - m_[0]) * k, m_[1] + (b[1] - m_[1]) * k, d), f.p(m_[0] + (a[0] - m_[0]) * k, m_[1] + (a[1] - m_[1]) * k, d)][::-1]) for d in (d1 + .07, d1)], ring, .5) for m_ in [((h[0][0] + h[1][0]) / 2, min(p[1] for p in P0))] for k in [1 + .16 / ((h[1][0] - h[0][0]) / 2)] for a, b in zip(P0, P0[1:])]
    [f.block(G, x - pier / 2 - .05, x + pier / 2 + .05, z_, z_ + .12, d0 - .03, d1 + .06, ring or wall, .5, True) for x in [s0 + w * i for i in range(n + 1)] for z_ in [min(p[1] for p in H_[0][2:]) - .10] if s0 < x < s1]
def moulding(f, s0, s1, z, d=0., mat='trim', k=1.):
    """cornice: three steps"""
    for a, b, o in ((0, .10, .08), (.10, .20, .18), (.20, .34, .30)): f.block(G, s0 - o * k * .6, s1 + o * k * .6, z + a * k, z + b * k, d - .02, d + o * k, mat, .5, True)
def pediment(f, s0, s1, z, h, wall, d=0., mat='trim', dp=.5, name=None, disc=True):
    """pointed gable with cornices"""
    m = (s0 + s1) / 2; flat(f, 'pediment', [(s0, z), (s1, z), (m, z + h)], [], d - dp, d, wall); moulding(f, s0, s1, z - .1, d, mat)
    for a, b in (((s0 - .35, z + .18), (m, z + h + .25)), ((s1 + .35, z + .18), (m, z + h + .25))):
        u = Vector((b[0] - a[0], b[1] - a[1])); n_ = Vector((-u.y, u.x)).normalized() * .30; n_ = n_ if n_.y > 0 else -n_; G.hexa(*[face(f, [f.p(a[0], a[1], e), f.p(b[0], b[1], e), f.p(b[0] + n_.x, b[1] + n_.y, e), f.p(a[0] + n_.x, a[1] + n_.y, e)][::1 if a[0] < b[0] else -1]) for e in (d + .32, d - dp - .1)], mat, .5, True)
    if disc: r = min(h * .24, .9); c = f.p(m, z + h * .40, d); [tube(Q, (c[0], c[1] + .02, c[2]), (c[0], c[1] - e, c[2]), q, k, 28) for q, e, k in ((r, .10, mat), (r * .8, .14, wall))]
# ---------------------------------------------------------------- boards of other shops: drawn once, used everywhere
TB = json.load(open(HERE + '/boards/list.json', encoding='utf-8')); BAG = []
def tenant(f, s0, s1, z0, z1, d0=.02, d1=.2, kind='wide'):
    global BAG
    L_ = [t for t in TB if t['kind'] == kind]; BAG = [t for t in BAG if t['kind'] == kind] and BAG or BAG + R.sample(L_, len(L_)); t = next(t for t in BAG if t['kind'] == kind); BAG.remove(t); n = 't' + t['name']; S.get('sign_' + n) or S.__setitem__('sign_' + n, signm('sign_' + n, f"{HERE}/boards/{t['name']}.png", .12, .4)); board(G, f, s0, s1, z0, z1, n, d0, d1, .04, 'metal_dark')
AWN = [('g_red', 'g_white'), ('g_green', 'g_white'), ('g_blue', 'g_white'), ('g_orange', 'g_white'), ('g_dark', 'g_dark'), ('g_blue', 'g_blue')]
def awning(f, s0, s1, z, d=1.3, h=.55, c=None):
    """canvas roof with stripes"""
    a, b = c or R.choice(AWN); n = max(2, round((s1 - s0) / .28)); w = (s1 - s0) / n
    for i in range(n): u, v = s0 + i * w, s0 + (i + 1) * w; m = a if i % 2 else b; Q.face(face(f, [f.p(u, z - h, d), f.p(v, z - h, d), f.p(v, z, .05), f.p(u, z, .05)]), m); Q.face(face(f, [f.p(u, z - h - .22, d), f.p(v, z - h - .22, d), f.p(v, z - h, d), f.p(u, z - h, d)]), m)
    [tube(G, f.p(s, z - h, d - .02), f.p(s, z - h - .1, .05), .015, 'metal_dark', 6) for s in (s0 + .05, s1 - .05)]
def bays(s0, s1, step=4.2, pier=.4): n = max(1, round((s1 - s0) / step)); w = (s1 - s0) / n; return [(s0 + w * i + pier / 2, s0 + w * (i + 1) - pier / 2) for i in range(n)]
def shop_bay(f, a, b, z, how=None, style=None, dp=4.5, z0=.15):
    """one shop: glass front, open counter or closed shutter"""
    how = how or R.choice(['glass', 'glass', 'open', 'open', 'shut']); style = style or R.choice(['goods', 'goods', 'cloth', 'food', 'lobby']); f.block(G, a, b, -.02, z0, -dp, .02, 'steps', .5, True)
    if how == 'shut': shutter(G, f, (a, b, z0, z)); return
    if how == 'glass': glass_front(G, f, (a, b, z0, z), style, 1.3, dp); return
    interior(G, f, a, b, z0, z - .3, style, dp); f.block(G, a, b, z - .34, z, -.22, .10, 'shutter', .5, True); c = R.random()
    if c < .6: k = a + (b - a) * R.uniform(.55, .7); f.block(G, a + .1, k, z0, z0 + .95, -.9, -.25, R.choice(['in_accent', 'wood', 'g_white']), .5, True); f.block(G, a + .08, k + .02, z0 + .95, z0 + .99, -.92, -.2, 'steel', .5, True); f.block(G, a + .12, k - .02, z0 + .99, z0 + 1.35, -.62, -.60, 'glass', .5, True)
    for i in range(R.randint(0, 3)): x = a + .3 + i * .5; x < b - .4 and f.block(G, x, x + .42, z0, z0 + R.uniform(.25, .55), -.2, .12, R.choice(['g_yellow', 'g_blue', 'g_orange', 'wood', 'g_green']), .5, True)
def shops(f, L, z=3.0, band=.95, lobby=None, wall='trim', boards_=True, dp=4.5):
    """row of shops under a building: L = openings (a, b)"""
    for a, b in L:
        if lobby is not None and a - .3 < lobby < b + .3: glass_front(G, f, (a, b, .15, z), 'lobby', 1.3, dp); f.block(G, a, b, -.02, .15, -dp, .3, 'steps', .5, True); continue
        shop_bay(f, a, b, z, dp=dp); boards_ and tenant(f, a - .12, b + .12, z + .08, z + band); R.random() < .3 and awning(f, a - .1, b + .1, z + .05)
        if R.random() < .12: f.block(G, b + .02, b + .12, z - .2, z + .7, .1, .8, 'metal_dark', .5, True)
# ---------------------------------------------------------------- entrances
def lamps(f, a, b, z, d0, d1, step=2.2): n, m = max(1, int((b - a) / step)), max(1, int((d1 - d0) / step)); [f.block(G, a + (b - a) * (i + .5) / n - .14, a + (b - a) * (i + .5) / n + .14, z - .02, z - .004, d0 + (d1 - d0) * (k + .5) / m - .14, d0 + (d1 - d0) * (k + .5) / m + .14, 'lamp') for i in range(n) for k in range(m)]
def stairs(f, a, b, d, n=3, h=.15): [f.block(G, a, b, 0, h * (n - i), 0, d + i * .32, 'steps', .5, True) for i in range(n)]
def porch_flat(f, e, w, z, po, wall):
    """concrete roof on two pillars"""
    a, b = e - w / 2, e + w / 2; f.block(V, a, b, z, z + .55, 0, po, wall, .5, True); f.block(G, a - .06, b + .06, z + .52, z + .60, -.02, po + .06, 'trim', .5, True); V.face([f.p(a, z - .001, 0), f.p(b, z - .001, 0), f.p(b, z - .001, po), f.p(a, z - .001, po)], 'soffit'); stain(Z, f, a, b, z + .52, .30, [], 'st_top', po + .004)
    for x in (a + .45, b - .45): f.block(V, x - .22, x + .22, 0, z, po - .75, po - .31, wall, .5, True); f.block(G, x - .25, x + .25, 0, .5, po - .78, po - .28, 'plinth', .5, True)
    lamps(f, a + .4, b - .4, z, .5, po - .6); stairs(f, a - .1, b + .1, po - .1); place(kit('camera', 'polyhaven/models/security_camera_01', height=.24), at(f, a + .9, z - .3, po + .16)); return (z + .09, w - .4, .34, po + .04)
def porch_slab(f, e, w, z, po, wall='alu_grey'):
    """thin metal roof held by steel rods"""
    a, b = e - w / 2, e + w / 2; f.block(G, a, b, z, z + .22, 0, po, wall, .5, True); f.block(G, a - .03, b + .03, z + .06, z + .16, -.01, po + .03, 'metal', .5, True); f.block(G, a + .1, b - .1, z - .012, z - .002, .1, po - .1, 'soffit', .5, True); lamps(f, a + .3, b - .3, z - .012, .3, po - .3, 1.6)
    for s in [a + .35 + (w - .7) * i / max(1, round(w / 3.2)) for i in range(max(1, round(w / 3.2)) + 1)]: tube(G, f.p(s, z + .2, po * .82), f.p(s, z + 1.9, .05), .035, 'metal', 8); f.block(G, s - .12, s + .12, z + 1.75, z + 2.02, 0, .05, 'metal', .5, True); f.block(G, s - .06, s + .06, z + .2, z + .32, po * .82 - .08, po * .82 + .08, 'metal', .5, True)
    stairs(f, a + .2, b - .2, po * .55, 2); return (z + .30, w * .8, .42, po * .55)
def portal(f, e, w, h, wall, dp=1.3, t=.85):
    """high frame round the entrance, glass inside"""
    a, b = e - w / 2, e + w / 2; f.block(V, a - t, a, 0, h + t * 1.25, 0, dp, wall, .5, True); f.block(V, b, b + t, 0, h + t * 1.25, 0, dp, wall, .5, True); f.block(V, a, b, h, h + t * 1.25, 0, dp, wall, .5, True); [f.block(G, x - .03, x + t + .03, 0, .45, -.01, dp + .03, 'plinth', .5, True) for x in (a - t, b)]; f.block(G, a - t - .04, b + t + .04, h + t * 1.25, h + t * 1.25 + .08, -.01, dp + .05, 'trim', .5, True); lamps(f, a, b, h, .2, dp, 1.3); stairs(f, a - .2, b + .2, dp + .2); f.block(G, a + .2, b - .2, 3.05, 3.2, 0, 1., 'alu_grey', .5, True); return (h + t * .2, w + t, t * .8, dp + .02)
def porch_tiles(f, e, w, z, po, wall, n=2):
    """small roof of clay tiles on round columns"""
    a, b = e - w / 2, e + w / 2; y = -(f.p(0, 0, 0)[1]) if False else f.p(0, 0, po)[1]; yb = f.p(0, 0, 0)[1]; [column(x, y + .45, .3, .19, z - .55, 'trim', 'old') for x in ([a + .4, b - .4] if n < 3 else [a + .4 + (w - .8) * i / (n - 1) for i in range(n)])]; f.block(V, a + .1, b - .1, z - .28, z + .05, po - .72, po - .20, wall, .5, True); [f.block(V, x - .2, x + .2, z - .28, z + .05, 0, po - .3, wall, .5, True) for x in (a + .35, b - .35)]; hip(a + .1, b - .1, y + .2, yb + .6, z + .1, .55, .55, top=2.2); f.block(G, a, b, 0, .3, 0, po - .1, 'in_floor', .5, True); stairs(f, a + .6, b - .6, po - .1, 2); return None
def porch_gable(f, e, w, z, po, wall, n=2):
    """porch with a pointed gable"""
    a, b = e - w / 2, e + w / 2; y, yb = f.p(0, 0, po)[1], f.p(0, 0, 0)[1]; g = Frame((0, y), (1, 0), (0, -1)); h = w * .24; [column(x, y + .4, 0, .24 if n < 3 else .32, z, 'trim', 'square') for x in ((a + .35, b - .35) if n < 3 else (a + .5, a + w * .22, b - w * .22, b - .5))]; g.block(V, a, b, z, z + .5, -po, 0, wall, .5, True); pediment(g, a, b, z + .5, h, wall, 0, 'trim', .3, disc=w > 5); pitched(a, b, y + .1, yb, z + .55, h, 'rooftiles', .3); lamps(f, a + .4, b - .4, z, .5, po - .6); stairs(f, a - .1, b + .1, po - .1); return (z + .08, w - .5, .34, po + .02)
def porch_drive(f, e, w, z, po, wall, name=True):
    """wide roof where cars stop: hotels, hospitals"""
    a, b = e - w / 2, e + w / 2; f.block(V, a, b, z, z + .95, 0, po, wall, .5, True); f.block(G, a - .05, b + .05, z + .90, z + 1.0, -.02, po + .05, 'trim', .5, True); f.block(G, a - .03, b + .03, z - .02, z + .10, -.02, po + .03, 'alu_grey', .5, True); V.face([f.p(a, z - .021, 0), f.p(b, z - .021, 0), f.p(b, z - .021, po), f.p(a, z - .021, po)], 'soffit'); y = f.p(0, 0, po)[1]
    [column(x, y + .75, 0, .30, z, wall, 'plain') for x in ((a + .8, b - .8) if w < 9 else (a + .8, e - w * .18, e + w * .18, b - .8))]; lamps(f, a + .6, b - .6, z - .02, .8, po - .6); stairs(f, e - w * .32, e + w * .32, po * .28); [f.block(G, a + .3, b - .3, 0, .14, po - 1.15, po - .35, 'kerb', .5, True)]; stain(Z, f, a, b, z + .9, .4, [], 'st_top', po + .004); return (z + .22, w * .8, .5, po + .03)
def portico(f, s0, s1, h, n, wall, po=4., gable=None, r=None):
    """row of high columns with entablature and gable: town hall, temple front of a school"""
    y = f.p(0, 0, po)[1]; g = Frame((0, y), (1, 0), (0, -1)); w = s1 - s0; r = r or min(.55, h * .055); [column(s0 + r * 1.6 + (w - r * 3.2) * i / (n - 1), y + r * 1.6, .75, r, h - .75, 'trim', 'doric', 28) for i in range(n)]; g.block(V, s0, s1, h, h + 1., -po, 0, wall, .5, True); g.block(G, s0 - .03, s1 + .03, h + .28, h + .36, -po, .05, 'trim', .5, True); pediment(g, s0, s1, h + 1., gable or w * .17, wall, 0, 'trim', .4); pitched(s0, s1, y + .2, f.p(0, 0, 0)[1] + 3., h + 1.05, (gable or w * .17), 'roof', .1); f.block(G, s0 - .2, s1 + .2, 0, .75, 0, po + .1, 'in_floor', .5, True); [f.block(G, s0 + .6, s1 - .6, 0, .15 * (5 - i), po, po + .1 + (i + 1) * .34, 'steps', .5, True) for i in range(5)]; return h + 1.
def poster_board(f, a, z, h, d=.06, k=None): k = R.randrange(8) if k is None else k; n = f'po{k}'; S.get('sign_' + n) or S.__setitem__('sign_' + n, signm('sign_' + n, f'{HERE}/shopsigns/poster{k}.png', .1, .35)); board(G, f, a, a + h * .7, z, z + h, n, d - .04, d, .03, 'metal')
def arch_glass(f, s, z, w, h, glass='glass_f'):
    """high arched window lying on the wall, with stone frame and bars"""
    l = loop((s - w / 2, s + w / 2, z, z + h), 1, 18); Q.face(face(f, [f.p(*a, .03) for a in l]), glass); P0 = l[1:] + [l[0]]; [G.hexa(*[face(f, [f.p(*a, o), f.p(*b, o), f.p(s + (b[0] - s) * 1.16, b[1] + (.22 if b[1] > z else 0), o), f.p(s + (a[0] - s) * 1.16, a[1] + (.22 if a[1] > z else 0), o)][::-1]) for o in (.18, 0)], 'trim', .5) for a, b in zip(P0, P0[1:-1] + [P0[-1]]) if a != b]; [f.block(G, s + k * w / 3 - .03, s + k * w / 3 + .03, z, z + h * .84, .03, .08, 'mull', .5, True) for k in (-.5, .5)]; [f.block(G, s - w / 2, s + w / 2, z + q, z + q + .06, .03, .08, 'mull', .5, True) for q in [1.2 + i * 1.7 for i in range(int((h - 1.5) / 1.7) + 1)]]
def sunbox(f, a, c, z0, z1, col, d=.55): [f.block(G, *q, 0, d * k, col, .5, True) for q, k in (((a - .16, c + .16, z1 + .02, z1 + .14), 1.), ((a - .16, a - .06, z0 - .1, z1 + .02), .9), ((c + .06, c + .16, z0 - .1, z1 + .02), .9), ((a - .16, c + .16, z0 - .16, z0 - .06), .6))]
def balcony(f, a, c, z, d=1.15): f.block(G, a - .25, c + .25, z - 1.02, z - .88, 0, d, 'trim', .5, True); f.block(G, a - .22, c + .22, z - .84, z - .02, d - .06, d - .04, 'glass_s', .5, True); f.block(G, a - .25, c + .25, z - .02, z + .03, d - .08, d - .02, 'metal', .5, True); [f.block(G, x, x + .03, z - .88, z, 0, d - .04, 'metal') for x in (a - .24, c + .21)]
def round_tower(x, y, r, z0, n, fl, wall, sign=None, m=56):
    """round building with bands of windows"""
    t = z0 + n * fl + 1.; turned(Q, (x, y, 0), [(r, z0 - .3), (r, t), (r - .3, t), (r - .3, t - .9), (0, t - .9)], wall, m); pt = lambda i, k, z: (x + (r + k) * math.cos(T2 * i / m), y + (r + k) * math.sin(T2 * i / m), z)
    for k in range(n):
        z = z0 + k * fl; turned(Q, (x, y, 0), [(r, z + 2.62), (r + .55, z + 2.62), (r + .55, z + 2.80), (r, z + 2.80)], 'trim', m); [Q.face([pt(i + .06, .03, z + 1.), pt(i + .94, .03, z + 1.), pt(i + .94, .03, z + 2.45), pt(i + .06, .03, z + 2.45)], 'glass_f') for i in range(m) if i % 5 < 4]; [tube(G, pt(i, .05, z + .98), pt(i, .05, z + 2.47), .035, 'frame', 6) for i in range(m)]
    turned(Q, (x, y, 0), [(r, t - .12), (r + .5, t - .12), (r + .5, t + .1), (r, t + .1)], 'trim', m)
    if sign: g = FR(y - r * .55); g.block(G, x - 4.4, x + 4.4, t + .6, t + 5.2, -.5, 0, 'g_white', .5, True); [tube(G, (x + s * 3.6, y - r * .55 + .25, t - .9), (x + s * 3.6, y - r * .55 + .25, t + .7), .12, 'metal', 8) for s in (-1, 1)]; words(sign, g, x, t + 2.4, 7.4, 1.9, .03, '#1f8a5a'); words('Hospital & Heart Institute', g, x, t + 1.3, 6.4, .6, .03, '#c3271b')
# ---------------------------------------------------------------- temple and mosque
def figure(x, y, z, h, cloth, skin='gold', n=9):
    """small painted figure in a niche"""
    r = h * .15; turned(Q, (x, y, z), [(r * 1.2, 0), (r * .95, h * .12), (r * .8, h * .4), (r * .95, h * .55)], cloth, n); turned(Q, (x, y, z), [(r * .9, h * .55), (r * 1.05, h * .70), (r * .4, h * .76), (r * .45, h * .79), (r * .55, h * .86), (r * .4, h * .93)], skin, n); turned(Q, (x, y, z), [(r * .62, h * .90), (r * .5, h * .97), (r * .15, h * 1.12), (0, h * 1.16)], 'gold', n); [tube(Q, (x + s * r, y, z + h * .68), (x + s * r * 1.7, y - r * .9, z + h * (.52 if s > 0 else .82)), r * .24, skin, 6) for s in (-1, 1)]
def kalash(x, y, z, h, mat='gold'): r = h * .22; turned(Q, (x, y, z), [(r * .7, 0), (r * .3, h * .08), (r, h * .28), (r * .95, h * .38), (r * .35, h * .52), (r * .5, h * .58), (r * .16, h * .74), (0, h)], mat, 14)
def gopuram(x, y, w, d, base, tiers, th, C_, stone='p8a7f70', door=3.4, side=False, figs=True, sh=.62, mono=None):
    """temple tower: base with a door, floors getting smaller, barrel roof with golden pots. C_ = colours"""
    c = lambda i: P_(C_[i % len(C_)])
    if door: gate_(x, y, w, d, base, door, c, stone, side)
    return tiers_(x, y, w, d, base, tiers, th, c, figs, None, sh, mono)
def gate_(x, y, w, d, base, door, c, stone, side):
    y0 = y - d / 2; g = Frame((x - w / 2, y0), (1, 0), (0, -1)); hd = min(base - .6, door * 1.35); a, b = w / 2 - door / 2, w / 2 + door / 2; M0 = stone if stone in S else P_('#' + stone[1:]) if stone[0] == 'p' else stone
    for q in ((0, a), (b, w)): g.block(V, *q, 0, base, -d, 0, M0, .5, True)
    g.block(V, a, b, hd, base, -d, 0, M0, .5, True); [g.block(G, s - .16, s + .16, .5, base - .5, 0, .16, M0, .5, True) for s in [.3 + (a - .6) * i / 2 for i in range(3)] + [w - .3 - (a - .6) * i / 2 for i in range(3)]]; g.block(G, -.12, a, 0, .5, -d - .1, .22, 'plinth', .5, True); g.block(G, b, w + .12, 0, .5, -d - .1, .22, 'plinth', .5, True); [g.block(G, -o, w + o, base - z0, base - z0 + .16, -d - o, o, m, .5, True) for z0, o, m in ((.55, .16, c(0)), (.38, .30, c(1)), (.2, .45, c(0)))]; frame4(G, g, a - .28, b + .28, 0, hd + .28, .28, 0, .14, c(1)); g.block(G, a, b, 0, hd, -d + .15, -d + .2, 'wood' if not side else 'dark', .5, True)
def tiers_(x, y, w, d, base, tiers, th, c, figs=True, pots=None, sh=.62, mono=None):
    z = base
    for i in range(tiers):
        k = 1 - sh * (i + .55) / (tiers + .8); ww, dd = w * k, d * (1 - .5 * (i + .55) / (tiers + .8)); h = th * (1 - .30 * i / max(1, tiers)); q = Frame((x - ww / 2, y - dd / 2), (1, 0), (0, -1)); m = c(i); V.box(x - ww / 2, x + ww / 2, y - dd / 2, y + dd / 2, z, z + h * .66, m); n = max(3, round(ww / 1.05)); st = ww / n
        for fr, L, nn in ((q, ww, n), (Frame((x - ww / 2, y - dd / 2), (0, 1), (-1, 0)), dd, max(2, round(dd / 1.1))), (Frame((x + ww / 2, y - dd / 2), (0, 1), (1, 0)), dd, max(2, round(dd / 1.1)))):
            s_ = L / nn; [fr.block(G, s_ * j - .06 if j else 0, s_ * j + .06 if j < nn else L, z, z + h * .66, 0, .12, c(i + 1), .5, True) for j in range(nn + 1)]
            for j in range(nn):
                m_ = s_ * (j + .5); mid = fr is q and abs(j + .5 - nn / 2) < .6
                if mid: fr.block(G, m_ - s_ * .34, m_ + s_ * .34, z, z + h * .60, .0, .03, 'dark'); frame4(G, fr, m_ - s_ * .42, m_ + s_ * .42, z, z + h * .66, .08, 0, .2, 'gold')
                elif figs: p = fr.p(m_, z, .20); figure(p[0], p[1], z + .04, h * (.56 if not mono else .5), mono or R.choice(['g_red', 'g_blue', 'g_green', 'g_pink', 'g_orange', 'g_yellow']), mono or R.choice(['gold', 'stone', 'g_blue', 'gold']))
        for z0, z1, o, m2 in ((.66, .74, .22, 'trim'), (.74, .86, .38, c(i + 2)), (.86, .91, .24, 'gold'), (.91, 1., .05, m)): V.box(x - ww / 2 - o, x + ww / 2 + o, y - dd / 2 - o, y + dd / 2 + o, z + h * z0, z + h * z1, m2)
        for j in range(n + 1): s_ = x - ww / 2 + st * j; r = min(.30, st * .30); [tube(Q, (s_, yy, z + h * .86 + r * .55), (s_, yy + (-.10 if yy < y else .10), z + h * .86 + r * .55), r, c(i + 1 + j % 2), 14) for yy in (y - dd / 2 - .30, y + dd / 2 + .30)]
        z += h
    k = 1 - sh * (tiers + .3) / (tiers + .8); ww, r = w * k, max(.6, d * .5 * .5); V.box(x - ww / 2, x + ww / 2, y - r * .9, y + r * .9, z, z + th * .35, c(1)); V.box(x - ww / 2 - .2, x + ww / 2 + .2, y - r * 1.1, y + r * 1.1, z + th * .35, z + th * .45, 'gold'); vault(x - ww / 2 - .1, x + ww / 2 + .1, y, z + th * .45, r, c(0)); [tube(Q, (x + s * (ww / 2 + .12), y, z + th * .45 + r * .45), (x + s * (ww / 2 + .24), y, z + th * .45 + r * .45), r * .95, 'gold', 20) for s in (-1, 1)]; n = pots or max(3, int(ww / .75) | 1); [kalash(x - ww / 2 + ww * (j + .5) / n, y, z + th * .45 + r * 1.12, th * .55) for j in range(n)]; return z + th * .45 + r * 1.15 + th * .55
def minaret(x, y, z, r, h, wall, trim='trim', top='g_green', n=16):
    """slim tower with a balcony and a small dome"""
    turned(Q, (x, y, z), [(r * 1.25, 0), (r * 1.25, h * .06), (r, h * .08), (r * .92, h * .62), (r * 1.1, h * .63), (r * 1.7, h * .67), (r * 1.7, h * .68)], wall, n); [tube(G, (x + r * 1.6 * math.cos(T2 * i / 16), y + r * 1.6 * math.sin(T2 * i / 16), z + h * .68), (x + r * 1.6 * math.cos(T2 * i / 16), y + r * 1.6 * math.sin(T2 * i / 16), z + h * .68 + .8), .03, trim, 6) for i in range(16)]; turned(Q, (x, y, z), [(r * 1.66, h * .68 + .78), (r * 1.66, h * .68 + .86), (r * 1.54, h * .68 + .86), (r * 1.54, h * .68 + .78)], trim, n); turned(Q, (x, y, z), [(r * .72, h * .68), (r * .70, h * .88), (r * 1.05, h * .90), (r * 1.05, h * .915)], wall, n); t = dome(x, y, z + h * .915, r * .82, top, h=r * 1.05, n=20, onion=True); crescent(x, y, t + r * .35, r * .30)
def tidy_round():
    """melts the corners of the round mesh together so that it is really smooth"""
    import bmesh
    if not Q.f: return
    o = Q.done(S, True); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0008); b.to_mesh(o.data); b.free(); o.data.set_sharp_from_angle(angle=math.radians(38))
