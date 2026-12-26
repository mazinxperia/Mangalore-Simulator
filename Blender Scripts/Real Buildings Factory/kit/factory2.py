"""Building factory v2: builds every real place, two at a time, without help. Everything it does is written to kit/live.json and work/<id>/kit/state.json, the window reads that.
python factory2.py [all | test | <ids>] [again]        kit/control.json: {"do": "run" | "pause" | "stop"}
steps of a building: 1 plan   2 quick picture and colour check (only where the photo was measured)   3 final model and pictures   4 check"""
import sys, os, time, subprocess, threading, traceback; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT]; sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
from common import *; from concurrent.futures import ThreadPoolExecutor
BL = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'; NW = 0x08000000 | 0x4000; PY = sys.executable; CT, LV = HERE + '/control.json', HERE + '/live.json'; LOCK = threading.Lock(); V = 2
MALL = {'C_Barbeque_Nation', 'C_Burger_King', 'C_Croma', 'C_Lenskart', 'C_Lifestyle', 'C_Max_Fashion', 'C_McDonald_s', 'C_Pantaloons', 'C_Reliance_Digital', 'C_SPAR_Hypermarket', 'C_Starbucks', 'C_Westside'}      # these brands only exist inside malls, there is no building
HAND = {'P050'}; SAME = {'P066': 'P065'}
TEST = 'C_KFC P042 C_Shell_petrol_pump P230 P103 P211 C_Fabindia P094 P019 P044 P109 P135 C_Girias P163 P166 C_MRPL_HiQ_petrol_pump P232 P086 P104 P051 P157 C_DMart P087 P154 P113 P234 P190 P181'.split()
def way(i):
    from eye import EYE; import synth
    return 'shop' if i in (load(HERE + '/shops.json') or {}) else 'eye' if i in EYE else 'type' if i in synth.SIZE or i in synth.SPEC else 'photo'
def sub(a, t=300):
    r = subprocess.run(a, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=t, creationflags=NW)
    if r.returncode: raise RuntimeError(next((l.strip() for l in reversed((r.stdout + r.stderr).splitlines()) if 'Error' in l and 'script failed' not in l), (r.stderr or r.stdout)[-200:]))
    return r.stdout
def py(f, *a): return sub([PY, f'{HERE}/{f}.py', *a])
def blender(i, *a): o = sub([BL, '-b', '--python-exit-code', '3', '--python', HERE + '/build.py', '--', i, *a, 'gpu'], 400); open(f'{WORK}/{i}/kit/build.log', 'w', encoding='utf-8').write(o[-9000:])
LIVE = dict(now={}, start=time.time(), text='', picture=None)
def live(i=None, step=None, **k):
    with LOCK:
        if i: LIVE['now'][i] = dict(step=step, t=time.time()) if step else LIVE['now'].pop(i, None) and None
        LIVE['now'] = {a: b for a, b in LIVE['now'].items() if b}; LIVE.update(k, beat=time.time()); dump(LIVE, LV)
def go_on():
    while True:
        d = (load(CT, {}) or {}).get('do', 'run')
        if d != 'pause': return d != 'stop'
        live(text='paused'); time.sleep(2)
