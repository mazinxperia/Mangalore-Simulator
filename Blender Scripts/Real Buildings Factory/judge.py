"""How much does the model look like the photo? SAM 3 traces both with the same words"""
from sam import *
GR = {'window': 'w', 'arched window': 'w', 'glass facade': 'w', 'door': 'w', 'archway': 'w', 'shutter': 'w', 'pillar': 'p', 'bar': 'p', 'shop sign': 's', 'billboard': 's', 'logo': 's', 'balcony': 'r', 'railing': 'r', 'canopy': 'c', 'staircase': 't', 'statue': 'f', 'cross': 'f'}
def bb(L): return [min(p[0] for p in L), min(p[1] for p in L), max(p[0] for p in L), max(p[1] for p in L)]
def iou(a, b): n = max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1])); return n / max(1e-6, (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - n)
def judge(i, pict='model_photo.jpg'):
    """-> points, what to say, what to repair"""
    D = folder(i); P = load(D + '/plan.json'); k = P['photo']; a = cv2.imread(f'{D}/{k}_photo.jpg'); h, w = a.shape[:2]; b = cv2.resize(cv2.imread(f'{D}/{pict}'), (w, h), interpolation=cv2.INTER_AREA); m = cv2.imread(f'{D}/{k}_mask.png', 0); B = cv2.dilate((m & 1), np.ones((int(w * .02) | 1,) * 2, np.uint8)) > 0; hid = (m & 28) > 0; ar = h * w
    if state(i, 'names')['words'] is not None and i.startswith('C_'): X_ = [p for q in P['parts'] if q['n'] >= 0 for p in load(f'{D}/{k}_parts.json')['parts'][q['n']]['outline']]; x0, y0, x1, y1 = bb(X_) if X_ else (0, 0, w, h); B = np.zeros((h, w), bool); B[max(0, y0 - 9):y1 + 9, max(0, x0 - 9):x1 + 9] = True
    ok = lambda q: (q[2] - q[0]) * (q[3] - q[1]) > .0004 * ar and B[int(min(h - 1, (q[1] + q[3]) / 2)), int(min(w - 1, (q[0] + q[2]) / 2))] and hid[int(q[1]):int(q[3]) + 1, int(q[0]):int(q[2]) + 1].mean() < .5
    A = [(GR[p['what']], bb(p['outline'])) for p in load(f'{D}/{k}_parts.json')['parts'] if p['what'] in GR]; A = [q for q in A if ok(q[1])]; W = BASE_W + [(x, y) for x, y in state(i, 'names')['words'] if x not in [q for q, _ in BASE_W]][:11]; C = []
    with torch.no_grad(): R = look(Image.fromarray(b[:, :, ::-1]), [x for x, _ in W])
    for (x, kd), L in zip(W, R):
        for u, v, z, s in L:
            q = [u, v, u + z.shape[1], v + z.shape[0]]
            if kd in GR and ok(q): C.append((GR[kd], q))
    def once(L):
        K = []
        for g, q in sorted(L, key=lambda e: -(e[1][2] - e[1][0]) * (e[1][3] - e[1][1])): all(g != o or iou(q, r) < .6 for o, r in K) and K.append((g, q))
        return K
    A, C = once(A), once(C); wt = lambda q: ((q[2] - q[0]) * (q[3] - q[1])) ** .5; E = sorted(((iou(p, q), x, y) for x, (g, p) in enumerate(A) for y, (o, q) in enumerate(C) if g == o), reverse=True); ua, uc = {}, {}
    for s, x, y in E:
        if s > .3 and x not in ua and y not in uc: ua[x] = s; uc[y] = s
    rec = sum(wt(A[x][1]) for x in ua) / max(1e-6, sum(wt(q) for _, q in A)); pre = sum(wt(C[y][1]) for y in uc) / max(1e-6, sum(wt(q) for _, q in C)); F = 2 * rec * pre / max(1e-6, rec + pre); z = (m & 1 > 0) & ~hid; z = z & B; La, Lb = (cv2.cvtColor(cv2.resize(cv2.blur(q, (24, 24)), (48, 36), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2LAB).astype(np.float32) for q in (a, b)); zz = cv2.resize(z.astype(np.uint8), (48, 36), interpolation=cv2.INTER_NEAREST) > 0; d = La[zz] - Lb[zz]; d[:, 0] -= np.median(d[:, 0]) if len(d) else 0; dE = float(np.mean(np.linalg.norm(d * [.45, 1, 1], axis=1))) if len(d) else 30.
    pts = round(100 * (.65 * min(1, F / .75) + .35 * max(0, 1 - dE / 32))); fix = {}; w_ = z.copy()      # wall colour: what is neither part in the photo nor in the model
    for _, q in A + C: w_[int(q[1]):int(q[3]) + 1, int(q[0]):int(q[2]) + 1] = False
    if w_.mean() > .01:
        lin_ = lambda q: float(np.median(((q[w_] / 255.) ** 2.2) @ [.0722, .7152, .2126])); sky = lambda q: float(np.percentile(((q[z] / 255.) ** 2.2) @ [.0722, .7152, .2126], 92)); g = (lin_(a) / max(1e-4, sky(a))) / max(1e-4, lin_(b) / max(1e-4, sky(b))); old = (load(D + '/fix.json', {}) or {}).get('gain', {}).get('wall', 1.); (g < .86 or g > 1.16) and fix.update(gain=dict(wall=round(float(np.clip(old * g ** .8, .35, 1.7)), 2)))
    cam = P['camera']; lost = [n for n, q in enumerate(P['parts']) if q.get('added')]      # guessed parts that the photo clearly does not show
    if lost:
        c, s = np.cos, np.sin; y, p, r = cam['yaw'], cam['pitch'], cam['roll']; f3 = np.array([s(y) * c(p), s(p), c(y) * c(p)]); r0 = np.array([c(y), 0, -s(y)]); u0 = np.cross(f3, r0); Rm = np.stack([c(r) * r0 + s(r) * u0, -s(r) * r0 + c(r) * u0, f3]); out = []
        for n in lost:
            q = P['parts'][n]; dd = cam['dist'] - P['levels'][q['lay']]; X = np.array([[x - cam['x'], z_ - cam['y'], dd] for x in q['b'][:2] for z_ in q['b'][2:]]) @ Rm.T; u, v = cam['cx'] + cam['f'] * X[:, 0] / X[:, 2], cam['cy'] - cam['f'] * X[:, 1] / X[:, 2]; e = [max(0, u.min()), max(0, v.min()), min(w - 1, u.max()), min(h - 1, v.max())]
            if e[2] - e[0] > 6 and e[3] - e[1] > 6 and hid[int(e[1]):int(e[3]), int(e[0]):int(e[2])].mean() < .15 and (m & 1)[int(e[1]):int(e[3]), int(e[0]):int(e[2])].mean() > .9 and not any(g == GR.get(q['k']) and iou(e, o) > .12 for g, o in A): out.append(n)
        if out: fix['drop'] = out
    why = []; rec < .45 and why.append('parts of the photo are missing'); pre < .45 and why.append('some parts are not in the photo'); dE > 17 and why.append('colours differ'); not P['full'] and why.append('photo shows only a part'); return pts, why, fix, [round(rec, 2), round(pre, 2), round(dE, 1)]
