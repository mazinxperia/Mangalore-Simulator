"""photo | old factory | kit way, same view | kit way from the road, one row per building"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from common import *; from PIL import Image, ImageDraw, ImageFont
out, ids = sys.argv[1], sys.argv[2:]; J = {j['id']: j['name'] for j in jobs()}; h = 400; F = lambda s: ImageFont.truetype(r'C:\Windows\Fonts\segoeuib.ttf', s); R = []
for i in ids:
    D = f'{WORK}/{i}'; p = load(D + '/plan.json')['photo']; I = [Image.open(f).convert('RGB') for f in (f'{D}/{p}_photo.jpg', D + '/model_photo.jpg', D + '/kit/model_photo.jpg', D + '/kit/model_eye.jpg')]; I = [x.resize((int(x.width * h / x.height), h), Image.LANCZOS) for x in I]; W = Image.new('RGB', (sum(x.width for x in I) + 18, h + 44), '#14171b'); d = ImageDraw.Draw(W); x0 = 0; d.text((8, 6), J[i], font=F(24), fill='white')
    for x, t in zip(I, ('REAL PHOTO', 'OLD FACTORY', 'NEW KIT WAY', 'NEW, FROM THE ROAD')): W.paste(x, (x0, 44)); d.rectangle((x0, 44, x0 + 8 + 13 * len(t), 72), fill='#14171b'); d.text((x0 + 6, 46), t, font=F(18), fill='#6ee08a' if 'NEW' in t else '#ffffff'); x0 += x.width + 6
    R.append(W)
w = max(r.width for r in R); S = Image.new('RGB', (w, sum(r.height + 8 for r in R)), '#14171b'); y = 0
for r in R: S.paste(r, (0, y)); y += r.height + 8
S.save(out, quality=90); print(S.size)
