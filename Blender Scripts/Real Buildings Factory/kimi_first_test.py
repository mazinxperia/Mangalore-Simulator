# waits until a photo model answers, then lets it fill in the building form for three places
import sys, time; sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
from kimi import *
from common import jobs
from concurrent.futures import ThreadPoolExecutor
M = ['moonshotai/kimi-k3.1-pro', 'z-ai/glm-5.3-flash', 'minimaxai/minimax-m3.1-flash', 'qwen/qwen4-35b-a3b']
Q = '''You are choosing ready 3D parts so that a script can rebuild this building realistically in Blender. It must feel like a real building, it does not have to be an exact copy. Use only what the photo shows; guess sensibly where it is hidden. Answer with JSON only:
{"kind":"mall|shop|hospital|tower|office|college|church|temple|mosque|fuel|house|other","floors":int,"bays":int (window columns on the front),"shape":"box|L|stepped|slanted|curved|gable","ground_floor":"shops|glass lobby|parking|porch|wall","wall":{"material":"paint|tiles|stone|aluminium panels|brick|concrete|glass","colour":"#hex","second_colour":"#hex or null","state":"new|lightly stained|heavily stained"},
"windows":{"type":"aluminium sliding|casement|arched|ribbon|curtain wall|fixed glass|wood louvre","width_m":num,"height_m":num,"glass":"clear|blue|green|dark|mirror","grill":bool,"shade_above":bool},"balconies":{"has":bool,"railing":"steel bars|glass|wall|grill"},"roof":"flat with parapet|clay tiles|metal sheet|dome|spire","entrance":"one short sentence","signs":[{"text":"","place":"","colours":""}],
"extras":["ac units","water tank","solar panels","pipes","mobile tower","shutters","awning","jali","pillars","compound wall","gate","flood lights"] (only those that fit),"special":"what makes it recognisable, two sentences","photo_usable":bool}'''
def go(m, p, wait):
    try: a, s, f = ask(Q, [p], model=m, wait=wait, effort='low' if 'kimi' in m else None); return dict(model=m, seconds=s, form=js(a))
    except Exception as e: return dict(model=m, error=repr(e)[:160])
J = {j['id']: j for j in jobs()}; ids = [i for i in ('P151', 'C_KFC', 'P104') if i in J]; end = time.time() + 5400
while time.time() < end:
    with ThreadPoolExecutor(len(M)) as x: R = list(x.map(lambda m: go(m, J[ids[0]]['photos'][0], 420), M))
    print(time.strftime('%H:%M'), [(r['model'].split('/')[1], r.get('seconds') or r['error'][:60]) for r in R]); ok = [r['model'] for r in R if 'form' in r]
    if ok:
        A = {ids[0]: [r for r in R if 'form' in r]}
        for i in ids[1:]: A[i] = [go(m, J[i]['photos'][0], 420) for m in ok]
        json.dump(A, open('work/kimi_first_test.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('ANSWERED', ok, {i: J[i]['name'] for i in ids}); break
    time.sleep(300)
else: print('NO PHOTO MODEL ANSWERED in 90 minutes')
