"""photo | model | from the road, one picture per building"""
import sys; from common import *; sys.path.append(VENV); from PIL import Image, ImageDraw, ImageFont
def sheet(i, h=620):
    D = f'{WORK}/{i}'; P = load(D + '/plan.json'); A = [Image.open(f) for f in (f"{D}/{P['photo']}_photo.jpg", D + '/model_photo.jpg', D + '/model_eye.jpg') if os.path.exists(f)]; A = [a.resize((int(a.width * h / a.height), h), Image.LANCZOS) for a in A]; Z = Image.new('RGB', (sum(a.width for a in A) + 10 * (len(A) - 1), h + 44), '#15181b'); x = 0; f = ImageFont.truetype('segoeuib.ttf', 24); d = ImageDraw.Draw(Z)
    for a, t in zip(A, ('REAL PHOTO', 'MODEL, same view', 'MODEL, from the road')): Z.paste(a, (x, 44)); d.text((x + 10, 6), (P['name'] + '  |  ' if x == 0 else '') + t, font=f, fill='white'); x += a.width + 10
    Z.save(D + '/compare.jpg', quality=90); return D + '/compare.jpg'
if __name__ == '__main__': [print(sheet(i)) for i in sys.argv[1:]]
