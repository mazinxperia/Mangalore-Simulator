"""Where does the front end and a side wall begin? In the straightened photo the long lines of the front are level; the lines of a side wall all run to one point on the horizon."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from form import *
def segments(S, P):
    x0, x1, z1 = P['left'], P['right'], P['height']; u = max(.25, max(x1 - x0, z1) / 30); st = u * .034; T = S.straight(x0, x1, 0, z1, 0, st); g = cv2.cvtColor(T, cv2.COLOR_BGR2GRAY); ok = cv2.erode((g > 0).astype(np.uint8), np.ones((7, 7))); L = cv2.createLineSegmentDetector().detect(g)[0]; Q = []
    for a, b, c, d in (np.asarray(L, float).reshape(-1, 4) if L is not None else []):
        if c < a: a, b, c, d = c, d, a, b
        X1, Z1, X2, Z2 = x0 + a * st, z1 - b * st, x0 + c * st, z1 - d * st; l = math.hypot(X2 - X1, Z2 - Z1) / u
        if l < .42 or X2 - X1 < .25 * u or not ok[int(np.clip((b + d) / 2, 0, g.shape[0] - 1)), int(np.clip((a + c) / 2, 0, g.shape[1] - 1))]: continue
        Q.append((X1, Z1, X2, Z2, l))
    return np.array(Q).reshape(-1, 5), u
def find(S, P):
    """-> (left corner or None, right corner or None): metres along the wall"""
    Q, u = segments(S, P); x0, x1, H = P['left'], P['right'], P['height']; W = x1 - x0; hz = P['camera']['y']
    if len(Q) < 25: return None, None
    an = np.degrees(np.arctan2(Q[:, 3] - Q[:, 1], Q[:, 2] - Q[:, 0])); xm, zm, l = (Q[:, 0] + Q[:, 2]) / 2, (Q[:, 1] + Q[:, 3]) / 2, np.minimum(Q[:, 4], 6); lev = np.abs(an) < 1.7; cw = u * .4; n = max(8, int(W / cw)); out = [None, None]; rng = np.random.default_rng(2)
    def hist(t):
        h = np.zeros(n)
        for q, w in zip(Q[t], l[t]): i, j = [int(np.clip((q[k] - x0) / cw, 0, n - 1)) for k in (0, 2)]; h[i:j + 1] += w
        return h
    free = (np.abs(an) > 2.6) & (np.abs(an) < 60); V = hist(lev); sky = np.array(P.get('sky_line') or [H]); sx = x0 + (np.arange(len(sky)) + .5) * P.get('step', .25); CA = []
    def cand(t, vx, vz, own):
        """how well does one bundle of lines explain the left or the right part of the picture"""
        C = hist(t); q = C - .8 * V
        for side in (0, 1):
            r, c_, v_ = [a if side == 0 else a[::-1] for a in (q, C, V)]; cum = np.cumsum(r); i = int(np.argmax(cum)); c1, v1 = c_[:i + 1].sum(), v_[:i + 1].sum()
            if not (cum[i] > 0 and i > 2 and c1 > 1.6 * v1 and c1 / (i + 1) > .85 and i < .84 * n and c1 / max(1e-6, c_.sum()) > .55): continue
            c = x0 + (i + 1) * cw if side == 0 else x1 - (i + 1) * cw; m = (sx < c - u) if side == 0 else (sx > c + u); hc = float(np.median(sky[np.abs(sx - c) < 2.5 * u])) if (np.abs(sx - c) < 2.5 * u).any() else H
            if m.sum() > 3 and hc > vz + 2 * u:      # the roof line must run to the same point
                pre = vz + (hc - vz) * (sx[m] - vx) / (c - vx); got = sky[m]; use = got > .25 * hc; drop = float(np.median((hc - got[use]) / hc)) if use.sum() > 2 else 0.; fit = float(np.median(np.abs(got[use] - pre[use]) / hc)) if use.sum() > 2 else 1.
            else: drop, fit = 0., 1.
            
            def back(lo, hi):      # how far back the wall stands there, from the depth picture
                v = [min([l['f'] for l in P['layers'] if min(p[0] for p in l['loops'][0]) <= x_ <= max(p[0] for p in l['loops'][0])] or [np.nan]) for x_ in np.linspace(lo + .3 * u, hi - .3 * u, 12)]; return float(np.nanmedian(v)) if not np.all(np.isnan(v)) else 0.
            deep = (back(x0, c) if side == 0 else back(c, x1)) < (back(c, x1) if side == 0 else back(x0, c)) - .02 * W; roof = drop > .05 and fit < .12; flat = drop < .02 and fit > .05; seg = int(t.sum()); CA.append((c1 * (1.6 if roof else .45 if flat else 1.), side, float(c), round(drop, 2), round(fit, 2), round(c1 / max(.1, v1), 1), seg, roof, vx, bool(deep)))
    to = np.degrees(np.arctan((hz - zm) / np.where(np.abs(P['camera']['x'] - xm) < 1e-3, 1e-3, P['camera']['x'] - xm))); t = free & (np.abs(an - to) < 3.2) & (np.abs(to) > 5); t.sum() > 7 and cand(t, P['camera']['x'], hz, True)
    for _ in range(3):
        I = np.where(free)[0]
        if len(I) < 8: break
        best = (0, None); p = l[I] / l[I].sum()
        for _ in range(900):      # two lines meet in a point; how many others run there too?
            a, b = rng.choice(I, 2, False, p); d1, d2 = math.tan(math.radians(an[a])), math.tan(math.radians(an[b]))
            if abs(d1 - d2) < .02: continue
            vx = (zm[b] - zm[a] + d1 * xm[a] - d2 * xm[b]) / (d1 - d2); vz = zm[a] + d1 * (vx - xm[a])
            if abs(vz - hz) > .30 * H + 1.5 * u or abs(vx - (x0 + x1) / 2) > 3.2 * max(W, H): continue
            to = np.degrees(np.arctan((vz - zm[I]) / np.where(np.abs(vx - xm[I]) < 1e-3, 1e-3, vx - xm[I]))); t = np.abs(an[I] - to) < 2.2; s = l[I][t].sum()
            if s > best[0]: best = (s, I[t], vx, vz)
        if best[1] is None or len(best[1]) < 8: break
        t = np.zeros(len(Q), bool); t[best[1]] = True; cand(t, best[2], best[3], False); free &= ~t
    for side in (0, 1):
        q = [c for c in CA if c[1] == side and (c[7] or c[9] and c[5] > 2. and c[6] > 9)]
        if q: out[side] = max(q)[2]
    q = [max([c for c in CA if c[1] == s_ and c[2] == out[s_]]) if out[s_] is not None else None for s_ in (0, 1)]
    if q[0] and q[1]:      # both ends bend away the same way: a round front, no corners
        if not (q[0][7] and q[1][7]) and .4 < (q[0][2] - x0 + u) / (x1 - q[1][2] + u) < 2.5: out = [None, None]
        elif out[1] - out[0] < .2 * W: out[0 if q[0][0] < q[1][0] else 1] = None
    if DEBUG: print(P['id'], [tuple(round(x, 1) if isinstance(x, float) else x for x in c) for c in sorted(CA, reverse=True)][:4], '->', out)
    return tuple(out)
DEBUG = False
if __name__ == '__main__':
    R = []; DEBUG = True
    for i in sys.argv[2:]:
        D = f'{WORK}/{i}'; P = load(D + '/plan.json'); im = cv2.imread(f"{D}/{P['photo']}_photo.jpg"); S = Photo(P, cv2.resize(im, tuple(P['size']))); a, b = find(S, P); st = max(P['right'] - P['left'], P['height']) / 900; T = S.straight(P['left'], P['right'], 0, P['height'], 0, st); [cv2.line(T, (int((c - P['left']) / st), 0), (int((c - P['left']) / st), T.shape[0]), (0, 0, 255), 8) for c in (a, b) if c is not None]; h = 200; T = cv2.resize(T, (min(384, int(T.shape[1] * h / T.shape[0])), h)); cv2.putText(T, i, (4, 18), 0, .55, (0, 255, 255), 2); R.append(T)
    W = np.zeros((((len(R) + 4) // 5) * 206, 5 * 390, 3), np.uint8)
    for n, T in enumerate(R): W[n // 5 * 206:n // 5 * 206 + T.shape[0], n % 5 * 390:n % 5 * 390 + T.shape[1]] = T
    cv2.imwrite(sys.argv[1], W)
