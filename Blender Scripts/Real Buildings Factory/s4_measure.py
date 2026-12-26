"""Station 4: every photo is straightened (lines of the building give the camera), brought to metres and turned into a plan of the front: outline, colour fields, windows, arches, pillars, signs. -> plan.json, plan.jpg"""
import sys, time, math
from common import *; sys.path.append(VENV); import numpy as np, cv2; from scipy.optimize import least_squares; import layers as LY
MG = r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Game Project\NorthernSkyCity\SourceFiles\Mangalore' + '\\'; B = dict(building=1, sky=2, tree=4, person=8, vehicle=16, fence=32); PX = 20       # pixels per metre in the plan
def rot(y, p, r):
    """camera -> wall axes (right, up, into the wall); y = turned to the right, p = looking up, r = tilt"""
    cy, sy, cp, sp, cr, sr = math.cos(y), math.sin(y), math.cos(p), math.sin(p), math.cos(r), math.sin(r); F = np.array([sy * cp, sp, cy * cp]); R0 = np.array([cy, 0, -sy]); U0 = np.cross(F, R0); return np.stack([cr * R0 + sr * U0, -sr * R0 + cr * U0, F])      # rows: camera right, up, forward
def project(c, X):
    d = X @ c['R'].T; return np.stack([c['cx'] + c['f'] * d[..., 0] / d[..., 2], c['cy'] - c['f'] * d[..., 1] / d[..., 2]], -1)
def to_wall(c, P):
    """pixels -> place on the wall for distance 1"""
    P = np.asarray(P, float); v = np.stack([(P[..., 0] - c['cx']) / c['f'], -(P[..., 1] - c['cy']) / c['f'], np.ones(P.shape[:-1])], -1) @ c['R']; z = np.where(np.abs(v[..., 2]) < 1e-4, 1e-4, v[..., 2]); return np.stack([v[..., 0] / z, v[..., 1] / z, z], -1)
def camera(im, bld, dep):
    """straight lines on the building must become level or upright; start from the depth picture"""
    h, w = bld.shape; g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); L = cv2.createLineSegmentDetector().detect(g)[0]; L = np.zeros((0, 4)) if L is None else np.asarray(L, float).reshape(-1, 4); n = np.hypot(L[:, 2] - L[:, 0], L[:, 3] - L[:, 1]); mx, my = ((L[:, 0] + L[:, 2]) / 2).astype(int).clip(0, w - 1), ((L[:, 1] + L[:, 3]) / 2).astype(int).clip(0, h - 1); big = cv2.dilate(bld, np.ones((9, 9), np.uint8)); k = (n > max(14, w * .012)) & (big[my, mx] > 0); L, n = L[k], n[k]
    if len(L) < 12: return None
    o = np.argsort(-n)[:700]; L, n = L[o], n[o]; W = np.minimum(n, w * .12); f0 = float(dep['K'][0, 0]) * w / dep['d'].shape[1]; f0 = float(np.clip(f0, .55 * w, 2.2 * max(w, h))); C = dict(cx=w / 2, cy=h / 2)
    def err(x, full=False):
        c = dict(C, f=f0 * math.exp(x[3]), R=rot(*x[:3])); a, b = to_wall(c, L[:, :2]), to_wall(c, L[:, 2:]); d = b[:, :2] - a[:, :2]; ok = (a[:, 2] > .05) & (b[:, 2] > .05); t = np.abs(np.arctan2(d[:, 1], d[:, 0])); t = np.minimum(t, math.pi - t); e = np.minimum(t, math.pi / 2 - t); e = np.where(ok, e, .5); up = t > math.pi / 4
        if full: return e, up
        s = np.minimum(e / .035, 1.6) * np.sqrt(W / W.sum()) * 4; return np.r_[s, x[3] * .35, x[2] * 1.2, max(0, abs(x[0]) - .9) * 3]
    best = None
    for y in (-.75, -.45, -.2, 0, .2, .45, .75):
        for p in (0., .15, .35):
            s = least_squares(err, [y, p, 0, 0], loss='linear', max_nfev=60, x_scale=[.3, .3, .1, .3]); e, up = err(s.x, True); good = e < .02; lev = (W * good * ~up).sum() / W.sum(); ver = (W * good * up).sum() / W.sum(); q = lev * .6 + ver * .4 + 1.2 * min(lev, ver) - .12 * abs(s.x[0]) - .25 * abs(s.x[2])
            if abs(s.x[0]) < 1.15 and -.35 < s.x[1] < .95 and (best is None or q > best[0]): best = (q, s.x, lev + ver)
    if best is None: return None
    x = best[1]; return dict(C, f=f0 * math.exp(x[3]), R=rot(*x[:3]), yaw=float(x[0]), pitch=float(x[1]), roll=float(x[2]), fit=float(best[2]), q=float(best[0]))
