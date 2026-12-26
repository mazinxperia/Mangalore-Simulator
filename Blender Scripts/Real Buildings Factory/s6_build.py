"""Station 6: draws the signs new, Blender builds the building and takes pictures"""
import subprocess, time, sys; from common import *; sys.path.append(VENV); import numpy as np; from PIL import Image
BL = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'; NW = 0x08000000; kn = lambda t: any('\u0c80' <= c <= '\u0cff' for c in t); KA = load(ROOT + '/kannada.json', dict(words={}, places={})); dif = lambda a, c: sum(abs(int(a[k:k + 2], 16) - int(c[k:k + 2], 16)) for k in (1, 3, 5))
def two(a):
    """main colour and the colour that stands out, of a piece of a sign"""
    v = a.reshape(-1, 3).astype(float); v = v[::max(1, len(v) // 4000)]; c = v[np.linspace(0, len(v) - 1, 4).astype(int)] + np.arange(4)[:, None]; c[1:3] = v[np.argsort(v.sum(1))[[len(v) // 20, -len(v) // 20 - 1]]]
    for _ in range(9): l = np.argmin(((v[:, None] - c) ** 2).sum(-1), 1); c = np.array([v[l == i].mean(0) if (l == i).any() else c[i] for i in range(4)])
    n = np.bincount(l, minlength=4) / len(l); a = int(np.argmax(n)); b = max((i for i in range(4) if i != a and n[i] > .04), key=lambda i: np.abs(c[i] - c[a]).sum(), default=a); hx = lambda q: '#%02x%02x%02x' % tuple(int(x) for x in np.clip(q, 0, 255)); return hx(c[a]), hx(c[b])
def kannada(X, j, Q):
    """Kannada lines: the known right name instead of what the small model thinks it reads"""
    big = max(X['signs'], key=lambda s: (lambda b: (b[1] - b[0]) * (b[3] - b[2]))(Q[s['sign']]['b']) if s['sign'] in Q else 0, default=None); n = 0
    for s in X['signs']:
        L = [l for l in s['lines'] if kn(l['text'])]
        if not L: continue
        en = ' '.join(l['text'] for l in s['lines'] if not kn(l['text'])).lower(); w = next((v for k, v in KA['words'].items() if re.search(r'\b' + re.escape(k), en)), None) or (KA['places'].get(j['id']) if s is big else None) or next((v for k, v in KA['words'].items() if j['chain'] and re.search(r'\b' + re.escape(k), j['name'].lower())), None)
        if not w: n += len(L); continue
        W = w.split(' '); m = min(len(L), len(W)); [l.update(text=' '.join(W[i:] if i == m - 1 else W[i:i + 1])) for i, l in enumerate(L[:m])]; s['lines'] = [l for l in s['lines'] if l not in L[m:]]
    return n
STR = {'kfc': ('#f5f3ee', '#c4122f', '#111111')}      # brands whose board has stripes left and right: ground, stripes, letters
def signs(j):
    D = folder(j['id']); os.makedirs(D + '/signs', exist_ok=True); X, P = load(D + '/text.json'), load(D + '/plan.json'); B, L = [], []; Q = {q['sign']: q for q in P['parts'] if 'sign' in q}; todo_kn = kannada(X, j, Q)
    if j['chain'] and 'petrol' not in j['id'].lower():      # brand front: the squarest big board carries the name, signs of the neighbours go
        br = j['name'].split()[0].lower(); no = [s for s in X['signs'] if s['sign'] in Q and br not in ' '.join(l['text'] for l in s['lines']).lower() and (not any(kn(l['text']) for l in s['lines']) or (lambda b: .6 < (b[1] - b[0]) / (b[3] - b[2]) < 1.7)(Q[s['sign']]['b']))]; size = lambda s: (lambda b: (b[1] - b[0]) * (b[3] - b[2]) * (1 if .6 < (b[1] - b[0]) / (b[3] - b[2]) < 1.7 else .2))(Q[s['sign']]['b']); top = max(no, key=size, default=None)
        for s in no:
            if s is top and size(s) > 1.: s.update(kind='board', lines=[dict(text=j['name'], box=[80, 250, 920, 750], colour=Q[s['sign']]['fg'])], main=True)
            else: s.update(kind='not a sign', lines=[])
    X['signs'] += [dict(sign=k, lines=[], kind='picture') for k in Q if k not in [s['sign'] for s in X['signs']] and Q[k]['k'] != 'logo']      # boards nobody read: at least their colours
    for s in X['signs']:
        q = Q.get(s['sign'])
        if not q: continue
        b = q['b']; r = (b[1] - b[0]) / max(.05, b[3] - b[2]); w, h = (1024, max(64, int(1024 / r))) if r > 1 else (max(64, int(1024 * r)), 1024); I = []; bg = q['bg']; im = np.asarray(Image.open(f"{D}/sign_{s['sign']}.jpg").convert('RGB'))
        k = next((v for a, v in STR.items() if a in j['name'].lower()), None)
        if s.get('main') and k and .6 < r < 1.7: B.append(dict(name=str(s['sign']), w=w, h=h, bg=k[0], items=[dict(k='rect', x=.07, y=.08, w=.17, h=.84, c=k[1]), dict(k='rect', x=.76, y=.08, w=.17, h=.84, c=k[1]), dict(k='text', t=j['name'], font='Arial Black', style=0, c=k[2], x=.28, y=.32, w=.44, h=.36)])); continue
        if s['kind'] == 'picture': I += [dict(k='grad', x=0, y=0, w=1, h=1, c=bg, c2=q['fg'], a=65), dict(k='oval', x=.45, y=.25, w=.8, h=.9, c=q['fg'] + '55'), dict(k='oval', x=-.2, y=.55, w=.7, h=.7, c='#ffffff22'), dict(k='rect', x=0, y=.9, w=1, h=.1, c=q['fg'])]
        for i, l in enumerate(s['lines']):
            x0, y0, x1, y1 = l['box']; x0, y0, x1, y1 = (x0, y0, x1, y1) if x1 - x0 > 40 and y1 - y0 > 25 else (80, 100 + 800 * i / len(s['lines']), 920, 60 + 800 * (i + 1) / len(s['lines'])); x0, y0, x1, y1 = [min(960, max(40, v)) for v in (x0, y0, x1, y1)]; ih, iw = im.shape[:2]; pc = im[int(y0 / 1000 * ih):max(int(y0 / 1000 * ih) + 2, int(y1 / 1000 * ih)), int(x0 / 1000 * iw):max(int(x0 / 1000 * iw) + 2, int(x1 / 1000 * iw))]; lb, lf = two(pc)
            if dif(l['colour'], lb) < 130 and dif(l['colour'], lf) > 130: lb, lf = lf, lb      # thick letters cover more than their ground
            if len(s['lines']) == 1 and s['kind'] != 'picture': bg = lb; q['bg'] = lb
            elif dif(lb, bg) > 120: I.append(dict(k='rect', x=0 if x1 - x0 > 450 else x0 / 1000 - .02, y=max(0, y0 / 1000 - .03), w=1 if x1 - x0 > 450 else (x1 - x0) / 1000 + .04, h=(y1 - y0) / 1000 + .06, c=lb))
            here = lb if dif(lb, bg) > 120 else bg; c = l['colour'] if dif(l['colour'], here) > 150 else lf if dif(lf, here) > 110 else '#ffffff' if dif('#ffffff', here) > 300 else '#111111'; l['colour'] = c; t = l['text'].strip()
            if not t or x1 <= x0 or y1 <= y0: continue
            font, st = ('Nirmala UI', 1) if kn(t) else ('Arial', 1); I.append(dict(k='text', t=t, font=font, style=st, c=c, x=x0 / 1000, y=y0 / 1000, w=(x1 - x0) / 1000, h=(y1 - y0) / 1000)); s['kind'] == 'letters' and L.append(dict(name=f"{s['sign']}_{i}", t=t, font=font, style=st))
        B.append(dict(name=str(s['sign']), w=w, h=h, bg=bg, items=I))
    if 'petrol' in j['id'].lower() or j['type'] == 'Petrol pump': n = j['name'].lower(); L.append(dict(name='brand', t='IndianOil' if 'indian' in n else 'HP' if 'hp' in n or 'hindustan' in n else 'Bharat Petroleum' if 'bharat' in n else 'Shell' if 'shell' in n else 'Nayara' if 'nayara' in n else 'Jio-bp' if 'jio' in n or 'reliance' in n else j['name'][:16], font='Arial', style=1))
    dump(X, D + '/text_used.json'); dump({str(k): q.get('bg') for k, q in Q.items()}, D + '/sign_grounds.json'); dump(dict(boards=B, letters=L), D + '/signs/signs.json'); subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', BASE + '/Build/draw_signs.ps1', '-Dir', D + '/signs'], check=True, capture_output=True, creationflags=NW); return todo_kn
def blender(i, quick=False):
    D = folder(i); r = subprocess.run([BL, '-b', '--python-exit-code', '3', '--python', ROOT + '/builder.py', '--', i] + (['quick'] if quick else []), capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=600, creationflags=NW); open(D + '/blender.log', 'w', encoding='utf-8').write(r.stdout[-20000:] + r.stderr[-8000:])
    if r.returncode: raise RuntimeError(next((l for l in reversed(r.stderr.strip().splitlines()) if 'Error' in l and 'script failed' not in l), '?'))
if __name__ == '__main__':
    for j in todo('build', ['describe']):
        if not go_on(): break
        t = time.time(); D = folder(j['id']); live(gpu='build', gpu_id=j['id'])
        try: k = signs(j); blender(j['id']); live(picture=f'{D}/model_photo.jpg'); mark(j['id'], 'build', True, t, faces=load(D + '/built.json')['faces'], kannada=k)
        except Exception as e: mark(j['id'], 'build', False, t, error=str(e)[:300])
