"""all buildings on small sheets: photo and model.  python all_sheets.py <folder> [per sheet]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv, A = ['x'], sys.argv[1:]; sys.path.insert(0, HERE); import factory2 as f; from PIL import Image, ImageDraw, ImageFont; F = ImageFont.truetype('arialbd.ttf', 14); L = f.todo([]); n = int(A[1]) if len(A) > 1 else 33; h, w = 200, 316
def cell(i):
    D = f'{f.WORK}/{i}'; p = D + '/kit/compare.jpg'; c = Image.new('RGB', (w * 2 + 4, h + 18), (20, 22, 26)); ImageDraw.Draw(c).text((3, 1), f"{i} {f.JB[i]['name'][:52]}", font=F, fill=(255, 214, 90)); P = [f"{D}/{(f.load(D + '/kit/form.json') or {}).get('photo') or 0}_photo.jpg", D + '/kit/model_photo.jpg']
    for k, q in enumerate(P):
        if os.path.exists(q): m = Image.open(q).convert('RGB'); s = min(w / m.width, h / m.height) if m.width < m.height * 1.3 else max(w / m.width, h / m.height); m = m.resize((int(m.width * s), int(m.height * s))); m = m.crop(((m.width - w) // 2, 0, (m.width - w) // 2 + w, h)) if m.width > w else m; c.paste(m, (k * (w + 4), 18))
    return c
for s in range(0, len(L), n):
    I = L[s:s + n]; C = Image.new('RGB', (3 * (w * 2 + 10), ((len(I) + 2) // 3) * (h + 22)), (6, 6, 8)); [C.paste(cell(i), (k % 3 * (w * 2 + 10), k // 3 * (h + 22))) for k, i in enumerate(I)]; C.save(f'{A[0]}/all{s // n + 1}.jpg', quality=86)
print(len(L), (len(L) + n - 1) // n)
