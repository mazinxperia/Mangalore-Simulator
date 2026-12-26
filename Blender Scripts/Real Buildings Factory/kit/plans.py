"""clean plans for many buildings at once, only the plan and its picture"""
import sys, os, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import form, refine; from common import *; from concurrent.futures import ProcessPoolExecutor
def one(i):
    try: form.make(i); log, N = refine.make(i); P, S, _ = refine.prep(i); form.draw(N, S, P, f'{WORK}/{i}/kit/form.jpg'); return i, 'ok', '; '.join(l for l in log if not l.startswith('bay'))
    except Exception as e:
        import traceback; return i, 'ERR', repr(e)[:90] + ' @ ' + traceback.format_exc().strip().splitlines()[-3].strip()[-60:]
if __name__ == '__main__':
    I = sys.argv[1:] or [j['id'] for j in jobs() if (state(j['id'], 'measure') or {}).get('ok')]
    with ProcessPoolExecutor(10) as x: R = list(x.map(one, I))
    print(len(R), 'plans, errors', sum(r[1] != 'ok' for r in R)); [print(*r) for r in R if r[1] != 'ok']
