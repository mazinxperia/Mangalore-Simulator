"""Realism meter: how much detail of every size the wall has, compared with the real photo (1.00 = same as the photo)
python kit/meter.py <ids>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from common import *; sys.path.append(VENV); import numpy as np, cv2
def detail(im):
    """light-dark change in five sizes, from fine grain to big patches; the sky and the ground are left out"""
    im = cv2.resize(im, (900, int(im.shape[0] * 900 / im.shape[1])), interpolation=cv2.INTER_AREA); h = im.shape[0]; im = im[int(h * .12):int(h * .72)]; hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); sky = (hsv[..., 0] > 95) & (hsv[..., 0] < 130) & (hsv[..., 1] > 40) & (hsv[..., 2] > 90); g = np.log1p(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)); flat = cv2.blur(np.abs(g - cv2.GaussianBlur(g, (0, 0), 2)), (41, 41)) > .004; m = ~cv2.dilate(sky.astype(np.uint8), np.ones((9, 9))).astype(bool) & flat; o = []; a = g
    for s in (1, 2, 4, 8, 16): b = cv2.GaussianBlur(g, (0, 0), s); o.append(float(np.abs(a - b)[m].mean())); a = b
    return np.array(o)
if __name__ == '__main__':
    print('%-10s %s' % ('', '   '.join(('fine', 'small', 'medium', 'big', 'huge')))); T = {}
    for i in sys.argv[1:]:
        D = f'{WORK}/{i}'; p = load(D + '/plan.json')['photo']; r = detail(cv2.imread(f'{D}/{p}_photo.jpg'))
        for n, f in (('old', 'model_photo.jpg'), ('kit 1', 'kit/v1_photo.jpg'), ('kit', 'kit/model_photo.jpg')):
            if os.path.exists(f'{D}/{f}'): q = detail(cv2.imread(f'{D}/{f}')) / r; T.setdefault(n, []).append(q); print('%-5s %-6s' % (i, n), '  '.join('%.2f' % x for x in q))
    for n, v in T.items(): print('ALL   %-6s' % n, '  '.join('%.2f' % x for x in np.mean(v, 0)))
