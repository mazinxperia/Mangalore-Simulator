"""Kit way 1: the AI on this laptop reads the signs of the chosen photo and answers short questions about colours and age -> m<k>/text.json, kit/answers.json; then the boards are drawn new -> m<k>/signs
python read2.py gpu <ids>"""
from ask import *
import s6_build as S6; HERE_ = os.path.dirname(os.path.abspath(__file__))
def tidy(t):
    """the AI sometimes repeats a letter or an invisible sign without end"""
    import re, unicodedata; t = ''.join(c for c in t if c not in '\u200b\u200c\u200d\ufeff' and (unicodedata.category(c)[0] != 'C')); t = re.sub(r'(.)\1{3,}', r'\1', t); t = re.sub(r'(\S{1,6})(\s*\1){3,}', r'\1', t); w = []
    for x in t.split():
        lat, kan = len(re.findall('[A-Za-z]', x)), len(re.findall('[\u0c80-\u0cff]', x)); x = x if not (lat and kan) else ''.join(c for c in x if (c.isascii() if lat > kan else not (c.isascii() and c.isalpha()))); x and w.append(x)
    return ' '.join(w)[:40].strip()
USE = ('wall_colour', 'second_colour', 'floor_ledges', 'shades', 'grills', 'frames', 'glass', 'curtains', 'age')
SG = OB(lines=A(OB(text=S(40), box={'type': 'array', 'items': {'type': 'integer', 'minimum': 0, 'maximum': 1000}, 'minItems': 4, 'maxItems': 4}, colour=HX), 4), kind=EN('board', 'letters', 'picture', 'not a sign'))
if __name__ == '__main__':
    J = {j['id']: j for j in jobs()}; F0 = S6.folder
    with Reader() as q:
        for i in IDS:
            j = J[i]; D = f'{WORK}/{i}'; k = (load(D + '/kit/pick.json') or {}).get('best')
            if k is None: print(i, 'no photo'); continue
            if 'new' not in sys.argv and os.path.exists(f'{D}/m{k}/text.json') and (load(D + '/kit/answers.json') or {}).get('photo') == k and os.path.exists(f'{D}/m{k}/signs/letters.json'): continue
            t = time.time(); P = load(f'{D}/m{k}/plan.json'); im = Image.open(f'{D}/{k}_photo.jpg'); R = []; a = load(D + '/kit/answers.json') or {}
            try:
                if a.get('photo') != k or not all(u in a for u in USE): a = {n: q.ask([im], BASE + x, sc, 130)['answer'] for n, x, sc in QS if n in USE}; a['photo'] = k; dump(a, D + '/kit/answers.json')
                for s in sorted((s for s in P['parts'] if 'sign' in s), key=lambda s: -(s['b'][1] - s['b'][0]) * (s['b'][3] - s['b'][2]))[:9 if j['type'] == 'Mall' else 5]:
                    c = Image.open(f'{D}/m{k}/sign_{s["sign"]}.jpg'); c = c.resize((max(28, c.width), max(28, c.height)))
                    try: r = q.ask([c], f'A sign at {j["name"]} in Mangalore, India. List every big line of text exactly as written (Kannada in Kannada letters, English in English). box = [x1, y1, x2, y2] of the line, 0 to 1000 of the picture. colour = colour of the letters. kind: board = printed board, letters = single letters fixed on a wall, picture = advertising picture, not a sign = something else.', SG, 420, 640)
                    except Exception: r = dict(lines=[], kind='picture')      # text without end: only its colours are used
                    r['lines'] = [dict(l, text=tidy(l['text'])) for l in r['lines'] if tidy(l['text'])]
                    R.append(dict(sign=s['sign'], **r))
                T = load(D + '/text.json') or {}; dump(dict(main=T.get('main') or load(HERE_ + '/main0.json') or {}, signs=R), f'{D}/m{k}/text.json')
                S6.folder = lambda _: f'{D}/m{k}'; S6.signs(j); S6.folder = F0; print(i, j['name'][:30], round(time.time() - t), 's', len(R), 'signs', [' / '.join(l['text'] for l in r['lines'])[:40] for r in R][:4], a, flush=True)
            except Exception as e: S6.folder = F0; print(i, 'FAILED', repr(e)[:200], flush=True)
