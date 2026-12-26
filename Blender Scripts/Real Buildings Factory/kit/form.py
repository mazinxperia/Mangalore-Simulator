"""Kit way 2: ragged measurements -> clean plan (volumes, floors, equal windows in rows, colour fields) -> work/<id>/kit/form.json + form.jpg
python form.py <ids>"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from common import *; sys.path.append(VENV); import numpy as np, cv2
med = lambda v: float(np.median(v)); hexc = lambda c: '#%02x%02x%02x' % tuple(int(max(0, min(255, x))) for x in c); rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
lab = lambda c: cv2.cvtColor(np.uint8([[np.clip(c, 0, 255)]]), cv2.COLOR_RGB2LAB)[0, 0].astype(float)
def fam(c):
    """plain name of a colour"""
    import colorsys; r, g, b = [x / 255 for x in np.clip(c, 0, 255)]; h, l, s = colorsys.rgb_to_hls(r, g, b); h *= 360; ch = max(r, g, b) - min(r, g, b)
    if ch < .07 or s < .09: return 'black' if l < .18 else 'white' if l > .68 else 'grey'
    if 190 <= h < 265: return 'blue'
    if 68 <= h < 190: return 'green'
    if 265 <= h < 340: return 'pink'
    if h < 14 or h >= 340: return 'pink' if l > .68 else 'brown' if l < .3 else 'red'
    return ('cream' if l > .74 else 'orange' if ch > .28 and h < 42 else 'yellow' if ch > .28 else 'brown') if l > .42 else 'brown'
WARM = {'cream', 'yellow', 'orange', 'brown', 'white'}
def allowed(A, main): o = ({A.get('wall_colour'), A.get('second_colour')} | ({main} if not A or main in WARM else set())) - {None, 'none'}; o |= {'orange', 'yellow', 'cream'} if o & {'orange', 'yellow', 'cream', 'brown'} else set(); return o
def groups(v, gap):
    """numbers -> groups, a new one starts where the step is bigger than gap"""
    o = sorted(range(len(v)), key=lambda i: v[i]); G = []
    for i in o:
        if G and v[i] - v[G[-1][-1]] <= gap: G[-1].append(i)
        else: G.append([i])
    return G
class Photo:
    """looks at the photo straight from the front, for any wall plane"""
    def __init__(s, P, img):
        k = P['camera']; s.k, s.I = k, img; y, p, r = k['yaw'], k['pitch'], k['roll']; cy, sy, cp, sp, cr, sr = math.cos(y), math.sin(y), math.cos(p), math.sin(p), math.cos(r), math.sin(r); s.F = np.array([sy * cp, sp, cy * cp]); A = np.array([cy, 0, -sy]); U = np.cross(s.F, A); s.A, s.U = cr * A + sr * U, -sr * A + cr * U
    def px(s, x, z, f): v = np.stack([np.asarray(x, float) - s.k['x'], np.asarray(z, float) - s.k['y'], np.full(np.shape(x), s.k['dist'] - f)], -1); d = v @ s.F; return s.k['cx'] + s.k['f'] * (v @ s.A) / d, s.k['cy'] - s.k['f'] * (v @ s.U) / d
    def straight(s, x0, x1, z0, z1, f, step): X, Z = np.meshgrid(np.arange(x0, x1, step), np.arange(z1, z0, -step)); u, v = s.px(X, Z, f); return cv2.remap(s.I, u.astype(np.float32), v.astype(np.float32), cv2.INTER_AREA if step > .1 else cv2.INTER_LINEAR, borderValue=(0, 0, 0))
def volumes(P):
    """walls of the measuring -> closed blocks that all stand on the ground"""
    V = []; L0, R0 = P['left'], P['right']
    for l in P['layers']:
        lp = np.array(l['loops'][0]); a, b = lp[:, 0].min(), lp[:, 0].max(); st = np.arange(a + .1, b, .2); top = []
        for s in st:      # height of the wall at every place
            z = [p[1] + (q[1] - p[1]) * (s - p[0]) / (q[0] - p[0]) for p, q in zip(lp, np.roll(lp, -1, 0)) if (p[0] - s) * (q[0] - s) < 0]; top.append(max(z, default=0))
        top = np.array(top); run = [[0, len(st)]]
        g = [[i for i in range(len(st))]]; seg = [0]
        for i in range(1, len(st)):
            if abs(top[i] - med(top[seg[-1]:i])) > 1.6 and len(st) - i > 12 and i - seg[-1] > 12: seg.append(i)
        seg.append(len(st))
        for i, k in zip(seg, seg[1:]): 
            t = top[i:k]; m = len(t); gb = None
            if m > 14 and st[k - 1] - st[i] < 16: c, e = max(t[m // 3:2 * m // 3 + 1]), (med(t[:max(2, m // 8)]) + med(t[-max(2, m // 8):])) / 2; q = med(np.r_[t[m // 5:m // 4 + 1], t[-m // 4 - 1:-m // 5]]); gb = c if c - e > .9 and e < q < c - .2 else None      # rises to the middle: pointed roof
            V.append(dict(x0=float(st[i] - .1), x1=float(st[k - 1] + .1), z1=float(e if gb else med(t)), f=l['f'], lev=l['lev'], gable=gb and float(gb)))
    M = []
    for v in sorted(V, key=lambda v: (v['lev'], v['x0'])):      # same wall, nearly same height: one block
        if M and M[-1]['lev'] == v['lev'] and abs(M[-1]['z1'] - v['z1']) < 1.6 and not v['gable'] and not M[-1]['gable'] and v['x0'] - M[-1]['x1'] < 1.: M[-1].update(x1=v['x1'], z1=max(M[-1]['z1'], v['z1'])); continue
        if v['x1'] - v['x0'] > 1.6 and v['z1'] > 2.2: M.append(v)
    K = []      # parts of the same front building with nearly the same height are one building
    for v in M:
        if K and v['lev'] > 0 and K[-1]['lev'] == v['lev'] and abs(K[-1]['f'] - v['f']) < 1 and v['x0'] - K[-1]['x1'] < 1. and abs(K[-1]['z1'] - v['z1']) < 5.5 and min(K[-1]['z1'], v['z1']) > 5: a = K[-1]; w1, w2 = a['x1'] - a['x0'], v['x1'] - v['x0']; lo, hi = (a, v) if v['z1'] > a['z1'] else (v, a); hi['z1'] - lo['z1'] > 1.5 and hi['x1'] - hi['x0'] < 14 and hi['z1'] > (a.get('cap') or [0, 0, 0])[2] and a.update(cap=[hi['x0'], hi['x1'], hi['z1']]); a.update(z1=a['z1'] if w1 > w2 else v['z1'], x1=v['x1']); continue
        K.append(v)
    M = K
    for v in M:
        if v['x0'] - L0 < 1.8: v['x0'] = L0
        if R0 - v['x1'] < 1.8: v['x1'] = R0
    return M
def ends(P):
    """front without the side walls: corners from the lines, otherwise from a roof line that runs down steadily to the edge"""
    a, b = P.get('corner') or (None, None); lo, hi = P['left'], P['right']; sky = np.array(P.get('sky_line') or [P['height']], float); st = P.get('step', .25); n = len(sky); H = max(1., float(np.percentile(sky, 90))); o = [a, b]
    for side in (0, 1):
        if o[side] is not None: continue
        h = sky if side == 0 else sky[::-1]; m = [q for q in range(2, int(n * .62)) if h[q] >= .94 * np.median(h[q:q + max(4, n // 5)])]
        if not m: continue
        i = m[0]; w = i * st
        if w < max(2.5, .07 * n * st) or i < 6: continue
        x = np.arange(i); v = h[:i]; k = np.polyfit(x, v, 1); res = float(np.sqrt(np.mean((np.polyval(k, x) - v) ** 2))); rise = (h[i] - v[:3].mean()) / H; up = float(np.mean(np.diff(np.convolve(v, np.ones(3) / 3, 'valid')) > -.02 * H / 10)) if i > 5 else 0
        if rise > .16 and k[0] > 0 and res < .07 * H and up > .8: o[side] = lo + w if side == 0 else hi - w
    x0, x1 = o[0] if o[0] is not None else lo, o[1] if o[1] is not None else hi
    return (x0, x1, o[0] is not None, o[1] is not None) if x1 - x0 > .16 * (hi - lo) else (lo, hi, False, False)
def beat(W, fl):
    """windows of one wall -> height (within a floor) at which most of them have their middle, and how well that fits all"""
    z = np.array([(w[2] + w[3]) / 2 for w in W]); g = np.array([min(3., w[1] - w[0]) for w in W]); t = np.arange(0, fl, .04); d = np.abs((z[None] - t[:, None] + fl / 2) % fl - fl / 2); s_ = (g * np.exp(-(d / (.1 * fl)) ** 2 / 2)).sum(1); i = int(np.argmax(s_)); return float(t[i]), float(s_[i] / g.sum())
def rows2(W, fl, z1):
    """windows -> rows, one per floor"""
    if not W: return [], None
    ph, fit = beat(W, fl); R = {}; rest_ = []
    for w in W:
        c = (w[2] + w[3]) / 2; n = round((c - ph) / fl); (R.setdefault(n, []) if abs(c - ph - n * fl) < .27 * fl else rest_).append(w)
    h = med([w[3] - w[2] for q in R.values() for w in q]); mid = med([(w[2] + w[3]) / 2 - ph - n * fl for n, q in R.items() for w in q]); O = []
    for n, q in sorted(R.items()):
        c = ph + n * fl + mid; hh = med([w[3] - w[2] for w in q]); cc = med([(w[2] + w[3]) / 2 for w in q]); own = len(q) > 2 and (abs(hh - h) > .3 * h or abs(cc - c) > .22); c, k = (cc, hh) if own else (c, h); O.append(dict(z0=c - k / 2, z1=c + k / 2, w=sorted([[w[0], w[1]] for w in q]), n=len(q), fl=n))
    for r in rows(rest_, None):
        if r['n'] > 2 and not any(min(r['z1'], o['z1']) - max(r['z0'], o['z0']) > -.25 for o in O): O.append(dict(r, fl=None))
    return sorted(O, key=lambda r: r['z0']), (ph + mid, h, fit)
def merge(B, gap):
    """pieces of one glass front -> one"""
    B = [list(b) for b in B]; go = True
    while go:
        go = False
        for i in range(len(B)):
            for k in range(i + 1, len(B)):
                a, b = B[i], B[k]
                if min(a[1], b[1]) - max(a[0], b[0]) > -gap and min(a[3], b[3]) - max(a[2], b[2]) > -gap: B[i] = [min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3])]; del B[k]; go = True; break
            if go: break
    return B
def rows(W, v):
    """windows of one block -> rows with equal windows"""
    if not W: return []
    h = med([w[3] - w[2] for w in W]); O = []
    for g in groups([(w[2] + w[3]) / 2 for w in W], h * .45): b = [W[i] for i in g]; O.append(dict(z0=med([w[2] for w in b]), z1=med([w[3] for w in b]), w=sorted([[w[0], w[1]] for w in b]), n=len(b)))
    return O
def clean(P, A, S):
    V = volumes(P); lo, hi, cL, cR = ends(P); V = [dict(v, x0=max(v['x0'], lo), x1=min(v['x1'], hi)) for v in V if min(v['x1'], hi) - max(v['x0'], lo) > 1.6] or V; P['parts'] = [q for q in P['parts'] if lo - .4 < (q['b'][0] + q['b'][1]) / 2 < hi + .4]; P['left'], P['right'] = lo, hi; Q = P['parts']; fl_, sure = P.get('floor'), P.get('floor_sure', 0) or 0; ar = lambda b: (b[1] - b[0]) * (b[3] - b[2]); N = dict(id=P['id'], name=P['name'], blocks=[], signs=[], extras=[])
    glass = [b for b in merge([q['b'] for q in Q if q['k'] == 'glass facade'], .5) if b[1] - b[0] > 1.6 and b[3] - b[2] > 2.2]; ov = lambda a, b: max(0, min(a[1], b[1]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[2], b[2]))
    W = [q for q in Q if q['k'] in ('window', 'arched window') and .35 < q['b'][1] - q['b'][0] and .4 < q['b'][3] - q['b'][2] and not any(ov(q['b'], g) > .5 * ar(q['b']) for g in glass)]
    # real size: a floor is about 3.4 m high
    allr = [r for l in set(v['lev'] for v in V) for r in [rows([q['b'] for q in W if q['lay'] == l], None)] if len(r) > 2]; sp = [b['z0'] - a['z0'] for r in allr for a, b in zip(r, r[1:]) if a['n'] > 1 and b['n'] > 1]; sp = [x for x in sp if x > .6 * med(sp)] if sp else []; g = med([x for x in sp if x < 1.5 * med(sp)]) if sp else None; g = fl_ if fl_ and sure > .2 else g; u = 1.
    if g and not 2.9 <= g <= 4.3: u = min(1.6, max(.55, (3.4 if g < 2.9 else 3.6) / g))
    V = [v for v in V if not (v['lev'] > 0 and v['z1'] < 6.5 and v['x1'] - v['x0'] < .5 * (P['right'] - P['left']) and not any(q['lay'] == v['lev'] and q['k'] in ('window', 'door', 'glass facade', 'canopy', 'pillar', 'shutter') and v['x0'] < (q['b'][0] + q['b'][1]) / 2 < v['x1'] and q['b'][2] < v['z1'] for q in Q))]
    N.update(ends=[cL, cR], sure=sure, scale=u, floor=(g or 3.5) * u, left=P['left'] * u, right=P['right'] * u)
    for v in V:
        x0, x1, z1 = v['x0'], v['x1'], v['z1']; mine = [q for q in W if q['lay'] == v['lev'] and x0 - .3 < (q['b'][0] + q['b'][1]) / 2 < x1 + .3 and (q['b'][2] + q['b'][3]) / 2 < z1]; front = [o for o in V if o['f'] > v['f'] + .5]
        hidden = lambda a, b, z, e=.4: any(o['x0'] - e < (a + b) / 2 < o['x1'] + e and z < o['z1'] for o in front); gg = g or 3.4; own = [q['b'] for q in mine]; bt = None; seen_ = len(own); avg = None
        if g and sure > .2 and x1 - x0 > 4 and z1 > 1.7 * g:
            if own: R_, bt = rows2(own, g, z1)
            if (not own or seen_ < 1.1 * (z1 / g) or bt[2] < .5) and not any(b_[1] - b_[0] > .45 * (x1 - x0) for b_ in glass if b_[0] < x1 and b_[1] > x0):      # hardly any window traced: look at the average floor
                import avgfloor as AF; cov_ = [(o['x0'], o['x1'], 0, o['z1'] + .4) for o in V if o['f'] > v['f'] + .5]; z0_ = (bt[0] - g / 2) % g if bt and bt[2] > .55 else AF.phase(S, P, x0, x1, z1, g); A_, n_, st_ = AF.strip(S, x0 + .1, x1 - .1, z0_, z1, v['f'], g, cov_ + [q['b'] for q in Q if 'sign' in q or q['k'] in ('canopy', 'glass facade')])
                if A_ is not None and n_ > 2:
                    WA, clear, _m = AF.windows(A_, st_, g); sh = sum(w[1] - w[0] for w in WA) / (x1 - x0)
                    if len(WA) > 1 and clear > 13 and .08 < sh < .9: avg = [dict(z0=z0_ + k * g + med([w[2] for w in WA]), z1=z0_ + k * g + med([w[3] for w in WA]), w=[[x0 + .1 + w[0], x0 + .1 + w[1]] for w in WA], n=len(WA), fl=k) for k in range(int((z1 - z0_) / g + .15))]; avg = [r for r in avg if r['z0'] > .35 and r['z1'] < z1 - .25]
        if avg: R_ = avg; N.setdefault('hidden', []).append([round(x0, 1), round(x1, 1), len(avg), len(avg[0]['w']) if avg else 0])
        elif not (g and sure > .2 and own and bt): R_ = [r for r in rows(own, v) if (r['n'] > 1 or len(mine) < 4) and r['z1'] > 1.2]
        R_ = [dict(r, z0=max(r['z0'], .35)) for r in R_ if r['z1'] > 1.2]
        for r in sorted(R_, key=lambda r: r['n']):
            if any(o is not r and o['n'] >= r['n'] and abs((o['z0'] + o['z1']) - (r['z0'] + r['z1'])) / 2 < .62 * gg for o in R_): R_.remove(r)
        out = []
        if len(R_) > 1:      # a floor that nobody saw between two others
            d = [b['z0'] - a['z0'] for a, b in zip(R_, R_[1:])]; s = g or med(d); K = [R_[0]]; strong = sure > .35
            for r in R_[1:]:
                n = round((r['z0'] - K[-1]['z0']) / s); n = n if (len([q for q in R_ if q['n'] > 1]) > 2 or strong) and abs((r['z0'] - K[-1]['z0']) / s - n) < .25 else 1; base = K[-1]
                for i in range(1, n): K.append(dict(z0=base['z0'] + (r['z0'] - base['z0']) * i / n, z1=base['z1'] + (r['z1'] - base['z1']) * i / n, w=[], n=0))
                K.append(r)
            if strong and not avg:      # and the floors above the highest traced row, up to the roof
                t_ = K[-1]
                while t_['z1'] + s < z1 - .35 and s > 2.4 and not any(b_[2] < t_['z1'] + s and b_[3] > t_['z0'] + s and b_[1] - b_[0] > .4 * (x1 - x0) for b_ in glass + [q['b'] for q in Q if 'sign' in q]): t_ = dict(z0=t_['z0'] + s, z1=t_['z1'] + s, w=[], n=0); K.append(t_)
            R_ = K; hh = [r['z1'] - r['z0'] for r in R_ if r['n'] > 2] or [r['z1'] - r['z0'] for r in R_]
            for r in R_:      # half hidden windows are as high as the others
                if r['z1'] - r['z0'] < .6 * med(hh): r['z0'] = max(.4, r['z1'] - med(hh))
            for r in R_:      # equal height where it is nearly equal anyway
                if abs((r['z1'] - r['z0']) - med(hh)) < .3 * med(hh): c = (r['z0'] + r['z1']) / 2; r['z0'], r['z1'] = c - med(hh) / 2, c + med(hh) / 2
        al = [w for r in R_ for w in r['w']]
        if al:
            wd = med([b - a for a, b in al]); reg = len([r for r in R_ if r['n'] > 1]) > 1; cols = []
            for c in groups([(a + b) / 2 for a, b in al], wd * .35):
                k = [al[i] for i in c]; cols.append(dict(c=med([(a + b) / 2 for a, b in k]), w=med([b - a for a, b in k]), n=len(k)))
            full = [r for r in R_ if r['n'] > 1]; cols = [c for c in cols if c['n'] >= max(1, .34 * len(full))] if reg else cols; F = []
            for c in sorted(cols, key=lambda c: -c['n']):
                if all(abs(c['c'] - o['c']) > .5 * (c['w'] + o['w']) - .05 for o in F): F.append(c)
            cols = sorted(F, key=lambda c: c['c'])
            for c in cols: c['w'] = wd if abs(c['w'] - wd) < .35 * wd else c['w']
            if len(cols) > 3:      # the row goes on to the end of the wall if there is room for it
                pt = [b['c'] - a['c'] for a, b in zip(cols, cols[1:])]; p_ = med(pt)
                if max(abs(x - p_) for x in pt) < .35 * p_: c0 = cols[0]['c']; n = len(cols); q_ = (cols[-1]['c'] - c0) / (n - 1); [c.update(c=c0 + i * q_) for i, c in enumerate(cols)]
                while cols[0]['c'] - p_ - wd / 2 > x0 + .25: cols.insert(0, dict(c=cols[0]['c'] - p_, w=wd, n=0))
                while cols[-1]['c'] + p_ + wd / 2 < x1 - .25: cols.append(dict(c=cols[-1]['c'] + p_, w=wd, n=0))
            for r in R_:
                own = r['w']; use = []
                for c in cols:
                    a, b = c['c'] - c['w'] / 2, c['c'] + c['w'] / 2; seen = any(min(b, q[1]) - max(a, q[0]) > .3 * c['w'] for q in own)
                    if (seen or reg and (c['n'] >= .5 * len(full) or c['n'] == 0)) and not hidden(a, b, r['z0']): use.append([a, b])
                if reg and own and r['n'] < .4 * len(cols): use = [q for q in own]      # a floor with its own order
                use = [[max(a, x0 + .35), min(b, x1 - .35)] for a, b in use]; use = [q for q in use if q[1] - q[0] > .45 * wd]
                if use: out.append(dict(z0=r['z0'], z1=r['z1'], w=use))
        if v.get('gable'): out = [r for r in out if r['z1'] < z1 - .2]
        if out and not v.get('gable') and out[-1]['z1'] + .9 > z1: z1 = v['z1'] = out[-1]['z1'] + 1.1      # the photo ends here, the wall does not
        for r in out: g_ = [b[0] - a[1] for a, b in zip(r['w'], r['w'][1:])]; r['ribbon'] = bool(g_) and len(r['w']) > 4 and med(g_) < .45
        G_ = [dict(b=b) for b in glass if x0 - .5 < (b[0] + b[1]) / 2 < x1 + .5 and b[3] <= z1 + .6 and max([o['lev'] for o in V if o['x0'] - .3 < (b[0] + b[1]) / 2 < o['x1'] + .3 and o['z1'] > (b[2] + b[3]) / 2] or [0]) == v['lev']]
        N['blocks'].append(dict(gable=v.get('gable'), cap=v.get('cap'), x0=x0, x1=x1, z1=z1, f=v['f'], lev=v['lev'], rows=out, glass=[[max(x0 + .15, b['b'][0]), min(x1 - .15, b['b'][1]), 0. if b['b'][2] < 1.2 else b['b'][2], min(z1 - .3, b['b'][3])] for b in G_]))
    # colours: every field between two floors gets the colour that is really there
    for b in N['blocks']:
        st = .08; I = S.straight(b['x0'], b['x1'], 0, b['z1'], b['f'], st).astype(float)[..., ::-1]; h, w = I.shape[:2]; mask = I.sum(-1) > 25; zz = b['z1'] - (np.arange(h) + .5) * st; xx = b['x0'] + (np.arange(w) + .5) * st
        cut = lambda q, e: mask.__setitem__((slice(max(0, int((b['z1'] - q[3] - e) / st)), max(0, int((b['z1'] - q[2] + e) / st) + 1)), slice(max(0, int((q[0] - b['x0'] - e) / st)), max(0, int((q[1] - b['x0'] + e) / st) + 1))), False)
        [cut(q['b'], .12) for q in Q if q['k'] in ('window', 'glass facade', 'door', 'shop sign', 'billboard', 'logo', 'air conditioner', 'shutter', 'arched window')]
        for o in V:
            if o['f'] > b['f'] + .5: cut([o['x0'], o['x1'], 0, o['z1']], .3)
        b['mask'] = mask; b['I'] = I; b['xx'], b['zz'] = xx, zz; px = I[mask]
        if len(px) < 200: b['col'] = None; continue
        fa = [fam(c) for c in px[::max(1, len(px) // 400)]]; px = px[::max(1, len(px) // 400)][[f != 'green' or A.get('wall_colour') == 'green' for f in fa]]; b['n'] = len(px)
        if len(px) < 60: b['col'] = None; continue
        L_ = px.sum(1); hi = px[L_ > np.percentile(L_, 45)]; b['col'] = hexc(np.median(hi, 0))
    if not any(b['col'] for b in N['blocks']):      # no free piece of wall anywhere: colour from the first measuring
        for b in N['blocks']: b['col'] = (P.get('layer_colours') or P.get('palette') or ['#cfc8ba'])[min(b['lev'], len(P.get('layer_colours') or P.get('palette') or [0]) - 1)]
    big = max((b for b in N['blocks'] if b['col']), key=lambda b: (b['x1'] - b['x0']) * b['z1']); l0 = lab(rgb(big['col'])); AL = allowed(A, fam(rgb(big['col'])))
    for b in N['blocks']:      # a wall in the shade is not a dark wall
        if b['col']: l = lab(rgb(b['col'])); (l[0] < l0[0] - 38 and fam(rgb(b['col'])) not in {A.get('wall_colour'), A.get('second_colour')} or fam(rgb(b['col'])) not in AL and l[0] < l0[0] - 12) and b.update(col=None)
        b['ribs'] = None; pl = [q['b'] for q in Q if q['k'] == 'pillar' and q['lay'] == b['lev'] and b['x0'] - .4 < (q['b'][0] + q['b'][1]) / 2 < b['x1'] + .4 and q['b'][3] - q['b'][2] > 2.2]; co = max((r['w'] for r in b['rows']), key=len, default=[])
        if len(co) > 3 and len(pl) > 3:
            gp = [(p[1], q[0]) for p, q in zip(co, co[1:])]; wd = min(med([y - x for x, y in gp]) * .8, max(.22, med([p[1] - p[0] for p in pl]) if pl else .3)); z0 = med([p[2] for p in pl]) if pl else 0.; z1 = max([p[3] for p in pl]) if pl else b['z1']; smp = []
            for x, y in gp:
                x, y = min(((p[0] + .05, p[1] - .05) for p in pl if p[0] < y + .3 and p[1] > x - .3), key=lambda p: abs(p[0] + p[1] - x - y), default=(x, y))
                xi = (b['xx'] > (x + y) / 2 - .12) & (b['xx'] < (x + y) / 2 + .12); zi = np.any([(b['zz'] > r['z0'] + .1) & (b['zz'] < r['z1'] - .1) for r in b['rows'] if r['z0'] > z0 - 1], 0); p = b['I'][zi][:, xi].reshape(-1, 3); len(p) and smp.append(np.median(p, 0))
            b['ribs'] = dict(x=[(x + y) / 2 for x, y in gp if y - x > .25], w=wd, z0=0. if z0 < 4.5 else z0, z1=b['z1'] if z1 > b['z1'] - 3 else z1, col=None if not smp else (lambda c: hexc(c) if fam(c) not in ('white', 'grey', 'black') and (fam(c) in AL | WARM and fam(c) != 'blue' or fam(c) in AL) and np.hypot(*(lab(c) - l0)[1:]) > 9 else None)(np.median(smp, 0)))
    N['V'] = V; N['AL'] = sorted(AL); return N, Q, W
def fields(N, A):
    """bands in every floor and coloured fields, compared with the colour of the block"""
    for b in N['blocks']:
        b['bands'], b['fields'] = [], []
        if not b['col']: b['col'] = max((o for o in N['blocks'] if o['col']), key=lambda o: o['x1'] - o['x0'], default=dict(col='#d8d2c4'))['col']; continue
        I, m, xx, zz = b['I'], b['mask'], b['xx'], b['zz']; base = lab(rgb(b['col'])); fb = fam(rgb(b['col']))
        def other(p, need=.55):
            """a really different colour, not only shade"""
            if len(p) < 30: return None
            q = np.array([lab(c) for c in p[:: max(1, len(p) // 150)]]); d = np.hypot(q[:, 1] - base[1], q[:, 2] - base[2]); t = (d > 12) & (q[:, 0] > 60)
            if t.mean() < need: return None
            c = np.median(p[:: max(1, len(p) // 150)][t], 0); f = fam(c); l = lab(c); warm = lambda n: n in WARM
            return hexc(c) if f in N['AL'] and (f != fb or d[t].mean() > 16) and not (warm(f) and warm(fb) and l[0] < base[0] - 48) else None
        R = b['rows']; Z = [0.] + [x for r in R for x in (r['z0'] - .1, r['z1'] + .1)] + [b['z1']]
        for a, c in zip(Z[::2], Z[1::2]):      # the wall strips between the window rows, cut fine
            if c - a < .25: continue
            zi = (zz > a) & (zz < c); k = np.where(zi)[0]; run = []
            for i in k:
                p = I[i][m[i]]; o = other(p, .5) if m[i].mean() > .15 else None; run.append((zz[i], o))
            i = 0
            while i < len(run):
                if not run[i][1]: i += 1; continue
                j = i
                while j + 1 < len(run) and run[j + 1][1]: j += 1
                z1, z0 = run[i][0] + .04, run[j][0] - .04
                if z1 - z0 > .22: b['bands'].append([z0, z1, hexc(np.median([rgb(r[1]) for r in run[i:j + 1]], 0))])
                i = j + 1
        if len(R) > 3:      # the same band in every floor (a stripe seen in most floors is in all of them)
            up = [(z0 - r['z1'], z1 - r['z1'], c) for z0, z1, c in b['bands'] for r in R if 0 <= z0 - r['z1'] + .2 < 1.4]; dn = [(z0 - r['z0'], z1 - r['z0'], c) for z0, z1, c in b['bands'] for r in R if -1.4 < z1 - r['z0'] - .2 <= 0 and not any(0 <= z0 - q['z1'] + .2 < 1.4 for q in R)]
            if max(len(up), len(dn)) >= .5 * len(R): b['bands'] = []      # stripes come once per floor, a single other one is a mistake
            for L, ref in ((up, 'z1'), (dn, 'z0')):
                if len(L) >= .5 * len(R): z0, z1 = med([l[0] for l in L]), med([l[1] for l in L]); c = hexc(np.median([rgb(l[2]) for l in L], 0)); b['bands'] = [q for q in b['bands'] if not any(r[ref] + z0 - .3 < (q[0] + q[1]) / 2 < r[ref] + z1 + .3 for r in R)] + [[r[ref] + max(z0, .06 if ref == 'z1' else z0), r[ref] + min(z1, z1 if ref == 'z1' else -.06), c] for r in R if r[ref] + z1 < b['z1'] - .1]
        # fields beside each other (columns between edges where the colour changes)
        cw = 1.2; n = max(1, int((b['x1'] - b['x0']) / cw)); X = np.linspace(b['x0'], b['x1'], n + 1); FZ = [0.] + [(p['z1'] + q['z0']) / 2 for p, q in zip(R, R[1:])] + [b['z1']] if R else [0., b['z1']]
        if R and R[0]['z0'] > 3.8: FZ.insert(1, R[0]['z0'] - .9)
        g = [[other(I[(zz > a) & (zz < c)][:, (xx > u) & (xx < v)][m[(zz > a) & (zz < c)][:, (xx > u) & (xx < v)]], .6) for u, v in zip(X, X[1:])] for a, c in zip(FZ, FZ[1:])]
        for r, (a, c) in zip(g, zip(FZ, FZ[1:])):
            i = 0
            while i < n:
                if not r[i]: i += 1; continue
                j = i
                while j + 1 < n and r[j + 1]: j += 1
                if j - i >= 1: b['fields'].append([float(X[i]), float(X[j + 1]), a, c, hexc(np.median([rgb(k) for k in r[i:j + 1]], 0))])
                i = j + 1
        F = []
        for q in b['fields']:      # fields on top of each other become one
            o = next((o for o in F if abs(o[3] - q[2]) < .1 and abs(o[0] - q[0]) < 1.3 and abs(o[1] - q[1]) < 1.3), None)
            if o: o[3] = q[3]
            else: F.append(q)
        F = [q for q in F if (q[1] - q[0]) * (q[3] - q[2]) > .02 * (b['x1'] - b['x0']) * b['z1'] and q[3] > 2.8]; b['fields'] = F; wide = b['x1'] - b['x0']; b['bands'] = [q for q in b['bands'] if not any(f[2] <= q[0] and q[1] <= f[3] and f[1] - f[0] > .8 * wide for f in F)]
def rest(N, P, Q, X):
    ov = lambda a, b: max(0, min(a[1], b[1]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[2], b[2])); K = dict(bar=[], canopy=[], door=[], pillar=[], railing=[], ac=[], shutter=[], balcony=[])
    for q in Q:
        k = {'air conditioner': 'ac', 'archway': 'door'}.get(q['k'], q['k'])
        if k in K and (q['b'][1] - q['b'][0] > .25): K[k].append(dict(word=q.get('word'), b=q['b'], lay=q['lay'], r=q.get('r', 0), col=q.get('col'), sc=q.get('sc')))
        if 'sign' in q: s = next((s for s in X['signs'] if s['sign'] == q['sign']), None); N['signs'].append(dict(b=q['b'], lay=q['lay'], n=q['sign'], bg=q.get('bg'), fg=q.get('fg'), kind=s and s['kind'], lines=s and s['lines'], logo=q['k'] == 'logo'))
    N['seen'] = K; N.pop('AL', None)
def scaled(o, u):
    """everything in metres times u"""
    S_ = lambda b: [x * u for x in b]; [b.update(gable=b['gable'] and b['gable'] * u, cap=b['cap'] and S_(b['cap']), x0=b['x0'] * u, x1=b['x1'] * u, z1=b['z1'] * u, f=b['f'] * u, glass=[S_(g) for g in b['glass']], bands=[S_(q[:2]) + q[2:] for q in b['bands']], fields=[S_(q[:4]) + q[4:] for q in b['fields']], ribs=b['ribs'] and dict(b['ribs'], x=S_(b['ribs']['x']), w=b['ribs']['w'] * u, z0=b['ribs']['z0'] * u, z1=b['ribs']['z1'] * u), rows=[dict(r, z0=r['z0'] * u, z1=r['z1'] * u, w=[S_(w) for w in r['w']]) for r in b['rows']]) for b in o['blocks']]
    for s in o['signs']: s['b'] = S_(s['b'])
    for l in o['seen'].values():
        for s in l: s['b'] = S_(s['b']); s['r'] = (s['r'] or 0) * u
def draw(N, S, P, f):
    u = N['scale']; st = .05; x0, x1, z1 = P['left'] - 1, P['right'] + 1, max(b['z1'] for b in N['blocks']) / u + 1; T = [S.straight(x0, x1, -1, z1, b, st) for b in (N['blocks'][0]['f'] / u,)][0]; C = np.full_like(T, 60); p = lambda x, z: (int((x / u - x0) / st), int((z1 - z / u) / st))
    def rec(im, b, c, t): cv2.rectangle(im, p(b[0], b[3]), p(b[1], b[2]), c, t)
    bgr = lambda h: tuple(int(x) for x in rgb(h)[::-1])
    for b in N['blocks']:
        rec(C, [b['x0'], b['x1'], 0, b['z1']], bgr(b['col']), -1); [rec(C, q[:4], bgr(q[4]), -1) for q in b['fields']]; [rec(C, [b['x0'], b['x1'], q[0], q[1]], bgr(q[2]), -1) for q in b['bands']]; [rec(C, [w[0], w[1], r['z0'], r['z1']], (70, 60, 40), -1) for r in b['rows'] for w in r['w']]; [rec(C, g, (170, 130, 60), -1) for g in b['glass']]; b['ribs'] and [rec(C, [x - b['ribs']['w'] / 2, x + b['ribs']['w'] / 2, b['ribs']['z0'], b['ribs']['z1']], bgr(b['ribs']['col'] or '#ffffff'), -1) for x in b['ribs']['x']]; rec(C, [b['x0'], b['x1'], 0, b['z1']], (30, 30, 30), 2)
    [rec(C, s['b'], bgr(s['bg'] or '#ff00ff'), -1) for s in N['signs']]; [rec(C, q['b'], c, 2) for k, c in dict(canopy=(0, 0, 255), door=(0, 200, 255), pillar=(255, 0, 255), railing=(0, 255, 0), ac=(255, 255, 0)).items() for q in N['seen'][k]]; o = np.concatenate([T, C], 1); k = 1500 / o.shape[1]; cv2.imwrite(f, cv2.resize(o, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), [1, 88])
MAIN0 = dict(floors=3, wall_finish='painted plaster', wall_colour='#d8d0c0', second_colour='#b0a898', trim_colour='#ffffff', window_type='sliding glass', window_frame_colour='#ffffff', window_glass='dark', metal_grills_on_windows=False, curtains='half open', concrete_sunshade_over_windows=False, roof='flat with parapet', condition='slightly dirty', behind_the_big_glass='lobby or office', style='')
def make(i):
    D = f'{WORK}/{i}'; pk = load(D + '/kit/pick.json') or {}; old = load(D + '/plan.json') or {}; k_ = pk.get('best'); P = load(f'{D}/m{k_}/plan.json') if k_ is not None else old; T0 = load(D + '/text_used.json') or load(D + '/text.json') or {}; X = load(f'{D}/m{k_}/text.json') or (T0 if old.get('photo') == P['photo'] and [q['b'][0] for q in old['parts'] if 'sign' in q] == [q['b'][0] for q in P['parts'] if 'sign' in q] else {}); X.setdefault('signs', []); X['main'] = X.get('main') or T0.get('main') or MAIN0; A = load(D + '/kit/answers.json', {}); HN = (load(os.path.dirname(os.path.abspath(__file__)) + '/hints.json') or {}).get(i, {}); im = cv2.imread(f"{D}/{P['photo']}_photo.jpg"); w, h = P['size']; S = Photo(P, cv2.resize(im, (w, h))); N, Q, W = clean(P, A, S); fields(N, A); rest(N, P, Q, X); u = N['scale']; scaled(N, u); k = dict(P['camera']); k.update(x=k['x'] * u, y=k['y'] * u, dist=k['dist'] * u); mp = P.get('map') or {}
    N.update(hint=HN, photo=P['photo'], camera=k, size=P['size'], white=P['white'], answers=A, main=X['main'], depth=min(40, max(9., (mp.get('depth') or 0) if (mp.get('depth') or 0) < 45 else 24.)), fence=P.get('fence')); [b.pop(q, None) for b in N['blocks'] for q in ('I', 'mask', 'xx', 'zz')]; N.pop('V'); os.makedirs(D + '/kit', exist_ok=True); dump(N, D + '/kit/form.json'); draw(N, S, P, D + '/kit/form.jpg'); return N
if __name__ == '__main__':
    for i in sys.argv[1:]:
        N = make(i); print(i, N['name'], 'scale', round(N['scale'], 2), 'floor', round(N['floor'], 2)); [print('   block', [round(b[k], 1) for k in ('x0', 'x1', 'z1', 'f')], b['col'], 'rows', [(round(r['z0'], 1), round(r['z1'], 1), len(r['w']), r['ribbon']) for r in b['rows']], 'glass', len(b['glass']), 'bands', len(b['bands']), 'fields', len(b['fields'])) for b in N['blocks']]
