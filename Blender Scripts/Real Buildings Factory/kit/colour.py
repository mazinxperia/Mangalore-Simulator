"""Kit way 4: same places of the wall in the real photo and in our picture -> the paint is corrected until both look alike (form.json 'gain')
python colour.py <id>   after a quick build"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from refine import *
li = lambda c: (np.asarray(c, float) / 255) ** 2.2
def make(i, k=1.):
    D = f'{WORK}/{i}'; N = load(D + '/kit/form.json'); P = dict(photo=N['photo']); sz = tuple(N['size']); A = cv2.resize(cv2.imread(f"{D}/{P['photo']}_photo.jpg"), sz, interpolation=cv2.INTER_AREA); B = cv2.resize(cv2.imread(D + '/kit/quick_photo.jpg'), sz, interpolation=cv2.INTER_AREA); S = Photo(N, A); S2 = Photo(dict(camera=N.get('camr') or N['camera']), B); K = {}
    for b in N['blocks']:
        X, Z = np.meshgrid(np.arange(b['x0'] + .3, b['x1'] - .3, .14), np.arange(min(1.9, b['z1'] * .4), b['z1'] - .3, .14)); m = np.ones(X.shape, bool); key = np.full(X.shape, b['col'], object); o = lambda q, g=0: (X > q[0] - g) & (X < q[1] + g) & (Z > q[2] - g) & (Z < q[3] + g)
        for q in b['fields']: key[o(q)] = q[4]
        for q in b['bands']: key[(Z > q[0] + .05) & (Z < q[1] - .05)] = q[2]; m[(np.abs(Z - q[0]) < .08) | (np.abs(Z - q[1]) < .08)] = False
        if b.get('ribs'):
            r = b['ribs']
            for x in r['x']: t = (np.abs(X - x) < r['w'] / 2) & (Z > r['z0']) & (Z < r['z1']); key[t] = r['col'] or b['col']; m[(np.abs(np.abs(X - x) - r['w'] / 2) < .1)] = False
        for r in b['rows']:
            for w in r['w']: m[o((w[0], w[1], r['z0'], r['z1']), .22)] = False
            for z, dp in b.get('ledges') or []: c = (r['z0'] + r['z1']) / 2 + z; m[(Z > c - dp * 1.2 - .1) & (Z < c + .1)] = False
        for q in cover(N, b) + [tuple(g) for g in b['glass']] + [tuple(q['b']) for n in ('canopy', 'door', 'pillar', 'ac', 'railing') for q in N['seen'][n]]: m[o(q, .3)] = False
        (u, v), (u2, v2) = [[np.round(q).astype(int) for q in s_.px(X, Z, b['f'])] for s_ in (S, S2)]; m &= (u >= 0) & (v >= 0) & (u < sz[0]) & (v < sz[1]) & (u2 >= 0) & (v2 >= 0) & (u2 < sz[0]) & (v2 < sz[1])
        for h in set(key[m]): t = m & (key == h); K.setdefault(h, []).append((A[v[t], u[t]][:, ::-1], B[v2[t], u2[t]][:, ::-1]))
    G = N.get('gain') or {}; R = []
    for h, L in K.items():
        a, b = np.concatenate([q[0] for q in L]), np.concatenate([q[1] for q in L])
        if len(a) < 60: continue
        top = lambda p: np.median(p[p.sum(1) >= np.percentile(p.sum(1), 50)], 0); a, b = top(a), top(b); Y = np.array([.2126, .7152, .0722]); f = (li(a) + .004) / (li(b) + .004); y = float(np.clip((li(a) @ Y + .004) / (li(b) @ Y + .004), .5, 1.7)); c = f / max(1e-3, float((li(a) @ Y + .004) / (li(b) @ Y + .004))); o = np.array(G.get(h, [1., 1., 1.])); oy = o[1]; oc = o / oy; white = max(a) - min(a) < 38 or max(rgb(h)) - min(rgb(h)) < 40
        c = np.ones(3) if white else np.clip(oc * np.clip(c, .6, 1.6) ** .7, .62, 1.45); c = c / c[1]; y = float(np.clip(oy * y ** k, .3, 2.6)); G[h] = [float(x) for x in c * y]; R.append((len(L[0][0]), h, hexc(a), hexc(b), round(float(np.linalg.norm(lab(a) - lab(b))), 1)))
    N['gain'] = G; dump(N, D + '/kit/form.json'); return R
if __name__ == '__main__':
    for i in sys.argv[1:]: R = make(i); print(i, 'photo / ours / difference', [(h, a, b, d) for _, h, a, b, d in sorted(R, reverse=True)][:6])
