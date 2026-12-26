"""Kit way 0: a plan from EVERY photo of a building, in the right size (rhythm of the floors), with its corners; the best photo wins.
python measure2.py [ids]     -> work/<id>/m0..m2/plan.json, work/<id>/kit/pick.json"""
import sys, os, warnings, math; warnings.filterwarnings('ignore'); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import common; from common import *; sys.path.append(VENV); import numpy as np, cv2, s4_measure as M, corner, rhythm; from form import Photo, rows, med; from concurrent.futures import ProcessPoolExecutor
LOOK0 = M.look; SHOPS = {'Restaurant', 'Clothes and shoes', 'Jewellery', 'Electronics and mobile', 'Supermarket', 'Ice cream and juice', 'Cafe', 'Medical shop', 'Bakery and sweets', 'Car and bike showroom', 'Other shop', 'Opticians'}
FLOOR = {'Hospital': 3.7, 'College': 3.7, 'School': 3.6, 'Building / apartment': 3.2, 'Hotel': 3.4, 'Mall': 4.4}
class Out: k = 0; true = None; kept = None
def look_one(j, k, F):
    if k != Out.k: return None
    f = M.folder; M.folder = common.folder
    try: v = Out.kept if Out.kept is not None else LOOK0(j, k, F)
    finally: M.folder = f
    Out.kept = v
    if v is None: return None
    v = dict(v, box=list(v['box']), sizes=[('forced', Out.true, 1000.)] if Out.true else v['sizes']); return v
def run(j, k, true=None):
    D = common.folder(j['id']) + f'/m{k}'; os.makedirs(D, exist_ok=True); Out.k, Out.true = k, true; M.look = look_one; M.folder = lambda i: D; return M.plan(j)
def photo(P, i, k): im = cv2.imread(f'{WORK}/{i}/{k}_photo.jpg'); return Photo(P, cv2.resize(im, tuple(P['size'])))
def floors(P, S, lo=None, hi=None):
    """height of a floor in metres of this plan: rhythm first, traced window rows as second voice -> (height, how sure 0..1, where from)"""
    r = rhythm.find(S, P, lo, hi); W = [q['b'] for q in P['parts'] if q['k'] == 'window' and (lo is None or q['b'][0] > lo - 1) and (hi is None or q['b'][1] < hi + 1)]; g = n = None
    if len(W) > 5:
        R = [x for x in rows(W, None) if x['n'] > 1]; d = [b['z0'] - a['z0'] for a, b in zip(R, R[1:])]
        if d: d = [x for x in d if x > .55 * med(d)]; g = med(d); n = len(d); h = med([w[3] - w[2] for w in W])
    p, q = r.get('floor'), r.get('floor_q', 0)
    if p and g:
        for m in (1, 2, 3):
            if abs(p - m * g) < .14 * p: return (p if m == 1 or h / g > .62 or q > .3 else g), min(1., q + .45), f'rhythm {p:.2f} rows {g:.2f}', r
        if abs(2 * p - g) < .14 * g and q > .3 and r.get('floor_2', 0) > .25: return g if h / p > .7 else p, .5, f'rhythm {p:.2f} rows {g:.2f} double', r
        return (p, q + .1, f'rhythm {p:.2f} not rows {g:.2f}', r) if q > .24 or n < 2 else (g, .3, f'rows {g:.2f} not rhythm {p:.2f}', r)
    if p: return p, q + .1, f'rhythm {p:.2f}', r
    if g and .25 < h / g < .75: return g, .25, f'rows {g:.2f}', r
    return None, 0., 'nothing', r
