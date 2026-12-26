"""Recipe: petrol pump of one of seven brands. Runs inside build.py"""
C = json.load(open(HERE + '/petrol.json', encoding='utf-8'))[ID]; LT = json.load(open(HERE + '/shopsigns/letters.json', encoding='utf-8-sig')); LET, SILL = [], []; L, BW, z, t = 19., 12., 5.4, 1.15; CURVE = 'MRPL' in ID; e = L / 2; po = 0.; L0, R0, YF, YB, H = 0., L, 0., 0., 7.4; f = FR(0.)
def cc(k): h = C[k]; n = 'pc' + h[1:]; n in S or S.__setitem__(n, clad(n, h, .28, .1, .03, .14, '#4a4a48', .4)); return n
c1, c2, c3, col = cc('c1'), cc('c2'), cc('c3'), cc('col')
for q in ('tower', 'badge'): S['sign_' + q] = signm('sign_' + q, f'{HERE}/shopsigns/{ID}_{q}.png', .25, .3)
def badge(x, y, z_, r, back=c3):
    """round emblem, both sides"""
    P0 = [(r * math.cos(T2 * i / 40), r * math.sin(T2 * i / 40)) for i in range(40)]; [Q.face([(x + a, y + s * .13, z_ + b) for a, b in (P0 if s < 0 else P0[::-1])], 'sign_badge', .5, [(.5 - s * a / r / 2, .5 + b / r / 2) for a, b in (P0 if s < 0 else P0[::-1])]) for s in (-1, 1)]; [Q.face([(x + a[0], y - .13, z_ + a[1]), (x + b[0], y - .13, z_ + b[1]), (x + b[0], y + .13, z_ + b[1]), (x + a[0], y + .13, z_ + a[1])], back) for a, b in zip(P0, P0[1:] + P0[:1])]
fr = [(f, L), (Frame((0, 0), (0, 1), (-1, 0)), BW), (Frame((L, 0), (0, 1), (1, 0)), BW), (Frame((0, BW), (1, 0), (0, 1)), L)]
if not CURVE:
    V.box(.1, L - .1, .1, BW - .1, z + .1, z + t - .1, 'soffit'); V.box(.05, L - .05, .05, BW - .05, z + t - .12, z + t - .05, 'steel')
    for i, (g, l) in enumerate(fr):
        g.block(G, 0, l, z, z + t, -.12, .02, c1, .5, True); g.block(G, 0, l, z - .03, z + .05, -.12, .06, c3, .5, True)
        if 'Indian' in ID: g.block(G, 0, l, z + t * .72, z + t + .04, -.12, .07, c2, .5, True)
        elif 'Jio' in ID: g.block(G, 0, l, z + t * .86, z + t + .05, -.12, .10, c2, .5, True); a, b = (l * .36, l * .64); flat(g, 'wave', [(a, z + t + .25), (b, z + t + .25)] + [(b - (b - a) * q / 14, z + .08 + (.5 if q in (0, 14) else .18 if q in (1, 13) else 0)) for q in range(15)], [], .02, .14, c3)
        elif 'Shell' in ID: g.block(G, 0, l, z + .05, z + .30, -.12, .05, c3, .5, True); g.block(G, 0, l, z + .30, z + .46, -.12, .06, c2, .5, True)
        elif 'Bharat' in ID: n = 24; flat(g, 'wave', [(0, z + .04), (l, z + .04)] + [(l - l * q / n, z + .04 + t * (.46 + .17 * math.sin(q / n * 7.5 + i))) for q in range(n + 1)], [], .02, .05, c2)
        elif 'Hindustan' in ID: k = l * .17; [flat(g, 'end', [(a0, z), (a1, z), (a2_, z + t), (a3, z + t)], [], .02, .05, m_) for a0, a1, a2_, a3, m_ in ((0, k, k + .5, 0, c3), (k, k + .5, k + 1.1, k + .5, c2), (l - k, l, l, l - k - .5, c3), (l - k - .5, l - k, l - k - .5, l - k - 1.1, c2))]
        elif 'Nayara' in ID: n = 20; flat(g, 'wave', [(0, z + t), (0, z + t * .55)] + [(l * q / n, z + t * (.55 - .35 * math.sin(math.pi * q / n) ** 2)) for q in range(1, n + 1)] + [(l, z + t)], [], .02, .05, c2)
        stain(Z, g, .1, l - .1, z + t - .05, .5, [], 'st_top', .072)
        w = min(l * .30, {'HP': 1.6}.get(C['t'], 5.2)); h = t * (.40 if C['t'] != 'HP' else .55); s0 = l * .5 - w / 2 if 'Jio' in ID or 'Shell' in ID or 'Nayara' in ID or 'Bharat' in ID else l * .62; LET.append((ID, g, s0, z + t * (.30 if 'Indian' not in ID else .20), w, h, .08 if 'Jio' not in ID else .16, '#ffffff' if 'Shell' not in ID and 'Jio' not in ID else C['c2']))
    if any(q in ID for q in ('Hindustan', 'Nayara', 'Indian')): badge(1.6, -.02, z + t + .15, .95 if 'Hindustan' in ID else .75)
    for i in range(int(L / .3)): V.box(.3 + i * .3, .306 + i * .3, .2, BW - .2, z + .09, z + .1, 'dark')
    XY = [(x, y) for x in (4.4, 9.5, 14.6) for y in (3.1, 8.9)]
    for x, y in XY:
        if 'Bharat' in ID: turned(Q, (x, y, 0), [(.24, 0), (.24, 3.6), (.34, 4.3), (.62, 4.9), (1.15, z + .1)], c3, 24)
        else: V.box(x - .24, x + .24, y - .24, y + .24, 0, z + .1, col); G.box(x - .27, x + .27, y - .27, y + .27, 0, 1.1, c1)
