"""Runs inside Blender: plan.json + text.json -> finished building with pictures. x along the front, y into the building, z up.
blender -b --python builder.py -- <id> [quick]      quick = only the comparison picture, no street"""
import sys, os, json, math, random; ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ROOT, os.path.dirname(ROOT) + '/Build']; from bk import *; from common import load, dump, WORK; from looks import *; from pieces import *; import pieces, looks
AR = sys.argv[sys.argv.index('--') + 1:]; ID = AR[0]; QUICK = 'quick' in AR; D = f'{WORK}/{ID}'; P, X = load(D + '/plan.json'), load(D + '/text_used.json') or load(D + '/text.json'); J = next(j for j in load(ROOT + '/jobs.json') if j['id'] == ID); LT = json.load(open(D + '/signs/letters.json', encoding='utf-8-sig')) if os.path.exists(D + '/signs/letters.json') else {}; FIX = load(D + '/fix.json', {}) or {}; R = random.Random(ID); pieces.R.seed(ID); looks.RN.seed(ID)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; main = X['main']; Q = [q for i, q in enumerate(P['parts']) if i not in FIX.get('drop', [])]; L0, R0, H, LEV = P['left'], P['right'], P['height'], P['levels']; W = R0 - L0; YB = -min(LEV); FR = [Frame((0, -f), (1, 0), (0, -1)) for f in LEV]; TY = J['type']
PETROL = 'petrol' in ID.lower() or TY == 'Petrol pump'; SHOP = bool(J['chain']) and not PETROL; OLD = TY in ('Church', 'Temple', 'Mosque', 'College', 'School', 'Museum and sight') and (sum(q['k'] == 'pillar' for q in Q) > 3 or any(q.get('arch') for q in Q)); PANEL = main['wall_finish'] in ('metal panels', 'glass'); SIGN = {s['sign']: s for s in X['signs']}
DIRT = {'new and clean': .25, 'slightly dirty': .5, 'dirty and stained': .85, 'old with moss': 1.1}[main['condition']]; DIRT = DIRT * .6 if SHOP else max(DIRT, .3)      # after some monsoons nothing on a Mangalore street is spotless
STYLE = {'restaurant': 'food', 'shop with shelves': 'goods', 'clothes shop': 'cloth'}.get(main['behind_the_big_glass'], 'lobby') if J['chain'] or TY in ('Bakery and sweets', 'Jewellery', 'Cafe', 'Ice cream', 'Shop', 'Electronics') else 'lobby'; STYLE = {'Restaurant': 'food', 'Clothes and shoes': 'cloth', 'Mall': 'cloth', 'Supermarket': 'goods', 'Hospital': 'lobby'}.get(TY, STYLE)
WS = dict(kind={'sliding glass': 'sliding', 'hinged with frame': 'hinged', 'large fixed glass': 'large', 'louvred glass': 'louvred'}[main['window_type']], grills=main['metal_grills_on_windows'] and not SHOP and TY != 'Mall', curtains={'mostly closed': 'closed', 'half open': 'half', 'blinds': 'blinds'}.get(main['curtains'], 'none'), shade=main['concrete_sunshade_over_windows'] and not OLD and not SHOP, old=OLD, panel=PANEL or SHOP, wall='wall0')
V, G, Z, LET, YF = Mesh('building'), Mesh('details'), Mesh('dirt'), [], -max(LEV); C1 = P['layer_colours']; dc = lambda a, b: sum(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for i in (1, 3, 5)); WM = {l: next((m for m in range(l) if dc(C1[l], C1[m]) < 30), l) for l in range(len(LEV))}; wm = lambda l: f'wall{WM[l]}'
def put_sign(M, f, q):
    if any(o['k'] == 'bar' and min(q['b'][1], o['b'][1]) > max(q['b'][0], o['b'][0]) and min(q['b'][3], o['b'][3]) - max(q['b'][2], o['b'][2]) > .5 for o in Q): f = Frame(f.o + f.nn * .5, f.du, (f.nn.x, f.nn.y))      # hangs in front of the slats
    s0, s1, z0, z1 = q['b']; w, h = s1 - s0, z1 - z0; x = SIGN.get(q['sign']); th = min(1.4, max(.14, q.get('r', 0))) if q.get('r', 0) > .3 else .14
    if not x or x['kind'] == 'not a sign' and (w * h < 3 or SHOP): return
    if x['kind'] == 'letters' and x['lines'] and f"{q['sign']}_0" in LT:
        for i, l in enumerate(x['lines']):
            b = l['box'] if l['box'][2] - l['box'][0] > 60 and l['box'][3] - l['box'][1] > 60 else [60, 100, 940, 900]; k = f"{q['sign']}_{i}"
            if LT.get(k): LET.append((k, f, s0 + w * b[0] / 1000, z1 - h * b[3] / 1000, w * (b[2] - b[0]) / 1000, h * (b[3] - b[1]) / 1000, .09, l['colour']))
        if LET: f.block(M, s0 + .1, s1 - .1, z0 + h * .3, z0 + h * .34, 0, .07, 'metal_dark', .5, True)
    else:
        board(M, f, s0, s1, z0, z1, str(q['sign']), 0, th, min(.05, h * .05), 'metal_dark' if h < 2 else 'alu_grey')
        if h > 1. and w > 2.5: [(tube(M, f.p(s, z1 + .02, th * .5), f.p(s, z1 + .32, th + .55), .018, 'metal_dark', 6), f.block(M, s - .1, s + .1, z1 + .24, z1 + .32, th + .45, th + .65, 'metal_dark', .5, True)) for s in [s0 + w * (i + .5) / max(2, int(w / 2.2)) for i in range(max(2, int(w / 2.2)))]]      # lamps over the board
