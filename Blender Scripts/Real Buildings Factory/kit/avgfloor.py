"""All floors of a front laid on top of each other: one clean average floor. Its dark fields are the windows, also where a single one is too small or too blurred to be traced."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from form import *
def strip(S, x0, x1, z0, z1, f, fl, hide=(), st=None):
    """-> average picture of one floor (rows from top to bottom of a floor that starts at z0), number of floors used"""
    st = st or max(.03, (x1 - x0) / 900); n = int((z1 - z0) / fl + .25); h = max(12, int(round(fl / st))); w = max(8, int((x1 - x0) / st)); L = []
    for k in range(n):
        a = z0 + k * fl; I = S.straight(x0, x1, a, a + fl, f, st); I = cv2.resize(I, (w, h)).astype(np.float32); I[I.sum(-1) < 12] = np.nan
        for q in hide:
            if min(q[3], a + fl) > max(q[2], a) and min(q[1], x1) > max(q[0], x0): I[int(np.clip((a + fl - q[3]) / st, 0, h)):int(np.clip((a + fl - q[2]) / st, 0, h)), int(np.clip((q[0] - x0) / st, 0, w)):int(np.clip((q[1] - x0) / st, 0, w))] = np.nan
        if np.isnan(I).mean() < .75: L.append(I)
    if len(L) < 2: return None, 0, st
    return np.nanmedian(np.array(L), 0), len(L), st
def windows(A, st, fl):
    """dark or glassy fields of the average floor -> [(x0, x1, z0, z1)] measured from the left end and the foot of the floor, and how clear the picture is"""
    A = np.nan_to_num(A, nan=float(np.nanmedian(A))); G = cv2.cvtColor((A / 255).astype(np.float32), cv2.COLOR_BGR2LAB); h, w = G.shape[:2]; k = max(3, int(9 / st) | 1); bg = cv2.GaussianBlur(cv2.dilate(cv2.medianBlur(G[..., 0].astype(np.float32), 5), np.ones((1, max(3, int(2.2 / st)))) ), (0, 0), max(1, 1.2 / st)); d = bg - cv2.GaussianBlur(G[..., 0], (0, 0), max(.8, .05 / st)); s = float(np.percentile(d, 97)); t = max(7., .45 * s); m = (d > t).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((max(1, int(.18 / st)), max(1, int(.12 / st))), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((max(1, int(.32 / st)), max(1, int(.28 / st))), np.uint8)); n, l, q, _ = cv2.connectedComponentsWithStats(m); W = []
    for i in range(1, n):
        x, y, ww, hh, a = q[i]; b = (x * st, (x + ww) * st, fl - (y + hh) * st, fl - y * st)
        if b[1] - b[0] > .4 and .45 < b[3] - b[2] < .92 * fl and a > .5 * ww * hh: W.append(b)
    return sorted(W), s, m
def phase(S, P, x0, x1, H, fl, W=()):
    """where a floor begins: the lightest, calmest level is the slab between two window rows"""
    st = fl / 40; I = S.straight(x0, x1, 0, H, 0, st); L = cv2.cvtColor(I, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32); ok = I.sum(-1) > 12; L[~ok] = np.nan; n = 40; z = (np.arange(L.shape[0])[::-1] + .5) * st; b = ((z / fl % 1) * n).astype(int) % n
    with np.errstate(all='ignore'): r = np.nanmedian(L, 1)
    p = np.array([np.nanmedian(r[b == k]) if (b == k).any() else np.nan for k in range(n)]); p = np.nan_to_num(p, nan=np.nanmedian(p)); sm = np.convolve(np.r_[p, p, p], np.ones(9) / 9, 'same')[n:2 * n]; lo = int(np.argmin(sm)); return ((lo / n + .5) % 1) * fl      # middle of the dark = middle of the window; a floor starts half a floor lower
if __name__ == '__main__':
    R = []
    for i in sys.argv[2:]:
        k = load(f'{WORK}/{i}/kit/pick.json')['best']; P = load(f'{WORK}/{i}/m{k}/plan.json'); im = cv2.imread(f'{WORK}/{i}/{k}_photo.jpg'); S = Photo(P, cv2.resize(im, tuple(P['size']))); a, b = P['corner']; x0, x1 = a if a is not None else P['left'], b if b is not None else P['right']; fl = P['floor']
        if not fl: print(i, 'no floor'); continue
        z0 = phase(S, P, x0, x1, P['height'], fl); hide = [q['b'] for q in P['parts'] if q['k'] in ('shop sign', 'billboard', 'canopy')]; A, n, st = strip(S, x0, x1, z0, P['height'], 0, fl, hide)
        if A is None: print(i, 'no strip'); continue
        W, s, m = windows(A, st, fl); V = np.nan_to_num(A, nan=0).astype(np.uint8).copy(); [cv2.rectangle(V, (int(q[0] / st), int((fl - q[3]) / st)), (int(q[1] / st), int((fl - q[2]) / st)), (0, 0, 255), 2) for q in W]; V = cv2.resize(V, (960, min(130, max(40, int(V.shape[0] * 960 / V.shape[1]))))); cv2.putText(V, f'{i} {P["name"][:24]} n{n} s{s:.0f}', (4, 14), 0, .45, (0, 255, 255), 1); R.append(V); print(i, P['name'][:22], f'floor {fl:.2f} floors {n} wide {x1 - x0:.1f} windows {len(W)} size', round(med([q[1] - q[0] for q in W]), 2) if W else 0, round(med([q[3] - q[2] for q in W]), 2) if W else 0, 'clear', round(s))
    H = [0, 0]; T = np.zeros((2400, 1930, 3), np.uint8)
    for V in R: c = int(H[1] < H[0]); T[H[c]:H[c] + V.shape[0], c * 966:c * 966 + 960] = V; H[c] += V.shape[0] + 5
    cv2.imwrite(sys.argv[1], T[:max(H)])
