"""Runs the stations again from a given one on, for some buildings: python again.py measure P044 C_KFC"""
import subprocess, sys, time; from common import *
FI = dict(names='s1_names.py', trace='s2_trace.py', depth='s3_depth.py', measure='s4_measure.py', describe='s5_describe.py', build='s6_build.py', check='s7_check.py'); PY = r'D:\AI Models\programs\py\Scripts\python.exe'
a = sys.argv[1]; ids = sys.argv[2:]; dump(dict(ids=ids, again={a: time.time()}), ROOT + '/run.json'); dump(dict(do='run'), ROOT + '/control.json')
for s in list(FI)[list(FI).index(a):]:
    t = time.time(); r = subprocess.run([PY if s in ('trace', 'depth', 'measure', 'check') else sys.executable, FI[s]], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace', env=dict(os.environ, PYTHONIOENCODING='utf-8'), creationflags=0x08000000); print(s, round(time.time() - t, 1), 's', '' if r.returncode == 0 else r.stderr[-400:], flush=True)
for i in ids: print(i, [s for s in FI if not (state(i, s) or {}).get('ok')], {k: v for k, v in (state(i, 'check') or {}).items() if k in ('points', 'level', 'why', 'raw', 'repair', 'error', 'trace')}, flush=True)
