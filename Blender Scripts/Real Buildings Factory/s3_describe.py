"""Station 3, Qwen3-VL on this computer: material, colours, roof, dirt; reads the signs from enlarged cut-outs"""
import sys, time, base64, io, subprocess, urllib.request; sys.path.append(VENV) if 'VENV' in globals() else None
from common import *; from PIL import Image
M = MODELS + 'Qwen3-VL-8B-Instruct-GGUF\\'; T = todo('describe', ['measure'])
if not T: sys.exit()
s = subprocess.Popen([r'D:\AI Models\programs\llama\llama-server.exe', '-m', M + 'Qwen3VL-8B-Instruct-Q4_K_M.gguf', '--mmproj', M + 'mmproj-Qwen3VL-8B-Instruct-Q8_0.gguf', '--host', '127.0.0.1', '--port', '8099', '-c', '8192', '-ngl', '99'], stdout=open(ROOT + '/qwen.log', 'w'), stderr=subprocess.STDOUT, creationflags=0x08000000)
def call(u, d=None): return json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8099' + u, data=json.dumps(d).encode() if d else None, headers={'Content-Type': 'application/json'}), timeout=240))
S = {'type': 'string', 'maxLength': 90}; HX = {'type': 'string', 'pattern': '^#[0-9A-Fa-f]{6}$'}; EN = lambda *v: {'type': 'string', 'enum': list(v)}; A = lambda i, n: {'type': 'array', 'items': i, 'maxItems': n}; OB = lambda **k: {'type': 'object', 'properties': k, 'required': list(k), 'additionalProperties': False}
def ask(I, q, sc, n):
    C = []
    for i in I: b = io.BytesIO(); i.convert('RGB').save(b, 'JPEG', quality=90); C.append({'type': 'image_url', 'image_url': {'url': 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()}})
    r = call('/v1/chat/completions', dict(messages=[dict(role='user', content=C + [{'type': 'text', 'text': q}])], temperature=.1, repeat_penalty=1.08, max_tokens=n, response_format={'type': 'json_schema', 'json_schema': {'name': 'a', 'strict': True, 'schema': sc}})); return json.loads(r['choices'][0]['message']['content'])
MAIN = OB(floors={'type': 'integer', 'minimum': 1, 'maximum': 40}, main_material=EN('painted plaster', 'glass curtain wall', 'metal panels', 'stone', 'brick', 'tiles', 'concrete', 'wood'), wall_colour=HX, second_colour=HX, trim_colour=HX, window_frame_colour=HX, window_glass=EN('clear', 'dark', 'green', 'blue', 'mirror'), roof=EN('flat with parapet', 'red clay tiles', 'metal sheet', 'dome', 'temple tower', 'concrete slab'), condition=EN('new and clean', 'slightly dirty', 'dirty and stained', 'old with moss'), style=S, in_front=S)
try:
    for _ in range(120):
        try:
            if call('/health').get('status') == 'ok': break
        except Exception: pass
        time.sleep(1)
    for j in T:
        if not go_on(): break
        t = time.time(); D = folder(j['id']); live(gpu='describe', gpu_id=j['id'])
        try:
            I = [Image.open(f'{D}/{k}_photo.jpg') for k in range(min(3, len(j['photos'])))]; [i.thumbnail((900, 900)) for i in I]; d = ask(I, f'Photos of the outside of one building: {j["name"]}, Mangalore, India. Describe only this building for a 3D artist. Colours as they are in neutral daylight.', MAIN, 500); R = []
            for q in sorted((q for q in load(f'{D}/plan.json')['parts'] if 'sign' in q), key=lambda q: -(q['b'][1] - q['b'][0]) * (q['b'][3] - q['b'][2]))[:14]:
                c = Image.open(f'{D}/sign_{q["sign"]}.jpg'); c = c.resize((max(28, c.width), max(28, c.height)))
                r = ask([c], f'A sign at {j["name"]} in Mangalore, India. List every big line of text exactly as written (Kannada in Kannada letters, English in English). box = [x1, y1, x2, y2] of the line, 0 to 1000 of the picture. colour = colour of the letters. kind: board = printed board, letters = single letters fixed on a wall, picture = advertising picture, not a sign = something else.', OB(lines=A(OB(text={'type': 'string', 'maxLength': 40}, box={'type': 'array', 'items': {'type': 'integer', 'minimum': 0, 'maximum': 1000}, 'minItems': 4, 'maxItems': 4}, colour=HX), 5), kind=EN('board', 'letters', 'picture', 'not a sign')), 420); R.append(dict(sign=q['sign'], **r))
            dump(dict(main=d, signs=R), f'{D}/text.json'); mark(j['id'], 'describe', True, t, signs=len(R))
        except Exception as e: mark(j['id'], 'describe', False, t, error=str(e)[:200])
finally: s.kill()
