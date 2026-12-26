"""Kit way 1: the AI on this laptop answers short single questions about the photo -> work/<id>/kit/answers.json
python ask.py <ids> [gpu]    without gpu it runs on the processor, so it does not disturb the factory"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
from qwen import *
GPU = 'gpu' in sys.argv; IDS = [a for a in sys.argv[1:] if a != 'gpu']
class Reader(Qwen):
    def __enter__(s):
        a = ['-ngl', '99'] if GPU else ['--no-mmproj-offload', '-ngl', '0', '--device', 'none', '-t', '8']
        s.p = subprocess.Popen([r'D:\AI Models\programs\llama\llama-server.exe', '-m', M + 'Qwen3VL-8B-Instruct-Q4_K_M.gguf', '--mmproj', M + 'mmproj-Qwen3VL-8B-Instruct-Q8_0.gguf', '--host', '127.0.0.1', '--port', '8098', '-c', '6144', '-np', '1'] + a, stdout=open(ROOT + '/kit/ai.log', 'w'), stderr=subprocess.STDOUT, creationflags=0x08000000 | 0x4000)
        for _ in range(240):
            try:
                if s.call('/health').get('status') == 'ok': return s
            except Exception: pass
            time.sleep(.5)
        raise SystemExit('the AI did not start')
    def call(s, u, d=None): return json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8098' + u, data=json.dumps(d).encode() if d else None, headers={'Content-Type': 'application/json'}), timeout=900))
E1 = lambda *v: OB(seen=S(110), answer=EN(*v)); YN = E1('yes', 'no'); CO = ('white', 'cream', 'yellow', 'orange', 'brown', 'red', 'pink', 'grey', 'blue', 'green', 'black')
BASE = 'Look only at the main building in the photo, not at neighbours, trees, cars or signs in front. First say in a few words what you see, then answer. '
QS = [('wall', 'What covers most of the outside wall between the windows? Smooth big squares with thin joints are panels.', E1('painted plaster', 'small tiles', 'natural stone', 'aluminium panels', 'bare brick', 'bare concrete', 'almost everything is glass')),
('wall_colour', 'What is the main colour of the wall itself in daylight, not of the glass or the signs?', E1(*CO)), ('second_colour', 'Which second colour do parts of the wall, bands or pillars have?', E1('none', *CO)),
('ribs', 'Do vertical concrete ribs or fins run up the front between the window columns?', YN), ('floor_ledges', 'Does a concrete ledge or slab edge stick out at every floor, running along the whole front?', YN),
('roof_edge', 'How does the top edge of the front look?', E1('plain low wall', 'thick slab that sticks out like a roof edge', 'moulded cornice', 'sloped tile roof')), ('shades', 'Is there a small concrete shade directly above each single window?', YN),
('grills', 'Are there steel bars in front of the windows?', YN), ('frames', 'What colour are the window frames?', E1('white', 'brown', 'black', 'silver', 'blue', 'green')), ('glass', 'How does the window glass look?', E1('dark', 'clear', 'blue', 'green', 'mirror')),
('curtains', 'What is behind most windows?', E1('light curtains', 'blinds', 'nothing visible')), ('age', 'How old does the wall look?', E1('new and clean', 'a few stains', 'many stains')), ('entrance', 'What is the main entrance like?', E1('porch with flat roof on pillars', 'glass doors in a glass front', 'shop front', 'simple door', 'not visible')),
('balconies', 'Do people have open balconies with railings on several floors?', YN)]
if __name__ == '__main__':
    J = {j['id']: j for j in jobs()}
    with Reader() as q:
        for i in IDS:
            D = f'{WORK}/{i}'; p = load(D + '/plan.json')['photo']; t = time.time(); im = Image.open(f'{D}/{p}_photo.jpg'); r = {k: q.ask([im], BASE + x, sc, 160)['answer'] for k, x, sc in QS}; os.makedirs(D + '/kit', exist_ok=True); dump(r, D + '/kit/answers.json'); print(J[i]['name'], round(time.time() - t), 's', r)
