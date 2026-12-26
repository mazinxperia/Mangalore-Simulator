"""The small language model that sees pictures, on this computer (llama.cpp, no internet)"""
import sys, time, base64, io, subprocess, urllib.request, json; from common import *; sys.path.append(VENV); from PIL import Image
M = MODELS + 'Qwen3-VL-8B-Instruct-GGUF\\'
class Qwen:
    def __enter__(s):
        s.p = subprocess.Popen([r'D:\AI Models\programs\llama\llama-server.exe', '-m', M + 'Qwen3VL-8B-Instruct-Q4_K_M.gguf', '--mmproj', M + 'mmproj-Qwen3VL-8B-Instruct-Q8_0.gguf', '--host', '127.0.0.1', '--port', '8099', '-c', '8192', '-ngl', '99'], stdout=open(ROOT + '/qwen.log', 'w'), stderr=subprocess.STDOUT, creationflags=0x08000000)
        for _ in range(120):
            try:
                if s.call('/health').get('status') == 'ok': break
            except Exception: pass
            time.sleep(.5)
        return s
    def __exit__(s, *a): s.p.kill()
    def call(s, u, d=None): return json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8099' + u, data=json.dumps(d).encode() if d else None, headers={'Content-Type': 'application/json'}), timeout=240))
    def ask(s, I, q, sc, n, size=900):
        C = []
        for i in I: i = i.convert('RGB'); i.thumbnail((size, size)); b = io.BytesIO(); i.save(b, 'JPEG', quality=90); C.append({'type': 'image_url', 'image_url': {'url': 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()}})
        r = s.call('/v1/chat/completions', dict(messages=[dict(role='user', content=C + [{'type': 'text', 'text': q}])], temperature=.1, repeat_penalty=1.08, max_tokens=n, response_format={'type': 'json_schema', 'json_schema': {'name': 'a', 'strict': True, 'schema': sc}})); return json.loads(r['choices'][0]['message']['content'])
S = lambda n=90: {'type': 'string', 'maxLength': n}
HX = {'type': 'string', 'pattern': '^#[0-9A-Fa-f]{6}$'}; EN = lambda *v: {'type': 'string', 'enum': list(v)}; A = lambda i, n: {'type': 'array', 'items': i, 'maxItems': n}; BO = {'type': 'boolean'}; OB = lambda **k: {'type': 'object', 'properties': k, 'required': list(k), 'additionalProperties': False}