def sheet(i):
    """real photo | our model | from the road"""
    from PIL import Image
    D = f'{WORK}/{i}'; F = load(D + '/kit/form.json') or {}; J = JB[i]; P = [f"{D}/{F.get('photo') or 0}_photo.jpg", f'{D}/kit/model_photo.jpg', f'{D}/kit/model_eye.jpg']; P[0] = P[0] if os.path.exists(P[0]) else J['photos'][0]; h = 420; L = [Image.open(p).convert('RGB') for p in P if os.path.exists(p)]; L = [m.resize((int(m.width * h / m.height), h)) for m in L]; L = [m.crop(((m.width - 700) // 2, 0, (m.width - 700) // 2 + 700, h)) if m.width > 700 else m for m in L]; C = Image.new('RGB', (sum(m.width for m in L) + 8 * (len(L) - 1), h), (14, 15, 18)); x = 0
    for m in L: C.paste(m, (x, 0)); x += m.width + 8
    C.save(D + '/kit/compare.jpg', quality=88)
def check(i):
    """simple test without an AI: is there a picture, does the house stand in it, is it neither empty nor huge"""
    import numpy as np; from PIL import Image; D = f'{WORK}/{i}/kit'; B = load(D + '/built.json') or {}; W = []; S_ = []
    for n in ('model_photo', 'model_eye'):
        p = f'{D}/{n}.jpg'
        if not os.path.exists(p): W.append('no picture'); continue
        a = np.asarray(Image.open(p).convert('RGB').resize((160, 100)), float); g = a.mean(-1); S_.append(float(g.std())); g.std() < 14 and W.append('picture nearly empty'); g.mean() < 25 and W.append('picture black')
    f = B.get('faces', 0); B.get('own', f) < 250 and W.append('very few faces'); (B.get('own', 0) > 500000 or f > 3000000) and W.append('too heavy for the game'); os.path.exists(D + '/model.blend') and os.path.getsize(D + '/model.blend') > 60000 or W.append('no model file'); return W, f
def one(i, again):
    D = f'{WORK}/{i}/kit'; os.makedirs(D, exist_ok=True); st = load(D + '/state.json') or {}
    if st.get('ok') and st.get('v') == V and not again: return
    if not go_on(): return
    t0 = time.time(); w = way(i); T = {}; k = 'plan'
    try:
        live(i, 'plan'); t = time.time()
        if w == 'photo': py('form', i); py('refine', i); py('wings', i)
        else: py('synth', i)
        T['plan'] = round(time.time() - t, 1); k = 'colour'
        if w == 'photo':
            live(i, 'colour'); t = time.time()
            for _ in range(0 if (load(HERE + '/hints.json') or {}).get(i, {}).get('corr') else 2): blender(i, 'quick'); py('colour', i)      # open corridors confuse the comparison
            T['colour'] = round(time.time() - t, 1)
        k = 'build'; live(i, 'build'); t = time.time(); blender(i); T['build'] = round(time.time() - t, 1); k = 'check'; live(i, 'check'); sheet(i); W, f = check(i)
        dump(dict(ok=True, v=V, way=w, warn=W, faces=f, times=T, secs=round(time.time() - t0, 1), at=time.time()), D + '/state.json'); print(time.strftime('%H:%M:%S'), i, JB[i]['name'], w, round(time.time() - t0), 's', f, 'faces', W or '', flush=True); live(i, None, picture=D + '/compare.jpg')
    except Exception as e:
        dump(dict(ok=False, v=V, way=w, step=k, error=str(e)[-300:], secs=round(time.time() - t0, 1), at=time.time()), D + '/state.json'); print(time.strftime('%H:%M:%S'), i, JB[i]['name'], 'FAILED at', k, str(e)[-300:], flush=True); live(i, None)
def todo(a): return [i for i in JB if i not in MALL | HAND | set(SAME)] if a in ([], ['all']) else [i for i in TEST if i in JB] if a == ['test'] else [i for i in a if i in JB]
JB = {j['id']: j for j in jobs()}
if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if a != 'again']; again = 'again' in sys.argv; L = todo(A); dump(dict(do='run'), CT); LIVE.update(ids=L, total=len(L), pid=os.getpid(), end=None); live(text='running'); stop = threading.Event()
    def beat():
        while not stop.wait(4): live()
    threading.Thread(target=beat, daemon=True).start()
    with ThreadPoolExecutor(2) as P: list(P.map(lambda i: one(i, again), L))
    bad = [i for i in L if not (load(f'{WORK}/{i}/kit/state.json') or {}).get('ok')]
    if bad and go_on(): print('second try for', bad); live(text='second try for the failed ones'); [one(i, False) for i in bad]
    stop.set(); live(end=time.time(), text='stopped' if (load(CT) or {}).get('do') == 'stop' else 'finished'); print('END', LIVE['text'])
