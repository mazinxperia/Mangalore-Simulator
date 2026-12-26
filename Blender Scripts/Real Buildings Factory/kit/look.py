"""Contact sheet: photo and quick picture beside each other.   python look.py <out.jpg> <ids> [name of picture]"""
import sys, os, json; from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); o, I = sys.argv[1], [a for a in sys.argv[2:] if not a.startswith('pic=')]; pc = next((a[4:] for a in sys.argv if a.startswith('pic=')), 'quick_photo'); F = ImageFont.truetype('arialbd.ttf', 15); J = {j['id']: j['name'] for j in json.load(open(H + '/../jobs.json', encoding='utf-8'))}; T = []
for i in I:
    D = f'{H}/../work/{i}'; k = (json.load(open(D + '/kit/form.json', encoding='utf-8')) if os.path.exists(D + '/kit/form.json') else {}).get('photo', 0); L = [Image.open(p).convert('RGB') for p in (f'{D}/{k}_photo.jpg', f'{D}/kit/{pc}.jpg') if os.path.exists(p)]; h = 250; L = [im.resize((int(im.width * h / im.height), h)) for im in L]; w = sum(im.width for im in L) + 4; c = Image.new('RGB', (w, h + 20), (24, 26, 30)); x = 0
    for im in L: c.paste(im, (x, 20)); x += im.width + 4
    ImageDraw.Draw(c).text((3, 1), f'{i} {J[i][:46]}', font=F, fill=(255, 214, 90)); T.append(c)
R_, x, W = [[]], 0, 1900
for t in T:
    if x + t.width > W and R_[-1]: R_.append([]); x = 0
    R_[-1].append(t); x += t.width + 8
C = Image.new('RGB', (W, 276 * len(R_)), (12, 13, 15))
for y, r in enumerate(R_):
    x = 0
    for t in r: C.paste(t, (x, y * 276)); x += t.width + 8
C.save(o, quality=90)
