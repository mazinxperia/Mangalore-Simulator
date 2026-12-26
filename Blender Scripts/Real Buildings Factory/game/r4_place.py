"""Puts every finished building model on its real spot: finds the house of our map, front to the road, old house and its extras out. -> inst/real_*.bin + group Real in index.json, inst/drop.json (what a132_squares.py leaves out), real/placed.json. args: <pylib>"""
import sys, json, csv, os, math; PRJ_ = 'C:/Users/YOUR-NAME/Documents/Mangalore simulator/Game Project/NorthernSkyCity/'; sys.path[:0] = [sys.argv[1], PRJ_ + 'Tools/Mangalore/build']
from mlib import *; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates; import collections
ROOT = 'C:/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/Mangalore Real Places/'; M = json.load(open(OUT + 'real/models.json'))['models']; JB = json.load(open(ROOT + 'Factory/jobs.json')); R = {r['ID']: r for r in csv.DictReader(open(ROOT + 'Real places.csv', encoding='utf-8-sig'))}; P = np.load(OUT + 'plan.npz', allow_pickle=True); px, py, yaw, pa, pb, pz, arch = (P[k] for k in ('x', 'y', 'yaw', 'a', 'b', 'z', 'arch')); HZ = np.load(OUT + 'houses.npz', allow_pickle=True)['h95']
J = json.load(open(OUT + 'inst/index.json')); HP = np.concatenate([np.fromfile(OUT + f"inst/{k['file']}.bin", 'f4').reshape(-1, 10 + k['cd'])[:, :2] for k in J['Houses']]) / 100 * [1, -1]; T = cKDTree(np.c_[px, py]); live = np.zeros(len(px), bool); live[T.query(HP)[1]] = True; LI = np.flatnonzero(live); TL = cKDTree(np.c_[px, py][LI])
q = np.load(OUT + 'road_samples.npz', allow_pickle=True); rx, ry, rh = q['x'], q['y'], q['hw']; TR = cKDTree(np.c_[rx, ry]); G = np.load(OUT + 'ground.npy', mmap_mode='r'); zat = lambda x, y: float(map_coordinates(G, [[(E - y) / ST], [(x + E) / ST]], order=1)[0]); rg = np.random.default_rng(5)
model = {}; import re; SHOPPY = re.compile('Restaurant|Petrol|Clothes|Medical shop|Supermarket|Jewell|Ice cream|Electronics|Hotel|showroom|Cafe|shop|Cinema|Mall|Bakery|Bank|Opticians|Market')
for j in JB:
    if j['id'] in M: [model.setdefault(p, j['id']) for p in j['places']]
