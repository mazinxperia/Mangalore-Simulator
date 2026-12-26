"""Rain simulator: thousands of drops run down a wall. They take dust along, leave it where they slow down, run along window sills, drip off ledges.
After many monsoons that gives the dark streaks and the green-black mould of a real wall (idea: Dorsey and others, Flow and Changes in Appearance, 1996)."""
import numpy as np
def soft(a, k, ax):
    if k < 1: return a
    c = np.cumsum(np.pad(a, [(k + 1, k) if i == ax else (0, 0) for i in range(2)], mode='edge'), axis=ax); n = a.shape[ax]; return (np.take(c, np.arange(2 * k + 1, 2 * k + 1 + n), axis=ax) - np.take(c, np.arange(0, n), axis=ax)) / (2 * k + 1)
def cloud(h, w, step, g):
    """soft uneven values 0..1, patches of about 'step' pixels"""
    a = g.random((int(h / step) + 3, int(w / step) + 3)); y, x = np.arange(h) / step, np.arange(w) / step; i, j = y.astype(int), x.astype(int); u, v = (y - i)[:, None], (x - j)[None]; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (a[i][:, j] * (1 - v) + a[i][:, j + 1] * v) * (1 - u) + (a[i + 1][:, j] * (1 - v) + a[i + 1][:, j + 1] * v) * u
def rain(W, H, holes, ledges, age, seed=1, ppm=22):
    """W, H in metres; holes = (x0, x1, z0, z1); ledges = (x0, x1, z, depth) -> picture (rows from the top) with see-through dirt"""
    ppm = min(ppm, 1900 / max(W, H)); g = np.random.default_rng(seed); w, h = max(8, int(W * ppm)), max(8, int(H * ppm)); X = lambda x: int(np.clip(x * ppm, 0, w - 1)); Y = lambda z: int(np.clip((H - z) * ppm, 0, h - 1)); D = np.zeros((h, w), np.float32); hole = np.zeros((h, w), bool); sill = {}; led = {}
    for a, b, c, d in holes: hole[Y(d):Y(c) + 1, X(a):X(b) + 1] = True; sill.setdefault(min(h - 1, Y(c) + 1), []).append((X(a), X(b)))
    for a, b, z, d in ledges: led.setdefault(Y(z), []).append((X(a), X(b), d))
    rough = .35 + 1.3 * cloud(h, w, 1.6 * ppm, g) * cloud(h, w, .35 * ppm, g) * 2; many = np.clip(cloud(1, w, 1.1 * ppm, g)[0] * 1.6 - .35, .05, 1) * (.3 + .7 * cloud(1, w, .22 * ppm, g)[0]) ** 2; p = many / many.sum(); n = int(w * 9); x = g.choice(w, n, p=p).astype(np.float32); load = g.gamma(1.6, .5, n).astype(np.float32); life = g.exponential(3.4 * ppm, n) + .4 * ppm; drift = np.zeros(n, np.float32); on = np.ones(n, bool)
    for y in range(h):
        if y in sill:      # under a window: water collects on the sill and runs off mostly at its ends
            for a, b in sill[y]:
                m = max(3, int((b - a) * 2.2)); e = g.random(m) < .55; q = np.where(e, np.where(g.random(m) < .5, a, b) + g.normal(0, .05 * ppm, m), g.uniform(a, b, m)); x = np.concatenate([x, q.astype(np.float32)]); load = np.concatenate([load, g.gamma(1.3, .62, m).astype(np.float32)]); life = np.concatenate([life, y + g.exponential(1.1 * ppm, m) + .15 * ppm]); drift = np.concatenate([drift, np.zeros(m, np.float32)]); on = np.concatenate([on, np.ones(m, bool)])
        for a, b, d in led.get(y, []): i = on & (x >= a) & (x <= b); on[i & (g.random(len(x)) < min(.93, .5 + d))] = False; k = int((b - a) * 1.2); x = np.concatenate([x, g.uniform(a, b, k).astype(np.float32)]); load = np.concatenate([load, g.gamma(1.2, .4, k).astype(np.float32)]); life = np.concatenate([life, y + g.exponential(.7 * ppm, k)]); drift = np.concatenate([drift, np.zeros(k, np.float32)]); on = np.concatenate([on, np.ones(k, bool)])
        on &= life > y
        if y % 40 == 0 and len(x) > 4 * n: x, load, life, drift, on = [q[on] for q in (x, load, life, drift, on)]
        drift = drift * .8 + g.normal(0, .045, len(x)).astype(np.float32); x = np.clip(x + drift, 0, w - 1); i = np.where(on)[0]; xi = x[i].astype(int); free = ~hole[y, xi]; np.add.at(D[y], xi[free], load[i][free] * rough[y, xi[free]])
    D = soft(soft(D, max(1, int(.10 * ppm)), 0), 1 if ppm > 9 else 0, 1); up = (np.arange(h)[::-1] / ppm)[:, None]; dn = (np.arange(h) / ppm)[:, None]; c1, c2 = cloud(h, w, 1.3 * ppm, g), cloud(h, w, .3 * ppm, g)
    foot = np.clip(1.15 - up / (.35 + 1.1 * c1), 0, 1) * (.35 + .65 * c2); head = np.clip(1.1 - dn / (.25 + 1.3 * c1 * c2 * 2), 0, 1) * (.3 + .7 * c2); m_ = .5 * cloud(h, w, 2.9 * ppm, g) + .3 * cloud(h, w, 1.13 * ppm, g) + .2 * cloud(h, w, .41 * ppm, g); damp = np.clip((m_ - .60) * 3.2, 0, 1) * (.4 + .6 * soft(cloud(h, w, .17 * ppm, g), max(1, int(.4 * ppm)), 0))
    s = 1 - np.exp(-D * .045 * (.4 + 1.25 * age)); mould = np.clip(head * (.25 + .75 * age) + damp * max(0, age - .3) * .75, 0, 1); soil = foot * (.3 + .55 * age); al = 1 - (1 - .80 * s) * (1 - .78 * mould) * (1 - .62 * soil); al = np.clip(al * (.45 + .5 * age), 0, .88); t = s + mould + soil + 1e-4; col = (s[..., None] * np.array([.24, .225, .19]) + mould[..., None] * np.array([.115, .125, .095]) + soil[..., None] * np.array([.36, .285, .20])) / t[..., None]; al[hole] = 0
    return np.dstack([col, al]).astype(np.float32)
if __name__ == '__main__':
    import time; t = time.time(); a = rain(40, 20, [(3 + i * 4, 5.2 + i * 4, 2 + k * 3.6, 3.5 + k * 3.6) for i in range(9) for k in range(5)], [(0, 40, 8.9, .3)], .8); print(a.shape, round(time.time() - t, 1), 's'); from PIL import Image; b = np.array([.86, .82, .72]); Image.fromarray((np.clip(b * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:], 0, 1) * 255).astype('uint8')).save('rain_test.png')
