"""Depth picture -> how far every spot stands in front of the main wall -> few clean layers (porch, towers, set-back middle, boxes) with straight edges"""
import math, numpy as np, cv2; from scipy import ndimage
OPEN = ('window', 'arched window', 'door', 'archway', 'glass facade', 'shutter')
def relief(v, D):
    """metres in front of the main wall for every pixel of the photo"""
    c, dep = v['c'], v['dep']; d, K = dep['d'].astype(np.float64), dep['K']; h, w = d.shape; H, W = v['bl'].shape; y, x = np.mgrid[:h, :w]; P = np.stack([(x - K[0, 2]) / K[0, 0] * d, -(y - K[1, 2]) / K[1, 1] * d, d], -1) @ c['R']; op = np.zeros((H, W), np.uint8)
    for q in v['P']: q['what'] in OPEN + ('canopy',) and cv2.fillPoly(op, [np.array(q['outline'], np.int32)], 1)
    rs = lambda a: cv2.resize(a.astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST) > 0; b = rs(cv2.erode(v['bl'], np.ones((7, 7), np.uint8))) & ~rs((v['m'] & 28) > 0); m = b & ~rs(op); m = m if m.sum() > 600 else b; Q = P[m]; rng = np.random.default_rng(1)
    if len(Q) < 200: return None
    Q = Q[rng.choice(len(Q), min(6000, len(Q)), False)]; thr = .008 * np.median(Q[:, 2]); best = (0, None)
    for _ in range(700):
        q = Q[rng.choice(len(Q), 3, False)]; M = np.c_[np.ones(3), q[:, :2]]
        if abs(np.linalg.det(M)) < 1e-6: continue
        s = np.linalg.solve(M, q[:, 2])
        if abs(s[1]) > .3 or abs(s[2]) > .3 or s[0] <= 0: continue
        n = (np.abs(Q[:, 0] * s[1] + Q[:, 1] * s[2] + s[0] - Q[:, 2]) < thr).sum()
        if n > best[0]: best = (n, s)
    if best[1] is None: return None
    s = best[1]
    for _ in range(3): i = np.abs(Q[:, 0] * s[1] + Q[:, 1] * s[2] + s[0] - Q[:, 2]) < thr; s = np.linalg.lstsq(np.c_[np.ones(i.sum()), Q[i, :2]], Q[i, 2], rcond=None)[0]
    F = (s[0] + s[1] * P[..., 0] + s[2] * P[..., 1] - P[..., 2]) * D / s[0]; F[~b & ~rs(op)] = np.nan
    i = ndimage.distance_transform_edt(np.isnan(F), return_distances=False, return_indices=True); F = F[i[0], i[1]]; return cv2.resize(F.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
def grid(Fp, mask, k):
    h, w = (mask.shape[0] // k) * k, (mask.shape[1] // k) * k; a = np.where(mask, Fp, np.nan)[:h, :w].reshape(h // k, k, w // k, k).swapaxes(1, 2).reshape(h // k, w // k, -1)
    import warnings
    with warnings.catch_warnings(): warnings.simplefilter('ignore'); return np.nanmedian(a, -1)
def levels(C, B, D):
    """few levels out of many numbers"""
    v = C[B]; sep = max(1.2, .045 * D); lo, hi = np.percentile(v, (1, 99)); bins = np.arange(lo - 1, hi + 1.05, .05); h = ndimage.gaussian_filter1d(np.histogram(v, bins)[0].astype(float), .22 * sep / .05); x = (bins[:-1] + bins[1:]) / 2; pk = [i for i in range(1, len(h) - 1) if h[i] >= h[i - 1] and h[i] > h[i + 1] and h[i] > .05 * h.max()]; L = []
    for i in sorted(pk, key=lambda i: -h[i]):
        if all(abs(x[i] - o) > sep for o in L) and len(L) < 4: L.append(float(x[i]))
    L = sorted(L or [float(np.median(v))]); E = np.stack([np.abs(C - l) / sep for l in L], -1); Z = np.argmin(E, -1)
    for _ in range(6):      # neighbours belong together
        N = np.stack([ndimage.uniform_filter(((Z == i) & B).astype(float), 3) for i in range(len(L))], -1); S = np.maximum(1e-6, ndimage.uniform_filter(B.astype(float), 3)); Z = np.argmin(np.minimum(E, 1.6) - 1.5 * N / S[..., None], -1)
    return L, Z
def clean(Z, B, L, amin):
    """small patches go to the neighbour they touch most"""
    for _ in range(60):
        small = None
        for i in range(len(L)):
            lab, n = ndimage.label((Z == i) & B)
            for a in range(1, n + 1):
                m = lab == a; s = m.sum()
                if s < amin and (small is None or s < small[0]): small = (s, m, i)
        if small is None: break
        _, m, i = small; r = ndimage.binary_dilation(m, np.ones((3, 3))) & ~m & B; c = np.bincount(Z[r], minlength=len(L)) if r.any() else np.zeros(len(L)); c[i] = 0
        if c.max() == 0: B = B & ~m if B.sum() > 3 * m.sum() else B; 
        if c.max() == 0 and small[0] and not (B & m).any(): continue
        if c.max() == 0: break
        Z[m] = int(np.argmax(c))
    return Z, B
def level_line(v, tol, mn):
    """ragged line -> few level steps"""
    v = ndimage.median_filter(np.asarray(v, float), 5, mode='nearest'); S = [[0, 1]]
    for x in range(1, len(v)):
        a = S[-1]
        if abs(v[x] - np.median(v[a[0]:a[1]])) <= tol: a[1] = x + 1
        else: S.append([x, x + 1])
    while len(S) > 1:
        i = min(range(len(S)), key=lambda i: S[i][1] - S[i][0])
        if S[i][1] - S[i][0] >= mn: break
        m = lambda q: np.median(v[q[0]:q[1]]); n = [k for k in (i - 1, i + 1) if 0 <= k < len(S)]; k = min(n, key=lambda k: abs(m(S[k]) - m(S[i]))); a, b = sorted((i, k)); S[a:b + 1] = [[S[a][0], S[b][1]]]
    o = np.zeros(len(v))
    for a, b in S: o[a:b] = np.median(v[a:b])
    return o
def tidy(own, B, cell):
    """a layer is made of upright blocks: every column goes from its foot to its top without holes; tops and feet run level"""
    M = np.zeros_like(own); lab, n = ndimage.label(own); gr = np.flatnonzero(B.any(1))[-1]
    for a in range(1, n + 1):
        m = lab == a; X = np.flatnonzero(m.any(0)); x0, x1 = X[0], X[-1] + 1; T, F, O = [], [], []
        for x in range(x0, x1):
            y = np.flatnonzero(m[:, x])
            if not len(y): T.append(T[-1]); F.append(F[-1]); O.append(O[-1]); continue
            T.append(y[0]); F.append(y[-1]); O.append(float(y[0] == 0 or not B[:y[0], x].any()))
        h = max(1., float(np.median(np.array(F) - np.array(T)))); mn = max(3, int(2. / cell)); T2 = level_line(T, 1.1 / cell, mn); F2 = level_line(F, 1.1 / cell, mn); O = ndimage.median_filter(np.array(O), 5, mode='nearest') > .5
        if np.mean(np.array(F) >= gr - 1.2 / cell) > .22 or np.median(gr - np.array(F)) < .3 * h: F2[:] = gr      # stands on the ground
        for i, x in enumerate(range(x0, x1)): M[0 if O[i] else int(round(T2[i])):int(round(F2[i])) + 1, x] = True
    return M & ndimage.binary_dilation(B, np.ones((3, 3)))
def peaks(im, vert, px, thr):
    """places of strong upright or level lines, in pixels"""
    L = cv2.createLineSegmentDetector().detect(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY))[0]; n = im.shape[1 if vert else 0]; h = np.zeros(n + 1)
    for a, b, c, d in (np.asarray(L, float).reshape(-1, 4) if L is not None else []):
        l = math.hypot(c - a, d - b)
        if l > px * .9 and (abs(c - a) < .05 * l if vert else abs(d - b) < .05 * l): h[int(np.clip(((a + c) if vert else (b + d)) / 2, 0, n))] += l
    h = ndimage.gaussian_filter1d(h, 1.2); return [(i, h[i]) for i in range(1, n) if h[i] > thr * px and h[i] >= h[i - 1] and h[i] >= h[i + 1]]
def build(R, Fp, bl, hid, opening, out, D, cam, px, s2i, z2i, i2s, i2z, Wm, Hm, cap=99.):
    """-> layers from back to front: f = metres in front, loops = outer outline and holes in metres, already moved to their true size; label(s, z) -> number of the layer"""
    cell = max(.4, max(Wm, Hm) / 90); k = max(3, int(round(cell * px))); nh, nw = bl.shape; sil = np.zeros((nh, nw), np.uint8); cv2.fillPoly(sil, [np.array([[s2i(a), z2i(b)] for a, b in out], np.int32)], 1)
    C = grid(Fp, (bl > 0) & (hid == 0) & (opening == 0), k); B = sil[:C.shape[0] * k, :C.shape[1] * k].reshape(C.shape[0], k, C.shape[1], k).mean((1, 3)) > .4
    if not B.any() or np.isfinite(C[B]).sum() < 12: return None
    i = ndimage.distance_transform_edt(~(np.isfinite(C) & B), return_distances=False, return_indices=True); C = C[i[0], i[1]]; C = ndimage.median_filter(C, 3); L, Z = levels(C, B, D); m = k / px; Z, B = clean(Z, B, L, max(6., .045 * B.sum() * m * m) / (m * m))
    use = sorted({int(q) for q in np.unique(Z[B])}, key=lambda q: L[q]); a_ = [float(np.median(C[(Z == q) & B])) for q in use]; sq = min(1., cap / max(1e-6, max(a_) - min(a_))); XV, ZH = peaks(R, True, px, 1.6), peaks(R, False, px, 1.6)
    def snap(c, P, n):
        if c <= 0 or c >= n: return c
        P = [(w / (1 + (abs(p - c) / (.5 * k)) ** 2), p) for p, w in P if abs(p - c) < 1.1 * k]; return max(P)[1] if P else c
    OUT = []; TM = [tidy((Z == i) & B, B, m) for i in use]; Z0 = Z.copy()
    for i, M in zip(use, TM): Z[M & B] = i      # back to front: what stands in front covers
    for r, i in enumerate(use):
        fwd = np.isin(Z, use[r + 1:]) & B; own = (Z0 == i) & B; M = TM[r].copy(); s = float(L[i]); f = float(np.median(C[own])) * sq
        for x in np.flatnonzero(own.any(0)):      # behind a porch the wall goes down to the ground
            y = np.flatnonzero(own[:, x])[-1] + 1
            while y < M.shape[0] and fwd[y, x]: M[y, x] = True; y += 1
        M |= ndimage.binary_dilation(M, np.ones((1, 5))) & fwd; big = np.zeros((nh, nw), np.uint8); xs = [snap(q * k, XV, C.shape[1] * k) for q in range(C.shape[1] + 1)]; ys = [snap(q * k, ZH, C.shape[0] * k) for q in range(C.shape[0] + 1)]; xs[-1], ys[-1] = nw, nh
        for a in range(C.shape[0]):
            for b in np.flatnonzero(M[a]): big[ys[a]:max(ys[a], ys[a + 1]), xs[b]:max(xs[b], xs[b + 1])] = 1
        big &= sil; big = cv2.morphologyEx(cv2.morphologyEx(big, cv2.MORPH_CLOSE, np.ones((max(3, int(px * .3)),) * 2, np.uint8)), cv2.MORPH_OPEN, np.ones((max(3, int(px * .35)),) * 2, np.uint8)); cs, hi = cv2.findContours(big, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); g = (D - f) / D; mv = lambda a, b: [round(cam[0] + (a - cam[0]) * g, 3), round(max(0., cam[1] + (b - cam[1]) * g) if b > .9 else 0., 3)]
        for a, c in enumerate(cs):
            if hi[0][a][3] >= 0 or cv2.contourArea(c) < 1.2 * px * px: continue
            def poly(c):
                e = cv2.approxPolyDP(c, .11 * px, True)[:, 0].astype(float); e = [list(q) for q in e]
                for u in range(len(e)):      # almost straight -> straight
                    p, q = e[u - 1], e[u]
                    if abs(p[0] - q[0]) < .12 * abs(p[1] - q[1]): p[0] = q[0] = (p[0] + q[0]) / 2
                    elif abs(p[1] - q[1]) < .12 * abs(p[0] - q[0]): p[1] = q[1] = (p[1] + q[1]) / 2
                return [mv(i2s(q[0]), i2z(q[1])) for q in e]
            H = []; b = hi[0][a][2]
            while b >= 0: cv2.contourArea(cs[b]) > .8 * px * px and H.append(poly(cs[b])); b = hi[0][b][0]
            p = poly(c); len(p) > 2 and OUT.append(dict(f=round(f, 2), k=round(g, 4), loops=[p] + H, lev=r, own=int(own.sum())))
    def label(s, z):
        y, x = int(np.clip(z2i(z) // k, 0, C.shape[0] - 1)), int(np.clip(s2i(s) // k, 0, C.shape[1] - 1)); return use.index(int(Z[y, x])) if int(Z[y, x]) in use else 0
    lv = [float(np.median(C[(Z0 == i) & B])) * sq for i in use]; Z0 = None; pic = np.zeros((*Z.shape, 3), np.uint8); PAL = [(120, 60, 20), (170, 140, 40), (90, 190, 90), (40, 170, 240), (60, 60, 230)]
    for r, i in enumerate(use): pic[(Z == i) & B] = PAL[r % 5]
    return dict(layers=OUT, lev=lv, label=label, pic=cv2.resize(pic, (C.shape[1] * k, C.shape[0] * k), interpolation=cv2.INTER_NEAREST), cell=m)