HINT = load(HERE + '/hints.json') or {}
def one(i):
    h_ = HINT.get(i, {}); nf = h_.get('n')
    j = next(q for q in jobs() if q['id'] == i); N = state(i, 'names'); R = []; brand = bool(j['chain']); shop = brand or j['type'] in SHOPS
    for k in ([h_['p']] if h_.get('p') is not None else range(len(N['photos']))):
        if not os.path.exists(f'{WORK}/{i}/{k}_depth.npz'): continue
        try:
            Out.kept = None; P = run(j, k); S = photo(P, i, k); a, b = (None, None) if brand else corner.find(S, P); lo, hi = a if a is not None else P['left'], b if b is not None else P['right']; f, sure, how, r = floors(P, S, lo, hi) if not brand else (None, 0, 'brand', {}); w0 = P['width']; HT = P['height']
            if nf and not brand:      # the number of floors seen by eye decides in doubt
                m = HT / f if f else 0
                if not f or not .74 < m / nf < 1.36: c_ = [x for x in ((f / 2, f / 3, f * 2, f * 1.5) if f else ()) if .8 < HT / x / nf < 1.25]; f = min(c_, key=lambda x: abs(HT / x - nf)) if c_ and sure > .3 else HT / (nf + .2); how += f' | {nf} floors by eye'; sure = max(.35, min(sure, .5))
                else: sure = max(sure, .4)
            if f and sure > .2:
                u = FLOOR.get(j['type'], 3.5) / f
                if abs(math.log(u)) > .06:
                    P = run(j, k, P['camera']['dist'] * Out.kept['wd'] * u); S = photo(P, i, k); s_ = P['camera']['dist'] / max(1e-6, P['camera']['dist']); a, b = corner.find(S, P); f2, sure2, how2, r2 = floors(P, S, a, b); how += f' -> x{u:.2f}'
                    if f2 and sure2 > .2 and abs(f2 / FLOOR.get(j['type'], 3.5) - 1) < .16: f, sure, r = f2, max(sure, sure2), r2
                    else: f = FLOOR.get(j['type'], 3.5)
            v = Out.kept; H = P['height']; P.update(corner=[a, b], floor=f, floor_sure=round(float(sure), 2), floor_how=how, bay=r.get('bay'), bay_q=r.get('bay_q', 0)); pxm = P['camera']['f'] / P['camera']['dist']; pitch, yaw = P['camera']['pitch'], P['camera']['yaw']; cut = v['cut']; big = v['m'].shape[1] * v['m'].shape[0] / 1.2e6; fw = ((b if b is not None else P['right']) - (a if a is not None else P['left'])) / max(1, P['right'] - P['left'])
            sc = v['score'] + (.9 * min(1, sure) if not shop else 0) - (1.6 if pitch < -.06 and not (sure > .5 and P['height'] > 45) else 0) - (.5 if big < .5 else 0) - .5 * max(0, .55 - fw) - (.4 if H * pxm < 260 else 0) - .15 * k + (.25 if state(i, 'measure') and (state(i, 'measure') or {}).get('photo') == k and not pitch < -.06 else 0); P['score2'] = round(float(sc), 2); dump(P, f'{WORK}/{i}/m{k}/plan.json'); R.append(dict(k=k, score=round(float(sc), 2), floor=how, sure=round(float(sure), 2), corner=[a and round(a, 1), b and round(b, 1)], w=P['width'], h=H, pitch=round(pitch, 2), yaw=round(yaw, 2), cut=[round(x, 2) for x in cut], file=os.path.basename(N['photos'][k])))
        except Exception as e:
            import traceback; R.append(dict(k=k, score=-9, error=repr(e)[:100] + ' @ ' + traceback.format_exc().strip().splitlines()[-2].strip()[:90]))
    good = [r for r in R if r['score'] > .95]
    for r in R:
        if r['score'] > -9 and r.get('pitch', 0) < -.06 and not good: r['score'] = round(r['score'] + 1.4, 2)      # only air photos: better than nothing
    ok = [r for r in R if r['score'] > -9]; os.makedirs(f'{WORK}/{i}/kit', exist_ok=True); dump(dict(best=max(ok, key=lambda r: r['score'])['k'] if ok else None, all=R), f'{WORK}/{i}/kit/pick.json'); return i, j['name'], R
if __name__ == '__main__':
    import time; t = time.time(); I = sys.argv[1:] or [j['id'] for j in jobs() if (state(j['id'], 'depth') or {}).get('ok') and 'petrol' not in j['id'].lower()]
    with ProcessPoolExecutor(12) as x:
        for i, n, R in x.map(one, I):
            b = load(f'{WORK}/{i}/kit/pick.json')['best']; print(i, n[:28], '| best', b, '|', ' || '.join(f"{r['k']}: {r['score']} {r.get('floor', r.get('error'))} c{r.get('corner')} {r.get('w')}x{r.get('h')} p{r.get('pitch')}" for r in R), flush=True)
    print(len(I), 'buildings in', round(time.time() - t), 's')
