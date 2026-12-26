"""Kit way 2b: the plan checks itself against the straightened photo. All windows of a wall are laid on top of each other; the clean average shows
whether they form a band, which stripes run between the floors, where slab edges throw a shadow. Also: top edges, slats, height of the ground.
python refine.py <ids>   (after form.py, changes form.json)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from form import *
def prep(i): D = f'{WORK}/{i}'; k = (load(D + '/kit/pick.json') or {}).get('best'); P = load(f'{D}/m{k}/plan.json') if k is not None else load(D + '/plan.json'); im = cv2.imread(f"{D}/{P['photo']}_photo.jpg"); return P, Photo(P, cv2.resize(im, tuple(P['size']))), load(D + '/kit/form.json')
def cover(N, b): return [(o['x0'], o['x1'], 0, o['z1'] + .6) for o in N['blocks'] if o['f'] > b['f'] + .5] + [tuple(s['b']) for s in N['signs'] if s['lay'] == b['lev']] + [tuple(q['b']) for q in N['seen'].get('bar', []) if q['lay'] == b['lev']]
hit = lambda a, C, g=0: any(min(a[1], c[1]) - max(a[0], c[0]) > g and min(a[3], c[3]) - max(a[2], c[2]) > g for c in C)
runs = lambda t: [(g[0], g[-1]) for g in (np.split(np.where(t)[0], np.where(np.diff(np.where(t)[0]) > 1)[0] + 1) if t.any() else [])]
def bay(S, N, b, u):
    """average picture of one bay, one floor high; x and z in metres from the middle of the window"""
    R = b['rows']; n = max((len(r['w']) for r in R), default=0)
    if len(R) < 2 or n < 3: return None
    pt = med([q[0] - p[0] for r in R for p, q in zip(r['w'], r['w'][1:])]); fl = med([q['z0'] - p['z0'] for p, q in zip(R, R[1:])]); st = .03; cw, ch = pt / 2, fl / 2; C = cover(N, b); L = []
    for r in R:
        for w in r['w']:
            c, z = (w[0] + w[1]) / 2, (r['z0'] + r['z1']) / 2
            if hit((c - cw, c + cw, z - ch * .6, z + ch * .6), C): continue
            q = S.straight((c - cw) / u, (c + cw) / u, (z - ch) / u, (z + ch) / u, b['f'] / u, st / u); q = cv2.resize(q, (max(8, int(2 * cw / st)), max(8, int(2 * ch / st)))).astype(np.float32); q[q.sum(-1) < 12] = np.nan; np.isnan(q).mean() < .4 and L.append(q)
    if len(L) < 4: return None
    A = np.nanmedian(np.array(L), 0)[..., ::-1]; A = np.nan_to_num(A, nan=float(np.nanmedian(A))); w = med([q[1] - q[0] for r in R for q in r['w']]); h = med([r['z1'] - r['z0'] for r in R]); return A, np.linspace(-cw, cw, A.shape[1]), np.linspace(ch, -ch, A.shape[0]), w, h, pt, fl, len(L)
def look(N, S, b, u, log):
    q = bay(S, N, b, u); b['ledges'] = []
    if not q: return
    A, X, Z, w, h, pt, fl, n = q; zone = lambda x0, x1, z0, z1: A[(Z > z0) & (Z < z1)][:, (np.abs(X) >= x0) & (np.abs(X) <= x1)].reshape(-1, 3); md = lambda p: np.median(p, 0) if len(p) else np.zeros(3); LB = lambda c: lab(c)
    win, gap, wall = LB(md(zone(0, .38 * w, -.35 * h, .35 * h))), LB(md(zone(w / 2 + .06, pt / 2, -.35 * h, .35 * h))), LB(rgb(b['col'])); d1, d2 = np.linalg.norm(gap - win), np.linalg.norm(gap - wall); gs = [q[0] - p[0] for r in b['rows'] for p, q in zip(r['w'], r['w'][1:])]; even = np.mean([abs(g - pt) < .2 * pt for g in gs]) > .8; band = even and not b.get('ribs') and pt - w < 1.9 and d1 < .85 * d2 and d2 > 45 and w > 1.2 and len(b['rows']) > 2
    if band: [r.update(ribbon=True, w=[[(x[0] + x[1]) / 2 - pt / 2, (x[0] + x[1]) / 2 + pt / 2] for x in r['w']]) for r in b['rows'] if len(r['w']) > 2]; [r['w'].__setitem__(0, [max(b['x0'] + .3, r['w'][0][0]), r['w'][0][1]]) or r['w'].__setitem__(-1, [r['w'][-1][0], min(b['x1'] - .3, r['w'][-1][1])]) for r in b['rows'] if r['ribbon']]
    # what runs between two window rows
    col = np.median(A[:, np.abs(X) < .42 * min(w, pt * .9)], 1); La = np.array([LB(c) for c in col]); out = np.abs(Z) > h / 2 + .05; d = np.hypot(La[:, 1] - wall[1], La[:, 2] - wall[2]); al = N['answers']; AL = allowed(al, fam(rgb(b['col']))); dz = abs(Z[1] - Z[0]); bn = []
    t = out & (d > 13)
    for i, k in runs(t):
        c = np.median(col[i:k + 1], 0); f = fam(c)
        if (k - i + 1) * dz < .12 or f in ('white', 'black', 'grey') or f == fam(rgb(b['col'])) or f not in AL | ({'blue'} if La[i:k + 1, 2].mean() < wall[2] - 18 else set()): continue
        bn.append([float(Z[k]), float(Z[i]), hexc(c)])
    many = sum(len(r['w']) > 2 for r in b['rows']) > 2
    if bn and many: b['bands'] = [[(r['z0'] + r['z1']) / 2 + a, (r['z0'] + r['z1']) / 2 + c, co] for r in b['rows'] for a, c, co in bn if (r['z0'] + r['z1']) / 2 + a > .3 and (r['z0'] + r['z1']) / 2 + c < b['z1'] - .05]
    inb = np.array([any(a - .03 <= z <= c + .03 for a, c, _ in bn) for z in Z]); ref = np.percentile(La[out & ~inb, 0], 70) if (out & ~inb).any() else wall[0]; dark = out & ~inb & (La[:, 0] < ref - max(9, .055 * ref))
    for i, k in runs(dark) if many else []:
        th = (k - i + 1) * dz
        if th < .06 or th > 1.2: continue
        z = float(Z[i]); dp = min(.75, max(.16, th * 1.1)); b['ledges'].append([z, dp])
    b['ledges'] = [l for i, l in enumerate(b['ledges']) if not any(abs(l[0] - o[0]) < .22 for o in b['ledges'][:i])][:3]; log.append(f"bay from {n}: pitch {pt:.1f} floor {fl:.1f} window {w:.1f}x{h:.1f} gap-win {d1:.0f} gap-wall {d2:.0f} band {band} stripes {[(round(a, 2), round(c, 2), k) for a, c, k in bn]} ledges {[(round(a, 2), round(c, 2)) for a, c in b['ledges']]}"); cv2.imwrite(f"{WORK}/{N['id']}/kit/bay_{N['blocks'].index(b)}.jpg", cv2.resize(A[..., ::-1].astype(np.uint8), None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC))
def tops(N, S, b, u, log):
    """the real top edge: the strongest level line near the measured one"""
    st = .06; lo, hi = b['z1'] - 2.4, b['z1'] + 2.4; I = S.straight(b['x0'] / u + .2, b['x1'] / u - .2, lo / u, hi / u, b['f'] / u, st / u).astype(np.float32); G = cv2.cvtColor(I / 255, cv2.COLOR_BGR2LAB); ok = I.sum(-1) > 12
    if ok.mean() < .5: return
    G = cv2.GaussianBlur(G, (0, 0), 1.2); e = np.linalg.norm(G[3:] - G[:-3], axis=-1); e[~(ok[3:] & ok[:-3])] = np.nan
    with np.errstate(all='ignore'): p = np.nan_to_num(np.nanmedian(e, 1)) * (np.nan_to_num(np.nanmean(e > 7, 1)) > .7)
    z = hi - (np.arange(len(p)) + 1.5) * st; g = p * np.exp(-((z - b['z1']) / 1.1) ** 2); k = int(np.argmax(g)); lim = max([r['z1'] for r in b['rows']] or [0]) + .35
    if g[k] > 9 and z[k] > lim and abs(z[k] - b['z1']) > .12 and not b.get('gable'): log.append(f"top {b['z1']:.1f} -> {z[k]:.1f} ({g[k]:.0f})"); b['z1'] = float(z[k])
def edge(N, S, b, u):
    """shadow directly under the top edge = the roof sticks out"""
    st = .05; I = S.straight(b['x0'] / u + .4, b['x1'] / u - .4, (b['z1'] - 2.4) / u, (b['z1'] - .05) / u, b['f'] / u, st / u); L_ = cv2.cvtColor(I, cv2.COLOR_BGR2LAB)[..., 0].astype(float); L_[I.sum(-1) < 12] = np.nan
    with np.errstate(all='ignore'): p = np.nanmedian(L_, 1)
    if np.isnan(p).mean() > .3: return 0., 0.
    n = int(1. / st); ref = np.nanpercentile(p, 75); q = p[:n] < ref * .86; r = runs(q); th = max([(k - i + 1) * st for i, k in r] or [0.]); return th, float(ref)
def slats(S, q, f, u):
    b = q['b']; I = cv2.cvtColor(S.straight(b[0] / u, b[1] / u, b[2] / u, b[3] / u, f / u, .04 / u), cv2.COLOR_BGR2GRAY).astype(np.float32); return 'upright' if np.abs(cv2.Sobel(I, cv2.CV_32F, 1, 0)).mean() > np.abs(cv2.Sobel(I, cv2.CV_32F, 0, 1)).mean() else 'level'
def lower(N, dz):
    """the ground is higher than thought: everything comes down by dz"""
    for b in N['blocks']:
        b['z1'] -= dz
        if b.get('gable'): b['gable'] -= dz
        if b.get('cap'): b['cap'][2] -= dz
        for r in b['rows']: r['z0'] -= dz; r['z1'] -= dz
        b['rows'] = [r for r in b['rows'] if r['z0'] > .2]; b['bands'] = [[q[0] - dz, q[1] - dz, q[2]] for q in b['bands'] if q[0] - dz > 0]; b['fields'] = [q[:2] + [max(0, q[2] - dz), q[3] - dz, q[4]] for q in b['fields'] if q[3] - dz > .5]; b['glass'] = [[g[0], g[1], max(0, g[2] - dz), g[3] - dz] for g in b['glass'] if g[3] - dz > 1.5]
        if b.get('ribs'): b['ribs']['z0'] = max(0, b['ribs']['z0'] - dz); b['ribs']['z1'] -= dz
    for q in N['signs'] + [q for l in N['seen'].values() for q in l]: q['b'][2] -= dz; q['b'][3] -= dz
    N['blocks'] = [b for b in N['blocks'] if b['z1'] > 2.2]; N['camera']['y'] -= dz; N['lowered'] = dz
def make(i):
    P, S, N = prep(i); u = N['scale']; log = []; A = N['answers'] or {}
    big = max(N['blocks'], key=lambda b: (b['x1'] - b['x0']) * b['z1']); th, ref = edge(N, S, big, u); N['overhang'] = th if th > .22 else 0.; I_ = S.straight(big['x0'] / u + .4, big['x1'] / u - .4, big['z1'] / u - .28, big['z1'] / u - .02, big['f'] / u, .05 / u).reshape(-1, 3)[:, ::-1].astype(float); I_ = I_[I_.sum(1) > 30]; N['edge'] = hexc(np.median(I_, 0)) if len(I_) else None; log.append(f'shadow under the roof edge {th:.2f}')
    for b in N['blocks']: b is big and N['overhang'] or tops(N, S, b, u, log)
    for b in N['blocks']: look(N, S, b, u, log)
    for q in N['seen'].get('bar', []): b = next((b for b in N['blocks'] if b['lev'] == q['lay']), big); q['way'] = slats(S, q, b['f'], u); log.append(f"slats {q['way']}")
    n = A.get('rows'); R = big['rows']; low = min([r['z0'] for r in R] or [0]); front = any(b['f'] > big['f'] + .5 and b['x1'] - b['x0'] > .4 * (big['x1'] - big['x0']) for b in N['blocks'])
    if n and R and n == len(R) and low > 2.3 and not front: lower(N, low - 1.0); log.append(f'ground up by {low - 1.0:.1f} m, {n} floors')
    N['camr'] = dict(N['camera'], y=max(1.5, N['camera']['y'])); dump(N, f'{WORK}/{i}/kit/form.json'); return log, N
if __name__ == '__main__':
    for i in sys.argv[1:]: l, N = make(i); print(i, N['name']); [print('   ', x) for x in l]
