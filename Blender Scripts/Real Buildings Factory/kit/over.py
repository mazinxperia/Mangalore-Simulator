"""lays the clean plan over the straightened photo -> work/<id>/kit/over.jpg; also the 'average window': all windows of a wall laid on top of each other"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from form import *
def prep(i): D = f'{WORK}/{i}'; P = load(D + '/plan.json'); im = cv2.imread(f"{D}/{P['photo']}_photo.jpg"); return P, Photo(P, cv2.resize(im, tuple(P['size']))), load(D + '/kit/form.json')
def average(S, b, u, cw, ch, pad=(.9, 1.3), st=.03):
    """mean picture of one bay of block b (metres of the plan / u)"""
    L = []
    for r in b['rows']:
        for w in r['w']:
            c, z = (w[0] + w[1]) / 2, (r['z0'] + r['z1']) / 2; q = S.straight((c - cw) / u, (c + cw) / u, (z - ch) / u, (z + ch) / u, b['f'] / u, st / u); L.append(cv2.resize(q, (int(2 * cw / st), int(2 * ch / st))).astype(np.float32))
    return np.median(np.array(L), 0).astype(np.uint8) if L else None
if __name__ == '__main__':
    for i in sys.argv[1:]:
        P, S, N = prep(i); u = N['scale']; st = .05; x0, x1, z1 = P['left'] - 1, P['right'] + 1, max(b['z1'] for b in N['blocks']) / u + 1; T = S.straight(x0, x1, -1, z1, N['blocks'][0]['f'] / u, st); p = lambda x, z: (int((x / u - x0) / st), int((z1 - z / u) / st))
        for b in N['blocks']:
            c = (0, 255, 255) if b['lev'] == 0 else (255, 120, 0) if b['lev'] == 1 else (255, 0, 255); cv2.rectangle(T, p(b['x0'], b['z1']), p(b['x1'], 0), c, 3); [cv2.rectangle(T, p(w[0], r['z1']), p(w[1], r['z0']), (0, 0, 255), 2) for r in b['rows'] for w in r['w']] if b['lev'] == 0 else None
        k = 1500 / T.shape[1]; O = cv2.resize(T, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); b = max(N['blocks'], key=lambda b: (b['x1'] - b['x0']) * b['z1']); A = average(S, b, u, 2.2, 2.4)
        if A is not None: A = cv2.resize(A, None, fx=2.4, fy=2.4, interpolation=cv2.INTER_CUBIC); H = max(A.shape[0], O.shape[0]); W = np.zeros((H, O.shape[1] + A.shape[1] + 6, 3), np.uint8); W[:O.shape[0], :O.shape[1]] = O; W[:A.shape[0], O.shape[1] + 6:] = A; O = W
        cv2.imwrite(f'{WORK}/{i}/kit/over.jpg', O, [1, 90])