[model.setdefault(p, p) for p in M if p in R]
def loc(c, th, x, y): dx, dy = x - c[0], y - c[1]; return dx * math.cos(th) + dy * math.sin(th), -dx * math.sin(th) + dy * math.cos(th)      # map -> building (front = -y)
PL = []; used = {}; log = collections.Counter(); ask = []
order = sorted((p for p in model if p in R and R[p]['Latitude'] and R[p]['Inside game map'] == 'Yes'), key=lambda p: (not R[p]['ID'] == model[p], R[p]['Location'] != 'exact', -M[model[p]]['w'] * M[model[p]]['d']))
for p in order:
    r, m = R[p], M[model[p]]; x, y = float(r['Game X (m east)']), float(r['Game Y (m north)']); w, d, h = m['w'], m['d'], m['h']; shop = m['recipe'] == 'shop' and w < 16; petrol = m['recipe'] == 'petrol'; hi = None; b = r['Building no. in map']
    if b and live[int(float(b))]: hi = int(float(b))
    elif not petrol:
        C = [LI[i] for i in TL.query_ball_point((x, y), 45 if r['Location'] != 'rough' else 70)]; best = 1e9
        for i in C:
            lx, ly = loc((px[i], py[i]), yaw[i], x, y); dist = math.hypot(max(abs(lx) - pa[i] / 2, 0), max(abs(ly) - pb[i] / 2, 0)); sc = dist + (0 if shop else 7 * abs(math.log(pa[i] * pb[i] / (w * d)))) + (200 if i in used and not shop else 0)
            if sc < best: best, hi = sc, i
    k = TR.query((x, y), k=1)[1] if hi is None else None
    if hi is not None: th, W, D, c, z, H = float(yaw[hi]), float(pa[hi]), float(pb[hi]), (float(px[hi]), float(py[hi])), float(pz[hi]), float(HZ[hi]) if HZ[hi] > 0 else 6.; cw = [float(v) for v in (r['Width (m)'], r['Depth (m)']) if v]; W, D = ((max(W, max(cw)), max(D, min(cw))) if W >= D else (max(W, min(cw)), max(D, max(cw)))) if len(cw) == 2 and not shop else (W, D)      # our map had made some big houses smaller
    else: th = math.atan2(rx[k] - x, -(ry[k] - y)); W, D, c, H = w, d, (x, y), 0.; z = zat(x, y)
    f = (math.sin(th), -math.cos(th)); a = (math.cos(th), math.sin(th)); sx = sy = sz = 1.; mode = 'house'
    if isinstance(used.get(hi), str) and hi is not None and (shop or w * d < 400): log['inside another real building'] += 1; ask.append((p, r['Name'], 'inside ' + R[used[hi]]['Name'])); continue
    if shop and hi is not None and (W * D > 1.7 * w * d or hi in used or H > h * 1.35):      # a shop in the ground floor of a bigger house: only its front stands out
        mode = 'front'; sx = min(1., (W - .3) / w); sy = min(1., (D - .4) / d); n = used.setdefault(hi, []); lx, ly = loc(c, th, x, y); half = max(0., W / 2 - w * sx / 2 - .1); s = min(max(lx, -half), half)
        for t in sorted(np.linspace(-half, half, 25), key=lambda t: abs(t - s)):
            if all(abs(t - a_) > (w * sx + b_) / 2 + .15 for a_, b_ in n): s = float(t); break
        else: log['no room in the house']; ask.append((p, r['Name'], 'no free front in its house')); log['no free front'] += 1; continue
        n.append((s, w * sx)); o = (c[0] + a[0] * s + f[0] * (D / 2 + .32), c[1] + a[1] * s + f[1] * (D / 2 + .32))
    else:
        if hi in used and hi is not None: ask.append((p, r['Name'], 'same house as ' + str(used[hi])[:40])); log['same house twice'] += 1; continue
        if hi is not None and not petrol:      # which side is the front: the size of the model has to fit and a road has to be there
            best = 9e9
            for t in (0, 1, -1, 2):
                tt = th + t * math.pi / 2; W_, D_ = (W, D) if t % 2 == 0 else (D, W); ff = (math.sin(tt), -math.cos(tt)); mx, my = c[0] + ff[0] * D_ / 2, c[1] + ff[1] * D_ / 2; dr, ir = TR.query((mx + ff[0] * 3, my + ff[1] * 3), k=1); sc = 1.3 * (abs(math.log(W_ / w)) + abs(math.log(D_ / d))) + .035 * max(0., dr - rh[ir] - 3) - .05 * min(rh[ir], 6.) + (0 if t == 0 else .22 if t != 2 else .5)
                if sc < best: best, tb = sc, t
            if tb: log['front on another side'] += 1; th += tb * math.pi / 2; W, D = (W, D) if tb % 2 == 0 else (D, W); f = (math.sin(th), -math.cos(th)); a = (math.cos(th), math.sin(th))
        if hi is not None: sx = float(np.clip(W / w, .72, 1.12)); sy = float(np.clip(D / d, .72, 1.15)); used[hi] = p
        o = (c[0] + f[0] * D / 2, c[1] + f[1] * D / 2) if hi is not None else (x + f[0] * d / 2, y + f[1] * d / 2)
        x0, x1 = m['lo'][0] * sx, m['hi'][0] * sx; y0, y1 = max(m['lo'][1], -3.) * sy, m['y1'] * sy
        o0 = o
        for t in range(28):      # off the road
            I = TR.query_ball_point((o[0] - f[0] * d / 2, o[1] - f[1] * d / 2), math.hypot(w, d) / 2 + 14); lx, ly = loc(o, th, rx[I], ry[I]); near = (lx > x0 - rh[I]) & (lx < x1 + rh[I]) & (ly > y0 - rh[I] - .4) & (ly < y1 + rh[I] * .5)
            if not near.any(): break
            v = ly[near].mean(); o = (o[0] - f[0] * .5, o[1] - f[1] * .5) if v < (y0 + y1) / 2 else (o[0] + f[0] * .5, o[1] + f[1] * .5)
        else: o = o0; log['still touches a road'] += 1; ask.append((p, r['Name'], 'touches a road in our map'))
        if t > 0 and hi is None: z = zat(o[0], o[1])
    PL.append(dict(id=p, model=model[p], name=r['Name'], q=r['Location'], x=round(o[0], 3), y=round(o[1], 3), z=round(z, 3), th=round(th, 5), sx=round(sx, 3), sy=round(sy, 3), mode=mode, house=None if hi is None else int(hi), petrol=petrol)); log[mode] += 1; log[r['Location']] += 1
