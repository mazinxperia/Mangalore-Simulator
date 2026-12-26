"""Quick look at many buildings: plan -> checks -> one quick picture each, two at a time.   python shapes.py [gpu] <ids>"""
import sys, subprocess, time, os; from concurrent.futures import ThreadPoolExecutor; H = os.path.dirname(os.path.abspath(__file__)); sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); A = sys.argv[1:]; g = [a for a in A if a == 'gpu']; I = [a for a in A if a not in ('gpu', 'noplan')]
BL = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
sys.path.insert(0, H); import json; SH = set(json.load(open(H + '/shops.json', encoding='utf-8'))) | set('P041 P042 P044 P045 P046 P047 P218 P230 P231 P232 P234 P163 P166 P038 P039 P157 P043 P096'.split()) | set(__import__('eye').EYE) | set(json.load(open(H + '/petrol.json')) if os.path.exists(H + '/petrol.json') else [])
def one(i):
    t = time.time(); W = f'{H}/../work/{i}/kit'; e = ''
    if 'noplan' not in A and i not in SH and os.path.exists(W + '/pick.json'):
        r = subprocess.run([sys.executable, H + '/form.py', i], capture_output=True, text=True, encoding='utf-8', errors='replace'); e = r.stderr[-160:] if r.returncode else ''
        if not e: r = subprocess.run([sys.executable, H + '/refine.py', i], capture_output=True, text=True, encoding='utf-8', errors='replace'); e = 'refine ' + r.stderr[-160:] if r.returncode else ''
        if not e: r = subprocess.run([sys.executable, H + '/wings.py', i], capture_output=True, text=True, encoding='utf-8', errors='replace'); e = 'wings ' + r.stderr[-160:] if r.returncode else ''
    if i in SH: subprocess.run([sys.executable, H + '/synth.py', i])
    r = subprocess.run([BL, '-b', '--python-exit-code', '3', '--python', H + '/build.py', '--', i, 'quick'] + g, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=280); open(W + '/b.log', 'w', encoding='utf-8').write(r.stdout + r.stderr); x = [l for l in (r.stdout + r.stderr).splitlines() if 'Error' in l and 'script failed' not in l]; print(i, 'OK' if not r.returncode else 'FAILED', round(time.time() - t), 's', e, x[-1][:200] if r.returncode and x else '')
with ThreadPoolExecutor(2) as P: list(P.map(one, I))
