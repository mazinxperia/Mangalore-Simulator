"""Picture sheet for the user: real photo and our final model.   python show.py <out> <title> <ids>"""
import sys, os, json; from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); o, t, I = sys.argv[1], sys.argv[2], sys.argv[3:]; J = {j['id']: j for j in json.load(open(H + '/../jobs.json', encoding='utf-8'))}; F, F2 = ImageFont.truetype('arialbd.ttf', 22), ImageFont.truetype('arialbd.ttf', 38); h, cw = 318, 950; BP = {'C_Shell_petrol_pump': 2, 'P164': 1, 'P166': 2, 'P046': 0, 'P234': 1, 'C_MRPL_HiQ_petrol_pump': 2, 'C_Indian_Oil_petrol_pump': 1, 'P232': 1, 'P163': 0}
R = (len(I) + 1) // 2; C = Image.new('RGB', (2 * cw + 30, 84 + R * (h + 42)), (18, 20, 24)); d = ImageDraw.Draw(C); d.text((14, 20), t, font=F2, fill=(255, 214, 90))
fit = lambda m, w: (lambda q: q.crop(((q.width - w) // 2, 0, (q.width - w) // 2 + w, h)) if q.width > w else q)(m.resize((int(m.width * h / m.height), h)))
for n, i in enumerate(I):
    D = f'{H}/../work/{i}'; f = json.load(open(D + '/kit/form.json', encoding='utf-8')); k = BP.get(i, f.get('photo') or 0); p = f'{D}/{k}_photo.jpg'; p = p if os.path.exists(p) else J[i]['photos'][0]; x, y = (n % 2) * (cw + 14) + 8, 84 + (n // 2) * (h + 42); d.text((x, y + 2), J[i]['name'][:52], font=F, fill=(235, 238, 242)); C.paste(fit(Image.open(p).convert('RGB'), 468), (x, y + 30)); C.paste(fit(Image.open(D + '/kit/model_photo.jpg').convert('RGB'), 474), (x + 474, y + 30))
C.save(o, quality=91); print(o, C.size)