else:      # MRPL: curved roof on Y-shaped columns
    n = 24; zz = lambda x: z + .3 + 1.9 * (1 - ((x - L / 2) / (L / 2)) ** 2); P0 = [L * i / n for i in range(n + 1)]
    for a, b in zip(P0, P0[1:]):
        V.face([(a, .1, zz(a)), (b, .1, zz(b)), (b, BW - .1, zz(b)), (a, BW - .1, zz(a))][::-1], 'soffit'); V.face([(a, 0, zz(a) + .55), (b, 0, zz(b) + .55), (b, BW, zz(b) + .55), (a, BW, zz(a) + .55)], c1); [G.hexa([(a, y, zz(a) - .06), (b, y, zz(b) - .06), (b, y, zz(b) + .62), (a, y, zz(a) + .62)], [(a, y + s, zz(a) - .06), (b, y + s, zz(b) - .06), (b, y + s, zz(b) + .62), (a, y + s, zz(a) + .62)], c1, .5, True) for y, s in ((-.04, .12), (BW + .04, -.12))]
    [G.box(x - .05, x + .05, -.05, BW + .05, zz(x) - .06, zz(x) + .62, c1) for x in (0, L)]; XY = [(x, BW / 2) for x in (4.2, 9.5, 14.8)]
    for x, y in XY: V.box(x - .34, x + .34, y - .34, y + .34, 0, 3.3, c1); G.box(x - .12, x + .12, y - .36, y + .36, .3, 3.2, c2); [G.hexa([(x - .24, y + s * .1, 3.1), (x + .24, y + s * .1, 3.1), (x + .24, y + s * 3.6, zz(x) + .05), (x - .24, y + s * 3.6, zz(x) + .05)], [(x - .24, y + s * .75, 3.1), (x + .24, y + s * .75, 3.1), (x + .24, y + s * 4.4, zz(x) + .05), (x - .24, y + s * 4.4, zz(x) + .05)], c3, .5, True) for s in (-1, 1)]
    badge(3.4, -.02, zz(3.4) + 1.15, .72); LET.append((ID, f, 7.6, zz(9.5) + .12, 3.8, .34, .06, '#ffffff'))
for x in ([2.4, 7., 12., 16.6] if not CURVE else [2.4, 7., 12., 16.6]):
    for y in (2.9, 9.1): zl = z + .06 if not CURVE else zz(x) - .06; V.box(x - .35, x + .35, y - .35, y + .35, zl, zl + .04, 'lamp')