# ---------------------------------------------------------------- what goes out: houses under the new ones, their extras, boards
gone = set(); zones = []
for e in PL:
    m = M[e['model']]; x0, x1 = m['x0'] * e['sx'], m['x1'] * e['sx']; y0, y1 = m['y0'] * e['sy'], m['y1'] * e['sy']; Z = dict(x=e['x'], y=e['y'], th=e['th'], x0=x0, x1=x1, y0=y0, y1=y1, mode=e['mode'])
    if e['mode'] == 'front': Z.update(y0=-1.7, y1=.5)
    else:
        if e['house'] is not None: i = e['house']; gone.add(i); zones.append(dict(x=float(px[i]), y=float(py[i]), th=float(yaw[i]), x0=-pa[i] / 2 - 1.7, x1=pa[i] / 2 + 1.7, y0=-pb[i] / 2 - 1.9, y1=pb[i] / 2 + 1.7, mode='old'))
        for i in LI[TL.query_ball_point((e['x'] + math.sin(-e['th']) * -0, e['y']), max(m['w'], m['d']) + 40)]:      # neighbours that lie mostly under it
            if i in gone or i in used and used[i] != e['id']: continue
            g = np.array([(u, v) for u in np.linspace(-.45, .45, 5) for v in np.linspace(-.45, .45, 5)]) * [pa[i], pb[i]]; gx = px[i] + g[:, 0] * math.cos(yaw[i]) - g[:, 1] * math.sin(yaw[i]); gy = py[i] + g[:, 0] * math.sin(yaw[i]) + g[:, 1] * math.cos(yaw[i]); lx, ly = loc((e['x'], e['y']), e['th'], gx, gy); s = ((lx > x0 + .3) & (lx < x1 - .3) & (ly > y0 + .3) & (ly < y1 - .3)).mean()
            if s > .22: gone.add(int(i)); zones.append(dict(x=float(px[i]), y=float(py[i]), th=float(yaw[i]), x0=-pa[i] / 2 - 1.7, x1=pa[i] / 2 + 1.7, y0=-pb[i] / 2 - 1.9, y1=pb[i] / 2 + 1.7, mode='old'))
    zones.append(Z)
    if SHOPPY.search(R[e['id']]['Type']) or e['petrol'] or e['mode'] == 'front':      # shops, malls, banks, restaurants: open to the street, no garden wall, gate or tree trunk in front
        c, n = math.cos(e['th']), math.sin(e['th']); I = TR.query_ball_point((e['x'] + n * 9, e['y'] - c * 9), 15 + (x1 - x0) / 2); lx, ly = loc((e['x'], e['y']), e['th'], rx[I], ry[I]); k = (abs(lx - (x0 + x1) / 2) < (x1 - x0) / 2 + 1) & (ly < 0); y = max(-16., (ly[k] + rh[I][k]).max()) if k.any() else -9.
        zones.append(dict(x=e['x'], y=e['y'], th=e['th'], x0=x0 - .6, x1=x1 + .6, y0=min(y - .2, -1.5), y1=.2, mode='open'))
