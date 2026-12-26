import sys; from common import *; sys.path.append(VENV); from PIL import Image, ImageDraw
ids = sys.argv[2:]; w, h = 480, 480; Z = Image.new('RGB', (w * 2 * 2, h * ((len(ids) + 1) // 2)))
for k, i in enumerate(ids):
    for a, f in enumerate(('plan', 'layers')):
        p = f'{WORK}/{i}/{f}.jpg'
        if os.path.exists(p): im = Image.open(p); im.thumbnail((w - 4, h - 4)); Z.paste(im, (k % 2 * 2 * w + a * w, k // 2 * h))
    ImageDraw.Draw(Z).text((k % 2 * 2 * w + 4, k // 2 * h + 4), i, fill=(255, 255, 0))
Z.save(sys.argv[1], quality=88)
