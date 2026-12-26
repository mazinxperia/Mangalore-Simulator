import sys; from common import *; sys.path.append(VENV); from PIL import Image
A = [Image.open(f'{WORK}/{i}/compare.jpg') for i in sys.argv[2:]]; B = [a.resize((1900, int(a.height * 1900 / a.width))) for a in A]; Z = Image.new('RGB', (1900, sum(b.height for b in B) + 8 * len(B))); y = 0
for b in B: Z.paste(b, (0, y)); y += b.height + 8
Z.save(f'{WORK}/{sys.argv[1]}', quality=90)