pump = kit('pump', 'blenderkit/kit_gas_station_pump_da59', height=2.05); xs = sorted({x for x, _ in XY})
for x in xs:
    V.box(x - .65, x + .65, 1.4, BW - 1.4, 0, .2, 'kerb'); [V.box(x - .66, x + .66, 1.4 + i * .6, 1.7 + i * .6, .02, .18, 'yellow') for i in range(int((BW - 2.8) / .6))]; [tube(V, (x + s, y, 0), (x + s, y, .95), .055, 'yellow', 10) for y in (1.05, BW - 1.05) for s in (-.35, .35)]
    for y in ((4.9, 7.1) if not CURVE else (3.2, 8.8)): place(pump, Matrix.Translation((x, y, .2)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'))
    G.box(x - .30, x + .30, 3.9 if not CURVE else 2.3, 8.1 if not CURVE else 9.7, 2.55, 2.95, c1); G.box(x - .31, x + .31, 3.88 if not CURVE else 2.28, 8.12 if not CURVE else 9.72, 2.55, 2.61, c2); [G.box(x - .12, x + .12, y - .12, y + .12, .2, 2.55, c3 if 'Jio' not in ID else c1) for y in ((4.0, 8.0) if not CURVE else (2.4, 9.6))]; [G.box(x + s * .305 - .005, x + s * .305 + .005, y - .5, y + .5, 2.66, 2.88, 'g_white') for s in (-1, 1) for y in ((5.0, 7.0) if not CURVE else (3.4, 8.6))]
# office and shop behind
yo = BW + 4.; g = FR(yo); w0 = 16.; x0 = 1.5; S['wall0'] = scan('wall0', 'k_stucco', '#e6e4dc', dirt=AGE * .3, k=.5, size=2.2); op = [(x0 + .6, x0 + 5.4, .12, 2.75), (x0 + 6., x0 + 7.5, .12, 2.75), (x0 + 8.2, x0 + 11.4, .12, 2.75), (x0 + 12., x0 + 15.3, .12, 2.75)]; [V.face(g.quad(*q), 'wall0') for q in cuts((x0, x0 + w0, -.05, 3.9), op)]; V.box(x0, x0 + .2, yo, yo + 6, -.05, 3.9, 'wall0'); V.box(x0 + w0 - .2, x0 + w0, yo, yo + 6, -.05, 3.9, 'wall0'); V.box(x0, x0 + w0, yo + 5.8, yo + 6, -.05, 3.9, 'wall0'); V.box(x0, x0 + w0, yo + .02, yo + 6, 3.55, 3.7, 'roof'); g.block(G, x0 - .2, x0 + w0 + .2, 2.95, 3.95, -.05, .9, c1, .5, True); g.block(G, x0 - .2, x0 + w0 + .2, 2.95, 3.08, -.05, .94, c2, .5, True); [glass_front(G, g, q, 'goods', 1.2, 4.6) for q in op[:3]]; shop_bay(g, op[3][0], op[3][1], 2.75, 'open', 'goods', 4.6, .12); LET.append((ID, g, x0 + 5.6, 3.22, 4., .46, .92, '#ffffff' if 'Shell' not in ID else C['c2'])); f.block(G, 0, 0, 0, 0, 0, 0, 'dark'); g.block(G, x0, x0 + w0, -.05, .12, -5.8, .7, 'steps', .5, True); WET.append(dict(f=g, x0=x0, x1=x0 + w0, z1=2.95, holes=op, led=[], b=None))
# price tower, air pump, fire buckets, plants
tx = -3.4; V.box(tx - .85, tx + .85, -3.3, -2.95, 0, 6.6, cc('tw')); board(G, FR(-3.31), tx - .85, tx + .85, .5, 5.6 if False else 5.6, 'tower', 0, .03, .0, cc('tw')); q = Frame((0, -2.94), (1, 0), (0, 1)); board(G, q, tx - .85, tx + .85, .5, 5.6, 'tower', 0, .03, .0, cc('tw')); G.box(tx - 1.1, tx + 1.1, -3.6, -2.65, 0, .35, 'kerb'); badge(tx, -3.12, 6.55, .62) if CURVE or 'Hindustan' in ID or 'Shell' in ID else None
V.box(17.8, 18.4, 13.2, 13.7, 0, 1.35, c1); tube(V, (18.1, 13.45, 1.35), (18.1, 13.45, 1.7), .12, 'metal'); [turned(Q, (.4 + i * .42, yo - .5, 1.0), [(.0, 0), (.13, .01), (.17, .26), (.0, .26)], 'g_red', 12) for i in range(4)]; G.box(.1, 1.9, yo - .56, yo - .50, 1.36, 1.42, 'g_red'); [G.box(x, x + .05, yo - .56, yo - .5, 0, 1.4, 'g_red') for x in (.1, 1.85)]
B = [dict(x0=0., x1=L, z1=H, f=0., lev=0, rows=[], glass=[], bands=[], fields=[], ribs=None, col='#e6e4dc', wall='wall0')]; DEP = yo + 6; [monsoon(k, q) for k, q in enumerate(WET)]
