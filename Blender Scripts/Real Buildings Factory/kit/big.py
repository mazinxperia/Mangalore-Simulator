"""photo and quick picture big, side by side.  python big.py out.jpg id:photo ..."""
import sys, os; from PIL import Image
o, L = sys.argv[1], sys.argv[2:]; h = 430; T = []
for q in L:
    i, k = q.split(':'); a = Image.open(f'../work/{i}/{k}_photo.jpg').convert('RGB'); p = f'../work/{i}/kit/quick_photo.jpg'; b = Image.open(p).convert('RGB'); T.append([a.resize((int(a.width * h / a.height), h)), b.resize((int(b.width * h / b.height), h))])
R, x = [[]], 0
for t in T:
    w = t[0].width + t[1].width + 14
    if x + w > 1920 and R[-1]: R.append([]); x = 0
    R[-1].append(t); x += w
C = Image.new('RGB', (1920, len(R) * (h + 8)), (10, 10, 12))
for y, r in enumerate(R):
    x = 0
    for t in r:
        for im in t: C.paste(im, (x, y * (h + 8))); x += im.width + 4
        x += 8
C.save(o, quality=88)
