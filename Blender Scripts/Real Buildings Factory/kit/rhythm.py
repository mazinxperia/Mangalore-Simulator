"""The rhythm of a front: floors repeat upwards, windows repeat sideways. The strongest repeat in the straightened photo gives the height of a floor and the width of a bay, also where single windows are too small to be traced."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from form import *
def repeat(G, M, lo, hi):
    """G = picture (rows are the direction that repeats), M = where it is valid; -> [(step in rows, strength)]"""
    h, w = G.shape; g = np.where(M, G, 0.); n = 2 * h; F = np.fft.rfft(g, n, axis=0); K = np.fft.rfft(M.astype(float), n, axis=0); F2 = np.fft.rfft(g * g, n, axis=0); A = np.fft.irfft(np.abs(F) ** 2, n, axis=0)[:h].sum(1); N1 = np.fft.irfft(np.conj(F2) * K, n, axis=0)[:h].sum(1); N2 = np.fft.irfft(np.conj(K) * F2, n, axis=0)[:h].sum(1); r = A / np.sqrt(np.maximum(1e-6, N1 * N2)); r = cv2.GaussianBlur(r.reshape(-1, 1).astype(np.float32), (1, 5), 0)[:, 0]; o = []
    for p in range(max(3, int(lo)), min(h - 3, int(hi))):
        if r[p] >= r[p - 1] and r[p] > r[p + 1]:
            dip = r[max(1, int(p * .35)):p].min(); o.append((p, float(r[p]), float(r[p] - dip)))
    return o, r
def find(S, P, x0=None, x1=None, f=0.):
    """-> dict(floor, bay, strength...) in metres of the plan, None where there is no clear repeat"""
    x0, x1, H = P['left'] if x0 is None else x0, P['right'] if x1 is None else x1, P['height']; st = max(H, x1 - x0) / 620; T = S.straight(x0, x1, 0, H, f, st); L = cv2.cvtColor(T, cv2.COLOR_BGR2LAB).astype(np.float32); M = (T.sum(-1) > 20); s = max(3., .05 * T.shape[0]); w = cv2.GaussianBlur(M.astype(np.float32), (0, 0), s); G = L[..., 0] - cv2.GaussianBlur(np.where(M, L[..., 0], 0).astype(np.float32), (0, 0), s) / np.maximum(.05, w); G = np.clip(G / 26, -1.6, 1.6); sky = np.array(P.get('sky_line') or [H]); out = {}
    for c in range(G.shape[1]):      # nothing above the roof line
        x = x0 + (c + .5) * st; t = sky[int(np.clip((x - P['left']) / P.get('step', .25), 0, len(sky) - 1))]; M[:max(0, int((H - t) / st) + 1), c] = False
    if M.mean() < .15: return out
    for name, A, B, lo, hi in (('floor', G, M, T.shape[0] / 34, T.shape[0] / 1.9), ('bay', G.T, M.T, T.shape[1] / 60, T.shape[1] / 2.6)):
        o, r = repeat(A.astype(float), B, lo, hi); o = [q for q in o if q[1] > .16 and q[2] > .16]
        if not o: continue
        top = max(q[1] for q in o); p = min((q for q in o if q[1] > .72 * top), key=lambda q: q[0]); q2 = [q for q in o if abs(q[0] - 2 * p[0]) < .12 * p[0]]; out[name] = p[0] * st; out[name + '_q'] = round(p[1], 2); out[name + '_2'] = round(q2[0][1], 2) if q2 else 0.
    return out
if __name__ == '__main__':
    for i in sys.argv[1:]:
        D = f'{WORK}/{i}'; P = load(D + '/plan.json'); im = cv2.imread(f"{D}/{P['photo']}_photo.jpg"); S = Photo(P, cv2.resize(im, tuple(P['size']))); r = find(S, P); W = [q['b'] for q in P['parts'] if q['k'] == 'window']; g = None
        if len(W) > 5:
            R = [x for x in rows(W, None) if x['n'] > 1]; d = [b['z0'] - a['z0'] for a, b in zip(R, R[1:])]; g = med(d) if d else None
        print(f"{i:5s} {P['name'][:26]:26s} H {P['height']:5.1f} | rhythm floor {r.get('floor', 0):5.2f} ({r.get('floor_q', 0)}/{r.get('floor_2', 0)}) bay {r.get('bay', 0):5.2f} ({r.get('bay_q', 0)}) | traced floor {g or 0:5.2f} | floors {P['height'] / r['floor'] if r.get('floor') else 0:4.1f} map h {(P.get('map') or {}).get('h')}")
