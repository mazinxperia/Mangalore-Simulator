"""work/<id>/game.npz -> light game models: SM_R_<id> (all that is seen), SM_RG_<id> (clear shop glass), SM_RC_<id> (simple solid shape for walking). Writes SourceFiles/Mangalore/glb/real_XX.glb, real/models.json, real/tex/*.png. args: <pylib> [ids]"""
import sys, os, json, glob; PRJ_ = 'C:/Users/YOUR-NAME/Documents/Mangalore simulator/Game Project/NorthernSkyCity/'; IDS = sys.argv[2:]; sys.path[:0] = [sys.argv[1], PRJ_ + 'Tools/Mangalore/build']; sys.argv = sys.argv[:2]
from mlib import *; import re, zlib; from PIL import Image; from scipy.ndimage import maximum_filter
FAC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = FAC + '/work/'; R_ = OUT + 'real/'; os.makedirs(R_ + 'tex', exist_ok=True); IDS = IDS or sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob(W + '*/game.json')); AGE = {'new and clean': .12, 'a few stains': .30, 'many stains': .52}
SIG = json.load(open(R_ + 'signs.json')) if os.path.exists(R_ + 'signs.json') else {}; SCAN = {}; INFO = {}
def sign(p):
    k = os.path.realpath(p).replace('\\', '/').lower()
    if k not in SIG:
        n = f'R_S_{len(SIG):03d}'; SIG[k] = n; i = Image.open(p).convert('RGB'); f = lambda v: int(2 ** np.clip(np.round(np.log2(v * 1.15)), 4, 10)); i.resize((f(i.width), f(i.height)), Image.LANCZOS).save(R_ + f'tex/{n}.png')
    return SIG[k]
def boxes(B, col, rough, mat='R_Plain'):
    """B: (n,3) origin + axes: list of (o, ex, ey, ez, x0,x1,y0,y1,z0,z1) -> quads without the back side"""
    o = np.array([b[0] for b in B]); E = np.array([b[1:4] for b in B]); d = np.array([b[4:] for b in B]); c = lambda i, j, k: o + E[:, 0] * d[:, i:i + 1] + E[:, 1] * d[:, j:j + 1] + E[:, 2] * d[:, k:k + 1]; v = {(i, j, k): c(i, 2 + j, 4 + k) for i in (0, 1) for j in (0, 1) for k in (0, 1)}
    Q = [((0,0,0),(1,0,0),(1,0,1),(0,0,1)), ((1,0,0),(1,1,0),(1,1,1),(1,0,1)), ((0,1,0),(0,0,0),(0,0,1),(0,1,1)), ((0,0,1),(1,0,1),(1,1,1),(0,1,1)), ((0,1,0),(1,1,0),(1,0,0),(0,0,0))]; N = [-E[:, 1], E[:, 0], -E[:, 0], E[:, 2], -E[:, 2]]
    P = np.concatenate([np.stack([v[a], v[b], v[c_], v[a], v[c_], v[e]], 1) for a, b, c_, e in Q]).reshape(-1, 3, 3); n = np.concatenate([np.repeat(q[:, None], 6, 1) for q in N]).reshape(-1, 3, 3); return P, n, np.tile([*np.sqrt(col), rough], (len(P), 1)), mat
def tint(c):
    r, g, b = c; return 'R_GlassBlue' if b > max(r, g) * 1.18 else 'R_GlassGreen' if g > max(r, b) * 1.10 else 'R_GlassMirror' if min(c) > .30 else 'H_Glass'