def petrol():
    global BR; b = J['name'].lower(); c1, c2, c3 = ('#ee6a1f', '#0b2f7a', '#f4f4f2') if 'indian' in b else ('#0a4a9c', '#d8232a', '#f4f4f2') if 'hp' in b or 'hindustan' in b else ('#f7d117', '#0a57a6', '#f4f4f2') if 'bharat' in b or 'bp' in b else ('#f7d117', '#d8232a', '#f4f4f2') if 'shell' in b else ('#0a57a6', '#f4f4f2', '#d8232a')
    BR = dict(c1=c1, c2=c2, c3=c3); L, B, z, t = 17., 11., 5.2, 1.05; f = Frame((0, 0), (1, 0), (0, -1)); fr = [f, Frame((0, 0), (0, 1), (-1, 0)), Frame((L, 0), (0, 1), (1, 0)), Frame((0, B), (1, 0), (0, 1))]; V.box(.1, L - .1, .1, B - .1, z + .1, z + t - .1, 'soffit'); V.box(.05, L - .05, .05, B - .05, z + t - .12, z + t - .05, 'steel')
    for i, g in enumerate(fr):
        l = L if i in (0, 3) else B; g.block(G, 0, l, z, z + t, -.1, .02, 'c1', .5, True); g.block(G, 0, l, z + t - .08, z + t, -.1, .05, 'c3', .5, True); g.block(G, 0, l, z, z + .06, -.1, .05, 'c3', .5, True); flat(g, 'stripes', [(0, z + .08)] + [(l * .36 * k / 12, z + .08 + t * .8 * (k / 12) ** .7) for k in range(1, 13)] + [(0, z + t * .9)], [], .02, .035, 'c2'); stain(Z, g, .1, l - .1, z + t - .08, .5, [], 'st_top', .04)
        for k in range(int(l / 1.6)): g.block(G, .8 + k * 1.6 - .006, .8 + k * 1.6 + .006, z + .06, z + t - .08, .02, .024, 'dark')
        if 'brand' in LT: h = t * .42; w = min(l * .34, 4.6); LET.append(('brand', g, (l - w - .7) if i in (0, 1) else .7, z + t * .3, w, h, .04, '#ffffff'))
    for i in range(int(L / .3)): V.box(.3 + i * .3, .306 + i * .3, .2, B - .2, z + .09, z + .1, 'dark')
    for x in (2.2, 6.4, 10.6, 14.8):
        for y in (2.6, 8.4): V.box(x - .35, x + .35, y - .35, y + .35, z + .06, z + .1, 'lamp'); frame4(G, Frame((x, y), (1, 0), (0, -1)), -.38, .38, z + .02, z + .1, .03, -.38, -.35, 'metal_dark')
    for x in (4.4, 12.6):
        for y in (3.0, 8.0): V.box(x - .22, x + .22, y - .22, y + .22, 0, z + .1, 'c3'); V.box(x - .24, x + .24, y - .24, y + .24, .2, 1.5, 'c1'); V.box(x - .245, x + .245, y - .245, y + .245, 1.5, 1.62, 'c2'); stain(Z, Frame((x - .22, y - .222), (1, 0), (0, -1)), 0, .44, z, 2.2, [], 'st_top')
        V.box(x - .62, x + .62, 1.6, 9.4, 0, .2, 'kerb'); [V.box(x - .63, x + .63, 1.6 + i * .6, 1.9 + i * .6, .02, .18, 'yellow') for i in range(13)]
        for y in (4.4, 6.6):
            V.box(x - .3, x + .3, y - .5, y + .5, .2, 2.1, 'c3'); V.box(x - .31, x + .31, y - .51, y + .51, 1.72, 2.12, 'c1'); V.box(x - .305, x + .305, y - .46, y + .46, .3, .62, 'c2')
            for sx in (-1, 1): a = x + sx * .305; V.box(min(a, a + sx * .02), max(a, a + sx * .02), y - .34, y + .34, 1.22, 1.62, 'dark'); [V.box(min(a, a + sx * .03), max(a, a + sx * .03), y - .3, y + .3, 1.27 + i * .11, 1.34 + i * .11, 'lcd') for i in range(3)]; V.box(min(a, a + sx * .1), max(a, a + sx * .1), y + .28, y + .42, .85, 1.12, 'c2'); tube(V, (a + sx * .1, y + .35, 1.05), (a + sx * .22, y + .5, .45), .02, 'dark', 6); tube(V, (a + sx * .22, y + .5, .45), (a + sx * .05, y + .52, 1.85), .02, 'dark', 6)
        [tube(V, (x, y, 0), (x, y, .95), .055, 'yellow', 10) for y in (1.2, 9.8)]
    g = Frame((1., 13.5), (1, 0), (0, -1)); op = [(.6, 5.2, .1, 2.75), (5.8, 7.4, .1, 2.75), (8.2, 11.4, .1, 2.75), (12, 14.4, .1, 2.75)]; flat(g, 'office', [(0, -.1), (15, -.1), (15, 3.7), (0, 3.7)], [loop(o, 0) for o in op], -.2, 0, 'wall0'); V.box(1., 16., 13.8, 19.5, 3.55, 3.7, 'roof'); V.box(1., 1.2, 13.5, 19.5, 0, 3.7, 'wall0'); V.box(15.8, 16., 13.5, 19.5, 0, 3.7, 'wall0'); V.box(1., 16., 19.3, 19.5, 0, 3.7, 'wall0'); g.block(G, 0, 15, 3., 3.85, 0, .25, 'c1', .5, True); g.block(G, 0, 15, 3., 3.1, 0, .27, 'c2', .5, True); [glass_front(G, g, o, 'goods', 1.2, 5.) for o in op]; stain(Z, g, 0, 15, .05, .8, op, 'st_base', up=True)
    if 'brand' in LT: LET.append(('brand', g, 5.6, 3.25, 3.6, .42, .27, '#ffffff'))
    tx = -3.2; V.box(tx - .8, tx + .8, -3.2, -2.9, 0, 6.4, 'c3'); V.box(tx - .82, tx + .82, -3.22, -2.88, 5., 6.4, 'c1'); V.box(tx - .82, tx + .82, -3.22, -2.88, 0, .8, 'c2'); [(V.box(tx - .66, tx + .66, -3.24, -2.86, 1.2 + i * .92, 1.95 + i * .92, 'dark'), V.box(tx + .02, tx + .56, -3.25, -2.85, 1.38 + i * .92, 1.76 + i * .92, 'lcd')) for i in range(4)]
    if 'brand' in LT: LET.append(('brand', Frame((tx - .8, -3.22), (1, 0), (0, -1)), .2, 5.55, 1.2, .3, .01, '#ffffff'))
    V.box(15.2, 16.6, 11.2, 11.9, 0, 1.3, 'c1'); tube(V, (15.6, 11.5, 1.3), (15.6, 11.5, 1.6), .12, 'metal'); return 0, L, 6.4, 19.5
