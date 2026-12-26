"""The photo often shows only a part of a long building; the map knows the real length -> the same windows go on to both sides
python wings.py <ids>   (after refine.py, changes form.json)"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]; from common import *
NO = {'Church', 'Temple', 'Mosque', 'Bus stand', 'Market', 'Railway station', 'Mall'}
def make(i, j=None):
    j = j or next(q for q in jobs() if q['id'] == i); p = f'{WORK}/{i}/kit/form.json'; N = load(p); B = [b for b in N['blocks'] if not b.get('wing')]; h = N.get('hint') or {}
    if N.get('recipe', 'block') != 'block' or not B: return 0
    if any(b.get('wing') for b in N['blocks']): N['blocks'] = B; N['left'], N['right'] = N['own']
    L, R = N['left'], N['right']; W = R - L; m = max(B, key=lambda b: (b['x1'] - b['x0']) * b['z1']); w = min(j.get('w') or 0, 74.); N['own'] = [L, R]
    if h.get('one'): N['right'] = R = max(R, L + min(w, 60)); dump(N, p); return round(R - L - W)
    if h.get('nowing') or (h.get('n') or 0) > 14 or j['type'] in NO or w < 1.3 * W or len(m['rows']) < 1 or h.get('blank'): dump(N, p); return 0
    r0 = max(m['rows'], key=lambda r: len(r['w'])); a = sorted(q[1] - q[0] for q in r0['w']); ww = min(a[len(a) // 2], 3.2); g = sorted(q[0] - p_[0] for p_, q in zip(r0['w'], r0['w'][1:])); st = max(g[len(g) // 2], ww + .3) if g else max(3.1, ww * 1.8); st = min(st, ww + 3.2); extra = w - W; cL, cR = (N.get('ends') or [0, 0])[:2]; sd = ['L', 'R'] if extra > 15 and not cL and not cR else ['L'] if cR and not cL else ['R']
    for s in sd:
        wd = min(42., extra / len(sd)); x0, x1 = (L - wd, L) if s == 'L' else (R, R + wd); k = max(1, int((wd - .8) / st)); at = [(x0 + x1) / 2 + (q - (k - 1) / 2) * st for q in range(k)]; b = dict(x0=x0, x1=x1, z1=m['z1'] - .35, f=m['f'] - .6, lev=-1, wing=1, cap=None, gable=None, glass=[], fields=[], col=m['col'], bands=[list(q) for q in m['bands'] if q[1] < m['z1'] - .5], ledges=m.get('ledges'), rows=[dict(z0=r['z0'], z1=r['z1'], ribbon=bool(r.get('ribbon')) and ww > .85 * st, w=[[x - ww / 2, x + ww / 2] for x in at]) for r in m['rows'] if r['z1'] < m['z1'] - .6], ribs=None)
        if m.get('ribs'): q = m['ribs']; b['ribs'] = dict(q, x=[x + st / 2 for x in at[:-1]], z1=min(q['z1'], b['z1']))
        N['blocks'].append(b)
    N['left'], N['right'] = min(b['x0'] for b in N['blocks']), max(b['x1'] for b in N['blocks']); dump(N, p); return round(N['right'] - N['left'] - W)
if __name__ == '__main__':
    J = {j['id']: j for j in jobs()}
    for i in sys.argv[1:]: print(i, J[i]['name'], 'longer by', make(i, J[i]), 'm')
