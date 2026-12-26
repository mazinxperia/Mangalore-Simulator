"""Station 2, SAM 3: words -> outlines of parts, also in four enlarged pieces; plus masks (building, sky, plants, people, vehicles)"""
import time; from common import *; T = todo('trace', ['names'])
if T:
    from sam import *
    for j in T:
        if not go_on(): break
        t = time.time(); D = folder(j['id']); N = state(j['id'], 'names'); W = BASE_W + [(w, k) for w, k in N['words'] if w not in [a for a, _ in BASE_W]][:11]; n = 0; live(gpu='trace', gpu_id=j['id'])
        try:
            for k, f in enumerate(N['photos']):
                im = Image.open(f).convert('RGB'); im.thumbnail((1600, 1600)); X, Y = im.size
                with torch.no_grad():
                    R = look(im, MASKS + [w for w, _ in W]); M = {}; C = [(x, y, z, s, w, kd, 0) for (w, kd), L in zip(W, R[len(MASKS):]) for x, y, z, s in L]
                    if k < 2:
                        SW = [q for q in W if q[1] in SMALL]
                        for a in (0, 1):
                            for b in (0, 1):
                                x0, y0, w_, h_ = int(a * X * .45), int(b * Y * .45), int(X * .55), int(Y * .55)
                                for (w, kd), L in zip(SW, look(im.crop((x0, y0, x0 + w_, y0 + h_)), [w for w, _ in SW], .5)):
                                    for x, y, z, s in L:
                                        cut = a == 1 and x < 3 or a == 0 and x + z.shape[1] > w_ - 3 or b == 1 and y < 3 or b == 0 and y + z.shape[0] > h_ - 3; cut or C.append((x + x0, y + y0, z, s, w, kd, 1))
                for w, L in zip(MASKS, R):
                    full = np.zeros((Y, X), np.uint8)
                    if w == 'building' and L: L = [max(L, key=lambda q: q[2].sum() * (1.2 - abs((q[0] + q[2].shape[1] / 2) / X - .5)) * q[3])]      # the main building: big, near the middle
                    for x, y, z, s in L: full[y:y + z.shape[0], x:x + z.shape[1]] |= z
                    M[w] = full
                C = [q for q in C if q[2].sum() > 60]; C.sort(key=lambda q: -(q[3] + .05 * q[6])); K = []
                for q in C:      # doubles out: same kind, same place
                    g = SAME.get(q[5], q[5]); a = q[2].sum(); bad = False
                    for o in K:
                        if SAME.get(o[5], o[5]) != g: continue
                        i = inter(q, o)
                        if i and (i / (a + o[2].sum() - i) > .5 or i / min(a, o[2].sum()) > .75): bad = True; break
                    bad or K.append(q)
                V = np.array(im)[:, :, ::-1].copy(); L = []
                for x, y, z, s, w, kd, tile in K:
                    cs, _ = cv2.findContours(z, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); cl = COL.get(kd, (200, 200, 200)); r = V[y:y + z.shape[0], x:x + z.shape[1]]; r[z > 0] = (r[z > 0] * .62 + np.array(cl) * .38).astype(np.uint8); am = max(cv2.contourArea(c) for c in cs)
                    for c in cs:      # a pillar in front may cut a part into pieces: all bigger pieces count
                        if cv2.contourArea(c) < max(50, .15 * am): continue
                        e = cv2.approxPolyDP(c, .005 * cv2.arcLength(c, True), True)[:, 0] + [x, y]; cv2.polylines(V, [e], True, cl, 2, cv2.LINE_AA); L.append(dict(what=kd, word=w, score=round(s, 2), outline=e.tolist()))
                lab = np.zeros((Y, X), np.uint8)
                for b, w in enumerate(MASKS): lab |= M[w] << b
                cv2.imwrite(f'{D}/{k}_mask.png', lab); im.save(f'{D}/{k}_photo.jpg', quality=92); cv2.imwrite(f'{D}/{k}_trace.jpg', V, [1, 85]); dump(dict(photo=f, size=im.size, parts=L), f'{D}/{k}_parts.json'); n += len(L); live(picture=f'{D}/{k}_trace.jpg')
            mark(j['id'], 'trace', True, t, parts=n, photos=len(N['photos']))
        except Exception as e: import traceback; mark(j['id'], 'trace', False, t, error=str(e)[:200], trace=traceback.format_exc()[-500:])