zones = [{k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in z.items()} for z in zones]; pet = [(e['x'], e['y']) for e in PL if e['petrol']]; json.dump(dict(houses=[[round(float(px[i]), 2), round(float(py[i]), 2)] for i in sorted(gone)], zones=zones, petrol=pet), open(OUT + 'inst/drop.json', 'w'))
# ---------------------------------------------------------------- the copies
def row(e, x=0., y=0., z=0., t=0., s=None, cd=()):
    c, n = math.cos(e['th']), math.sin(e['th']); x, y = x * e['sx'], y * e['sy']; X, Y = e['x'] + x * c - y * n, e['y'] + x * n + y * c; q = -(e['th'] + t) / 2; s = s or (e['sx'], e['sy'], 1.); return [X * 100, -Y * 100, (e['z'] + z) * 100, 0, 0, math.sin(q), math.cos(q), *s, *cd]
B = collections.defaultdict(list); K = {}; DR = {k['file']: k for g in ('Dress', 'Details', 'Street') for k in J[g]}
def add(f, spec, rw): K[f] = spec; B[f].append(rw)
for e in PL:
    i = e['model']; m = M[i]; add('real_' + i, dict(mesh='Real/SM_R_' + i, cd=0, coll=0, shadow=1, df=1), row(e)); add('realc_' + i, dict(mesh='Real/SM_RC_' + i, cd=0, coll=1, hide=1, shadow=0, df=0, far=180), row(e)); m['glass'] and add('realg_' + i, dict(mesh='Real/SM_RG_' + i, cd=0, coll=0, shadow=0, df=0, far=175), row(e))
    if e['mode'] == 'front': continue      # tanks and ACs of a shop inside a bigger house stay away
    for n, x, y, z, t in m['kits']:
        f = {'ac unit': ('dr_AC_0', 'dr_AC_1')[int(rg.integers(2))], 'water tank': 'dr_Tank_4', 'dish': 'dr_Dish_0', 'power box': 'st2_utility_box_green', 'fridge': 'dt_Fridge_fridge_drinks'}[n]; k = DR.get(f)
        if not k: log['no part ' + f] += 1; continue
        a = np.fromfile(OUT + f"inst/{f}.bin", 'f4').reshape(-1, 10 + k['cd']) if 'rows' not in k else k['rows']; k['rows'] = a; s = .9 if n == 'dish' else 1.; add('realk_' + f, {**{u: v for u, v in k.items() if u not in ('rows', 'n', 'file')}, 'coll': 0}, row(e, x, y, z, t, (s, s, s), a[int(rg.integers(len(a))), 10:].tolist()))
L = []
for f in os.listdir(OUT + 'inst'):
    if f.startswith(('real_', 'realc_', 'realg_', 'realk_')): os.remove(OUT + 'inst/' + f)
for f, rw in B.items(): a = np.array(rw, 'f4'); a.tofile(OUT + f'inst/{f}.bin'); L.append(dict(K[f], file=f, n=len(a)))
[k.pop('rows', None) for k in DR.values()]; J['Real'] = L; t_ = json.dumps(J); open(OUT + 'inst/index.json', 'w').write(t_); json.dump(dict(placed=PL, ask=ask), open(OUT + 'real/placed.json', 'w'), indent=0); say('placed', len(PL), dict(log)); print('houses out', len(gone), 'zones', len(zones), 'kinds', len(L), 'to ask', len(ask), ask[:14], 'ALLDONE')
