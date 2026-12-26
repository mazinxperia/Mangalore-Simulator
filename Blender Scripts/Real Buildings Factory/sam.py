"""SAM 3 on this computer: words -> outlines. All words in one go."""
from common import *
import sys; import numpy as np, torch, cv2; from PIL import Image; from transformers import Sam3Processor, Sam3Model
BASE_W = [('window', 'window'), ('arched window', 'arched window'), ('door', 'door'), ('archway', 'archway'), ('pillar', 'pillar'), ('balcony', 'balcony'), ('railing', 'railing'), ('shop sign', 'shop sign'), ('billboard', 'billboard'), ('logo', 'logo'), ('glass facade', 'glass facade'), ('entrance canopy', 'canopy'), ('air conditioner', 'air conditioner'), ('tiled roof', 'tiled roof'), ('cross', 'cross'), ('statue', 'statue'), ('staircase', 'staircase')]; MASKS = ['building', 'sky', 'tree', 'person', 'vehicle', 'fence']; SMALL = {'window', 'arched window', 'pillar', 'door', 'railing', 'balcony', 'air conditioner', 'statue', 'bar', 'archway', 'shutter'}
COL = {'window': (255, 200, 0), 'arched window': (255, 120, 60), 'door': (200, 0, 200), 'archway': (180, 80, 255), 'pillar': (0, 230, 230), 'balcony': (255, 120, 0), 'railing': (0, 180, 180), 'shop sign': (0, 110, 255), 'billboard': (0, 160, 255), 'logo': (0, 0, 255), 'glass facade': (80, 255, 160), 'canopy': (255, 0, 255), 'bar': (90, 200, 90), 'staircase': (200, 200, 0)}; SAME = {'arched window': 'window', 'billboard': 'shop sign', 'logo': 'logo'}
p = Sam3Processor.from_pretrained(MODELS + 'sam3'); m = Sam3Model.from_pretrained(MODELS + 'sam3', dtype=torch.float16).to('cuda').eval(); TX = {}
def text(ws):
    k = tuple(ws)
    if k not in TX: len(TX) > 60 and TX.clear(); TX[k] = p(text=list(ws), return_tensors='pt', padding=True).to('cuda')
    return TX[k]
def ex(o, n):
    if torch.is_tensor(o): return o.expand(n, *o.shape[1:]) if o.shape[0] == 1 else o
    return type(o)(ex(q, n) for q in o) if isinstance(o, (list, tuple)) else o
def look(im, words, thr=.45, n=9):
    """all words in one go; -> per word: list of (x, y, cut-out mask, score)"""
    import copy; q = p(images=im, return_tensors='pt').to('cuda'); v = m.get_vision_features(pixel_values=q.pixel_values.half()); R = []
    for a in range(0, len(words), n):
        ws = words[a:a + n]; v2 = copy.copy(v); [v2.__setitem__(k, ex(v[k], len(ws))) for k in list(v.keys())]
        for r in p.post_process_instance_segmentation(m(vision_embeds=v2, **text(ws)), threshold=thr, mask_threshold=.5, target_sizes=[im.size[::-1]] * len(ws)):
            L = []
            for z, s in zip(r['masks'].bool(), r['scores'].tolist()):
                ys, xs = z.any(1).nonzero(), z.any(0).nonzero()
                if len(ys): y0, y1, x0, x1 = int(ys[0]), int(ys[-1]) + 1, int(xs[0]), int(xs[-1]) + 1; L.append((x0, y0, z[y0:y1, x0:x1].cpu().numpy().astype(np.uint8), s))
            R.append(L)
    return R
def inter(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[0] + a[2].shape[1], b[0] + b[2].shape[1]), min(a[1] + a[2].shape[0], b[1] + b[2].shape[0]); return int((a[2][y0 - a[1]:y1 - a[1], x0 - a[0]:x1 - a[0]] & b[2][y0 - b[1]:y1 - b[1], x0 - b[0]:x1 - b[0]]).sum()) if x1 > x0 and y1 > y0 else 0
