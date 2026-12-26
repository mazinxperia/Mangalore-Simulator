"""Shared by all stations of the building factory. A station is done for a building when work/<id>/<station>.json exists. control.json: run / pause / stop."""
import csv, json, os, time, re
ROOT = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(ROOT); WORK = ROOT + '/work'; VENV = r'D:\AI Models\programs\py\Lib\site-packages'; MODELS = r'D:\AI Models\models' + '\\'
STATIONS = ['names', 'trace', 'depth', 'measure', 'describe', 'build', 'check']; TITLE = dict(names='Qwen names the parts', trace='SAM 3 traces', depth='Depth Anything', measure='Measuring', describe='Qwen reads the signs', build='Blender builds', check='Check and repair')
KINDS = [('bar', r'slat|louver|louvre|\bfins?\b|batten'), ('staircase', r'\bsteps?\b|stair'), ('shutter', r'shutter'), ('arched window', r'arched window'), ('glass facade', r'glass (facade|wall|front|curtain|panel)|curtain wall|glazed wall|glazing'), ('door', r'door|entrance gate'), ('window', r'window|\bpanes?\b'), ('archway', r'\barch'), ('pillar', r'pillar|column|pilaster'), ('railing', r'railing|balustrade|handrail'), ('balcony', r'balcon|veranda'),
    ('canopy', r'awning|canopy|overhang|porch|portico|sunshade|chajja'), ('logo', r'logo|emblem'), ('shop sign', r'\bsign|signboard|billboard|banner|name ?board|lettering'), ('cross', r'\bcross\b'), ('statue', r'statue|sculpture|figure'), ('dome', r'\bdome'), ('tiled roof', r'(tiled?|clay|sloped|gabled?|pitched) roof|roof tiles'), ('planter', r'planter|flower box'), ('air conditioner', r'air.?con'), ('ledge', r'cornice|ledge|mou?lding|\bband'), ('surface', r'brick|stone|tiles?\b|tiled|wood|cladding|metal panel|plinth|wall panel|granite|marble'), ('screen', r'grill|mesh|jali|perforated|screen|lattice')]
def kind(w):
    """what a free word means for the builder"""
    w = re.split(r'\b(?:on|above|over|with|to|atop|under|below|between|of|in|leading|near)\b', w.lower())[0]      # 'statues on pillars' are statues
    return None if re.search(r'sill|window ledge|door ?mat|window frame|door frame', w) else next((k for k, r in KINDS if re.search(r, w)), None)
def load(p, d=None):
    for _ in range(5):
        try: return json.load(open(p, encoding='utf-8'))
        except FileNotFoundError: return d
        except Exception: time.sleep(.05)
    return d
def dump(o, p):
    q = f'{p}.{os.getpid()}.t'
    with open(q, 'w', encoding='utf-8') as f: json.dump(o, f, ensure_ascii=False)
    for k in range(40):      # Windows: the file may just be open in the window
        try: os.replace(q, p); return
        except PermissionError: time.sleep(.05)
def jobs(new=False):
    """one job per real building; branches of a chain share one job for the brand's front"""
    J = load(ROOT + '/jobs.json')
    if J and not new: return J
    # brands: any branch will do, the clearest photo counts (user, 24 Dec 2026)
    R = list(csv.DictReader(open(BASE + '/Real places.csv', encoding='utf-8-sig'))); J, seen = [], {}; PR = ['Mall', 'Hospital', 'College', 'Church', 'Temple', 'Mosque', 'Railway station', 'School', 'Hotel', 'Hall and convention centre', 'Government office', 'Building / apartment', 'Museum and sight', 'Library', 'Cinema']; R.sort(key=lambda r: (PR.index(r['Type']) if r['Type'] in PR else 50, r['ID']))
    for r in R:
        if r['Type'] in ('Park and garden', 'Stadium and ground') or r['Name'] in ('NorthernSky City', 'Netravati Bridge'): continue      # no house fronts, or already built by hand
        if r['Name'] == 'City Centre Mall' or r['Photo quality'] == 'none' or r['Inside game map'] != 'Yes' or r['Location'] == 'rough' and not r['Chain']: continue
        k = r['Chain'] or r['Building no. in map'] or r['ID']
        if k in seen: seen[k]['places'].append(r['ID']); continue
        D = BASE + '/' + r['Photo folder'].replace('\\', '/'); ph = sorted(f for f in os.listdir(D) if f.endswith('.jpg')); day = [f for f in ph if 'night' not in f] or ph; f = lambda k: float(r[k]) if r[k] else None
        j = dict(id=('C_' + re.sub(r'\W+', '_', r['Chain'])) if r['Chain'] else r['ID'], name=r['Chain'] or r['Name'], type=r['Type'], chain=r['Chain'], building=int(r['Building no. in map']) if r['Building no. in map'] else None, w=f('Width (m)'), d=f('Depth (m)'), h=f('Height (m)'), photos=[D + '/' + f_ for f_ in day[:8]], places=[r['ID']]); seen[k] = j; J.append(j)
    dump(J, ROOT + '/jobs.json'); return J
def folder(i): p = f'{WORK}/{i}'; os.makedirs(p, exist_ok=True); return p
def state(i, s): return load(f'{WORK}/{i}/{s}.json')
AG = [0, {}]
def again_():
    if time.time() - AG[0] > 3: AG[:] = [time.time(), (load(ROOT + '/run.json', {}) or {}).get('again') or {}]
    return AG[1]
def fresh(i, s):
    """result of a station, or None if it is missing or older than what it was made from"""
    v = state(i, s)
    if v is None or v.get('at', 0) < again_().get(s, 0): return None
    return None if any((state(i, p) or {}).get('at', 0) > v['at'] for p in STATIONS[:STATIONS.index(s)]) else v
def mark(i, s, ok=True, t0=None, **k): dump(dict(ok=ok, secs=round(time.time() - t0, 1) if t0 else 0, at=time.time(), **k), f'{folder(i)}/{s}.json')
def live(**k):
    """what is going on: the factory writes live.json, the stations live_gpu / live_cpu"""
    p = ROOT + '/' + ('live_gpu.json' if 'gpu' in k or LAST[0] == 'gpu' and 'cpu' not in k and 'beat' not in k and 'text' not in k else 'live_cpu.json' if 'cpu' in k or LAST[0] == 'cpu' and 'beat' not in k and 'text' not in k else 'live.json'); LAST[0] = 'gpu' if 'gpu' in p else 'cpu' if 'cpu' in p else LAST[0]; s = load(p, {}) or {}; s.update(k, at=time.time(), **(dict(pic_at=time.time()) if 'picture' in k else {})); dump(s, p)
LAST = [None]
def now():
    """all three together, the newest picture wins"""
    a, g, c = (load(f'{ROOT}/{n}.json', {}) or {} for n in ('live', 'live_gpu', 'live_cpu')); n = max((g, c), key=lambda q: q.get('pic_at', 0)); return dict(a, gpu_id=g.get('gpu_id'), cpu_id=c.get('cpu_id'), picture=n.get('picture') or g.get('picture') or c.get('picture'))
def go_on():
    """waits while paused; False = stop"""
    while True:
        c = (load(ROOT + '/control.json', {}) or {}).get('do', 'run')
        if c != 'pause': return c == 'run'
        time.sleep(1)
def todo(station, need=()):
    """buildings of this run that are ready for the station"""
    ids = (load(ROOT + '/run.json', {}) or {}).get('ids'); return [j for j in jobs() if (not ids or j['id'] in ids) and fresh(j['id'], station) is None and all((fresh(j['id'], n) or {}).get('ok') for n in need)]
