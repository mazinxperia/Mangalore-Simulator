# asks the online model (NVIDIA free endpoint). The key is read from the private file, never written here.
import os, io, json, time, base64, re, urllib.request, urllib.error
URL = 'https://integrate.api.nvidia.com/v1/chat/completions'
MODELS = ['moonshotai/kimi-k3.1-pro', 'stepfun-ai/step-5-preview', 'z-ai/glm-5.3-flash']
def key(): return open(os.path.join(os.path.expanduser('~'), '.keys', 'nvidia.txt')).read().strip()
def pic(p, size=1280):
    from PIL import Image
    im = Image.open(p).convert('RGB'); im.thumbnail((size, size)); b = io.BytesIO(); im.save(b, 'JPEG', quality=88)   # new file: no hidden photo data (place, camera)
    return {'type': 'image_url', 'image_url': {'url': 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()}}
def ask(text, pics=(), model=MODELS[0], effort='low', tokens=16384, wait=240):
    body = {'model': model, 'max_tokens': tokens, 'stream': True, 'messages': [{'role': 'user', 'content': [pic(p) for p in pics] + [{'type': 'text', 'text': text}]}]}
    if effort: body['reasoning_effort'] = effort
    r = urllib.request.Request(URL, json.dumps(body).encode(), {'Authorization': 'Bearer ' + key(), 'Content-Type': 'application/json', 'Accept': 'text/event-stream'})
    t = time.time(); out = ''; first = None
    try:
        with urllib.request.urlopen(r, timeout=wait) as h:
            for l in h:
                l = l.decode('utf-8', 'replace').strip()
                if time.time() - t > wait: raise TimeoutError('too slow')
                if not l.startswith('data:') or l == 'data: [DONE]': continue
                c = json.loads(l[5:]).get('choices') or []
                if c:
                    first = first or time.time() - t; out += (c[0].get('delta') or {}).get('content') or ''
    except urllib.error.HTTPError as e: raise RuntimeError(f'{e.code} ' + e.read().decode('utf-8', 'replace')[:300].replace(key(), '***'))
    return out, round(time.time() - t, 1), first and round(first, 1)
def js(s):
    s = re.sub(r'^```\w*|```$', '', s.strip(), flags=re.M); return json.loads(s[s.index('{'):s.rindex('}') + 1])
