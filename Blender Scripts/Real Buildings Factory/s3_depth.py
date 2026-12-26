"""Station 3, Depth Anything 3, photo by photo: depth picture and lens"""
import sys, time; sys.path.insert(0, r'D:\AI Models\programs\da3\Depth-Anything-3-main\src'); import numpy as np, torch; from common import *
import matplotlib; matplotlib.use('Agg'); from matplotlib import cm; from PIL import Image; from depth_anything_3.api import DepthAnything3
T = todo('depth', ['trace']); T or sys.exit(); m = DepthAnything3.from_pretrained(MODELS + 'DA3-BASE').to('cuda').eval()
for j in T:
    if not go_on(): break
    t = time.time(); D = folder(j['id']); live(gpu='depth', gpu_id=j['id'])
    try:
        for k in range(len(state(j['id'], 'names')['photos'])):
            with torch.no_grad(): r = m.inference([f'{D}/{k}_photo.jpg'], process_res=1008)
            d = np.asarray(r.depth)[0]; np.savez_compressed(f'{D}/{k}_depth.npz', d=d.astype(np.float32), K=np.asarray(r.intrinsics)[0]); a, b = np.percentile(d, (2, 92)); v = (cm.turbo(1 - np.clip((d - a) / (b - a), 0, 1))[:, :, :3] * 255).astype(np.uint8); Image.fromarray(v).save(f'{D}/{k}_depth.jpg'); live(picture=f'{D}/{k}_depth.jpg')
        mark(j['id'], 'depth', True, t)
    except Exception as e: mark(j['id'], 'depth', False, t, error=str(e)[:200])