def straight(im, c, x0, x1, y0, y1, nw, nh, inter=cv2.INTER_LINEAR):
    X, Y = np.meshgrid(np.linspace(x0, x1, nw), np.linspace(y1, y0, nh)); q = project(c, np.stack([X, Y, np.ones_like(X)], -1)).astype(np.float32); return cv2.remap(im, q[..., 0], q[..., 1], inter, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
def front(j):
    """front side of the outline on the map: the one that looks at the bigger, nearer road; and its true length"""
    if j['building'] is None: return None
    z = np.load(MG + 'houses_poly.npz'); p, o = z['p'], z['off']; b = j['building']; P = p[o[b]:o[b + 1]].astype(float); A = np.load(MG + 'houses.npz', allow_pickle=True)['a'][b].astype(float); q = np.load(MG + 'road_samples.npz', allow_pickle=True); an = A[2]; ax = [np.array([math.cos(an), math.sin(an)]), np.array([-math.sin(an), math.cos(an)])]; ctr = A[:2]; near = np.hypot(q['x'] - ctr[0], q['y'] - ctr[1]) < max(A[3], A[4]) / 2 + 45; R = np.stack([q['x'][near], q['y'][near]], 1); hw = q['hw'][near]; best = None
    for i, u in enumerate((ax[0], -ax[0], ax[1], -ax[1])):
        half = A[3 if i < 2 else 4] / 2; L = A[4 if i < 2 else 3]; v = R - ctr; d = v @ u - half; s = np.abs(v @ np.array([-u[1], u[0]])) < L / 2 + 5; k = (d > -2) & (d < 45) & s; sc = float((hw[k] ** 1.5 * np.exp(-d[k] / 14)).sum()) if k.any() else 0
        if best is None or sc > best[0]: best = (sc, u, L, half * 2)
    sc, u, L, dep = best; r = np.array([-u[1], u[0]]) * -1.; r = r if np.cross(np.append(r, 0), np.append(u, 0))[2] < 0 else -r; e = (P - ctr); uv = np.stack([e @ r + L / 2, dep / 2 - e @ u], 1); return dict(L=float(L), depth=float(dep), outline=np.round(uv, 2).tolist(), look=u.tolist(), right=r.tolist(), centre=ctr.tolist(), h=j['h'], road=sc)
def boxes_iou(a, b): n = max(0, min(a[1], b[1]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[2], b[2])); return n / min((a[1] - a[0]) * (a[3] - a[2]), (b[1] - b[0]) * (b[3] - b[2]))
def look(j, k, F):
    """one photo -> camera, size, quality"""
    D = folder(j['id']); im = cv2.imread(f'{D}/{k}_photo.jpg'); m = cv2.imread(f'{D}/{k}_mask.png', 0); dep = np.load(f'{D}/{k}_depth.npz'); h, w = m.shape; bl = (m & 1).astype(np.uint8); P = load(f'{D}/{k}_parts.json')['parts']
    if j['chain'] and 'petrol' not in j['chain'] or bl.mean() < .04:      # shop fronts: the field that holds the signs, glass and doors
        Q = [(np.array(q['outline'], float), q['what']) for q in P if q['what'] in ('shop sign', 'glass facade', 'window', 'door', 'canopy', 'logo', 'bar', 'pillar')]; Q = [(a, n) for a, n in Q if abs(cv2.contourArea(a.astype(np.float32))) > .002 * h * w]
        E_ = [a for a, n in Q if n in ('glass facade', 'door', 'canopy', 'bar')]
        if E_ and j['chain']: lo_, hi_ = min(a[:, 0].min() for a in E_), max(a[:, 0].max() for a in E_); Q = [(a, n) for a, n in Q if lo_ - .02 * w < a[:, 0].mean() < hi_ + .02 * w]      # what stands beside the shop belongs to the neighbour
        if Q:
            z = np.zeros((h, w), np.uint8); [cv2.fillPoly(z, [a.astype(np.int32)], 1) for a, _ in Q]; g_ = max(9, w // 16) | 1; z2 = cv2.dilate(z, np.ones((g_, g_), np.uint8)); n, l, s_, c_ = cv2.connectedComponentsWithStats(z2); v_ = [((l == i) & (z > 0)).sum() * (1.3 - abs(c_[i][0] / w - .5)) for i in range(1, n)]; i = 1 + int(np.argmax(v_)); yy, xx = np.nonzero((l == i) & (z > 0)); a, b, d_, e_ = np.percentile(xx, .5), np.percentile(xx, 99.5), np.percentile(yy, .5), np.percentile(yy, 99.5); bl = np.zeros_like(bl); bl[int(d_):int(min(h, e_ + .06 * h)), int(a):int(b)] = 1; bl[(m & 2) > 0] = 0
    if bl.mean() < .04: return None
    c = camera(im, bl, dep)
    if c is None: return None
    ys, xs = np.nonzero(cv2.erode(bl, np.ones((5, 5), np.uint8))); q = to_wall(c, np.stack([xs, ys], 1)[::37]); q = q[q[:, 2] > .12]
    if len(q) < 50: return None
    x0, x1 = np.percentile(q[:, 0], (.6, 99.4)); y0, y1 = np.percentile(q[:, 1], (.6, 99.7)); e = max(2, w // 200); cutL, cutR, cutT = bl[:, :e].mean(), bl[:, -e:].mean(), bl[:e].mean()
    if x1 - x0 > 9 or y1 - y0 > 9: return None
    S = []; wd, ht = x1 - x0, y1 - y0; full = cutL < .03 and cutR < .03; Q = [(p['what'], to_wall(c, np.array(p['outline'], float))) for p in P]; Q = [(n, v) for n, v in Q if v[:, 2].min() > .1]; hg = lambda v: v[:, 1].max() - v[:, 1].min()      # S: true width of the front by different clues
    pe = cv2.connectedComponentsWithStats(((m & 8) > 0).astype(np.uint8))[2][1:]; pe = [(q[0], q[1], q[2], q[3]) for q in pe if q[3] > 1.6 * q[2] and q[4] > 60]; ph = []
    for a, b, w_, h_ in pe:
        v_ = to_wall(c, [[a + w_ / 2, b + h_], [a + w_ / 2, b]])
        if abs(v_[0, 1] - y0) < .05 * ht and v_[1, 1] > v_[0, 1]: ph.append(v_[1, 1] - v_[0, 1])
    if ph: S.append(('people', 1.62 / float(np.median(ph)) * wd, .9 if len(ph) > 1 else .5))
    if y0 < -.02: S.append(('eye', 1.6 / -y0 * wd, .3))
    if F and F['h'] and cutT < .03 and F['h'] > 5: S.append(('map height', F['h'] / ht * wd, .8 if F['h'] > 12 else .15))
    dh = [hg(v) for n, v in Q if n == 'door' and abs(v[:, 1].min() - y0) < .08 * ht]; dh and S.append(('doors', 2.3 / float(np.median(dh)) * wd, .45))
    zc = sorted((v[:, 1].min() + v[:, 1].max()) / 2 for n, v in Q if n in ('window', 'arched window')); g = np.diff(zc); g = g[g > ht * .035]
    if len(zc) > 6 and len(g): S.append(('floors', 3.35 / float(np.median(g)) * wd, .6))
    n = sum(p['what'] in ('window', 'arched window', 'archway', 'pillar', 'shop sign', 'billboard', 'glass facade', 'balcony') for p in P); occ = ((m & 28) > 0)[ys.min():ys.max() + 1, xs.min():xs.max() + 1].mean()
    sc = c['q'] * 1.3 + min(1, bl.mean() * 2.2) * .7 + min(1, n / 25) * .4 - .55 * (cutL + cutR) - .5 * cutT - .5 * abs(c['yaw']) - .4 * occ + (.25 if full else 0)
    return dict(k=k, c=c, box=[float(v) for v in (x0, x1, y0, y1)], dist=1., wd=float(wd), sizes=S, score=float(sc), full=bool(full), cut=[float(cutL), float(cutR), float(cutT)], bl=bl, m=m, im=im, P=P, dep=dep)
def runs(v, mn):
    """steps of a height line -> few straight pieces"""
    return v
def plan(j):
    F = front(j) if not j['chain'] else None; V = [v for v in (look(j, k, F) for k in range(len(state(j['id'], 'names')['photos']))) if v]
    if not V: raise ValueError('no photo shows the building well enough')
    V.sort(key=lambda v: -v['score']); v = V[0]; c = v['c']; S = [(n, math.log(max(1., a)), b) for q in V if q is v or q['full'] and v['full'] and abs(q['c']['yaw']) < .6 for n, a, b in q['sizes']]
    if F and v['full']:      # which side of the outline is this? the one that agrees best with the other clues
        W2 = [math.log(F['L']), math.log(F['depth'])]; q = [sum(b * min(1.2, abs(x - a)) for _, a, b in S if _ != 'eye') for x in W2]; i = int(q[1] + .25 < q[0]); S.append(('map width', W2[i], .8)); F['side'] = i
        if i: F.update(L=F['depth'], depth=F['L'], turned=True)
    if j['chain'] and 'petrol' in j['chain']: S = [('usual', math.log(17.), 1.)]
    elif j['chain']: S = [q for q in S if q[0] in ('people', 'doors')] + [('usual', math.log(11.), .2)]
    if not S: S = [('usual', math.log(14.), 1.)]
    a_, b_ = np.array([q[1] for q in S]), np.array([q[2] for q in S]); o_ = np.argsort(a_); cu = np.cumsum(b_[o_]); true = math.exp(a_[o_][np.searchsorted(cu, cu[-1] / 2)])
    if F and v['full'] and abs(math.log(F['L'] / true)) < .16: true = F['L']
    D = true / v['wd']
    CL = S
    if -v['box'][2] * D < 1.: v['box'][2] = -1.6 / D
    x0, x1, y0, y1 = v['box']; mx = .06 * (x1 - x0); X0, X1, Y0, Y1 = x0 - mx, x1 + mx, y0 - .02, y1 + .05 * (y1 - y0); px = PX * min(1, 90 / ((X1 - X0) * D)); nw, nh = int((X1 - X0) * D * px), int((Y1 - Y0) * D * px); R = straight(v['im'], c, X0, X1, Y0, Y1, nw, nh); bl = straight(v['bl'], c, X0, X1, Y0, Y1, nw, nh, cv2.INTER_NEAREST); mm = straight(v['m'], c, X0, X1, Y0, Y1, nw, nh, cv2.INTER_NEAREST); hid = ((mm & 28) > 0).astype(np.uint8)
    S = lambda x: (x - x0) * D; Z = lambda y: (y - y0) * D; Wm, Hm = S(x1), Z(y1); s2i = lambda s: (s / D + x0 - X0) / (X1 - X0) * nw; z2i = lambda z: (Y1 - z / D - y0) / (Y1 - Y0) * nh
    if not j['chain']:      # a roof over the entrance is no building, unless there is building above and below it
        cm = np.zeros(v['m'].shape, np.uint8); [cv2.fillPoly(cm, [np.array(p['outline'], np.int32)], 1) for p in v['P'] if p['what'] == 'canopy']; cm = straight(cm, c, X0, X1, Y0, Y1, nw, nh, cv2.INTER_NEAREST) > 0; bn = (bl > 0) & ~cm; bl = (bn | cm & (np.cumsum(bn, 0) > px) & (np.cumsum(bn[::-1], 0)[::-1] > px)).astype(np.uint8)
    # outline from the top: what hides the building counts as building when there is building next to it
    U = cv2.morphologyEx(((bl > 0) | (hid > 0) & (cv2.dilate(bl, np.ones((int(px * 3) | 1,) * 2, np.uint8)) > 0)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((int(px * .8) | 1,) * 2, np.uint8)); st = .25; N = max(4, int(Wm / st)); top = np.zeros(N)
    for i in range(N): a = U[:, int(np.clip(s2i(i * st), 0, nw - 1)):max(int(np.clip(s2i(i * st), 0, nw - 1)) + 1, int(np.clip(s2i((i + 1) * st), 1, nw)))]; r = np.nonzero(a.mean(1) > .5)[0]; top[i] = max(0, (nh - r[0]) / nh * (Y1 - Y0) * D + (Y0 - y0) * D) if len(r) else 0
    if not j['chain']:      # ends where hardly any building is to be seen (only trees or sky) are cut off
        co = [float((bl[int(np.clip(z2i(top[i]), 0, nh - 1)):int(np.clip(z2i(0), 1, nh)), int(np.clip(s2i(i * st), 0, nw - 1)):int(np.clip(s2i((i + 1) * st), 1, nw)) + 1] > 0).mean()) if top[i] > .5 else 0. for i in range(N)]
        for r_i in (range(N), range(N - 1, -1, -1)):
            for i in r_i:
                if co[i] >= .38 or i == N // 2: break
                top[i] = 0
    top = np.array([np.median(top[max(0, i - 2):i + 3]) for i in range(N)]); mir = top[::-1]; sym = float(np.mean(np.abs(top - mir)) / max(1, Hm)); sy = sym < .09 and abs(c['yaw']) < .45 and v['full']; top = (top + mir) / 2 if sy else top; pts = np.stack([np.arange(N) * st + st / 2, top], 1); cur = np.vstack([pts, [[Wm, 0], [0, 0]]]).astype(np.float32); ap = cv2.approxPolyDP((pts * 100).astype(np.int32).reshape(-1, 1, 2), max(22, 1.3 * Hm), False)[:, 0] / 100.; T = []
    for a, b in zip(ap, ap[1:]):
        if abs(b[1] - a[1]) > max(1., 1.5 * abs(b[0] - a[0])): m_ = (a[0] + b[0]) / 2; T += [[m_, a[1]], [m_, b[1]]]
        else: T += [a.tolist(), b.tolist()]
    out = [[0, 0]] + [[0, T[0][1]]] + T + [[Wm, T[-1][1]], [Wm, 0]]; out = [p for i, p in enumerate(out) if i == 0 or math.hypot(p[0] - out[i - 1][0], p[1] - out[i - 1][1]) > .05]
    # parts
    I = []; PR = ['bar', 'shop sign', 'billboard', 'arched window', 'window', 'archway', 'door', 'glass facade', 'balcony', 'railing', 'pillar', 'canopy', 'air conditioner', 'statue', 'cross', 'dome', 'tiled roof', 'staircase', 'fuel dispenser', 'logo']
    for n, p in enumerate(v['P']):
        q = to_wall(c, np.array(p['outline'], float))
        if q[:, 2].min() < .08: continue
        s, z = S(q[:, 0]), Z(q[:, 1]); b = [float(s.min()), float(s.max()), float(z.min()), float(z.max())]; w_, h_ = b[1] - b[0], b[3] - b[2]
        if b[1] < 0 or b[0] > Wm or b[2] > Hm * 1.08 or b[3] < 0 or w_ < .15 or h_ < .15 or w_ > Wm * 1.05: continue
        area = abs(cv2.contourArea(np.stack([s, z], 1).astype(np.float32))); i0, i1, k0, k1 = int(max(0, s2i(b[0]))), int(min(nw, s2i(b[1]) + 1)), int(max(0, z2i(b[3]))), int(min(nh, z2i(b[2]) + 1)); inside = bl[k0:k1, i0:i1].mean() if i1 > i0 and k1 > k0 else 0
        if inside < .3 and p['what'] not in ('cross', 'dome', 'canopy', 'fuel dispenser'): continue
        up = z > b[2] + .8 * h_; arch = p['what'] in ('arched window', 'archway') or p['what'] == 'window' and area / (w_ * h_) > .7 and up.any() and (s[up].max() - s[up].min()) / w_ < .72 and h_ > w_ * 1.1; I.append(dict(k='window' if p['what'] == 'arched window' else p['what'], b=b, arch=bool(arch), sc=p['score'], fill=round(area / (w_ * h_), 2), n=n, word=p.get('word', p['what'])))
    I.sort(key=lambda q: (PR.index(q['k']) if q['k'] in PR else 1, -q['sc'])); K = []
    for q in I:
        A_ = (q['b'][1] - q['b'][0]) * (q['b'][3] - q['b'][2]); GR = dict(window='o', archway='o', door='o'); GR.update({'shop sign': 's', 'billboard': 's'})
        if q['k'] in ('window', 'door') and any(o['k'] in ('shop sign', 'billboard') and boxes_iou(q['b'], o['b']) > .7 for o in K): continue
        if q['k'] == 'glass facade' and not j['chain'] and sum(o['k'] in ('window', 'door') and boxes_iou(q['b'], o['b']) > .8 for o in K) > 2: continue
        dup = [o for o in K if GR.get(o['k'], o['k']) == GR.get(q['k'], q['k']) and boxes_iou(q['b'], o['b']) > .5]
        if dup and q['k'] in ('archway', 'door') and all((o['b'][1] - o['b'][0]) * (o['b'][3] - o['b'][2]) < .45 * A_ for o in dup): K = [o for o in K if o not in dup]; dup = []      # an entrance beats the little window in it
        if dup: [o.update(arch=True) for o in dup if q['arch'] and boxes_iou(q['b'], o['b']) > .75]; continue
        K.append(q)
    TH = [q for q in K if q['k'] in ('pillar', 'bar') and q['b'][3] - q['b'][2] > 3 * (q['b'][1] - q['b'][0]) and q['b'][1] - q['b'][0] < .7]
    for q in TH: g_ = [o for o in TH if abs(o['b'][3] - q['b'][3]) < .8 and abs(o['b'][2] - q['b'][2]) < .8]; len(g_) > 7 and np.median(np.diff(sorted(o['b'][0] for o in g_))) < 1.4 and q.update(k='bar')
    BR_ = [q for q in K if q['k'] == 'bar']      # slats: same height, same width, gaps in the row filled
    if len(BR_) > 5:
        lo, hi, wm = (float(np.median([f_(q) for q in BR_])) for f_ in (lambda q: q['b'][2], lambda q: q['b'][3], lambda q: q['b'][1] - q['b'][0])); xs = sorted((q['b'][0] + q['b'][1]) / 2 for q in BR_ if abs(q['b'][3] - hi) < 1.2 or abs(q['b'][2] - lo) < 1.2); g0 = float(np.median(np.diff(xs))); X_ = [xs[0]]
        for x_ in xs[1:]:
            n_ = max(1, round((x_ - X_[-1]) / g0)); X_ += [X_[-1] + (x_ - X_[-1]) * i / n_ for i in range(1, n_ + 1)] if x_ - X_[-1] > .5 * g0 else []
        K = [q for q in K if q['k'] != 'bar'] + [dict(BR_[0], b=[x_ - wm / 2, x_ + wm / 2, lo, hi]) for x_ in X_]
    tp = lambda s: float(np.interp(s, pts[:, 0], pts[:, 1])); AR = [q for q in K if q['k'] == 'archway']; K = [q for q in K if not (q['k'] == 'pillar' and any(boxes_iou(q['b'], a['b']) > .55 for a in AR)) and not (q['k'] in ('window', 'pillar', 'door') and (q['b'][2] + q['b'][3]) / 2 > tp((q['b'][0] + q['b'][1]) / 2))]
    # order: same rows, same sizes, gaps in the pattern filled where trees or cars hide them
    def tidy(kind, tol=.35):
        Q = [q for q in K if q['k'] == kind]; rows = []
        for q in sorted(Q, key=lambda q: q['b'][2]):
            h_ = q['b'][3] - q['b'][2]; r = next((r for r in rows if abs(np.median([o['b'][2] for o in r]) - q['b'][2]) < tol * max(.8, h_) and abs(np.median([o['b'][3] for o in r]) - q['b'][3]) < tol * max(.8, h_) and not any(min(o['b'][1], q['b'][1]) - max(o['b'][0], q['b'][0]) > .3 * (q['b'][1] - q['b'][0]) for o in r)), None); r.append(q) if r else rows.append([q])
        for r in rows:
            if len(r) < 3: continue
            a, b = np.median([o['b'][2] for o in r]), np.median([o['b'][3] for o in r]); wm = np.median([o['b'][1] - o['b'][0] for o in r]); c_ = np.sort([(o['b'][0] + o['b'][1]) / 2 for o in r]); wm = min(wm, .94 * float(np.min(np.diff(c_)))) if kind == 'window' and np.min(np.diff(c_)) > .6 * wm else wm
            for o in r: o['b'][2:] = [float(a), float(b)]; m_ = (o['b'][0] + o['b'][1]) / 2; abs(o['b'][1] - o['b'][0] - wm) < .3 * wm and o['b'].__setitem__(slice(0, 2), [float(m_ - wm / 2), float(m_ + wm / 2)])
            r.sort(key=lambda o: o['b'][0]); xs = np.array([(o['b'][0] + o['b'][1]) / 2 for o in r]); g = np.diff(xs); g0 = float(np.median(g))
            if len(r) >= 4 and g0 > wm * 1.02 and np.mean(np.abs(g / g0 - np.round(g / g0)) < .16) > .7:
                for x_, d_ in zip(xs, g):
                    for i in range(1, int(round(d_ / g0))):
                        s_ = x_ + i * d_ / round(d_ / g0); b_ = [float(s_ - wm / 2), float(s_ + wm / 2), float(a), float(b)]
                        if not any(o['k'] not in ('railing', 'balcony') and boxes_iou(b_, o['b']) > .3 for o in K): K.append(dict(k=kind, b=b_, arch=r[0]['arch'], sc=.3, fill=.95, n=-1, added=True))
    [tidy(k, .72 if k == 'window' else .35) for k in ('window', 'archway', 'pillar', 'balcony', 'door')]
    WN = [q for q in K if q['k'] == 'window' and not q['arch']]; grp = {id(q): id(q) for q in WN}      # panes that touch each other are one big glass front
    def root(i):
        while grp[i] != i: i = grp[i]
        return i
    for a, q in enumerate(WN):
        for o in WN[a + 1:]:
            if max(o['b'][0], q['b'][0]) - min(o['b'][1], q['b'][1]) < .28 and max(o['b'][2], q['b'][2]) - min(o['b'][3], q['b'][3]) < .28: grp[root(id(o))] = root(id(q))
    for r_0 in set(root(id(q)) for q in WN):
        g_ = [q for q in WN if root(id(q)) == r_0]; hb = [min(q['b'][0] for q in g_), max(q['b'][1] for q in g_), min(q['b'][2] for q in g_), max(q['b'][3] for q in g_)]; two = len({round(q['b'][2] / .8) for q in g_}) > 1
        if (len(g_) > 3 and j['chain'] or len(g_) > 5 and two and hb[3] - hb[2] > 3 and (hb[1] - hb[0]) * (hb[3] - hb[2]) > 25) and sum((q['b'][1] - q['b'][0]) * (q['b'][3] - q['b'][2]) for q in g_) > .5 * (hb[1] - hb[0]) * (hb[3] - hb[2]) and hb[3] - hb[2] < 14: K = [q for q in K if not any(q is o for o in g_)] + [dict(k='glass facade', b=hb, arch=False, sc=.8, fill=.9, n=-1, panes=round(float(np.median([q['b'][1] - q['b'][0] for q in g_])), 2))]
    if j['chain']: K = [q for q in K if q['k'] not in ('billboard', 'statue') and not (q['k'] == 'window' and any(o['k'] == 'glass facade' and boxes_iou(q['b'], o['b']) > .5 for o in K))]
    PL = [q for q in K if q['k'] == 'pillar']      # pillars that end at the same height also start at the same height
    for q in PL:
        g_ = [o for o in PL if abs(o['b'][3] - q['b'][3]) < .8]; len(g_) > 3 and q['b'].__setitem__(2, float(np.percentile([o['b'][2] for o in g_], 15)))
    RW = {}      # windows stand in columns too: what several rows have, a row with a gap gets as well
    for q in K: q['k'] == 'window' and RW.setdefault((round(q['b'][2], 1), round(q['b'][3], 1)), []).append(q)
    RW = [r for r in RW.values() if len(r) > 3]; CO_ = sorted((o['b'][0] + o['b'][1]) / 2 for r in RW for o in r); cl = []
    for x_ in CO_: cl[-1].append(x_) if cl and x_ - np.mean(cl[-1]) < .9 else cl.append([x_])
    for c_ in cl:
        if len(RW) > 2 and len(c_) >= max(3, .5 * len(RW)):
            for r in RW:
                m_ = float(np.mean(c_)); wm = float(np.median([o['b'][1] - o['b'][0] for o in r])); b_ = [m_ - wm / 2, m_ + wm / 2, *r[0]['b'][2:]]; b_[0] > .1 and b_[1] < Wm - .1 and b_[3] < tp(m_) - .2 and not any(o['k'] in ('window', 'archway', 'door', 'glass facade', 'shop sign', 'billboard') and boxes_iou(b_, o['b']) > .05 for o in K) and K.append(dict(k='window', b=[float(x_) for x_ in b_], arch=r[0]['arch'], sc=.3, fill=.95, n=-1, added=True))
    K = [q for q in K if not (q.get('added') and q['b'][3] > tp((q['b'][0] + q['b'][1]) / 2))]
    if sy:      # both halves the same: what one half has and the other lacks is mirrored
        for q in list(K):
            if q['k'] in ('window', 'archway', 'pillar', 'railing', 'balcony', 'statue'):
                b = [Wm - q['b'][1], Wm - q['b'][0], q['b'][2], q['b'][3]]; w_ = b[1] - b[0]
                near = max(.5, .8 * w_)
                if not any((o['k'] == q['k'] and abs((o['b'][0] + o['b'][1]) - (b[0] + b[1])) / 2 < near and min(o['b'][3], b[3]) - max(o['b'][2], b[2]) > .3 * (b[3] - b[2])) or (o['k'] != 'railing' and q['k'] != 'railing' and boxes_iou(b, o['b']) > .3) for o in K): K.append(dict(q, b=b, n=-1, added=True))
    # colours: wall photo without parts, few flat fields
    free = (bl > 0) & (hid == 0); wall = free.copy()
    for q in K: q['k'] in ('window', 'archway', 'door', 'shop sign', 'billboard', 'glass facade', 'statue', 'air conditioner', 'canopy', 'staircase', 'planter', 'railing') and (q['b'][1] - q['b'][0]) * (q['b'][3] - q['b'][2]) < .4 * Wm * Hm and wall.__setitem__((slice(int(max(0, z2i(q['b'][3]) - 2)), int(min(nh, z2i(q['b'][2]) + 3))), slice(int(max(0, s2i(q['b'][0]) - 2)), int(min(nw, s2i(q['b'][1]) + 3)))), False)
    for q in K:
        if q['k'] == 'bar': wall[int(max(0, z2i(q['b'][3]) - 2)):int(min(nh, z2i(q['b'][2]) + 3))] = False
    lab = cv2.cvtColor(cv2.medianBlur(R, 5), cv2.COLOR_BGR2LAB).astype(np.float32); W_ = lab[wall]; col = lambda l: '#%02x%02x%02x' % tuple(int(x_) for x_ in cv2.cvtColor(np.uint8([[np.clip(l, 0, 255)]]), cv2.COLOR_LAB2RGB)[0, 0])
    if len(W_) < 400: W_ = lab[free] if free.sum() > 400 else lab.reshape(-1, 3); wall = free
    rl = (R[free if free.sum() > 400 else slice(None)].reshape(-1, 3)[:, ::-1] / 255.) ** 2.2; Y_ = rl @ [.2126, .7152, .0722]; a_, b_ = np.percentile(Y_, (88, 97)); wr = np.median(rl[(Y_ >= a_) & (Y_ <= b_)], 0); wr = wr if wr.max() - wr.min() < .28 * wr.max() else np.full(3, float(wr @ [.2126, .7152, .0722]))      # brightest paint of the building = white in this light
    sub = W_[np.random.default_rng(1).choice(len(W_), min(20000, len(W_)), False)] * [.55, 1.3, 1.3]; nK = 4; _, l_, cen = cv2.kmeans(sub.astype(np.float32), nK, None, (3, 40, .5), 3, cv2.KMEANS_PP_CENTERS); cnt = np.bincount(l_[:, 0], minlength=nK) / len(l_); cnt = cnt * np.where(cen[:, 0] / .55 < 85, .3, 1.); o_ = np.argsort(-cnt); cen = cen[o_] / [.55, 1.3, 1.3]; keep = [0]
    for i in range(1, nK):
        if cnt[o_[i]] > .05 and min(np.linalg.norm((cen[i] - cen[a]) * [.45, 1.6, 1.6]) for a in keep) > 17: keep.append(i)
    cen = cen[keep]; r_ = lambda m_: max(3, int(px * m_)) | 1; base = np.array(cen[0]); gain = max(1., min(1.25, 170 / max(60, float(np.percentile(W_[:, 0], 70))))) if base[0] < 140 else 1.; fix = lambda q: col(np.array([q[0] * gain, 128 + (q[1] - 128) * 1.08, 128 + (q[2] - 128) * 1.08])); pal = [fix(q) for q in cen]; PT = []
    LB = np.argmin(np.stack([(((lab - q) * [.45, 1.6, 1.6]) ** 2).sum(-1) for q in cen]), 0) if len(cen) > 1 else np.zeros((nh, nw), int)
    for i in range(1, len(cen)):      # real paint only: another hue than the wall. Grey fields are shadows
        if np.linalg.norm(cen[i][1:] - base[1:]) < 15: continue
        z = cv2.morphologyEx(((LB == i) & free).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((r_(.15), r_(.5)), np.uint8)); z = cv2.morphologyEx(z, cv2.MORPH_OPEN, np.ones((r_(.18),) * 2, np.uint8)); n, l, s_, _ = cv2.connectedComponentsWithStats(z); Q = []
        for a in range(1, n):
            x_, y_, w_, h_, ar = s_[a]
            if ar < .35 * px * px: continue
            if ar / (w_ * h_) > .5: Q.append((x_, x_ + w_, y_, y_ + h_)); continue
            m_ = (l[y_:y_ + h_, x_:x_ + w_] == a); v_ = m_.mean(0) > .55; e_ = np.flatnonzero(np.diff(np.r_[0, v_, 0]))
            for b_, d_ in zip(e_[::2], e_[1::2]):
                if d_ - b_ > px * .35 and h_ > px * 5: Q.append((x_ + b_, x_ + d_, y_, y_ + h_)); m_[:, b_:d_] = False
            f_ = m_.mean(1) > .45      # ragged field: only the full rows
            e_ = np.flatnonzero(np.diff(np.r_[0, f_, 0])); Q += [(x_, x_ + w_, y_ + b_, y_ + d_) for b_, d_ in zip(e_[::2], e_[1::2]) if d_ - b_ > px * .3]
        for x_, x2, y_, y2 in Q: b = [(x_ / nw * (X1 - X0) + X0 - x0) * D, (x2 / nw * (X1 - X0) + X0 - x0) * D, (Y1 - y2 / nh * (Y1 - Y0) - y0) * D, (Y1 - y_ / nh * (Y1 - Y0) - y0) * D]; b = [max(0., b[0]), min(Wm, b[1]), max(0., b[2]), min(Hm, b[3])]; b[1] - b[0] > .4 and b[3] - b[2] > .15 and PT.append(dict(k='paint', b=[float(q) for q in b], c=i))
    for r in range(len(PT)):      # same height in one row
        g_ = [q for q in PT if q['c'] == PT[r]['c'] and abs(q['b'][2] - PT[r]['b'][2]) < .55 and abs(q['b'][3] - PT[r]['b'][3]) < .55]; lo, hi = np.median([q['b'][2] for q in g_]), np.median([q['b'][3] for q in g_]); [q['b'].__setitem__(slice(2, 4), [float(lo), float(hi)]) for q in g_]
    for i in {q['c'] for q in PT}:
        for lo, hi in {(q['b'][2], q['b'][3]) for q in PT if q['c'] == i}:
            g_ = sorted((q for q in PT if q['c'] == i and (q['b'][2], q['b'][3]) == (lo, hi)), key=lambda q: q['b'][0])
            if len(g_) > 2 and sum(q['b'][1] - q['b'][0] for q in g_) > .4 * Wm:
                hb = [g_[0]['b'][0], max(q['b'][1] for q in g_), lo, hi]; PT = [q for q in PT if not any(q is o for o in g_)] + [dict(k='paint', b=hb, c=i)]
    BA = []
    for z_ in np.arange(.1, Hm, .2):
        for i in {q['c'] for q in PT}: sum(q['b'][1] - q['b'][0] for q in PT if q['c'] == i and q['b'][2] <= z_ <= q['b'][3]) > .55 * Wm and BA.append((round(float(z_), 1), i))
    PL_ = cv2.cvtColor(v['im'], cv2.COLOR_BGR2LAB).astype(np.float32)
    for q in K:
        ys_, xs_ = slice(int(np.clip(z2i(q['b'][3]), 0, nh - 1)), int(np.clip(z2i(q['b'][2]), 1, nh))), slice(int(np.clip(s2i(q['b'][0]), 0, nw - 1)), int(np.clip(s2i(q['b'][1]), 1, nw))); a_ = lab[ys_, xs_].reshape(-1, 3)
        if q['n'] >= 0: m_ = cv2.erode(cv2.fillPoly(np.zeros(v['m'].shape, np.uint8), [np.array(v['P'][q['n']]['outline'], np.int32)], 1), np.ones((3, 3), np.uint8)) > 0; a_ = PL_[m_] if m_.sum() > 30 else a_
        q['col'] = col(np.median(a_, 0) * [gain ** .5, 1, 1]) if len(a_) else '#888888'
    n_ = 0
    for q in K:
        if q['k'] not in ('shop sign', 'billboard', 'logo') or q['k'] == 'logo' and any(o['k'] in ('shop sign', 'billboard') and boxes_iou(q['b'], o['b']) > .6 for o in K): continue
        b = q['b']; w_, h_ = b[1] - b[0], b[3] - b[2]; s_ = min(900 / w_, 900 / h_, 160); C_ = straight(v['im'], c, b[0] / D + x0, b[1] / D + x0, b[2] / D + y0, b[3] / D + y0, max(8, int(w_ * s_)), max(8, int(h_ * s_)), cv2.INTER_CUBIC); fl = C_.reshape(-1, 3).astype(np.float32); fl = fl[::max(1, len(fl) // 9000)]; _, l_, ce = cv2.kmeans(fl, 3, None, (3, 30, .5), 3, cv2.KMEANS_PP_CENTERS); cn = np.bincount(l_[:, 0], minlength=3); hx = lambda x_: '#%02x%02x%02x' % tuple(int(np.clip(u, 0, 255)) for u in x_[::-1]); a_ = int(np.argmax(cn)); f_ = max((i for i in range(3) if i != a_ and cn[i] > .02 * cn.sum()), key=lambda i: np.linalg.norm(ce[i] - ce[a_]), default=(a_ + 1) % 3); q.update(sign=n_, bg=hx(ce[a_]), fg=hx(ce[f_])); cv2.imwrite(f"{folder(j['id'])}/sign_{n_}.jpg", C_, [1, 90]); n_ += 1
    # long level edges = ledges
    g = cv2.cvtColor(R, cv2.COLOR_BGR2GRAY); L = cv2.createLineSegmentDetector().detect(g)[0]; hist = np.zeros(nh); SG = []
    for a, b, d, e in (np.asarray(L, float).reshape(-1, 4) if L is not None else []):
        if abs(e - b) < .03 * abs(d - a) and abs(d - a) > px * .8: y_ = int(np.clip((b + e) / 2, 0, nh - 1)); x_ = int(np.clip((a + d) / 2, 0, nw - 1)); ok_ = bl[y_, x_] and not hid[y_, x_]; hist[y_] += abs(d - a) if ok_ else 0; ok_ and SG.append((y_, min(a, d), max(a, d)))
    hist = np.convolve(hist, np.ones(int(px * .3) | 1), 'same'); led = []
    for y_ in np.argsort(-hist):
        if hist[y_] < .22 * Wm * px or len(led) > 22: break
        z_ = float((Y1 - y_ / nh * (Y1 - Y0) - y0) * D)
        if .6 < z_ < Hm - .2 and all(abs(z_ - q[0]) > .7 for q in led):
            c_ = np.zeros(nw + 1)
            for a, b, d in SG: abs(a - y_) < px * .22 and c_.__setitem__(slice(int(max(0, b)), int(max(0, d)) + 1), 1)
            c_ = cv2.morphologyEx(c_.astype(np.uint8)[None], cv2.MORPH_CLOSE, np.ones((1, r_(2.5)), np.uint8))[0]; e_ = np.flatnonzero(np.diff(np.r_[0, c_, 0])); rn = [[round(max(0., (b_ / nw * (X1 - X0) + X0 - x0) * D), 2), round(min(Wm, (d_ / nw * (X1 - X0) + X0 - x0) * D), 2)] for b_, d_ in zip(e_[::2], e_[1::2]) if d_ - b_ > px * 1.6]; rn and led.append([round(z_, 2), rn])
    V_ = R.copy(); V_[bl == 0] = V_[bl == 0] // 3; cv2.polylines(V_, [np.array([[s2i(p[0]), z2i(p[1])] for p in out], np.int32)], False, (255, 255, 255), 2); CO = dict(window=(255, 200, 0), archway=(255, 80, 180), door=(200, 0, 200), pillar=(0, 230, 230), balcony=(255, 120, 0), railing=(0, 180, 180), canopy=(255, 0, 255)); CO.update({'shop sign': (0, 110, 255), 'billboard': (0, 110, 255), 'glass facade': (80, 255, 160)})
    for q in PT: b = q['b']; O_ = V_.copy(); cv2.rectangle(O_, (int(s2i(b[0])), int(z2i(b[3]))), (int(s2i(b[1])), int(z2i(b[2]))), tuple(int(pal[q['c']][i:i + 2], 16) for i in (5, 3, 1)), -1); V_[:] = cv2.addWeighted(V_, .5, O_, .5, 0)
    for q in K: b = q['b']; cv2.rectangle(V_, (int(s2i(b[0])), int(z2i(b[3]))), (int(s2i(b[1])), int(z2i(b[2]))), CO.get(q['k'], (210, 210, 210)), 1 if q.get('added') else 2); q['arch'] and cv2.circle(V_, (int(s2i((b[0] + b[1]) / 2)), int(z2i(b[3]))), 4, (0, 0, 255), -1)
    [cv2.line(V_, (0, int(z2i(q[0]))), (nw // 40, int(z2i(q[0]))), (0, 255, 0), 2) for q in led]; cv2.imwrite(f"{folder(j['id'])}/plan.jpg", V_, [1, 88]); cc = {k: v['c'][k] for k in ('f', 'cx', 'cy', 'yaw', 'pitch', 'roll')}
    fe = (v['m'] & 32) > 0; fe[:int(.45 * fe.shape[0])] = 0; FE = dict(share=round(float(fe.mean()), 3), col=col(np.median(cv2.cvtColor(v['im'], cv2.COLOR_BGR2LAB)[fe], 0).astype(np.float32))) if fe.mean() > .015 else None
    # ---- the third dimension
    cam_ = (-x0 * D, -y0 * D); Fr = LY.relief(v, D); G_ = None; i2s = lambda i: (i / nw * (X1 - X0) + X0 - x0) * D; i2z = lambda i: (Y1 - i / nh * (Y1 - Y0) - y0) * D
    if Fr is not None:
        Fp = straight(Fr, c, X0, X1, Y0, Y1, nw, nh); op = np.zeros((nh, nw), np.uint8)
        for q in K: (q['k'] in ('window', 'archway', 'door', 'canopy') or q['k'] == 'glass facade' and (q['b'][1] - q['b'][0]) * (q['b'][3] - q['b'][2]) < 30) and cv2.rectangle(op, (int(s2i(q['b'][0])), int(z2i(q['b'][3]))), (int(s2i(q['b'][1])), int(z2i(q['b'][2]))), 1, -1)
        G_ = LY.build(R, Fp, bl, hid, op, out, D, cam_, px, s2i, z2i, i2s, i2z, Wm, Hm, min(.25 * max(Wm, Hm), .5 * F['depth'] if F else 99.))
    if not G_ or not G_['layers']: G_ = dict(layers=[dict(f=0., k=1., loops=[[[round(a, 2), round(b, 2)] for a, b in out]], lev=0)], lev=[0.], label=lambda s, z: 0, pic=None)
    lev, label = G_['lev'], G_['label']; sc_ = [(D - f) / D for f in lev]; mv = lambda b, l: [cam_[0] + (b[0] - cam_[0]) * sc_[l], cam_[0] + (b[1] - cam_[0]) * sc_[l], max(0., cam_[1] + (b[2] - cam_[1]) * sc_[l]) if b[2] > .3 else b[2], cam_[1] + (b[3] - cam_[1]) * sc_[l]]
    def near(q):
        """own depth of a part against the wall round it"""
        if Fr is None or q['n'] < 0: return 0.
        m_ = np.zeros(v['m'].shape, np.uint8); cv2.fillPoly(m_, [np.array(v['P'][q['n']]['outline'], np.int32)], 1); w_ = int(max(5, .35 * (D and v['c']['f'] / D))); a_ = cv2.erode(m_, np.ones((3, 3), np.uint8)) if m_.sum() > 400 else m_; r_ = cv2.dilate(m_, np.ones((2 * w_ + 1,) * 2, np.uint8)); r_ = (r_ > 0) & (cv2.dilate(m_, np.ones((5, 5), np.uint8)) == 0) & (v['bl'] > 0) & ((v['m'] & 30) == 0); return float(np.median(Fr[a_ > 0]) - np.median(Fr[r_])) if a_.any() and r_.sum() > 30 else 0.
    top_ = lambda q: float(np.percentile(Fr[cv2.fillPoly(np.zeros(v['m'].shape, np.uint8), [np.array(v['P'][q['n']]['outline'], np.int32)], 1) > 0], 88)) if Fr is not None and q['n'] >= 0 else 0.
    for q in K:
        b = q['b']; vote = [label(b[0] + (b[1] - b[0]) * a_, b[2] + (b[3] - b[2]) * e_) for a_ in (.1, .3, .5, .7, .9) for e_ in (.1, .5, .9)]; l = max(set(vote), key=vote.count); q['r'] = round(near(q), 2)
        if q['k'] == 'canopy': l = label((b[0] + b[1]) / 2, min(Hm, b[3] + .6)); q['f'] = round(top_(q), 2)      # front edge of the roof over the entrance
        q['lay'] = l; q['b'] = mv(b, l)
    led = [[round(cam_[1] + (z_ - cam_[1]) * sc_[l], 2), round(cam_[0] + (a_ - cam_[0]) * sc_[l], 2), round(cam_[0] + (b_ - cam_[0]) * sc_[l], 2), l] for z_, rn in led for a_, b_ in rn for l in [label((a_ + b_) / 2, z_ - .1)]]
    for q in PT: q['lay'] = label((q['b'][0] + q['b'][1]) / 2, (q['b'][2] + q['b'][3]) / 2); q['b'] = mv(q['b'], q['lay'])
    LC = []
    for l in range(len(lev)):      # colour of every layer
        m_ = wall & (cv2.resize((np.all(G_['pic'] == [(120, 60, 20), (170, 140, 40), (90, 190, 90), (40, 170, 240), (60, 60, 230)][l % 5], -1)).astype(np.uint8), (nw, nh), interpolation=cv2.INTER_NEAREST) > 0) if G_['pic'] is not None else wall; cL = np.median(lab[m_], 0) if m_.sum() > max(200, .02 * wall.sum()) else cen[0]; LC.append(col(cL * [gain, 1, 1]) if cL[0] > .55 * cen[0][0] else pal[0])      # shadow is not paint
    s_ = [a for q in G_['layers'] for a, _ in q['loops'][0]]; lo, hi = min(s_), max(s_); n_ = max(4, int((hi - lo) / st)); ras = np.zeros((int((Hm * 1.3 + 2) * 10), int((hi - lo) * 10) + 2), np.uint8)
    for q in G_['layers']: cv2.fillPoly(ras, [np.array([[(a - lo) * 10, b * 10] for a, b in q['loops'][0]], np.int32)], 1)
    sky = [float(np.flatnonzero(ras[:, min(ras.shape[1] - 1, int((i + .5) * st * 10))])[-1] / 10) if ras[:, min(ras.shape[1] - 1, int((i + .5) * st * 10))].any() else 0. for i in range(n_)]
    if G_['pic'] is not None: p_ = cv2.resize(G_['pic'], (nw, nh), interpolation=cv2.INTER_NEAREST); V2 = cv2.addWeighted(R, .45, p_, .55, 0); V2[bl == 0] //= 3; cv2.imwrite(f"{folder(j['id'])}/layers.jpg", V2, [1, 88])
    if j['chain'] and 'petrol' not in j['chain']:      # shops: the ground lies at the foot of the steps, or a hand under door and glass
        st_ = [q['b'][2] for q in K if q['k'] == 'staircase']; lo_ = [q['b'][2] for q in K if q['k'] in ('door', 'glass facade', 'shutter') and q['b'][3] - q['b'][2] > 1.4] or [0.]; gz = min(st_) if st_ else max(0., min(lo_) - .3)
        if gz > .15:
            for q in K + PT: q['b'][2] = max(0., q['b'][2] - gz); q['b'][3] -= gz
            for q in G_['layers']: q['loops'] = [[[a, max(0., b - gz)] for a, b in l] for l in q['loops']]
            led = [[round(z_ - gz, 2), a_, b_, l] for z_, a_, b_, l in led if z_ - gz > .3]; sky = [max(0., q - gz) for q in sky]; cam_ = (cam_[0], cam_[1] - gz); Hm -= gz
    P = dict(white=[round(float(q), 4) for q in wr], fence=FE, id=j['id'], name=j['name'], width=round(Wm, 2), height=round(Hm, 2), left=round(lo, 2), right=round(hi, 2), photo=v['k'], size=list(v['m'].shape[::-1]), camera=dict(cc, x=cam_[0], y=cam_[1], dist=D), full=v['full'], symmetric=bool(sy), outline=[[round(a, 2), round(b, 2)] for a, b in out], layers=G_['layers'], levels=[round(f, 2) for f in lev], layer_colours=LC, parts=[dict(q, b=[round(x_, 2) for x_ in q['b']]) for q in K], palette=pal, paint=[dict(q, b=[round(x_, 2) for x_ in q['b']]) for q in PT], bands=BA, ledges=sorted(led), sky_line=[round(q, 2) for q in sky], step=st, map=F, photos=[(q['k'], round(q['score'], 2), round(q['c']['yaw'], 2), round(q['c']['pitch'], 2)) for q in V], clues=[(n, round(math.exp(a), 1), b) for n, a, b in CL]); dump(P, f"{folder(j['id'])}/plan.json"); return P
if __name__ == '__main__':
    for j in todo('measure', ['trace', 'depth']):
        if not go_on(): break
        t = time.time(); live(cpu='measure', cpu_id=j['id'])
        try: P = plan(j); live(picture=f"{folder(j['id'])}/plan.jpg"); mark(j['id'], 'measure', True, t, w=P['width'], h=P['height'], parts=len(P['parts']), photo=P['photo'])
        except Exception as e:
            import traceback; mark(j['id'], 'measure', False, t, error=str(e)[:200], trace=traceback.format_exc()[-700:])
