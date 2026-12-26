"""sheet of finished buildings: photo and final picture.  python done.py <out> <from> <to>  (order of the log)"""
import sys, os, re; from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); o, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = [m.group(1) for l in open(H + '/factory2.log', encoding='utf-8', errors='replace') for m in [re.match(r'\d\d:\d\d:\d\d (\S+) ', l)] if m and 'FAILED' not in l][a:b]; F = ImageFont.truetype('arialbd.ttf', 14); T = []
for i in L:
    p = f'{H}/../work/{i}/kit/compare.jpg'
    if os.path.exists(p): m = Image.open(p).convert('RGB'); m = m.resize((int(m.width * 235 / m.height), 235)); c = Image.new('RGB', (m.width, 253), (20, 22, 26)); c.paste(m, (0, 18)); ImageDraw.Draw(c).text((3, 1), i, font=F, fill=(255, 214, 90)); T.append(c)
R, x = [[]], 0
for t in T:
    if x + t.width > 1900 and R[-1]: R.append([]); x = 0
    R[-1].append(t); x += t.width + 6
C = Image.new('RGB', (1900, 257 * len(R)), (8, 8, 10))
for y, r in enumerate(R):
    x = 0
    for t in r: C.paste(t, (x, y * 257)); x += t.width + 6
C.save(o, quality=87); print(len(T), C.size)
