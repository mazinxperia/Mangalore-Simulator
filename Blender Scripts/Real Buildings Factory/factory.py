"""The building factory. Runs the stations one after the other, 12 buildings per round, until all are done. No internet, no Claude. Can be stopped any time and goes on where it was.
python factory.py [ids ...]      without ids: all buildings"""
import subprocess, sys, time, ctypes, csv; from common import *
PY = r'D:\AI Models\programs\py\Scripts\python.exe'; RUN = dict(names=(sys.executable, 's1_names.py'), trace=(PY, 's2_trace.py'), depth=(PY, 's3_depth.py'), measure=(PY, 's4_measure.py'), describe=(sys.executable, 's5_describe.py'), build=(sys.executable, 's6_build.py'), check=(PY, 's7_check.py')); PACK = 12
def summary():
    R = []
    for j in jobs():
        s = {k: fresh(j['id'], k) for k in STATIONS}; c = s['check']; bad = next((k for k in STATIONS if s[k] and not s[k]['ok']), None)
        if any(s.values()): R.append([j['id'], j['name'], j['type'], (c or {}).get('points', ''), 'failed at ' + bad if bad else (c or {}).get('level', 'not finished'), '; '.join((c or {}).get('why', [])) or (s[bad].get('error', '') if bad else ''), f"Factory/work/{j['id']}/compare.jpg", f"Factory/work/{j['id']}/model.blend"])
    with open(BASE + '/Models - result.csv', 'w', newline='', encoding='utf-8-sig') as f: w = csv.writer(f); w.writerow(['ID', 'Name', 'Type', 'Points (0-100)', 'Result', 'What to look at', 'Picture photo and model', 'Blender file']); w.writerows(sorted(R, key=lambda r: (str(r[4]) != 'good', str(r[4]) != 'okay', r[1])))
def main():
    me = ROOT + '/factory.pid'; old = load(me)
    if old:
        h = ctypes.windll.kernel32.OpenProcess(0x1000, False, old['pid'])
        if h and time.time() - (load(ROOT + '/live.json', {}) or {}).get('beat', 0) < 90: print('already running'); return
    dump(dict(pid=os.getpid()), me); ids = sys.argv[1:] or [j['id'] for j in jobs()]; dump(dict(do='run'), ROOT + '/control.json'); live(all=ids, start=time.time(), beat=time.time(), end=None, text='starting', trouble=None); ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)      # the PC does not fall asleep while it works
    left = lambda: [i for i in ids if not fresh(i, 'check') and not any((fresh(i, k) or {'ok': True})['ok'] is False for k in STATIONS)]
    nr = 0; broken = False
    while not broken and left() and go_on():
        nr += 1; pack = left()[:PACK]; live(round=nr, rounds=nr - 1 + -(-len(left()) // PACK), beat=time.time()); dump(dict(ids=pack, again=(load(ROOT + '/run.json', {}) or {}).get('again', {})), ROOT + '/run.json')
        for s in STATIONS:
            if not go_on(): break
            need = STATIONS[:STATIONS.index(s)]
            if not any(fresh(i, s) is None and all((fresh(i, k) or {}).get('ok') for k in need) for i in pack): continue      # nothing to do here: do not load the model
            live(station=s, text=TITLE[s], beat=time.time(), pack=pack); lf = open(f'{ROOT}/log_{s}.txt', 'w', encoding='utf-8'); p = subprocess.Popen([RUN[s][0], RUN[s][1]], cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT, creationflags=0x08000000 | 0x4000, env=dict(os.environ, PYTHONIOENCODING='utf-8')); t = time.time()
            while p.poll() is None:
                time.sleep(1); live(beat=time.time())
                if (load(ROOT + '/control.json', {}) or {}).get('do') == 'stop' and time.time() - t > 5 and s in ('trace', 'depth', 'describe', 'build', 'check', 'names') and p.poll() is None: pass      # the station ends by itself after the building it is on
            if p.returncode: [mark(i, s, False, None, error=f'station stopped with code {p.returncode}, see log_{s}.txt') for i in pack if fresh(i, s) is None and all((fresh(i, k) or {}).get('ok') for k in STATIONS[:STATIONS.index(s)])]
            summary(); tried = [v for i in pack for v in [state(i, s)] if v and v.get('at', 0) > t - 2]
            if len(tried) > 4 and sum(not v['ok'] for v in tried) > .7 * len(tried): live(beat=time.time(), trouble=f'{TITLE[s]}: most buildings of this round failed, stopped'); broken = True; break      # better stop than waste the night
    summary(); live(station=None, gpu_id=None, cpu_id=None, text='finished' if not left() else 'trouble' if broken else 'stopped', end=time.time()); os.path.exists(me) and os.remove(me)
if __name__ == '__main__': main()