BR = {}
def house():
    sky, st = P['sky_line'], P['step']; at = lambda s: sky[min(len(sk_) - 1, max(0, int((s - L0) / st)))]; sk_ = sky; PO = [(l['lev'], [[(a, -.6 if b < .05 else b) for a, b in lp] for lp in l['loops']]) for l in P['layers']]; hit = lambda a, b, g=.05: min(a[1], b[1]) - max(a[0], b[0]) > -g and min(a[3], b[3]) - max(a[2], b[2]) > -g; ar = lambda b: (b[1] - b[0]) * (b[3] - b[2])
    def fits(b, lp): e = [(b[0] + (b[1] - b[0]) * i / 5, z) for i in range(6) for z in (b[2], b[3])] + [(s, b[2] + (b[3] - b[2]) * i / 5) for i in range(6) for s in (b[0], b[1])]; return all(inside(p, lp[0]) and not any(inside(p, h) for h in lp[1:]) for p in e)
    def into(b, lp):
        """the opening, cut back on the sides where it would stick out of its wall"""
        c = list(b); e = lambda p: inside(p, lp[0]) and not any(inside(p, h) for h in lp[1:])
        if not e(((b[0] + b[1]) / 2, (b[2] + b[3]) / 2)): return None
        for _ in range(14):
            g = (c[0] - .05, c[1] + .05, max(.03, c[2] - .05), c[3] + .05); w, h = b[1] - b[0], b[3] - b[2]; k = [i / 6 for i in range(7)]; L, R_ = [[e((x, g[2] + (g[3] - g[2]) * a)) for a in k] for x in g[:2]]; B_, T_ = [[e((g[0] + (g[1] - g[0]) * a, z)) for a in k] for z in g[2:]]
            if all(L + R_ + B_ + T_): return c if c[1] - c[0] > .45 * w and c[3] - c[2] > .45 * h else None
            n = [sum(not v for v in s) for s in (L, R_, B_, T_)]; j = max(range(4), key=lambda i: n[i] - (.5 if i == 2 and b[2] < .3 else 0)); c[j] += (1, -1, 1, -1)[j] * .05 * (w if j < 2 else h)
        return None
    def level(s, z):
        for l, lp in reversed(PO):
            if inside((s, z), lp[0]) and not any(inside((s, z), h) for h in lp[1:]): return l
        return 0
    global Q
    for c in [q for q in Q if SHOP and q['k'] == 'canopy' and q['b'][1] - q['b'][0] > 1.6 and q['b'][2] < .45 * q['b'][3] + 1.]:      # portal of a shop: a glass door belongs into it
        s0, s1, z0, z1 = c['b']; d_ = [q for q in Q if q['k'] in ('door', 'window', 'glass facade') and q['b'][0] > s0 - .3 and q['b'][1] < s1 + .3]; zf = min([q['b'][2] for q in d_] + [max(z0, 0.)]); Q = [q for q in Q if q not in d_] + [dict(k='door', b=[s0 + .3, s1 - .3, zf if zf > .3 else 0., z1 - .5], r=min(-1.2, min([q.get('r', 0) for q in d_] or [0])), lay=c['lay'], n=-1, sc=1., portal=True)]
    big = [q['b'] for q in Q if q['k'] in ('shop sign', 'billboard') and (q['b'][1] - q['b'][0]) * (q['b'][3] - q['b'][2]) > 8]; N_ = []
    for q in Q:      # a glass front goes on beside and under the big boards
        if q['k'] != 'glass facade' or not any(min(q['b'][1], s[1]) - max(q['b'][0], s[0]) > .5 and min(q['b'][3], s[3]) - max(q['b'][2], s[2]) > .5 for s in big): N_.append(q); continue
        hull = [min(s[0] for s in big), max(s[1] for s in big)]; N_ += [dict(q, b=[r[0], r[1], r[2], r[3] - .1]) for r in cuts(tuple(q['b']), [grow(s, .15) for s in big]) if r[1] - r[0] > 1.6 and r[3] - r[2] > 1.6]
    Q = N_
    SG = [q for q in Q if 'sign' in q and q['k'] != 'logo']; OPS, AP = [[] for _ in PO], []
    for q in sorted((q for q in Q if q['k'] in ('window', 'archway', 'door', 'glass facade', 'shutter') or q['k'] == 'balcony' and q['b'][3] - q['b'][2] > 1.9), key=lambda q: (q['k'] == 'glass facade' and not SHOP, q.get('added', False), -ar(q['b']))):
        b = list(q['b'])
        if q['k'] in ('door', 'archway', 'shutter') or q['k'] == 'glass facade' and b[2] < 1.: b[2] = 0. if b[2] < (1.1 if not SHOP else .35) else b[2]
        if b[1] - b[0] < .3 or b[3] - b[2] < .3: continue
        if q['k'] in ('window', 'door') and any(min(b[1], s['b'][1]) - max(b[0], s['b'][0]) > .5 * (b[1] - b[0]) and min(b[3], s['b'][3]) - max(b[2], s['b'][2]) > .5 * (b[3] - b[2]) for s in SG): continue
        if q['k'] == 'glass facade':
            for s in SG:
                if ar(s['b']) > 12 and hit(b, s['b'], 0): b[1] = s['b'][0] if s['b'][0] > b[0] + 2 and s['b'][0] + s['b'][1] > b[0] + b[1] else b[1]; b[0] = s['b'][1] if s['b'][1] < b[1] - 2 and s['b'][0] + s['b'][1] < b[0] + b[1] else b[0]
        ok = None
        for i, (l, lp) in sorted(enumerate(PO), key=lambda a: (a[1][0] != q['lay'], -a[1][0])):
            c = into(b, lp)
            if c: ok = (i, c); break
        if not ok: continue
        if ok[1][1] - ok[1][0] < .45 or ok[1][3] - ok[1][2] < .4: continue
        i, b = ok; hs = [o for o in OPS[i] if hit(b, o['b'])]; q = dict(q, b=b)
        if hs and q['k'] != 'glass facade': continue
        if hs:
            if sum(ar(o['b']) for o in hs) > .45 * ar(b) or any(o['k'] in ('archway', 'glass facade') for o in hs): continue
            OPS[i][:] = [o for o in OPS[i] if o not in hs]
        OPS[i].append(q)
    lv = [[] for _ in LEV]
    for i, (l, lp) in enumerate(PO):
        f = FR[l]; lv[l] += [q['b'] for q in OPS[i]]; flat(f, f'wall {i}', lp[0], lp[1:] + [loop([*q['b'][:2], max(q['b'][2], 0.), q['b'][3]], q.get('arch')) for q in OPS[i]], -.3, 0., wm(l)); back = -(LEV[l] - min(LEV)) - .3; up = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(lp[0], lp[0][1:] + lp[0][:1])) > 0
        for a, b in zip(lp[0], lp[0][1:] + lp[0][:1]):
            if a[1] < 0 and b[1] < 0: continue
            n = (b[1] - a[1], a[0] - b[0]) if up else (a[1] - b[1], b[0] - a[0]); ln = math.hypot(*n) or 1; m = 'roof' if n[1] / ln > .5 else 'soffit' if n[1] / ln < -.5 else wm(l); V.face([f.p(*a, -.3), f.p(*b, -.3), f.p(*b, back - .3), f.p(*a, back - .3)], m)
            if n[1] / ln > .97 and abs(a[0] - b[0]) > .7:      # top edge: coping and the black streaks of the rain
                s0, s1 = sorted((a[0], b[0])); z = max(a[1], b[1]); f.block(G, s0 - .05, s1 + .05, z - .02, z + .07, -.36, .06, 'trim' if not SHOP else 'coping', .5, True)
                if not PANEL and z > 2.4: stain(Z, f, s0, s1, z, min(2.8, z * .4) * (.5 + .6 * DIRT), [grow(o, .05) for o in lv[l]] + [s['b'] for s in SG if s['lay'] == l], 'st_top')
        if not PANEL and min(p[1] for p in lp[0]) < 0: xs = [p[0] for p in lp[0] if p[1] < 0]; stain(Z, f, min(xs), max(xs), .02, 1.1 * (.5 + .7 * DIRT), [grow(q['b'], .05) for q in OPS[i]], 'st_base', up=True)
        if PANEL:
            zz = [p[1] for p in lp[0]]; xx = [p[0] for p in lp[0]]
            for s in lines(min(xx), max(xx), 1.25)[1:-1]: [f.block(G, s - .006, s + .006, r[2], r[3], 0, .003, 'dark') for r in cuts((s - .05, s + .05, 0, max(zz)), lv[l]) for _ in [0] if inside((s, (r[2] + r[3]) / 2), lp[0]) and inside((s, r[3] - .06), lp[0]) and inside((s, r[2] + .06), lp[0])]
            for z in lines(0, max(zz), 1.2)[1:-1]: [f.block(G, r[0], r[1], z - .006, z + .006, 0, .003, 'dark') for r in cuts((min(xx), max(xx), z - .05, z + .05), lv[l]) if inside((r[0] + .06, z), lp[0]) and inside((r[1] - .06, z), lp[0])]
    for q in P['paint']: [FR[q['lay']].block(V, *r, 0, .012, f"paint{q['c']}") for r in cuts(tuple(q['b']), lv[q['lay']]) if level((r[0] + r[1]) / 2, (r[2] + r[3]) / 2) == q['lay']]
    SF = dict(brick='brick', wood='wood', beam='wood', stone='blocks', granite='granite', marble='marble', tile='blocks', metal='panel', cladding='panel', plinth='granite')
    for q in Q:
        if q['k'] == 'surface' and ar(q['b']) > 2.5 and ar(q['b']) < .35 * W * H: m = next((v for k, v in SF.items() if k in q.get('word', '')), None); m and m != 'panel' and [FR[q['lay']].block(V, *r, 0, .03, 'sf_' + m, .5, True) for r in cuts(tuple(q['b']), lv[q['lay']] + [s['b'] for s in SG])]
    CA = [q for q in Q if q['k'] == 'canopy' and q['b'][1] - q['b'][0] > 1.]
    for i, (l, lp) in enumerate(PO):
        f = FR[l]
        for q in OPS[i]:
            b = s0, s1, z0, z1 = q['b']; k = q['k']
            if k == 'window': win(G, f, dict(q, light='col' in q and lum(q['col']) > 128), dict(WS, wall=wm(l)))
            elif k == 'glass facade': glass_front(G, f, b, STYLE, q.get('panes') or 1.3, min(6., 3. + (s1 - s0) * .3), 'spandrel' if z1 - z0 > 5.5 and not SHOP else None)
            elif k == 'shutter': shutter(G, f, b)
            elif k == 'balcony': [G.face(p, wm(l)) for p in (f.quad(s0, s1, z0, z1, -1.4), [f.p(s0, z0, 0), f.p(s0, z0, -1.4), f.p(s0, z1, -1.4), f.p(s0, z1, 0)], [f.p(s1, z0, 0), f.p(s1, z0, -1.4), f.p(s1, z1, -1.4), f.p(s1, z1, 0)], [f.p(s0, z1, 0), f.p(s1, z1, 0), f.p(s1, z1, -1.4), f.p(s0, z1, -1.4)])]; f.block(G, s0 - .05, s1 + .05, z0 - .14, z0 + .02, -1.4, .7, wm(l), .5, True); rail(G, f, s0, s1, z0, z0 + 1.05, .67, OLD); win(G, Frame(f.o - f.nn * 1.38, f.du, (f.nn.x, f.nn.y)), dict(b=[s0 + (s1 - s0) * .2, s0 + (s1 - s0) * .8, z0 + .02, min(z1 - .1, z0 + 2.2)]), dict(WS, kind='sliding', shade=False, grills=False, panel=True))
            else:      # entrance: recessed as deep as the depth picture says
                r_ = -q.get('r', 0); e = max(.22, min(1.6 if SHOP else 3.5, r_)) if r_ > .4 else 2.6 if q.get('arch') and OLD else .22; wa = 'accent' if SHOP else wm(l); [G.face(p, m_) for p, m_ in (([f.p(s0, z0, 0), f.p(s0, z0, -e), f.p(s0, z1, -e), f.p(s0, z1, 0)], wa), ([f.p(s1, z0, 0), f.p(s1, z0, -e), f.p(s1, z1, -e), f.p(s1, z1, 0)], wa), ([f.p(s0, z1, 0), f.p(s1, z1, 0), f.p(s1, z1, -e), f.p(s0, z1, -e)], wa), ([f.p(s0, z0 + .01, 0), f.p(s1, z0 + .01, 0), f.p(s1, z0 + .01, -e), f.p(s0, z0 + .01, -e)], 'steps'))]; m_ = (s0 + s1) / 2; g = Frame(f.o - f.nn * e, f.du, (f.nn.x, f.nn.y))
                if OLD and z0 < .5:
                    dw, dh = min((s1 - s0) * .7, 2.4), min((z1 - z0) * .72, 2.9); G.face(g.quad(s0, s1, z0, z1, 0), wm(l)); G.face(g.quad(m_ - dw / 2, m_ + dw / 2, z0, z0 + dh, .03), 'dark')
                    for a, c in ((m_ - dw / 2, m_ - .02), (m_ + .02, m_ + dw / 2)): g.block(G, a, c, z0 + .02, z0 + dh, 0, .09, 'wood', .5, True); [frame4(G, g, a + .12, c - .12, z0 + y_, z0 + y_ + dh * .36, .05, .09, .12, 'wood') for y_ in (dh * .08, dh * .54)]
                else:      # glass double door, the room goes on behind it
                    zt = min(z1, z0 + 2.6); zt = z1 if z1 - zt < .5 else zt; n = 2 if s1 - s0 > 1.2 else 1
                    for a in range(n): u, v = s0 + (s1 - s0) * a / n, s0 + (s1 - s0) * (a + 1) / n; frame4(G, g, u + .01, v - .01, z0 + .02, zt, .06, -.04, .02, 'mull'); G.face(g.quad(u + .06, v - .06, z0 + .08, zt - .06, -.01), 'glass_f', R.random()); h_ = v - .16 if a == 0 and n == 2 else u + .16; tube(G, g.p(h_, z0 + .85, .06), g.p(h_, z0 + 1.45, .06), .016, 'metal', 8)
                    if zt < z1: G.face(g.quad(s0, s1, zt, z1, -.01), 'glass_f', R.random()); g.block(G, s0, s1, zt - .03, zt + .03, -.05, .03, 'mull', .5, True)
                    interior(G, g, s0, s1, z0, z1, STYLE, 5., True)
                if q.get('arch') and OLD: flat(f, 'trims', loop(grow([s0, s1, z0 + .22, z1], .22), 1), [loop([s0, s1, z0 + .01, z1], 1)], 0, .1, 'trim'); f.block(G, m_ - .16, m_ + .16, z1 - .05, z1 + .6, 0, .2, 'trim', .5, True)
            if k == 'window' and not PANEL and not SHOP and z0 > 1.: [stain(Z, f, a, a + .3, z0 - .07, .9 * (.5 + DIRT), [grow(o, .04) for o in lv[l]], 'st_top', step=.6) for a in (s0 - .12, s1 - .18) if R.random() < .35 + DIRT * .6]
    # mouldings; they stop at openings and signs
    for z, a, b, l in P['ledges']:
        f = FR[l]; long = b - a > .5 * W
        if not OLD and (not long or any(abs(z - e) < .4 for r in lv[l] for e in r[2:])): continue
        for s0, s1, _, _ in cuts((a, b, z - .1, z + .1), [grow(r, .04) for r in lv[l]] + [s['b'] for s in SG if s['lay'] == l]):
            if s1 - s0 < .8 or level((s0 + s1) / 2, z - .15) != l: continue
            if OLD: [f.block(G, s0 - e, s1 + e, z + u, z + v, 0, w_ * (1.35 if long else 1.), 'trim', .5, True) for u, v, w_, e in ((-.2, -.08, .1, 0), (-.08, .04, .2, .03), (.04, .12, .3, .06))]
            elif not PANEL: f.block(G, s0, s1, z - .07, z + .05, 0, .16, 'trim', .5, True)
            PANEL or stain(Z, f, s0, s1, z - (.2 if OLD else .07), 1. * (.4 + DIRT), [grow(o, .05) for o in lv[l]], 'st_top')
    for q in Q:
        s0, s1, z0, z1 = b = q['b']; k = q['k']; l = q['lay']; f = FR[l]; ow = [o for o in OPS for o in o]
        if k in ('railing', 'balcony', 'statue', 'pillar', 'planter', 'air conditioner', 'screen') and z0 > at((s0 + s1) / 2) - .2: continue
        if k == 'pillar' and z1 - z0 > .9 and not any(o['k'] in ('archway', 'glass facade') and min(s1, o['b'][1]) - max(s0, o['b'][0]) > .6 * (s1 - s0) and z1 < o['b'][3] for o in ow):
            c = next((c for c in CA if s0 > c['b'][0] - .8 and s1 < c['b'][1] + .8 and z1 < c['b'][3] and z1 - z0 > 1.5), None)
            if q.get('r', 0) > .9 or c: r_ = min(.45, (s1 - s0) * .42); d_ = max(.8, min(q.get('r', 0) if not c else min(8., c['f'] - LEV[c['lay']]) - .8, 8.)); p = f.p((s0 + s1) / 2, 0, d_); tube(V, p, (p[0], p[1], c['b'][3] - .3 if c else z1), max(.13, r_), 'column', 20); turned(V, p, [(r_ * 1.5, 0), (r_ * 1.5, .12), (r_ * 1.1, .16)], 'column', 20)
            else: pillar(G, f, q, OLD, 'trim' if not SHOP else wm(l))
        elif k == 'bar' and not any(ar(s['b']) > 1 and min(s1, s['b'][1]) - max(s0, s['b'][0]) > .5 * (s1 - s0) and z0 > s['b'][2] - .3 and z1 < s['b'][3] + .3 for s in SG): t = min(.5, max(.18, q.get('r', 0))); f.block(G, s0, s1, z0, z1, .05, .05 + t, 'bars', .5, True)
        elif k == 'railing' and s1 - s0 > .8: rail(G, f, s0, s1, z0, min(z1, z0 + 1.6), .42 if OLD else .1, OLD, 'metal' if not SHOP else 'metal_dark'); OLD and f.block(G, s0, s1, z0 - .12, z0, 0, .45, 'trim', .5, True)
        elif k == 'balcony' and z1 - z0 <= 1.9 and s1 - s0 > .8 and not any(o['k'] == 'railing' and min(s1, o['b'][1]) - max(s0, o['b'][0]) > .5 * (s1 - s0) and min(z1, o['b'][3]) - max(z0, o['b'][2]) > .3 * (z1 - z0) for o in Q): e = .6 if s1 - s0 > 3 else .3; f.block(G, s0, s1, z0 - .16, z0, 0, e, 'trim', .5, True); rail(G, f, s0, s1, z0, z1, e - .04, OLD)
        elif k == 'air conditioner' and s1 - s0 < 2.: ac(G, f, (s0 + s1) / 2, z0)
        elif k == 'statue' and z1 - z0 < 5 and OLD: statue(G, f, q)
        elif k == 'cross' and TY == 'Church': cross(G, f, q)
        elif k == 'dome': r = (s1 - s0) / 2; turned(V, f.p((s0 + s1) / 2, z0, -r), [(r * math.cos(a * math.pi / 20), (z1 - z0) * math.sin(a * math.pi / 20)) for a in range(11)], 'trim', 28)
        elif k == 'staircase' and z0 < 1.2 and s1 - s0 > .8: steps(G, f, [s0, s1, 0, next((o['b'][2] for o in ow if o['k'] == 'door' and hit((s0, s1, 0, 9), o['b'])), min(z1, 1.4)) or min(z1, .6)])
        elif k == 'planter' and s1 - s0 < 5: f.block(G, s0, s1, z0, z0 + (z1 - z0) * .8, 0, .4, 'sf_planter', .5, True); PLANT.append((f.p((s0 + s1) / 2, z0 + (z1 - z0) * .7, .2), s1 - s0))
        elif k == 'screen' and ar(b) > .5: n = max(2, int((s1 - s0) / .16)); m = max(2, int((z1 - z0) / .16)); [f.block(G, s0 + (s1 - s0) * i / n - .012, s0 + (s1 - s0) * i / n + .012, z0, z1, .0, .03, 'trim' if OLD else 'metal') for i in range(n + 1)]; [f.block(G, s0, s1, z0 + (z1 - z0) * i / m - .012, z0 + (z1 - z0) * i / m + .012, .0, .03, 'trim' if OLD else 'metal') for i in range(m + 1)]
        elif k == 'canopy' and s1 - s0 > 1.:
            c = P['camera']; kf = (c['dist'] - LEV[l]) / c['dist']; ex = max(.5, min(8., q.get('f', 0) - LEV[l]))
            if SHOP and z0 < .45 * z1 + 1.: e = min(1.2, max(.5, ex)); zl = 0.; [f.block(V, a, c_, zl, z1, 0, e, 'accent', .5, True) for a, c_ in ((s0, s0 + .3), (s1 - .3, s1))]; f.block(V, s0, s1, z1 - .5, z1, 0, e, 'accent', .5, True); [flat(f, 'stripes', [(s0 + (s1 - s0) * u, z1 - .02), (s0 + (s1 - s0) * u + .16, z1 - .02), (s0 + (s1 - s0) * u + .16, z1 - .48), (s0 + (s1 - s0) * u, z1 - .48)], [], e, e + .012, 'white') for u in (.42, .52, .62)]
            else:      # roof over the entrance, as far out as the depth picture says
                g = (c['dist'] - LEV[l] - ex) / (c['dist'] - LEV[l]); mv = lambda a: c['x'] + (a - c['x']) * g; zt = c['y'] + (z1 - c['y']) * g; a, b_ = mv(s0), mv(s1); th = min(.75, max(.22, (z1 - z0) * .3)); zt = max(zt, 2.7); f.block(V, a, b_, zt - th, zt, 0, ex, 'canopy', .5, True); f.block(V, a - .04, b_ + .04, zt - .1, zt + .02, -.05, ex + .05, 'coping', .5, True); G.face([f.p(a + .05, zt - th - .004, .05), f.p(b_ - .05, zt - th - .004, .05), f.p(b_ - .05, zt - th - .004, ex - .05), f.p(a + .05, zt - th - .004, ex - .05)], 'soffit'); [f.block(G, s - .09, s + .09, zt - th - .02, zt - th - .006, d - .09, d + .09, 'lamp') for s in lines(a, b_, 1.8)[1:-1] for d in (ex * .3, ex * .75)]
                if ex > 2.5 and not any(o['k'] == 'pillar' and o['b'][0] > s0 - 1 and o['b'][1] < s1 + 1 and o['b'][3] < z1 for o in Q): [tube(V, f.p(s, 0, ex - .7), f.p(s, zt - th, ex - .7), .16, 'column', 16) for s in (a + .9, b_ - .9)]
        if 'sign' in q: put_sign(G, f, q)
    # ---- sides, back, roof
    srt = sorted(sky); Hb = srt[int(len(srt) * (.1 if OLD else .3))]; Hb = srt[len(srt) // 2] if Hb < H * .35 else Hb; Hb = max(Hb, 2.8); dep = P['map']['depth'] if P['map'] else 9.; dep = YB + (min(max(dep, 6.), 70.) if not SHOP else 9.); U = P['map']['outline'] if P['map'] and not P['map'].get('turned') and abs(math.log(W / P['map']['L'])) < .17 else None
    if U: k = W / P['map']['L']; U = [(min(R0, max(L0, L0 + a * k)), YB + max(0, min(dep - YB, b))) for a, b in U]; a_ = sum(U[i][0] * U[(i + 1) % len(U)][1] - U[(i + 1) % len(U)][0] * U[i][1] for i in range(len(U))); U = U if a_ > 0 else U[::-1]
    if not U or max(q[0] for q in U) - min(q[0] for q in U) < .8 * W: dep = min(dep, YB + max(12., 1.6 * W)); U = [(L0, YB), (R0, YB), (R0, dep), (L0, dep)]
    lo_ = [i for i, v in enumerate(sky) if v >= Hb - 1.3]; a0, a1 = L0 + lo_[0] * st, min(R0, L0 + (lo_[-1] + 1) * st)      # lower wings at the ends
    if a0 > L0 + 1.2 and len(U) == 4: h = sorted(sky[:lo_[0]])[lo_[0] // 2]; h > 1 and V.box(L0, a0, YB + .3, dep, 0, h - .1, 'wall0'); U = [(max(a0, x), y) for x, y in U]
    if a1 < R0 - 1.2 and len(U) == 4: k_ = sky[lo_[-1] + 1:]; h = sorted(k_)[len(k_) // 2]; h > 1 and V.box(a1, R0, YB + .3, dep, 0, h - .1, 'wall0'); U = [(min(a1, x), y) for x, y in U]
    for i, v in enumerate(sky): a = L0 + i * st; a0 <= a < a1 and v < Hb - .15 and V.box(a, a + st, YB + .33, YB + .4, max(0, v - .4), Hb - .02, 'wall0')
    par = 0 if OLD and main['roof'] == 'red clay tiles' else .9; Zr = Hb - par; V.face([(x, y + (.3 if y < YB + .3 else 0), Zr) for x, y in U], 'roof'); rows = {}
    for q in [q for o in OPS for q in o]:
        if q['k'] == 'window' and q['b'][3] < Zr - .1 and q['b'][3] - q['b'][2] < 4: rows.setdefault(round((q['b'][2] + q['b'][3]) / 2 / 1.1), []).append(q)
    RW = []
    for r in sorted(rows.values(), key=lambda r: -len(r)): z0, z1 = sorted(q['b'][2] for q in r)[len(r) // 2], sorted(q['b'][3] for q in r)[len(r) // 2]; w = min(2.6, sorted(q['b'][1] - q['b'][0] for q in r)[len(r) // 2]); all(min(z1, o[1]) - max(z0, o[0]) < -.5 for o in RW) and RW.append((z0, z1, w, sum(bool(q.get('arch')) for q in r) > len(r) / 2))
    if not RW and not SHOP: RW = [(z + 1., z + 2.4, 1.5, False) for z in lines(0, Zr, 3.4)[:-1] if z + 2.8 < Zr]
    for i in range(len(U)):
        a, b = Vector(U[i]), Vector(U[(i + 1) % len(U)]); L = (b - a).length
        if L < .3 or max(a.y, b.y) < YB + 1.5 and abs(b.y - a.y) < 1.5: continue
        u = (b - a) / L; g = Frame(a, u, (u.y, -u.x)); A = []
        for z0, z1, w, arc in RW:
            gap = max(w * 1.9, 3.2); n = 0 if PANEL or SHOP else int((L - 1.6) / gap); A += [dict(b=[(L - (n - 1) * gap) / 2 + k * gap - w / 2, (L - (n - 1) * gap) / 2 + k * gap + w / 2, z0, z1], arch=arc) for k in range(n)]
        A = A[:220]; flat(g, 'side wall', [(0, -.6), (L, -.6), (L, Hb), (0, Hb)], [loop(q['b'], q['arch']) for q in A], -.25, 0., 'wall0'); [win(G, g, q, dict(WS, shade=WS['shade'] or not OLD and not PANEL), True) for q in A]; B = [grow(q['b'], .05) for q in A]
        for z, c in P['bands']: z < Hb and [g.block(V, *r, 0, .012, f'paint{c}') for r in cuts((0, L, z - .1, z + .1), B)]
        if not PANEL:
            stain(Z, g, 0, L, Hb, min(3.2, Hb * .4) * (.6 + .6 * DIRT), B, 'st_top'); stain(Z, g, 0, L, .02, 1.3, B, 'st_base', up=True); g.block(G, -.04, L + .04, Hb - .02, Hb + .07, -.3, .06, 'coping', .5, True)
            for k in range(1, max(2, int(L / 11))): s = L * k / max(2, int(L / 11)) + .4; tube(G, g.p(s, 0, .08), g.p(s, Hb - .3, .08), .055, 'pipe', 8)
            [ac(G, g, q['b'][0] - .1, q['b'][2] - .9) for q in A if R.random() < .07 and q['b'][2] > 1.5 and TY not in ('Church', 'Temple')]
    i = 0      # towers and gables above the main roof get their own body
    while i < len(sky):
        if sky[i] < Hb + 1.3: i += 1; continue
        k = i
        while k < len(sky) and sky[k] >= Hb + 1.3 and abs(sky[k] - sky[max(i, k - 1)]) < 1.5: k += 1
        k = max(k, i + 1); a, b = L0 + i * st, min(R0, L0 + k * st); z = sky[i:k]; hi, w = max(z), b - a; i = k
        if w < 1.: continue
        mid, ed = max(z[len(z) // 3:len(z) * 2 // 3 + 1]), max(z[0], z[-1]); z_ = sorted(z)[len(z) // 2]; l = level((a + b) / 2, z_ - .8); y0 = -LEV[l]
        if OLD and w > 5 and mid > ed + 1.2 and min(mid - z[len(z) // 4], mid - z[len(z) * 3 // 4]) > .7:      # gable: tiled roof running back
            e = min(z[0], z[-1]) - .2; m = (a + b) / 2; t = hi - .6; y1 = dep * .9; V.box(a, b, y0 + .3, y1, Zr, e, wm(l)); [V.face(q, 'rooftiles') for q in ([(a - .4, y0 + .25, e - .1), (m, y0 + .25, t), (m, y1, t), (a - .4, y1, e - .1)], [(m, y0 + .25, t), (b + .4, y0 + .25, e - .1), (b + .4, y1, e - .1), (m, y1, t)])]; V.face([(a, y1, e), (b, y1, e), (m, y1, t)], wm(l)); continue
        dp = min(dep * .9 - y0, w if w < W * .45 else dep * .9); h = z_ - .4; OW = [q for o, (l2, _) in zip(OPS, PO) if l2 == l for q in o if q['k'] == 'window']
        for g, L in ((Frame((a, y0), (0, 1), (-1, 0)), dp), (Frame((b, y0), (0, 1), (1, 0)), dp), (Frame((a, y0 + dp), (1, 0), (0, 1)), w)):
            A = [dict(b=[q['b'][0] - a, q['b'][1] - a, q['b'][2], q['b'][3]], arch=q.get('arch')) for q in OW if q['b'][0] > a and q['b'][1] < b and q['b'][2] > Zr and q['b'][3] < h - .1 and q['b'][1] - a < L - .1]; flat(g, 'tower wall', [(0, Zr - .5), (L, Zr - .5), (L, z_), (0, z_)], [loop(q['b'], q['arch']) for q in A], -.25, 0, wm(l)); [win(G, g, q, WS) for q in A]; PANEL or stain(Z, g, 0, L, z_, 2.2, [grow(q['b'], .05) for q in A], 'st_top')
            for z, a_, b_, l2 in P['ledges']: z > Hb and z < z_ and a_ < b and b_ > a and not PANEL and [g.block(G, r[0], r[1], z - .08, z + .08, 0, .22 if OLD else .1, 'trim', .5, True) for r in cuts((0, L, z - .08, z + .08), [grow(q['b'], .04) for q in A])]
        V.box(a, b, y0 + .1, y0 + dp, h - .2, h, 'roof')
    if main['roof'] == 'red clay tiles' and not OLD and not SHOP:      # hipped tiled roof
        e = .7; x0, x1, y0, y1 = L0 - e, R0 + e, YB - e, dep + e; rh = min(W, dep - YB) * .28; m = min(W, dep - YB) / 2 + e; wd = W >= dep - YB; A, B = ((x0 + m, (y0 + y1) / 2, Hb + rh), (x1 - m, (y0 + y1) / 2, Hb + rh)) if wd else (((x0 + x1) / 2, y0 + m, Hb + rh), ((x0 + x1) / 2, y1 - m, Hb + rh)); c = [(x0, y0, Hb), (x1, y0, Hb), (x1, y1, Hb), (x0, y1, Hb)]; [V.face(q, 'rooftiles') for q in (([c[0], c[1], B, A], [c[1], c[2], B], [c[2], c[3], A, B], [c[3], c[0], A]) if wd else ([c[0], c[1], A], [c[1], c[2], B, A], [c[2], c[3], B], [c[3], c[0], A, B]))]
    elif not OLD and not SHOP and W > 8 and dep - YB > 8:      # what stands on Indian roofs
        n = 1 + int(W * (dep - YB) > 500) * 2; x, y = L0 + W * .62, YB + (dep - YB) * .55; V.box(x, x + 4.5, y, y + 5, Zr, Zr + 2.6, 'wall0'); V.box(x - .2, x + 4.7, y - .2, y + 5.2, Zr + 2.6, Zr + 2.75, 'roof')
        for i in range(n): c = (L0 + W * .25 + i * 1.7, YB + (dep - YB) * .5, Zr); V.box(c[0] - .7, c[0] + .7, c[1] - .7, c[1] + .7, Zr, Zr + .9, 'slab'); turned(V, (c[0], c[1], Zr + .9), [(.58, 0), (.6, .1), (.6, 1.1), (.5, 1.3), (.2, 1.42), (.2, 1.5), (0, 1.5)], 'tank', 18)
    return L0, R0, H, dep
PLANT = []; EXT = petrol() if PETROL else house()
# ---- materials
S = {}; GN = FIX.get('gain', {}); w_ = P.get('white') or [.8] * 3; y_ = .2126 * w_[0] + .7152 * w_[1] + .0722 * w_[2]; k_ = max(.55, min(1.7, .74 / max(.05, y_))); looks.WB[:] = [k_ * max(.86, min(1.16, y_ * t / max(.02, c))) for c, t in zip(w_, (1.02, 1., .95))]; fin = main['wall_finish']; NM = ' '.join((load(D + '/names.json') or {}).get('said', [])).lower(); fin = fin if fin not in ('stone blocks', 'tiles', 'dark granite', 'brick') or SHOP or any(k in NM for k in dict([('stone blocks', ('stone',)), ('tiles', ('tile', 'cladding')), ('dark granite', ('granite', 'stone')), ('brick', ('brick',))])[fin]) else 'painted plaster'; KEY = {'painted plaster': 'plaster_new' if DIRT < .4 else 'plaster_mid', 'bare concrete': 'concrete', 'stone blocks': 'plaster_mid' if OLD else 'blocks', 'tiles': 'blocks', 'dark granite': 'granite', 'brick': 'brick', 'wood': 'wood'}.get(fin, 'plaster_new')
def wallm(n, c, d=DIRT): S[n] = clad(n, c, .3, .15, .05, d * .7, '#55565a', .2) if PANEL else scan(n, KEY, c, dirt=d, k=.8, bump=.35)
for l in sorted(set(WM.values())) if not PETROL else [0]: wallm(f'wall{l}', pho(C1[l], GN.get('wall', 1.)) if not PETROL else alb('#e6e4de', .62))
TC = sorted((q['col'] for q in Q if q['k'] in ('pillar', 'railing', 'balcony', 'ledge') and q.get('n', -1) >= 0 and q.get('col')), key=lum); tr = TC[int(len(TC) * .6)] if len(TC) > 3 else main['trim_colour']; tr = tr if dc(tr, C1[0]) > 24 else C1[0]; tp = alb('#eceae4' if lum(tr) > 228 else tr, .74) if tr == main['trim_colour'] else pho(tr); S['trim'] = scan('trim', 'plaster_new', tp, dirt=DIRT * .8, k=.7); S['coping'] = scan('coping', 'concrete', alb('#a9a69e', .7), dirt=.5)
ac_ = next((c for c in sorted([q.get('col') for q in Q if q['k'] == 'canopy' and q.get('col')] + P['palette'], key=sat, reverse=True) if sat(c) > 60), None) or (next((c for c in sorted((q['bg'] for q in Q if q.get('bg')), key=sat, reverse=True) if sat(c) > 70), None) if SHOP else None); S['accent'] = clad('accent', pho(ac_, 1.1) if ac_ else tp, .22, 0, .02, .12, '#3a3a3a', .5)
for i, c in enumerate(P['palette']): S[f'paint{i}'] = scan(f'paint{i}', 'plaster_new', pho(c), dirt=DIRT * .7, k=.7)
bc = next((q.get('col') for q in Q if q['k'] == 'bar' and q.get('col')), '#8f877a'); S['bars'] = scan('bars', 'concrete', pho(bc), dirt=.45, dcol='#2c2a26'); cc = next((q.get('col') for q in Q if q['k'] == 'canopy' and q.get('col')), '#c9cccd'); S['canopy'] = clad('canopy', pho(cc) if lum(cc) > 90 else alb('#b9bcbe', .75), .35, .3, .04, .3, '#45464a', .1)
for n, k, c, kw in (('sf_brick', 'brick', None, {}), ('sf_wood', 'wood', '#6b4a30', dict(k=1.)), ('sf_blocks', 'blocks', '#8c8a86', {}), ('sf_granite', 'granite', '#3f4144', dict(k=.8)), ('sf_marble', 'marble', None, {}), ('sf_planter', 'concrete', '#8f8a82', {}), ('roof', 'concrete_old', '#8f897e', dict(dirt=.8)), ('steps', 'granite', '#6c6a67', dict(k=.7)), ('wood', 'wood_dark', '#5c3822', dict(k=1., gloss=.4)), ('rooftiles', 'rooftiles', None, dict(dirt=.7, dcol='#2b2a22', bump=.8)), ('shutter', 'shutter', '#8e949a', dict(dirt=.4)), ('steel', 'steel', None, dict(metal=.6)), ('kerb', 'concrete', '#a8a59d', dict(dirt=.7)), ('in_floor', 'terrazzo', '#b9b4aa', dict(k=.8, gloss=.25, bump=.05)), ('pavers', 'pavers', '#8b857c', dict(dirt=.5)), ('road', 'asphalt', '#585654', dict(bump=.5)), ('soil', 'asphalt_worn', '#7b6f5f', {})): S[n] = scan(n, k, alb(c, .75) if c else None, **kw)
r_, g_, b_ = (int(main['window_frame_colour'][i:i + 2], 16) for i in (1, 3, 5)); fc = main['window_frame_colour']; fc = fc if sat(fc) < 40 or r_ > g_ > b_ and r_ < 170 else '#d9d9d4'; fc = '#26292c' if SHOP and lum(fc) < 120 else '#e2e2dd' if lum(fc) > 232 else '#202326' if lum(fc) < 20 else fc; gt = dict(clear='#d3dbd8', dark='#6a7377', green='#86b8a6', blue='#83a9c2', mirror='#93a6ad')[main['window_glass']]; S['glass'] = pane('glass', gt); S['glass_f'] = pane('glass_f', '#dfe6e3' if SHOP or main['window_glass'] == 'clear' else gt, .03)
gc = next((q['col'] for q in sorted(Q, key=lambda q: -(q['b'][3] - q['b'][2])) if q['k'] == 'glass facade' and q.get('col')), '#7d8f94'); S['spandrel'] = clad('spandrel', pho(gc) if lum(gc) > 95 else alb('#93a9ac', .8), .06, .1, .08, .25, '#4d5a58', 1.); ia = ac_ or '#8a3b2a'; seat = ia if SHOP else '#3d4a57'
for n, c, r, k in (('frame', fc, .4, dict(metal=.2)), ('dark', '#0e1012', .6, {}), ('mull', '#1f2225' if SHOP or PANEL else '#3a3e41', .32, dict(metal=.7)), ('metal', '#9aa0a4', .3, dict(metal=.9)), ('metal_dark', '#2a2c2f', .4, dict(metal=.6)), ('grill', '#dcdad4', .45, {}), ('alu_grey', '#8d9196', .35, dict(metal=.6)), ('room_a', '#5f5a50', .9, dict(vary=.3, scale=1)), ('room_b', '#3f4a50', .9, dict(vary=.3, scale=1)), ('room_c', '#6d6252', .9, dict(vary=.3, scale=1)), ('room_floor', '#4a4540', .7, {}), ('room_ceil', '#8a8780', .9, {}), ('curtain', '#cfc9ba', .9, dict(vary=.25, scale=5)), ('curtain_b', '#97a3a0', .9, dict(vary=.3, scale=5)), ('blind', '#c8c4b8', .7, {}), ('slab', '#b5b2aa', .8, {}), ('stone', '#cfcdc5', .7, dict(vary=.25, scale=3)), ('cross', '#4a2a22', .5, {}), ('ac', '#d2d1ca', .5, dict(vary=.25)), ('pipe', '#a9a69d', .5, dict(vary=.3)), ('tank', '#141516', .45, {}), ('soffit', '#d6d6d1', .5, dict(vary=.1)), ('white', '#e6e5e0', .45, {}), ('yellow', '#d9a91c', .55, dict(vary=.35)), ('line', '#cfcdc4', .7, dict(vary=.45, scale=6)), ('column', '#8b9094', .3, dict(metal=.6)), ('cable', '#141414', .6, {}), ('in_wall', '#d8d4c9', .8, {}), ('in_ceil', '#cfccc4', .9, {}), ('in_accent', ia, .5, {}), ('in_seat', seat, .5, {}), ('in_shelf', '#b9b5ab', .5, {}), ('g_red', '#a8261f', .5, {}), ('g_yellow', '#d9a72a', .5, {}), ('g_blue', '#2a4f8f', .5, {}), ('g_green', '#3f7a45', .5, {}), ('g_white', '#dcdad2', .6, {}), ('g_orange', '#cc6a24', .5, {}), ('g_dark', '#26282c', .6, {}), ('g_pink', '#b9708a', .5, {})): S[n] = plain(n, c, r, **k)
S['lamp'] = plain('lamp', '#fff1da', .5, emit=16.); S['lcd'] = plain('lcd', '#ff5a2a', .5, emit=1.5); S['menu'] = picm('menu', ROOT + '/menu.png', 1.6); S['st_top'] = stainm('st_top', 'leak_top', min(1., .45 + .6 * DIRT)); S['st_base'] = stainm('st_base', 'leak_base', min(1., .35 + .5 * DIRT), '#4a4032')
for k, c in BR.items(): S[k] = clad(k, alb(c, .85), .28, 0, .03, .25, '#4a463d', .35)
def sign_mat(n):
    p = f'{D}/signs/{n[5:]}.png'
    if not os.path.exists(p): return S['alu_grey']
    m = signm(n, p, 0., .5); q = m.node_tree; b = next(x for x in q.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Specular IOR Level'].default_value = .25; i = next(x for x in q.nodes if x.type == 'TEX_IMAGE'); g = q.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = 1.3; to = i.outputs[0].links[0].to_socket; q.links.new(i.outputs[0], g.inputs[0]); q.links.new(g.outputs[0], to); return m
for M in (V, G, Z):
    for n in set(M.m):
        if n.startswith('sign_') and n not in S: S[n] = sign_mat(n)
[M.done(S) for M in (V, G, Z) if M.f]; finish_sheets(S); lm = {}
for k, f, s0, z0, w, h, d, c in LET:
    if not LT.get(k): continue
    X_ = [p[0] for l in LT[k] for p in l]; Y_ = [p[1] for l in LT[k] for p in l]; r = (max(X_) - min(X_)) / max(1e-6, max(Y_) - min(Y_)); w1 = min(w, h * r); h1 = w1 / r; c in lm or lm.__setitem__(c, plain('let_' + c, alb(c, .85), .35, vary=.04)); letters('letters', LT[k], lm[c], S['alu_grey'], f, s0 + (w - w1) / 2, z0 + (h - h1) / 2, w=w1, thick=.05 if h1 < .5 else .1, d=d)
FACES = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'); col = bpy.data.collections.new('building'); sc.collection.children.link(col); [(sc.collection.objects.unlink(o), col.objects.link(o)) for o in list(bpy.data.objects)]; bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection
if not QUICK: bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f'{D}/model.blend', compress=True)      # only the building itself is kept
print('FACES', FACES); import street; street.make(dict(P=P, S=S, EXT=EXT, YF=YF if not PETROL else 0., R=R, PETROL=PETROL, SHOP=SHOP, QUICK=QUICK, PLANT=PLANT, Q=Q, D=D, ROOT=ROOT, H=H)); dump(dict(faces=FACES), f'{D}/built.json')
