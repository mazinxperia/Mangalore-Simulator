"""Station 1, SAM 3: words -> outlines of parts, plus masks (building, sky, plants, people, vehicles)"""
import sys, time; import numpy as np, torch, cv2; from PIL import Image; from transformers import Sam3Processor, Sam3Model; from common import *
PARTS = {'window': (255, 200, 0), 'arched window': (255, 120, 60), 'door': (200, 0, 200), 'archway': (180, 80, 255), 'pillar': (0, 230, 230), 'balcony': (255, 120, 0), 'railing': (0, 180, 180), 'shop sign': (0, 110, 255), 'billboard': (0, 160, 255), 'logo': (0, 0, 255), 'glass facade': (80, 255, 160), 'canopy': (255, 0, 255), 'entrance canopy': (255, 0, 255), 'louver': (90, 200, 90), 'air conditioner': (120, 255, 255), 'tiled roof': (40, 80, 200), 'dome': (200, 200, 60), 'cross': (60, 60, 255), 'statue': (220, 220, 220), 'staircase': (160, 160, 255), 'fuel dispenser': (255, 60, 160)}
MASKS = ['building', 'sky', 'tree', 'person', 'vehicle', 'fence']
T = todo('trace'); p = Sam3Processor.from_pretrained(MODELS + 'sam3'); m = Sam3Model.from_pretrained(MODELS + 'sam3', dtype=torch.float16).to('cuda').eval(); X = {w: p(text=w, return_tensors='pt').to('cuda') for w in list(PARTS) + MASKS}
for j in T:
    if not go_on(): break
    t = time.time(); D = folder(j['id']); n = 0; live(gpu='trace', gpu_id=j['id'])
    try:
        for k, f in enumerate(j['photos']):
            im = Image.open(f).convert('RGB'); im.thumbnail((1600, 1600)); V = np.array(im)[:, :, ::-1].copy(); L = []; M = {}
            with torch.no_grad():
                q = p(images=im, return_tensors='pt').to('cuda'); v = m.get_vision_features(pixel_values=q.pixel_values.half())
                for w, x in X.items():
                    r = p.post_process_instance_segmentation(m(vision_embeds=v, **x), threshold=.45, mask_threshold=.5, target_sizes=[im.size[::-1]])[0]; Z = r['masks'].cpu().numpy().astype(np.uint8); S = r['scores'].tolist()
                    if w in MASKS:
                        if w == 'building' and len(Z):      # the main building: big, near the middle
                            H, W = Z[0].shape; c = [z.sum() * (1.2 - abs(np.nonzero(z.any(0))[0].mean() / W - .5)) * s if z.any() else 0 for z, s in zip(Z, S)]; M[w] = Z[int(np.argmax(c))]
                        elif len(Z): M[w] = Z.max(0)
                        continue
                    for z, s in zip(Z, S):
                        c, _ = cv2.findContours(z, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                        if not c: continue
                        c = max(c, key=cv2.contourArea)
                        if cv2.contourArea(c) < 60: continue
                        e = cv2.approxPolyDP(c, .006 * cv2.arcLength(c, True), True)[:, 0]; L.append(dict(what='canopy' if w == 'entrance canopy' else w, score=round(s, 2), outline=e.tolist())); V[z > 0] = (V[z > 0] * .62 + np.array(PARTS[w]) * .38).astype(np.uint8); cv2.polylines(V, [e], True, PARTS[w], 2, cv2.LINE_AA)
            lab = np.zeros(im.size[::-1], np.uint8)
            for b, w in enumerate(MASKS): lab |= (M[w] << b).astype(np.uint8) if w in M else 0
            cv2.imwrite(f'{D}/{k}_mask.png', lab); im.save(f'{D}/{k}_photo.jpg', quality=92); cv2.imwrite(f'{D}/{k}_trace.jpg', V, [1, 85]); dump(dict(photo=f, size=im.size, parts=L), f'{D}/{k}_parts.json'); n += len(L); live(picture=f'{D}/{k}_trace.jpg')
        mark(j['id'], 'trace', True, t, parts=n, photos=len(j['photos']))
    except Exception as e: mark(j['id'], 'trace', False, t, error=str(e)[:200])
