"""Recipe: a normal building (hospital, college, hotel, office, flats, school, mall ...) from the measured plan. Runs inside build.py"""
ALLB = list(B); HANG = [b for b in B if b.get('zz')]; B[:] = [b for b in B if not b.get('zz')]
if HINT.get('one'):      # the photo was cut into pieces, in truth it is one long house
    q = max(B, key=lambda b: sum(len(r['w']) for r in b['rows']) * 3 + (b['x1'] - b['x0'])); st_ = [w[0] - v[0] for r in q['rows'] for v, w in zip(r['w'], r['w'][1:])]; st_ = sorted(st_)[len(st_) // 2] if st_ else 3.2; q['z1'] = FL * HINT['n'] + 1. if HINT.get('n') else q['z1']; r0 = q['rows'][-1] if q['rows'] else None; ww = min(2.6, sorted(w[1] - w[0] for w in r0['w'])[len(r0['w']) // 2]) if r0 else 1.5; hh = min(1.9, r0['z1'] - r0['z0']) if r0 else 1.4; st_ = max(st_, ww + .5); nn = int((R0 - L0 - 1) / st_); q.update(x0=L0, x1=R0, ribs=None, fields=[], bands=[], glass=[], cap=None, gable=None); q['rows'] = [dict(z0=FL * i + 1., z1=FL * i + 1. + hh, ribbon=ww > .82 * st_, w=[[(L0 + R0) / 2 + (k - (nn - 1) / 2) * st_ - ww / 2, (L0 + R0) / 2 + (k - (nn - 1) / 2) * st_ + ww / 2] for k in range(nn)]) for i in range(int((q['z1'] - 1.2) / FL))]; B[:] = [q]; H = q['z1']; fmax = fmin = q['f']; YB = YF = -q['f']; DEP = max(DEP, YB + 11)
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
    if HINT.get('blank') or b.get('blank') or b['rows'] or b['glass'] or wd < 5 or b['z1'] < 5.5 or any(s['lay'] == b['lev'] and b['x0'] < (s['b'][0] + s['b'][1]) / 2 < b['x1'] for s in F['signs']): continue
    st = max(SZ[0] * 1.8, 2.9); n = int((wd - 1.) / st); h = min(SZ[1], 1.6); m = int((b['z1'] - .9 - h) / FL) + 1; b['rows'] = [dict(z0=FL * i + 1., z1=FL * i + 1. + h, ribbon=False, w=[[b['x0'] + wd / 2 + (k - (n - 1) / 2) * st - SZ[0] / 2, b['x0'] + wd / 2 + (k - (n - 1) / 2) * st + SZ[0] / 2] for k in range(n)]) for i in range(max(1, m))] if n else []
main = max(B, key=lambda b: (b['x1'] - b['x0']) * b['z1'])
dark_ = lambda h: (lambda r, g, b_: b_ > r + 14 or (r + g + b_) / 3 < 125)(*[int(h[i:i + 2], 16) for i in (1, 3, 5)])
for b in B:      # fronts that are glass from top to bottom
    if HINT.get('glass') and not b['glass'] and b['x1'] - b['x0'] > 3 and b['z1'] > 7 and (dark_(b['col']) or b is main): b['glass'] = [[b['x0'] + .35, b['x1'] - .35, 4.35, b['z1'] - .9]]; b['rows'] = [r for r in b['rows'] if r['z1'] < 4.3]
    if HINT.get('stripes') and b['x1'] - b['x0'] > 4: b['bands'] = [[z, z + FL * .42, HINT['stripes']] for z in [FL * (i + .75) for i in range(int(b['z1'] / FL))] if z + FL * .42 < b['z1'] - .3]
EK = HINT.get('e') or ('portico' if HINT.get('port') else 'tiles' if ROOFT else {'Hotel': 'drive', 'Hospital': 'drive' if W > 26 else 'slab', 'Mall': 'slab', 'Building/apartment': 'drive', 'Cinema': 'slab', 'Bank': 'slab'}.get(TY, 'flat'))
# entrance: where the photo shows a roof over the door or a door, otherwise in the middle of the front
CN = [q for q in F['seen']['canopy'] if q['b'][1] - q['b'][0] > 2.4 and 2.2 < q['b'][3] < 11]; DR = [q for q in F['seen']['door'] if q['b'][2] < 2.5]; cn = max(CN, key=lambda q: (q['b'][1] - q['b'][0]), default=None); e = (cn['b'][0] + cn['b'][1]) / 2 if cn else (DR[0]['b'][0] + DR[0]['b'][1]) / 2 if DR else (main['x0'] + main['x1']) / 2; PT = [b for b in B if 4 < b['x1'] - b['x0'] < .3 * W and L0 + 4 < b['x0'] and b['x1'] < R0 - 4 and b['z1'] > main['z1'] + .8]; e = (PT[0]['x0'] + PT[0]['x1']) / 2 if PT and not cn else e; e = L0 + (R0 - L0) * HINT['ex'] if HINT.get('ex') else e; e = min(max(e, L0 + 3.), R0 - 3.); eb = max((b for b in B if b['x0'] < e < b['x1']), key=lambda b: b['f'], default=main); ew = min(eb['x1'] - eb['x0'] - 1., 5.2); e = min(max(e, eb['x0'] + ew / 2 + .4), eb['x1'] - ew / 2 - .4); top = min(3.1, FL - .5)
if EK == 'portal': ew = min(eb['x1'] - eb['x0'] - 2.4, 6.4 if W > 18 else 4.2); top = min(eb['z1'] - 2.2, FL * 2 - .6 if eb['z1'] > 9 else FL - .4)
if EK == 'drive' and W > 18: ew = min(eb['x1'] - eb['x0'] - 1., 7.)
e = min(max(e, eb['x0'] + ew / 2 + .4), eb['x1'] - ew / 2 - .4)
if not (eb['glass'] and any(g[0] < e < g[1] and g[2] < 1.5 for g in eb['glass'])) and EK != 'none': DOORS[id(eb)] = [(e - ew / 2, e + ew / 2, 0., top)]
SHOPB = []
if EK == 'shops':
    for b in B:
        if b['f'] < fmax - 4 or b['x1'] - b['x0'] < 3.4: continue
        L = [q for q in bays(b['x0'] + .15, b['x1'] - .15, R.choice([3.8, 4.2, 4.6])) if not covered(b, *q, 1.)]; SHOPB.append((b, L)); DOORS[id(b)] = [(p, q, .0, 3.0) for p, q in L]; b['rows'] = [r for r in b['rows'] if r['z0'] > 3.9]; b['glass'] = [[g[0], g[1], max(g[2], 4.1), g[3]] for g in b['glass'] if g[3] > 6]
PO = None
if EK == 'portico': pl_ = [q['b'] for q in F['seen']['pillar'] if q['b'][3] - q['b'][2] > .3 * main['z1']]; PO = HINT['pw'] if HINT.get('pw') else (min([q[0] for q in pl_] + [e - W * .30]) - .4, max([q[1] for q in pl_] + [e + W * .30]) + .4, min(max([q[3] for q in pl_] + [main['z1'] * .62]), main['z1'] - 1.2)); e = (PO[0] + PO[1]) / 2; DOORS[id(eb)] = [(e + k * 3.2 - 1.1, e + k * 3.2 + 1.1, .75, 3.5) for k in (-1, 0, 1)]
for b in B:
    f = Frame((0, -b['f']), (1, 0), (0, -1)); x0, x1, z1 = b['x0'], b['x1'], b['z1']; y0 = -b['f']; back = DEP if b['f'] <= fmin + .8 else YB + .3; wet = len(WET); rw = [dict(r, w=[w for w in r['w'] if not covered(b, *w, r['z0'] + .2)]) for r in b['rows'] if r['z1'] < z1 - .15]; rw = [r for r in rw if r['w']]; sw = rw or [dict(r) for r in main['rows'] if r['z1'] < z1 - .5]; 
    for q in [q for q in F['seen'].get('bar', []) if q['lay'] == b['lev'] and x0 - .5 < (q['b'][0] + q['b'][1]) / 2 < x1 + .5 and (q['b'][3] - q['b'][2]) > 3 and q['b'][1] - q['b'][0] > 3]:      # screen of slats: the windows behind it are not seen
        a, c, z0, z = max(x0 + .1, q['b'][0]), min(x1 - .1, q['b'][1]), q['b'][2], min(z1 - .4, q['b'][3]); q['f'] = b['f']; SCREEN.append(q); n = 'slat' + (q['col'] or '#4a4440')[1:]; S[n] = S.get(n) or plain(n, pho(q['col'] or '#4a4440', .8), .5, vary=.3, scale=3); rw = [dict(r, w=[w for w in r['w'] if not (min(w[1], c) - max(w[0], a) > .3 and min(r['z1'], z) - max(r['z0'], z0) > .3)]) for r in rw]; rw = [r for r in rw if r['w']]; b['rows'] = [dict(r, w=[w for w in r['w'] if not (min(w[1], c) - max(w[0], a) > .3 and min(r['z1'], z) - max(r['z0'], z0) > .3)]) for r in b['rows']]; b['rows'] = [r for r in b['rows'] if r['w']]; f.block(G, a, c, z0, z, .02, .10, 'metal_dark', .5, True); [f.block(V, a, c, y_, y_ + .085, .16, .34, n, .5, True) for y_ in [z0 + i * .17 for i in range(int((z - z0) / .17))]] if q.get('way') != 'upright' else [f.block(V, x_, x_ + .07, z0, z, .14, .34, n, .5, True) for x_ in [a + i * .19 for i in range(int((c - a) / .19))]]; [f.block(V, x_ - .05, x_ + .05, z0 - .05, z + .05, .1, .38, n, .5, True) for x_ in [a + i * (c - a) / max(1, round((c - a) / 2.4)) for i in range(max(1, round((c - a) / 2.4)) + 1)]]
    CO_ = HINT.get('corr') and not b.get('nocorr') and x1 - x0 > 6 and not b['glass'] and z1 > FL * .9
    if CO_: corridor(f, x0, x1, z1, b['wall'], max(2, round((x1 - x0) / HINT['corr'])), ARCH, P_(HINT['two']) if HINT.get('two') else None, rl=HINT.get('rl', 'solid'), pc=P_(HINT['pc']) if HINT.get('pc') else None); b['rows'] = []; rw = []
    holes = [] if CO_ else facade(f, x0, x1, z1, rw, b['wall'], b, True); par = .95 if z1 > 5 else .5; zr = z1 - par
    # sides: the same floors, windows in an even step; only where the side is free
    for x, u, n in ((x0, (0, 1), (-1, 0)), (x1, (0, 1), (1, 0))):
        g = Frame((x, y0), u, n); L = back - y0; o = [q for q in B if q is not b and abs((q['x1'] if n[0] < 0 else q['x0']) - x) < .6 and q['z1'] >= z1 - .5 and q['f'] >= b['f'] - .6]; wd = sorted(w[1] - w[0] for r in sw for w in r['w'])[len([w for r in sw for w in r['w']]) // 2] if sw else 1.5; wd = min(wd, 2.4); st = max(wd * 1.9, 3.); k = int((L - 1.2) / st)
        if L < 1.: continue
        sr = [dict(z0=r['z0'], z1=r['z1'], w=[[L / 2 + (i - (k - 1) / 2) * st - wd / 2, L / 2 + (i - (k - 1) / 2) * st + wd / 2] for i in range(k)]) for r in sw] if k and L > 4.5 and not o and not PANEL else []; hs_ = facade(g, 0, L, z1, sr, b['wall'], dict(b, fields=[], glass=[], ribs=None))
        if L > 8 and not PANEL: [tube(G, g.p(s, .1, .09), g.p(s, z1 - .4, .09), .055, 'pipe', 8) for s in (.35, L - .5)]
        for h in hs_:
            if R.random() < .10 and TY not in ('Church', 'Temple') and h[2] > 1.4: place(kit('ac unit', 'polyhaven/models/exterior_aircon_unit', width=.9, only=lambda o: 'rust' not in o.name.lower()), at(g, h[0] + .5, h[2] - .95, .26)); [g.block(G, h[0] + .5 + q - .02, h[0] + .5 + q + .02, h[2] - .72, h[2] - .68, 0, .45, 'metal_dark', .5, True) for q in (-.3, .3)]
    V.face([(x0, back, -.3), (x1, back, -.3), (x1, back, z1), (x0, back, z1)][::-1], b['wall'])
    if ROOFT and not b.get('flat') and x1 - x0 > 3 and b.get('gable') and b['gable'] - z1 > .6: V.face([(x0, y0, z1), (x1, y0, z1), ((x0 + x1) / 2, y0, b['gable'])], b['wall']); V.face([(x0, back, z1), (x1, back, z1), ((x0 + x1) / 2, back, b['gable'])][::-1], b['wall']); pitched(x0, x1, y0, back, z1, b['gable'] - z1)
    elif ROOFT and not b.get('flat') and x1 - x0 > 3: hip(x0, x1, y0, back, z1, .46, .8 if b['f'] >= fmax - .5 else .6)
    else: V.face([(x0, y0, zr), (x1, y0, zr), (x1, back, zr), (x0, back, zr)], 'roof')
    t = .22; ROOFT and not b.get('flat') and x1 - x0 > 3 or [V.face(p, b['wall']) for p in ([(x0, y0 + t, zr), (x1, y0 + t, zr), (x1, y0 + t, z1), (x0, y0 + t, z1)][::-1], [(x0 + t, y0, zr), (x0 + t, back, zr), (x0 + t, back, z1), (x0 + t, y0, z1)], [(x1 - t, y0, zr), (x1 - t, back, zr), (x1 - t, back, z1), (x1 - t, y0, z1)][::-1], [(x0, back - t, zr), (x1, back - t, zr), (x1, back - t, z1), (x0, back - t, z1)])]
    big = A.get('roof_edge') == 'thick slab that sticks out like a roof edge' or any(q['z1'] - q['z0'] > .5 for q in []); big = F.get('overhang', 0) > 0 and z1 > main['z1'] - 2.6 and x1 - x0 > 2 if 'overhang' in F else big and b is main; ov = min(1.15, .35 + F.get('overhang', .4) * 1.1) if big else .07; EM = paint('edge' + F['edge'][1:], F['edge']) if big and F.get('edge') else 'trim'; ROOFT and not b.get('flat') and x1 - x0 > 3 or [G.box(*q, z1 - (.02 if not big else .24), z1 + (.07 if not big else .06), EM if big else 'coping', .5) for q in ((x0 - ov, x1 + ov, y0 - ov, y0 + t + .05), (x0 - ov, x1 + ov, back - t - .05, back + ov), (x0 - ov, x0 + t + .05, y0, back), (x1 - t - .05, x1 + ov, y0, back))]
    LG = b.get('ledges')
    if LG:
        for r in rw:
            for dz, dp in LG:
                z = (r['z0'] + r['z1']) / 2 + dz
                if not .8 < z < z1 - .15: continue
                for q in cuts((x0, x1, z - .06, z + .16), [(o['x0'], o['x1'], 0, o['z1']) for o in B if o['f'] > b['f'] + .5] + SB(b)): f.block(G, q[0], q[1], z, z + .11, 0, dp, b['wall'], .5, True); len(WET) > wet and WET[wet]['led'].append((q[0], q[1], z, dp))
    elif A.get('floor_ledges') == 'yes' or len(rw) > 5 and not b['ribs']:      # slab edges, they give the front depth
        for r in rw: z = r['z0'] - .32; z > 1 and [(f.block(G, q[0], q[1], z - .07, z + .07, 0, .30, b['wall'], .5, True), len(WET) > wet and WET[wet]['led'].append((q[0], q[1], z, .3))) for q in cuts((x0, x1, z - .07, z + .07), [(o['x0'], o['x1'], 0, o['z1']) for o in B if o['f'] > b['f'] + .5])]
    if b['ribs']:
        q = b['ribs']; n = paint('ribs' + (q['col'] or b['col'])[1:], q['col'] or b['col']) if q['col'] and TY != 'x' else b['wall']; dp = .22 if q['w'] > .55 else .5
        for x in q['x']: [f.block(V, x - q['w'] / 2, x + q['w'] / 2, c[2], c[3], 0, dp, n, .5, True) for c in cuts((x - .05, x + .05, max(0, q['z0']), min(z1 - .02, q['z1'])), [(o['x0'], o['x1'], 0, o['z1'] - .05) for o in B if o['f'] > b['f'] + .5] + DOORS.get(id(b), []) + SB(b))]
        if q['w'] < .75 and len(rw) > 3 and not q['col'] and not LG:      # ribs and slab edges together: deep boxes around the windows
            for r in rw: [(f.block(G, c[0], c[1], c[2], c[3], 0, .42, b['wall'], .5, True), len(WET) > wet and WET[wet]['led'].append((c[0], c[1], c[2], .42))) for z in (r['z0'] - .14, r['z1'] + .30) for c in cuts((x0, x1, z - .06, z + .06), [(o['x0'], o['x1'], 0, o['z1']) for o in B if o['f'] > b['f'] + .5]) if z > q['z0'] - .5]
    if z1 > 6 and not PANEL and not b['glass']: [f.block(G, q[0], q[1], .0, .55, 0, .035, 'plinth', .5, True) for q in cuts((x0, x1, 0., .55), holes)]
    zz = z1 + .05
    for q in F['seen']['railing']:      # railing on the terrace of a lower block
        if abs(q['b'][2] - z1) < 1.1 and q['b'][1] > x0 and q['b'][0] < x1 and b['f'] > fmin + 1: rail(G, f, max(x0 + .1, q['b'][0]), min(x1 - .1, q['b'][1]), zz, zz + .9, -.05, False)
    if b.get('box'): [sunbox(f, w[0], w[1], r['z0'], r['z1'], P_(b['box'])) for r in rw for w in r['w']]
    if b.get('bal'): [balcony(f, w[0], w[1], r['z0']) for r in rw if r['z0'] > 14 for w in r['w']]
    if b.get('slat'): SC_ = P_(b['slat']); [f.block(G, q[0], q[1], q[2], q[3], 0, .06, SC_, .5, True) for i in range(int((x1 - x0) / .62)) for a in [x0 + .3 + i * .62] for h0 in [4.6 + (i * 7 % 5) * 1.3] for q in cuts((a, a + .09, h0, z1 - .6 - (i * 3 % 4) * .8), [tuple(t[:4]) for t in b['fields']] + [tuple(t) for t in b['glass']])]
    if b.get('bx'): [(f.block(V, x0 + p, x0 + p + 4.6, z, z + 3.1, 0, 1.8, b['wall'], .5, True), f.block(G, x0 + p + .3, x0 + p + 4.3, z + .5, z + 2.7, 1.8, 1.83, 'glass_f', .5, True)) for p, z in b['bx']]
    if b.get('dia'):      # diamond shaped windows in two rows
        c1_, c2_ = P_(b['dia'][0]), P_(b['dia'][1]); n_ = int((x1 - x0 - 1) / 2.7); f.block(V, x0, x1, 4.3, z1 - .8, 0, .10, c2_, .5, True)
        for i in range(n_):
            for k, z in enumerate((6.4, 9.6)):
                s = x0 + (x1 - x0) * (i + .5 + .5 * (k % 2) * (i < n_ - 1)) / n_; r = 1.55; flat(f, 'diamond', [(s - r, z), (s, z - r), (s + r, z), (s, z + r)], [[(s - r * .66, z), (s, z - r * .66), (s + r * .66, z), (s, z + r * .66)]], .08, .55, c1_); Q.face(face(f, [f.p(s - r * .7, z, .13), f.p(s, z - r * .7, .13), f.p(s + r * .7, z, .13), f.p(s, z + r * .7, .13)]), 'glass_f'); f.block(G, s - .03, s + .03, z - r * .66, z + r * .66, .13, .20, 'frame', .5, True)
    if b.get('stepg'):      # stepped gable of the old colleges
        TG_ = P_(b['stepg']); m_, w_ = (x0 + x1) / 2, x1 - x0
        for fr_, h0, h1 in ((1., -1.2, .5), (.76, .5, 1.6), (.48, 1.6, 2.7), (.22, 2.7, 3.7)): f.block(V, m_ - w_ * fr_ / 2, m_ + w_ * fr_ / 2, z1 + h0, z1 + h1, -.4, .06, b['wall'], .5, True); f.block(G, m_ - w_ * fr_ / 2 - .08, m_ + w_ * fr_ / 2 + .08, z1 + h1 - .16, z1 + h1 + .06, -.46, .16, TG_, .5, True)
        [f.block(G, x0 - .04, x1 + .04, FL * k_ - .12, FL * k_ + .12, 0, .16, TG_, .5, True) for k_ in (1, 2, 3)]
    if b.get('dst'):      # two flights of stairs meet at a landing on the first floor
        m_ = (x0 + x1) / 2; zl = FL; n_ = 15; f.block(V, m_ - 2.6, m_ + 2.6, 0, zl, 2.2, 4.4, b['wall'], .5, True); f.block(G, m_ - 2.7, m_ + 2.7, zl, zl + .12, 0, 4.5, 'steps', .5, True); arch_glass(Frame((0, -b['f'] - 4.4), (1, 0), (0, -1)), m_, .1, 2.4, 3.2, 'dark'); rail(G, f, m_ - 2.6, m_ + 2.6, zl + .12, zl + 1.1, 4.4, True)
        for s_ in (-1, 1):
            for i in range(n_): a_ = m_ + s_ * (2.6 + i * .34); c_ = a_ + s_ * .34; f.block(G, min(a_, c_), max(a_, c_), 0, zl * (n_ - i) / (n_ + 1), 2.7, 4.3, 'steps', .5, True)
            x_e = m_ + s_ * (2.6 + n_ * .34); [G.hexa([f.p(m_ + s_ * 2.6, 0, d1), f.p(x_e, 0, d1), f.p(x_e, 1.0, d1), f.p(m_ + s_ * 2.6, zl + 1.0, d1)], [f.p(m_ + s_ * 2.6, 0, d0), f.p(x_e, 0, d0), f.p(x_e, 1.0, d0), f.p(m_ + s_ * 2.6, zl + 1.0, d0)], b['wall'], .5, True) for d0, d1 in ((4.3, 4.5), (2.5, 2.7))]
    if b.get('merl'): [f.block(V, x0 + i * 1.5 + .2, x0 + i * 1.5 + .95, z1 - .05, z1 + .55, -.25, .06, b['wall'], .5, True) for i in range(int((x1 - x0) / 1.5))]
    if b.get('fin'): FC_ = P_(b['fin'][0]); [f.block(G, x0 + .5 + i * 1.55, x0 + 1.45 + i * 1.55, 3.4, b['fin'][1] - o, 0, .7 + (i == 1) * .4, FC_, .5, True) for i, o in enumerate((1.6, 0., .9))]
    if b.get('figs'): [(f.block(G, x - .5, x + .5, 0, .8, 0, .7, 'trim', .5, True), figure(*f.p(x, .8, .35)[:2], .8, 2.1, R.choice(['g_red', 'g_orange', 'g_green', 'g_pink']), 'gold', 14)) for k in b['figs'] for x in [x0 + (x1 - x0) * k]]
    if b.get('post'): [poster_board(f, x0 + (x1 - x0) * k, .7, 2.3, .06) for k in (.10, .27, .82)]
    if b.get('archw'): fx_, z_, w_, h_ = b['archw']; arch_glass(f, x0 + (x1 - x0) * fx_, z_, w_, h_)
    if (b.get('ribs') or {}).get('high'): q = b['ribs']; q['high'] > z1 and [(f.block(V, x - q['w'] / 2, x + q['w'] / 2, z1 - .1, q['high'], -.5, .22, paint('ribs' + q['col'][1:], q['col']), .5, True), f.block(G, x - q['w'] / 2 - .08, x + q['w'] / 2 + .08, q['high'], q['high'] + .16, -.58, .30, 'trim', .5, True)) for x in q['x']]
    if HINT.get('quoin'): [f.block(G, a, c, .6 + i * .56, .6 + i * .56 + .44, 0, .06, 'trim', .5, True) for i in range(int((z1 - 1.6) / .56)) for e_ in [.75 if i % 2 else .5] for a, c in ((x0, x0 + e_), (x1 - e_, x1))]
    b['zr'] = zr; b['back'] = back
for b in B:      # air conditioners where the photo shows them (one under a window each)
    f = Frame((0, -b['f']), (1, 0), (0, -1)); seen = [q for q in F['seen']['ac'] if q['lay'] == b['lev'] and b['x0'] < q['b'][0] < b['x1'] and q['b'][2] < b['z1'] - 1]
    for q in seen[:14]: w = min(((abs((w[0] + w[1]) / 2 - q['b'][0]) + abs(r['z0'] - q['b'][3]), w, r) for r in b['rows'] for w in r['w']), default=None, key=lambda t: t[0]); s, z = (w[1][0] + .5, w[2]['z0'] - .95) if w and w[0] < 3 else (q['b'][0], q['b'][2]); covered(b, s, s, z) or (place(kit('ac unit', 'polyhaven/models/exterior_aircon_unit', width=.9, only=lambda o: 'rust' not in o.name.lower()), at(f, s, z, .26)), [f.block(G, s + q - .02, s + q + .02, z + .23, z + .27, 0, .45, 'metal_dark', .5, True) for q in (-.3, .3)], tube(G, f.p(s + .45, z + .3, .05), f.p(s + .45, z - 2.2, .03), .018, 'white', 6))
# entrance: many kinds, chosen by eye or by the type of the house
f = Frame((0, -eb['f']), (1, 0), (0, -1)); fr = eb['f']; big_ = W > 18; ct = min(max(top + .55, 3.55), eb['z1'] - .6) if eb['z1'] > 4.6 else eb['z1'] - .1; cc = paint('porch' + main['col'][1:], main['col'], AGE * .8); NP = None; po = 1.2
if EK == 'portico':
    po = 4.4; portico(f, PO[0], PO[1], PO[2], int(HINT.get('port', 6)), cc, po)
    if HINT.get('pt'): porch_tiles(Frame((0, -eb['f'] - po + .4), (1, 0), (0, -1)), e, 9., 3.6, 4.2, cc, 4); po = 8.4
elif EK == 'portal': ph = DOORS[id(eb)][0][3] if id(eb) in DOORS else top; NP = portal(f, e, ew, ph, P_(HINT['two']) if HINT.get('two') else cc if not near_white(main['col']) else P_('#dcd8cf')); po = 1.6
elif EK == 'slab': po = 2.6 if big_ else 1.9; NP = porch_slab(f, e, ew + (3. if big_ else 1.2), ct, po, 'alu_grey')
elif EK == 'tiles' and HINT.get('big'): po = 6.5; porch_tiles(f, e, 12., 3.9, po, cc, 4)
elif EK == 'gable' and HINT.get('big'): po = 6.8; NP = porch_gable(f, e, 11.5, 4.6, po, cc, 4)
elif EK == 'tiles': po = 4.0 if big_ else 2.8; porch_tiles(f, e, ew + (1.6 if big_ else .6), min(ct, 3.4), po, cc, 4 if ew > 6 else 2)
elif EK == 'gable': po = 4.0 if big_ else 2.8; NP = porch_gable(f, e, ew + (2.4 if big_ else .8), ct, po, cc)
elif EK == 'drive': po = 6.2 if big_ else 3.6; NP = porch_drive(f, e, min(W * .5, 13.) if big_ else ew + 1.2, max(ct, 3.7), po, cc)
elif EK == 'shops':
    po = 1.3; stairs(f, L0, R0, .25, 1); sb = [grow(q['b'], .05) for q in F['signs']]
    for b, L in SHOPB: shops(Frame((0, -b['f']), (1, 0), (0, -1)), L, 3.0, .92, e if b is eb else None, boards_=not any(q[2] < 4.4 and q[3] > 3. and q[1] - q[0] > .3 * W for q in sb))
    f.block(G, e - ew / 2 - .4, e + ew / 2 + .4, 3.05, 3.3, 0, 1.5, 'alu_grey', .5, True); NP = (3.36, ew + .4, .42, 1.0)
elif EK != 'none': po = 4.2 if big_ else 2.6; NP = porch_flat(f, e, ew + (3.2 if big_ else 1.), ct, po, cc)
if id(eb) in DOORS and EK != 'shops': glass_front(G, f, DOORS[id(eb)][0], 'lobby', 1.3, 5.)
if HINT.get('minaret'): minaret(L0 + (R0 - L0) * .24, YF - 1.3, 0, .95, H * 1.55, P_('#ecebe4'), P_('#a9c795'), P_('#a9c795')); dome((L0 + R0) / 2, DEP * .45, H, min(W, DEP) * .22, 'g_green', onion=True)
for b in HANG: b['wall'] = paint('wall' + b['col'][1:], b['col']); y0 = -b['f']; V.box(b['x0'], b['x1'], y0, YB + .3, b['zz'], b['z1'], b['wall']); G.box(b['x0'] - .05, b['x1'] + .05, y0 - .05, YB + .3, b['z1'], b['z1'] + .08, 'coping'); V.face([(b['x0'], y0, b['zz'] - .004), (b['x0'], YB, b['zz'] - .004), (b['x1'], YB, b['zz'] - .004), (b['x1'], y0, b['zz'] - .004)], 'soffit'); b.get('lou') and [G.box(b['x0'] + .3, b['x1'] - .3, y0 - .34, y0 - .02, b['zz'] + .5 + i * .46, b['zz'] + .56 + i * .46, 'metal_dark') for i in range(int((b['z1'] - b['zz'] - 1.) / .46))]; b.get('pil') and [column(x, y0 + 1., 0, .32, b['zz'], c_, 'square') for k, x in enumerate([b['x0'] + 1. + i * (b['x1'] - b['x0'] - 2.) / 4 for i in range(5)]) for c_ in [b['wall'] if k % 2 else P_('#f0c62c')]]
if HINT.get('disc'):      # umbrella roof on top of a tower
    x, r, h_ = HINT['disc']; y = DEP * .5; [tube(G, (x + 5 * math.cos(a), y + 5 * math.sin(a), H - .8), (x + 5.6 * math.cos(a), y + 5.6 * math.sin(a), H + h_), .28, 'trim', 12) for a in [T2 * i / 8 for i in range(8)]]; turned(Q, (x, y, H + h_), [(0, .0), (r, .5), (r + .2, .9), (r, 1.2), (0, 1.0)], 'trim', 40); turned(Q, (x, y, H - .8), [(4., 0), (4., h_ + .8)], 'glass_f', 28)
if HINT.get('heli'): x, r = HINT['heli']; y = DEP * .5; S['hg'] = plain('hg', '#2f7f56', .7); [tube(G, (x + (r - 1.) * math.cos(a), y + (r - 1.) * math.sin(a), H - .8), (x + (r - 1.) * math.cos(a), y + (r - 1.) * math.sin(a), H + 2.4), .25, 'metal', 10) for a in [T2 * i / 10 for i in range(10)]]; turned(Q, (x, y, H + 2.4), [(0, 0), (r, 0), (r, .45), (r - .8, .46), (0, .46)], 'trim', 44); turned(Q, (x, y, H + 2.87), [(r - 1.1, 0), (0, .01)], 'hg', 44); [G.box(x + a, x + b, y + c, y + d, H + 2.89, H + 2.90, 'g_white') for a, b, c, d in ((-2., -1.2, -2.6, 2.6), (1.2, 2., -2.6, 2.6), (-1.2, 1.2, -.4, .4))]
if HINT.get('ba'):      # one big flat arch over the entrance
    xc, hw, z_, ri = HINT['ba']; y = YF - 2.4; P0 = [(xc + hw * math.cos(math.pi - math.pi * i / 28), z_ + ri * math.sin(math.pi * i / 28)) for i in range(29)]; [G.hexa([(a[0], y, a[1]), (b_[0], y, b_[1]), (b_[0], y, b_[1] + .95), (a[0], y, a[1] + .95)], [(a[0], YF + .2, a[1]), (b_[0], YF + .2, b_[1]), (b_[0], YF + .2, b_[1] + .95), (a[0], YF + .2, a[1] + .95)], cc, .5, True) for a, b_ in zip(P0, P0[1:])]; [column(x, y + .6, 0, .42, z_ + .2, cc, 'doric') for x in (xc - hw + .2, xc + hw - .2)]; [G.box(a, c_, y + .1, YF + .1, z_ + .02, z_ + .95, cc) for a, c_ in ((xc - hw - 4., xc - hw + .1), (xc + hw - .1, xc + hw + 3.6))]
if HINT.get('sky'):      # sheet roof on posts above the terrace, against sun and rain
    S['skyr'] = tiles_('skyr', 'k_sheet', dirt=.5); x0, x1, y0, y1 = L0 - .8, R0 + .8, YF - 1.2, DEP + .6; z = main['z1']; slope([(x0, y0, z + 2.1), (x1, y0, z + 2.1), (x1, y1, z + 3.), (x0, y1, z + 3.)], 'skyr'); V.face([(x0, y0, z + 2.06), (x0, y1, z + 2.96), (x1, y1, z + 2.96), (x1, y0, z + 2.06)], 'metal'); [tube(G, (x, y, z - .9), (x, y, z + 2.1 + .9 * (y - y0) / (y1 - y0)), .05, 'metal_dark', 8) for x in [x0 + 1.2 + i * (x1 - x0 - 2.4) / max(2, int((x1 - x0) / 5)) for i in range(max(2, int((x1 - x0) / 5)) + 1)] for y in (YF + .4, (YF + DEP) / 2, DEP - .4)]; [tube(G, (x0, y, z + 2.02), (x1, y, z + 2.02), .04, 'metal_dark', 6) for y in (YF + .4,)]
for x, w_ in HINT.get('bill') or []:      # hoardings on the roof
    g = Frame((0, YF + 1.6), (1, 0), (0, -1)); z = main['z1'] + 1.2; k_ = R.randrange(8); poster_board(g, x - w_ * .5, z, 4.6, .1, k_); g.block(G, x - w_ * .5 + 3.3, x + w_ * .5, z, z + 4.6, .06, .10, ['g_red', 'g_blue', 'g_orange'][k_ % 3], .5, True); words(['GRAND OPENING', 'BEST OFFERS', 'CALL TODAY'][k_ % 3], g, x + 1.7, z + 2., w_ - 4., 1., .12, '#ffffff'); [(tube(G, (a, YF + 1.8, main['z1'] - .9), (a, YF + 1.8, z + 4.4), .07, 'metal_dark', 8), tube(G, (a, YF + 4., main['z1'] - .9), (a, YF + 1.9, z + 3.6), .05, 'metal_dark', 6)) for a in (x - w_ * .45, x, x + w_ * .45)]
if F.get('rnd'): q = F['rnd']; round_tower(q['x'], YF + q['r'] + 1.5, q['r'], q['z0'], q['n'], FL, paint('wall' + main['col'][1:], main['col']), q.get('sign')); H = max(H, q['z0'] + q['n'] * FL + 6.5)
for t in F.get('tx') or []:
    b = ALLB[t[6]]; xm = b['x0'] + (b['x1'] - b['x0']) * t[1]; len(t) > 7 and Frame((0, -b['f']), (1, 0), (0, -1)).block(G, xm - t[3] * .55, xm + t[3] * .55, t[2] - t[4] * .35, t[2] + t[4] * 1.35, 0, .08, P_(t[7]), .5, True); words(t[0], Frame((0, -b['f']), (1, 0), (0, -1)), b['x0'] + (b['x1'] - b['x0']) * t[1], t[2], t[3], t[4], .10 if t[2] < b['z1'] - t[4] else -.4, t[5]); NAMED = True
# signs as real boards or letters
BIG = max((s for s in F['signs'] if not s['logo'] and (s['b'][1] - s['b'][0]) > 2.6 * (s['b'][3] - s['b'][2]) and (s['b'][1] - s['b'][0]) > 4), key=lambda s: (s['b'][1] - s['b'][0]) * (s['b'][3] - s['b'][2]), default=None)
LT = {}; q_ = SIGND + '/letters.json'; LT = json.load(open(q_, encoding='utf-8-sig')) if os.path.exists(q_) else {}; LET = []
for s in F['signs']:
    b = next((b for b in sorted(B, key=lambda b: -b['f']) if b['lev'] == s['lay'] and b['x0'] - .5 < (s['b'][0] + s['b'][1]) / 2 < b['x1'] + .5), None)
    if not b or s['b'][3] > b['z1'] + 1 or s['kind'] == 'not a sign' or not s['lines'] and not s['logo'] and s is not BIG and TY not in ('Mall', 'Cinema', 'Hotel'): continue
    g = Frame((0, -b['f'] - (.4 if any(min(s['b'][1], q['b'][1]) - max(s['b'][0], q['b'][0]) > .3 and min(s['b'][3], q['b'][3]) - max(s['b'][2], q['b'][2]) > .3 for q in SCREEN) else 0)), (1, 0), (0, -1)); s0, s1, z0, z1 = s['b']; w, h = s1 - s0, z1 - z0
    if s is BIG:      # the big board carries the name
        bg = s['bg'] or '#23407c'; S['sg_big'] = clad('sg_big', pho(bg), .35, 0, .02, .15, '#3a3a3a', .3); g.block(G, s0, s1, z0, z1, .02, .2, 'metal_dark', .5, True); g.block(G, s0 + .05, s1 - .05, z0 + .05, z1 - .05, .19, .215, 'sg_big', .5, True); words(NM, g, (s0 + s1) / 2, z0 + h * .2, w * .9, h * .6, .24, '#f2f2ee' if lum(bg) < 150 else '#1d3f77'); NAMED = True; continue
    if s['kind'] == 'letters' and s['lines'] and LT.get(f"{s['n']}_0"):
        for i, l in enumerate(s['lines']): x = l['box'] if l['box'][2] - l['box'][0] > 60 and l['box'][3] - l['box'][1] > 60 else [60, 100, 940, 900]; LT.get(f"{s['n']}_{i}") and LET.append((f"{s['n']}_{i}", g, s0 + w * x[0] / 1000, z1 - h * x[3] / 1000, w * (x[2] - x[0]) / 1000, h * (x[3] - x[1]) / 1000, .06, l['colour']))
    elif os.path.exists(f"{SIGND}/{s['n']}.png"): n = f"sign_{s['n']}"; S[n] = signm(n, f"{SIGND}/{s['n']}.png", 0., .45); board(G, g, s0, s1, z0, z1, str(s['n']), .02, .2, min(.05, h * .05), 'metal_dark')
NAMED or NP and words(NM, f, e, NP[0], NP[1], NP[2], NP[3], '#1d3f77' if near_white(main['col']) else '#5a2417')
if HINT.get('ten'): [tenant(Frame((0, -b['f']), (1, 0), (0, -1)), x, x + 3., z - .55, z + .5, .02, .2, 'small') for b in B if b['x1'] - b['x0'] > 9 for z in [FL * 2 + .1] for n_ in [max(1, int((b['x1'] - b['x0']) / 5))] for q in range(n_) if R.random() < .7 for x in [b['x0'] + .6 + (b['x1'] - b['x0'] - 4.2) * q / max(1, n_ - 1)]]
# what stands on Indian roofs
rb = max(B, key=lambda b: (b['x1'] - b['x0']) * (b['back'] + b['f'])); x0, x1, y0, y1, zr = rb['x0'], rb['x1'], -rb['f'], rb['back'], rb['zr']
if x1 - x0 > 12 and y1 - y0 > 7 and not ROOFT and TY not in ('Church', 'Temple', 'Mosque'):
    sx, sy = x0 + (x1 - x0) * R.uniform(.55, .7), y0 + (y1 - y0) * .5; V.box(sx, sx + 5, sy, min(y1 - .5, sy + 4.5), zr, zr + 3., rb['wall']); G.box(sx - .25, sx + 5.25, sy - .25, min(y1 - .3, sy + 4.7), zr + 3., zr + 3.15, 'coping'); stain(Z, Frame((sx, sy), (1, 0), (0, -1)), 0, 5, 3. + zr, 2., [], 'st_top', .01); stain(Z, Frame((sx, sy), (0, 1), (-1, 0)), 0, 3.5, 3. + zr, 2., [], 'st_top', .01)
    tk = kit('water tank', 'lib/tank_black.blend', height=1.75); [(G.box(sx - 2.2 - i * 1.7, sx - .8 - i * 1.7, sy + .4, sy + 1.8, zr, zr + 1.3, 'slab'), place(tk, Matrix.Translation((sx - 1.5 - i * 1.7, sy + 1.1, zr + 1.3)) @ Matrix.Rotation(R.uniform(0, 6), 4, 'Z'))) for i in range(2 + (W > 40) * 2)]; place(kit('dish', 'lib/dish1.blend', height=1.5), Matrix.Translation((sx + 2, sy + 1.4, zr + 3.15)) @ Matrix.Rotation(-.5, 4, 'Z'))
    if W > 24: sp = kit('solar', 'blenderkit/kit_3_6kw_solar_panels_structure_1b40'); [place(sp, Matrix.Translation((x0 + (x1 - x0) * .16 + i * 6.6, y0 + (y1 - y0) * .55, zr))) for i in range(int((x1 - x0) * .3 / 6.6))]
place(kit('power box', 'polyhaven/models/utility_box_02', height=1.3), Matrix.Translation((R0 - 1.6, -eb['f'] - 1.2 if eb['x1'] > R0 - 3 else YB - 1.5, 0)))
# slats: a dark screen of thin slats, or a roof of beams that sticks out
for q in F['seen'].get('bar', []):
    b = next((b for b in B if b['lev'] == q['lay'] and b['x0'] - .5 < (q['b'][0] + q['b'][1]) / 2 < b['x1'] + .5), None); s0, s1, z0, z1 = q['b']
    if not b or s1 - s0 < 2.2 or q in SCREEN: continue
    f = Frame((0, -b['f']), (1, 0), (0, -1)); tops = [r['z1'] for r in b['rows'] if r['z1'] < z1 + .4 and any(w[1] > s0 and w[0] < s1 for w in r['w'])]; z = (max(tops) + .38) if tops else z1; n = paint('beam' + b['col'][1:], (max((o for o in B if o['f'] > b['f']), key=lambda o: o['f'], default=b)['col']), AGE); s0, s1 = max(b['x0'], s0), min(b['x1'], s1)
    if z1 - z0 > 1.2: f.block(V, s0, s1, z, z + .32, 1.25, 1.45, n, .5, True); f.block(V, s0, s1, z + .02, z + .26, 0, .12, n, .5, True); [f.block(V, x_ - .05, x_ + .05, z + .06, z + .24, .1, 1.27, n, .5, True) for x_ in [s0 + .3 + i * .55 for i in range(int((s1 - s0 - .4) / .55))]]; [f.block(V, x_ - .16, x_ + .16, z - .03, z + .35, 0, 1.47, n, .5, True) for x_ in (s0 + .18, (s0 + s1) / 2, s1 - .16)]
# the name on the big blank wall, under the emblem
for s in F['signs']:
    b = next((b for b in B if b['lev'] == s['lay'] and b['x0'] < (s['b'][0] + s['b'][1]) / 2 < b['x1']), None)
    if b and (s['logo'] or s['kind'] != 'letters') and not b['rows'] and s is not BIG and b['x1'] - b['x0'] > 4 and s['b'][1] - s['b'][0] < .6 * (b['x1'] - b['x0']) and s['b'][2] > 2.4: words(NM, Frame((0, -b['f']), (1, 0), (0, -1)), (b['x0'] + b['x1']) / 2, s['b'][2] - .75, (b['x1'] - b['x0']) * .8, .5, .05, '#2b2f36'); break
# pointed roofs and small roofs on top
for b in B:
    x0, x1, z1, y0 = b['x0'], b['x1'], b['z1'], -b['f']; f = Frame((0, y0), (1, 0), (0, -1)); m = (x0 + x1) / 2
    if b.get('gable') and b['gable'] - z1 > .6 and not (ROOFT and not b.get('flat') and x1 - x0 > 3):
        t = min(b['gable'], z1 + (x1 - x0) * .42); V.face([f.p(x0, z1, .02), f.p(x1, z1, .02), f.p(m, t, .02)], b['wall']); y1 = min(b['back'], y0 + 9); V.face([(x0, y1, z1), (x1, y1, z1), (m, y1, t)][::-1], b['wall']); o_ = .45; k = (t - z1) / (m - x0)
        for sg, e_ in ((-1, x0 - o_), (1, x1 + o_)):
            a = [(e_, y0 - .5, z1 - o_ * k), (m, y0 - .5, t), (m, y1 + .3, t), (e_, y1 + .3, z1 - o_ * k)]; a = a if sg < 0 else a[::-1]; slope([(p[0], p[1], p[2] + .16) for p in a], 'rooftiles'); V.face(a[::-1], 'soffit'); c = [(e_, y0 - .5, z1 - o_ * k - .06), (m, y0 - .5, t - .06), (m, y0 - .5, t + .18), (e_, y0 - .5, z1 - o_ * k + .18)]; V.face(c if sg < 0 else c[::-1], 'trim')
        r_ = min(.75, (t - z1) * .3); tube(G, f.p(m, z1 + (t - z1) * .36, .0), f.p(m, z1 + (t - z1) * .36, .09), r_ + .1, 'trim', 24); tube(G, f.p(m, z1 + (t - z1) * .36, .02), f.p(m, z1 + (t - z1) * .36, .10), r_, 'metal_dark', 24); f.block(G, x0 - .1, x1 + .1, z1 - .14, z1 + .06, -.1, .22, 'trim', .5, True)
    if b.get('cap'):
        a0, a1, t = b['cap']; m_ = (a0 + a1) / 2; hw = min(max(a1 - a0, 4.6 * (t - z1)) / 2, (x1 - x0) * .32); m_ = min(max(m_, x0 + hw + .3), x1 - hw - .3); a0, a1 = m_ - hw, m_ + hw; w_c = a1 - a0; d_ = min(9., b['back'] - y0 - 1); y_ = y0 + .8; zb = z1 - .1; za = zb + 1.0; c2 = next((q[2] for o in B for q in o['bands']), None); n = paint('cap' + c2[1:], c2) if c2 else 'trim'; V.box(a0 + .8, a1 - .8, y_ + .6, y_ + d_ - .6, zb, za, b['wall']); P0 = [(a0, y_, za), (a1, y_, za), (a1, y_ + d_, za), (a0, y_ + d_, za)]; q_ = min(w_c, d_) * .36; P1 = [(a0 + q_, y_ + q_, t), (a1 - q_, y_ + q_, t), (a1 - q_, y_ + d_ - q_, t), (a0 + q_, y_ + d_ - q_, t)]; [V.face([P0[i], P0[(i + 1) % 4], P1[(i + 1) % 4], P1[i]], b['wall']) for i in range(4)]; V.face(P0[::-1], 'soffit'); G.box(a0 - .08, a1 + .08, y_ - .08, y_ + d_ + .08, za - .16, za + .05, n); G.box(P1[0][0] - .05, P1[1][0] + .05, P1[0][1] - .05, P1[2][1] + .05, t, t + .9, b['wall']); G.box(P1[0][0] - .3, P1[1][0] + .3, P1[0][1] - .3, P1[2][1] + .3, t + .9, t + 1.08, n)
# life: cables, pipes, old window coolers, plants on sills
SILL = []
for b in B:
    f = Frame((0, -b['f']), (1, 0), (0, -1)); own = [w + [r['z0'], r['z1']] for r in b['rows'] for w in r['w'] if not covered(b, *w, r['z0'] + .2)]; base = max([o['z1'] for o in B if o['f'] > b['f'] + .5 and o['x0'] < b['x1'] - 1 and o['x1'] > b['x0'] + 1] or [0.])
    if not own or PANEL: continue
    for w in own:
        q = R.random()
        if q < .035 and w[3] - w[2] < 1.9 and TY not in ('Church', 'Temple', 'Mosque'): place(kit('window cooler', 'blenderkit/kit_windows_ac_unit_2e87', width=.62), at(f, w[0] + .42, w[2] + .02, .12))
        elif q < .075: SILL.append(((w[0] + (w[1] - w[0]) * R.uniform(.25, .75), -b['f'] - .02, w[2] + .01), .5))
    if b['z1'] - base > 4:
        gaps = [] if b['x1'] - b['x0'] < 9 else [(p[1] + n[0]) / 2 for r in b['rows'][-1:] for p, n in zip(r['w'], r['w'][1:]) if n[0] - p[1] > .35]; R.shuffle(gaps); ribs = (b.get('ribs') or {}).get('x', [])
        for x in gaps[:max(1, len(gaps) // 6)]:
            if any(abs(x - r) < .5 for r in ribs): continue
            tube(G, f.p(x, base + .05, .07), f.p(x, b['z1'] - .3, .07), .055, 'pipe', 8); [f.block(G, x - .09, x + .09, z, z + .05, 0, .13, 'metal_dark', .5, True) for z in [base + 1. + i * 2.4 for i in range(int((b['z1'] - base - 1) / 2.4))]]
        for _ in range(1 + int((b['x1'] - b['x0']) / 14)):      # black cables, never quite straight
            r = R.choice(b['rows']); w = R.choice(r['w']); x = w[0] - .12 - R.random() * .2; z = b['z1']; p = f.p(x, z, .03)
            if x < b['x0'] + .1 or covered(b, x, x, r['z0']): continue
            while z > r['z0'] + .3: z2 = z - R.uniform(.7, 1.4); x2 = x + R.uniform(-.035, .035); e2 = f.p(x2, z2, .035); tube(G, p, e2, .011, 'cable', 5); p, z, x = e2, z2, x2
            tube(G, p, f.p(w[0] + .06, r['z0'] + .15, .0), .011, 'cable', 5)
# an invented banner on the fence, like everywhere in the town
if TY in ('Hospital', 'College', 'School', 'Hotel') and W > 20:
    t1, c1 = {'Hospital': ('FREE EYE CHECK-UP CAMP', '#1f7a4d'), 'College': ('ADMISSIONS OPEN 2027', '#b3261e'), 'School': ('ADMISSIONS OPEN 2027', '#b3261e'), 'Hotel': ('LUNCH BUFFET  RS 349', '#c2571a')}[TY]; g = Frame((0, YF - po - 4.2 + .4 - .16), (1, 0), (0, -1)); bx = min(R0 - 6, e + 5.5); S['banner'] = clad('banner', c1, .45, 0, .03, .3, '#4a463d', .1); g.block(G, bx, bx + 4.2, .3, 1.38, 0, .02, 'banner', .5, True); words(t1, g, bx + 2.1, .72, 3.8, .42, .03, '#f4efdc'); g.block(G, bx + .15, bx + 4.05, .42, .56, .02, .025, 'g_yellow', .5, True)
[monsoon(n, q) for n, q in enumerate(q for q in WET if (q['x1'] - q['x0']) * q['z1'] > 12)]
