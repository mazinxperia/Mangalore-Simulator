"""Station 6: photo next to model, points for how well they agree. good = green, okay = yellow, bad = red"""
import time; from common import *; sys_path = __import__('sys').path; sys_path.append(VENV); import numpy as np, cv2; from sheet import sheet
def points(i):
    D = folder(i); P, X = load(D + '/plan.json'), load(D + '/text.json'); why = []; fit = min(1, max(0, (next((q[1] for q in P['photos'] if q[0] == P['photo']), 1) - .4) / 1.4)); s = 30 * fit; a, b = cv2.imread(f"{D}/{P['photo']}_photo.jpg"), cv2.imread(D + '/model_photo.jpg'); m = cv2.imread(f"{D}/{P['photo']}_mask.png", 0)
    if 'petrol' in i.lower(): return 70, ['standard petrol pump in the colours of the brand'], []
    a, b, m = (cv2.resize(q, (640, 480), interpolation=cv2.INTER_NEAREST if q is m else cv2.INTER_AREA) for q in (a, b, m)); ok = ((m & 1) > 0) & ((m & 28) == 0)
    if ok.mean() < .03: return 25, ['building hardly visible in the photo'], []
    def edges(q): g = cv2.cvtColor(cv2.GaussianBlur(q, (0, 0), 1.2), cv2.COLOR_BGR2GRAY).astype(np.float32); return [np.abs(cv2.Sobel(g, cv2.CV_32F, *k_)) for k_ in ((1, 0), (0, 1))]
    A, B, C = edges(a), edges(b), []      # do windows, ledges and signs sit at the same place? small tiles, upright and level lines apart
    for y in range(0, 480, 60):
        for x in range(0, 640, 64):
            z = ok[y:y + 60, x:x + 64]
            if z.mean() < .6: continue
            for u, v in zip(A, B):
                u, v = (cv2.GaussianBlur(q[y:y + 60, x:x + 64], (0, 0), 2.5)[z] for q in (u, v))
                if u.std() > 4: C.append(float(np.corrcoef(u, v)[0, 1]) if v.std() > 1 else 0.)
    e = float(np.mean(np.clip(C, 0, 1))) if C else 0.; L = [cv2.cvtColor(cv2.resize(cv2.blur(q, (24, 24)), (40, 30)), cv2.COLOR_BGR2LAB).astype(np.float32) for q in (a, b)]; z = cv2.resize(ok.astype(np.uint8), (40, 30), interpolation=cv2.INTER_NEAREST) > 0; d = L[0][z] - L[1][z]; d[:, 0] -= np.median(d[:, 0]); d = float(np.mean(np.linalg.norm(d * [.5, 1, 1], axis=1))); n = len(P['parts']); s = 25 * fit + 40 * min(1, e / .5) + 25 * max(0, 1 - d / 30) + 10 * min(1, n / 18)
    n < 8 and why.append('few parts found'); e < .2 and why.append('details do not sit where they are in the photo'); not P['full'] and why.append('photo shows only a part of the building'); fit < .4 and why.append('no straight photo'); d > 17 and why.append('colours differ')
    return round(s), why, [round(fit, 2), round(e, 2), round(d, 1)]
if __name__ == '__main__':
    for j in todo('check', ['build']):
        t = time.time(); live(cpu='check', cpu_id=j['id'])
        try:
            s, why, raw = points(j['id']); X = load(folder(j['id']) + '/text.json'); kn = sum(any('\u0c80' <= c <= '\u0cff' for l in q['lines'] for c in l['text']) for q in X['signs']); kn and why.append(f'{kn} Kannada signs to read again'); f = sheet(j['id']); live(picture=f); mark(j['id'], 'check', True, t, points=s, level='good' if s >= 65 else 'okay' if s >= 45 else 'bad', why=why, raw=raw)
        except Exception as e: mark(j['id'], 'check', False, t, error=str(e)[:200])
