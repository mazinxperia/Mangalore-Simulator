"""Station 1, Qwen: which parts does THIS building have? SAM 3 then looks for exactly these words"""
import time; from qwen import *
T = todo('names'); TAG = dict(front=0, side=1, road=1, gate=2, sign=2, air=3, night=4)
def rank(f):
    """front views first, big pictures first (asked for this, the small model is no help: it takes front views for air views)"""
    w = max(Image.open(f).size); return TAG.get(re.sub(r'^\d+_|\.jpg$', '', os.path.basename(f)).split('_')[0], 1.5) * 10 + (9 if w < 800 else 5 if w < 1100 else 2 if w < 1400 else 0)
if T:
    with Qwen() as q:
        for j in T:
            if not go_on(): break
            t = time.time(); live(gpu='names', gpu_id=j['id'])
            try:
                R = sorted((rank(f), f) for f in j['photos']); G = R[:3]
                p = []
                for a in G[:1 if j['chain'] else 2]: p += q.ask([Image.open(a[1])], 'Look at the main building only. List every different kind of building part you can see on its outside, each as a short visual name of 1 to 3 words that a person could point at (shape and material, for example "wooden shutter"). Do not forget repeated small things like slats, grilles, railings, steps, planters, awnings. No people, cars, trees.', OB(parts=A(S(34), 16)), 260, 1000)['parts']
                W = []
                for w in p: w = re.sub(r'\s+', ' ', w.strip().lower()); k = kind(w); k and w not in [a for a, _ in W] and W.append((w, k))
                mark(j['id'], 'names', True, t, photos=[a[1] for a in G], rank=[[os.path.basename(a[1]), a[0]] for a in R], words=W, said=p); live(picture=G[0][1])
            except Exception as e: mark(j['id'], 'names', False, t, error=str(e)[:200])
