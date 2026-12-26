# the AI on this laptop fills in the same building form (on the processor, so the factory keeps the graphics card)
import sys; sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
import qwen; from qwen import *
class Slow(Qwen):
    def __enter__(s):
        s.p = subprocess.Popen([r'D:\AI Models\programs\llama\llama-server.exe', '-m', M + 'Qwen3VL-8B-Instruct-Q4_K_M.gguf', '--mmproj', M + 'mmproj-Qwen3VL-8B-Instruct-Q8_0.gguf', '--no-mmproj-offload', '--host', '127.0.0.1', '--port', '8098', '-c', '6144', '-ngl', '0', '--device', 'none', '-t', '8', '-np', '1'], stdout=open(ROOT + '/qwen_slow.log', 'w'), stderr=subprocess.STDOUT, creationflags=0x08000000 | 0x4000)
        for _ in range(180):
            try:
                if s.call('/health').get('status') == 'ok': return s
            except Exception: pass
            if s.p.poll() is not None: raise SystemExit('AI did not start')
            time.sleep(.5)
        return s
    def call(s, u, d=None): return json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8098' + u, data=json.dumps(d).encode() if d else None, headers={'Content-Type': 'application/json'}), timeout=900))
N = lambda a, b: {'type': 'integer', 'minimum': a, 'maximum': b}
FORM = OB(kind=EN('mall','shop','hospital','tower','office','college','church','temple','mosque','fuel','house','hotel','other'), floors=N(1,40), window_columns=N(0,40), shape=EN('box','L','stepped','slanted','curved','gable'), ground_floor=EN('shops','glass lobby','parking','porch','wall'),
 wall=OB(material=EN('paint','tiles','stone','aluminium panels','brick','concrete','glass'), colour=HX, second_colour=HX, state=EN('new','lightly stained','heavily stained')),
 windows=OB(type=EN('aluminium sliding','casement','arched','ribbon','curtain wall','fixed glass','wood louvre'), glass=EN('clear','blue','green','dark','mirror'), grill=BO, shade_above=BO), balconies=EN('none','steel bars','glass','wall','grill'), roof=EN('flat with parapet','clay tiles','metal sheet','dome','spire'), entrance=S(110),
 signs=A(OB(text=S(50), place=S(40), colours=S(40)), 4), extras=A(EN('ac units','water tank','solar panels','pipes','mobile tower','shutters','awning','jali','pillars','compound wall','gate','flood lights'), 8), special=S(220), photo_shows_whole_front=BO)
Q = 'You choose ready 3D parts so that a script can rebuild the main building in this photo in Blender. Count the floors and the window columns on the front carefully, floor by floor from the ground up. Describe only the main building, not its neighbours, trees or cars. Pick what fits best for every point. Name only extras you really see.'
J = {j['id']: j for j in jobs()}; R = {}
with Slow() as q:
    for i in sys.argv[1:]:
        t = time.time(); R[i] = q.ask([Image.open(J[i]['photos'][0])], Q, FORM, 900); print(i, J[i]['name'], round(time.time() - t), 's', json.dumps(R[i], ensure_ascii=False))
json.dump(R, open(ROOT + '/work/local_first_test.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