def build(ID):
    J = json.load(open(W + ID + '/game.json')); Z = np.load(W + ID + '/game.npz'); P, N, U, M, O = Z['P'].astype(float), Z['N'].astype(float), Z['U'].astype(float), Z['M'].astype(int), Z['O'].astype(int); mats = J['mats']; b0, b1 = np.array(J['body'][0]), np.array(J['body'][1]); cx = (J['left'] + J['right']) / 2 if J['left'] is not None else (b0[0] + b1[0]) / 2; sh = np.array([cx, 0., 0.]); P = P - sh; ag = AGE.get(J['age'], .26); rg = np.random.default_rng(zlib.crc32(ID.encode())); L = []; clear = []
    fr = next((m for m in mats if m['name'] == 'frame'), dict(col=[.66, .66, .62], rough=.4)); gl = next((m for m in mats if m['name'] == 'glass'), None); GM = tint(gl['col']) if gl else 'H_Glass'
    for i, m in enumerate(mats):
        s = M == i
        if not s.any(): continue
        nm, k = m['name'], m['kind']; c = np.sqrt(np.clip(m['col'], 0, 1)); p, n, u = P[s], N[s], U[s]
        if k == 'scan': SCAN[m['key']] = m; a = 0. if nm.startswith('in_') else .55 if nm in ('roof', 'coping', 'slab') else .25 if nm in ('steps', 'plinth', 'kerb', 'lm_apron') else ag; L.append((p, n, np.tile([*c, a], (len(p), 1)), 'R_' + m['key'], None))
        elif k == 'sign': L.append((p, n, np.tile([1. if m.get('glow') or nm.startswith(('sign', 'menu')) else 0., 0, 0, 1.], (len(p), 1)), sign(m['image']) + '_M', u))
        elif k == 'glass':
            if nm.startswith('glass_s') and p[..., 2].min() < 4.5: clear.append((p, n, np.tile([*c, 1.], (len(p), 1)), 'R_ShopGlass', None))
            else: ed_ = np.stack([np.linalg.norm(p[:, i] - p[:, (i + 1) % 3], axis=1) for i in range(3)], 1).round(3).argmax(1); r_ = np.arange(len(p)); md = np.round((p[r_, ed_] + p[r_, (ed_ + 1) % 3]) / 2, 3); v = rg.random(int(O[s].max()) + 1)[O[s]]; q = np.floor((md @ [1, .37, 0]) / 2.6).astype(int) * 31 + np.floor(md[:, 2] / 3.1).astype(int); v = np.modf(v + q * .61803)[0] % 1; L.append((p, n, np.c_[v, v, v, np.ones(len(p))], tint(m['col']) if nm != 'glass' else GM, None))
        else: L.append((p, n, np.tile([*c, 1. if k == 'lamp' else m['rough']], (len(p), 1)), {'lamp': 'R_Lamp', 'metal': 'R_Metal'}.get(k, 'R_Letter' if nm.startswith('let') else 'R_Plain'), None))
    if J['wins']:
        F, G, H = [], [], []
        for w in np.array(J['wins']):
            ex, ey, ez = (w[:3, i] for i in range(3)); lx, ly, lz = (np.linalg.norm(e) for e in (ex, ey, ez)); ex, ey, ez = ex / lx, ey / ly, ez / lz; o = w[:3, 3] - sh; w2, h = .75 * lx, lz; A = (o, ex, ey, ez); t, s_ = .042, .036
            for x0, x1, z0, z1 in ((-w2, w2, 0, t), (-w2, w2, h - t, h), (-w2, -w2 + t, t, h - t), (w2 - t, w2, t, h - t)): F.append((*A, x0, x1, -.04, .03, z0, z1))
            for x0, x1, y in ((-w2 + t, s_ / 2, -.022), (-s_ / 2, w2 - t, .006)):
                for a0, a1, z0, z1 in ((x0, x1, t, t + s_), (x0, x1, h - t - s_, h - t), (x0, x0 + s_, t + s_, h - t - s_), (x1 - s_, x1, t + s_, h - t - s_)): F.append((*A, a0, a1, y, y + .022, z0, z1))
                q = [o + ex * a + ey * (y + .010) + ez * z for a, z in ((x0 + s_, t + s_), (x1 - s_, t + s_), (x1 - s_, h - t - s_), (x0 + s_, h - t - s_))]; G.append((q, -ey, rg.random()))
            H.append((*A, -.012, .012, -.040, -.022, h * .42, h * .42 + .11))
        L.append((*boxes(F, fr['col'], fr['rough']), None)); L.append((*boxes(H, [.02] * 3, .5), None)); q = np.array([[g[0][i] for i in (0, 1, 2, 0, 2, 3)] for g in G]).reshape(-1, 3, 3); nn = np.repeat([g[1] for g in G], 6, 0).reshape(-1, 3, 3); v = np.repeat([g[2] for g in G], 2); L.append((q, nn, np.c_[v, v, v, np.ones(len(v))], GM, None))
    kits = []
    for n, m, dim in J['kits']:
        m = np.array(m); E = m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0); o = m[:3, 3] - sh; A = (o, *E.T); th = float(np.arctan2(E[1, 0], E[0, 0]))
        if n == 'window cooler': L.append((*boxes([(*A, -.31, .31, -.30, .13, 0, .43)], [.62, .60, .54], .6), None)); L.append((*boxes([(*A, -.27, .27, -.305, -.29, .04 + .055 * i, .065 + .055 * i) for i in range(7)], [.20, .20, .19], .6), None))
        elif n == 'solar': d = (o, E[:, 0], E[:, 1] * .87 + E[:, 2] * .5, E[:, 2] * .87 - E[:, 1] * .5); L.append((*boxes([(*d, -3 + 1.0 * i + .01, -2.01 + 1.0 * i, -1.2, 1.2, .95, .99) for i in range(6)], [.012, .018, .045], .12), None)); L.append((*boxes([(*A, x, x + .05, y, y + .05, 0, z) for x in (-2.8, 0, 2.75) for y, z in ((-.9, .45), (.9, 1.45))], [.5, .5, .5], .4, 'R_Metal'), None))
        elif n == 'pump': L.append((*boxes([(*A, -.42, .42, -.28, .28, 0, .14)], [.12] * 3, .7), None)); L.append((*boxes([(*A, -.38, .38, -.24, .24, .14, 1.55)], [.78, .78, .76], .35), None)); L.append((*boxes([(*A, -.40, .40, -.26, .26, 1.55, 1.92)], fr['col'] if 0 else [.55, .03, .03], .35), None)); L.append((*boxes([(*A, -.26, .26, -.25, -.235, .98, 1.38), (*A, -.33, -.22, -.33, -.24, .55, .95), (*A, .22, .33, -.33, -.24, .55, .95)], [.015] * 3, .3), None))
        elif n in ('ac unit', 'water tank', 'dish', 'power box', 'fridge'): y = {'ac unit': .21}.get(n, 0.); p = o + E[:, 1] * y; kits.append([n, *[round(float(x), 3) for x in p], round(th, 4)])
    # height of the top edge above every wall point (rain marks)
    a = np.concatenate([l[0] for l in L]); lo = a.reshape(-1, 3).min(0); hi = a.reshape(-1, 3).max(0); wl = np.concatenate([l[0] for l in L if l[3].startswith('R_') and not l[3].startswith(('R_S_', 'R_L', 'R_G', 'R_P', 'R_M'))] or [a]).reshape(-1, 3); g = ((wl[:, :2] - lo[:2]) // 1.).astype(int); T = np.zeros((g + 2).max(0)); np.maximum.at(T, (g[:, 0], g[:, 1]), wl[:, 2]); T = maximum_filter(T, 3)
    def prims(L):
        B = {}
        for p, n, c, m, u in L: B.setdefault(m, []).append((p, n, c, u))
        out = []; tri = 0
        for m, Q in B.items():
            p = np.concatenate([q[0] for q in Q]).reshape(-1, 3); n = np.concatenate([q[1] for q in Q]).reshape(-1, 3); c = np.repeat(np.concatenate([q[2] for q in Q]), 3, 0)
            if Q[0][3] is not None: u = np.concatenate([q[3] for q in Q]).reshape(-1, 2); uv = np.c_[u[:, 0], 1 - u[:, 1]]
            else:
                f = np.cross(p[1::3] - p[::3], p[2::3] - p[::3]); f = np.repeat(f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12), 3, 0); fl = abs(f[:, 2]) > .75; h = np.maximum(np.hypot(f[:, 0], f[:, 1]), 1e-9); al = (-f[:, 1] * p[:, 0] + f[:, 0] * p[:, 1]) / h; uv = np.where(fl[:, None], p[:, :2], np.c_[al, p[:, 2]])
            k = np.clip(((p[:, :2] - lo[:2]) // 1.).astype(int), 0, np.array(T.shape) - 1); top = np.maximum(T[k[:, 0], k[:, 1]] - p[:, 2], 0); V = np.c_[p, n, uv, p[:, 2], top, c].astype('f4'); K = np.round(V * [1e3] * 1).astype('i8') if 0 else np.round(V * np.array([2e3] * 3 + [200] * 3 + [2e3] * 2 + [200] * 2 + [255] * 4)).astype('i4'); _, i, r = np.unique(K.view([('', K.dtype)] * K.shape[1]).ravel(), return_index=True, return_inverse=True); V = V[i]; F = r.reshape(-1, 3); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; tri += len(F); out.append(dict(mat=m, P=V[:, :3], N=V[:, 3:6], UV=[V[:, 6:8], V[:, 8:10]], C=V[:, 10:14], F=F))
        return out, tri
    main, tri = prims(L); gls = prims(clear)[0] if clear else None
    # solid: what a walking man meets (up to 4.4 m), no signs, no tiny things
    S = np.concatenate([l[0] for l in L + clear if not l[3].startswith(('R_S_', 'R_L'))]); S = S[S[..., 2].min(1) < 4.4]; ar = np.linalg.norm(np.cross(S[:, 1] - S[:, 0], S[:, 2] - S[:, 0]), axis=1) / 2; S = S[ar > .012]; q = S.reshape(-1, 3); K, r = np.unique(np.round(q * 200).astype('i4'), axis=0, return_inverse=True); SF = r.reshape(-1, 3); SF = SF[(SF[:, 0] != SF[:, 1]) & (SF[:, 1] != SF[:, 2]) & (SF[:, 0] != SF[:, 2])]; sol = dict(mat='W_Metal', P=K / 200., F=SF, N=np.tile([0, 0, 1.], (len(K), 1)), UV=[np.zeros((len(K), 2))])
    INFO[ID] = dict(w=float(b1[0] - b0[0]), d=float(b1[1] - b0[1]), h=float(b1[2]), y0=float(b0[1]), y1=float(b1[1]), x0=float(b0[0] - cx), x1=float(b1[0] - cx), lo=[round(float(x), 2) for x in lo], hi=[round(float(x), 2) for x in hi], tri=tri, solid=len(SF), glass=bool(clear), kits=kits, recipe=J['recipe']); return main, gls, sol
PRE = 'real' if len(IDS) > 20 else 'realx'; G = None; n = 0; files = []; GG, GS = GLB(), GLB()
for ID in IDS:
    if G is None: G = GLB()
    m, g, s = build(ID); G.add('SM_R_' + ID, m); g and GG.add('SM_RG_' + ID, g); GS.add('SM_RC_' + ID, [s]); n += 1
    if G.o > 90e6 or ID == IDS[-1]: f = PRE + f'_{len(files):02d}'; G.save(OUT + f'glb/{f}.glb'); files.append(f); G = None
GG.save(OUT + f'glb/{PRE}_glass.glb'); GS.save(OUT + f'glb/{PRE}_solid.glb'); old = json.load(open(R_ + 'models.json')) if PRE == 'realx' else dict(models={}, files=[], scans={}); INFO = {**old['models'], **INFO}; json.dump(dict(models=INFO, files=sorted({*old['files'], *files}), scans={**old['scans'], **{k: dict(size=v['size'], pics=v['pics']) for k, v in SCAN.items()}}), open(R_ + 'models.json', 'w'))
json.dump(SIG, open(R_ + 'signs.json', 'w')); t = [v['tri'] for v in INFO.values()]; say('models', len(INFO), 'triangles', sum(t), 'most', max(t), 'solid', sum(v['solid'] for v in INFO.values()), 'signs', len(SIG), 'files', files, 'biggest', sorted(((v['tri'], k) for k, v in INFO.items()), reverse=True)[:4], 'ALLDONE')
