"""Kit way, all steps for one building: plan -> check with the photo -> quick build -> correct the colours (twice) -> final build
python run.py <ids> [gpu] [quick]"""
import sys, os, subprocess, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import form, refine, colour; from common import ROOT, WORK
BL = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'; W = [a for a in sys.argv[1:] if a in ('gpu', 'quick')]
def blender(i, *a):
    r = subprocess.run([BL, '-b', '--python-exit-code', '3', '--python', ROOT + '/kit/build.py', '--', i, *a], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=900, creationflags=0x08000000 | 0x4000)
    if r.returncode: raise RuntimeError('\n'.join(l for l in r.stderr.splitlines() if 'Error' in l or 'line ' in l)[-600:])
for i in [a for a in sys.argv[1:] if a not in W]:
    t = time.time()
    try:
        form.make(i); log, N = refine.make(i); print(i, N['name'], '|', '; '.join(l for l in log if not l.startswith('bay')), flush=True); g = ['gpu'] if 'gpu' in W else []
        for k in range(3): blender(i, 'quick', *g); R = colour.make(i); print('   colours', k + 1, 'difference', [(h, d) for _, h, a, b, d in sorted(R, reverse=True)][:5], flush=True)
        blender(i, *(['quick'] if 'quick' in W else []), *g); print('   ready in', round(time.time() - t), 's', flush=True)
    except Exception as e: print(i, 'FAILED', str(e)[-500:], flush=True)
