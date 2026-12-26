"""Building parts: windows of several kinds, glass fronts with rooms behind, pillars, railings, slats, roofs over entrances, stains. A Frame is one wall: s along it, z up, d in front of it"""
from bk import *; T2 = 2 * math.pi; R = random.Random(3); SH = []
def flat(f, name, outer, holes, d0, d1, mat):
    """wall of any outline with holes of any shape, real thickness"""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = abs(d1 - d0) / 2
    for l in [outer] + holes:
        s = c.splines.new('POLY'); s.points.add(len(l) - 1); s.use_cyclic_u = True; [setattr(q, 'co', (p[0], p[1], 0, 1)) for q, p in zip(s.points, l)]
    o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o); SH.append((o, f, (d0 + d1) / 2, mat))
def finish_sheets(S):
    bpy.context.view_layer.update()
    for o, f, d, m in SH:
        e = bpy.data.meshes.new_from_object(o); n = o.name; bpy.data.objects.remove(o); e.vertices.foreach_set('co', [c for v in e.vertices for c in f.p(v.co.x, v.co.y, d + v.co.z)]); e.materials.clear(); e.materials.append(S[m]); a = e.attributes.new('tint', 'FLOAT', 'FACE'); a.data.foreach_set('value', [.5] * len(e.polygons))
        if f.du.x * f.nn.y - f.du.y * f.nn.x > 0: e.flip_normals()
        e.update(); bpy.context.collection.objects.link(bpy.data.objects.new(n, e))
    SH.clear()
def loop(b, arch, n=14):
    s0, s1, z0, z1 = b
    if not arch: return [(s0, z0), (s1, z0), (s1, z1), (s0, z1)]
    r = min((s1 - s0) / 2, (z1 - z0) * .55); c, m = z1 - r, (s0 + s1) / 2; return [(s0, z0), (s1, z0)] + [(m + (s1 - s0) / 2 * math.cos(math.pi * i / n), c + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
grow = lambda b, g: (b[0] - g, b[1] + g, b[2] - g, b[3] + g); face = lambda f, P: P if f.du.x * f.nn.y - f.du.y * f.nn.x < 0 else P[::-1]
def inside(p, l): return sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(l, l[1:] + l[:1])) % 2 == 1
def tube(M, p, q, r, mat, n=12, r2=None):
    p, q = Vector(p), Vector(q); w = (q - p).normalized(); u = w.orthogonal().normalized(); v = w.cross(u); r2 = r if r2 is None else r2; A = [p + (u * math.cos(T2 * i / n) + v * math.sin(T2 * i / n)) * r for i in range(n)]; B = [q + (u * math.cos(T2 * i / n) + v * math.sin(T2 * i / n)) * r2 for i in range(n)]
    for i in range(n): k = (i + 1) % n; M.face([A[i], A[k], B[k], B[i]], mat)
    M.face(A[::-1], mat); M.face(B, mat)
def turned(M, c, prof, mat, n=14):
    """turned shape: prof = (radius, height)"""
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for i in range(n): a, b = T2 * i / n, T2 * (i + 1) / n; M.face([(c[0] + r0 * math.cos(a), c[1] + r0 * math.sin(a), c[2] + z0), (c[0] + r0 * math.cos(b), c[1] + r0 * math.sin(b), c[2] + z0), (c[0] + r1 * math.cos(b), c[1] + r1 * math.sin(b), c[2] + z1), (c[0] + r1 * math.cos(a), c[1] + r1 * math.sin(a), c[2] + z1)], mat)
def frame4(M, f, s0, s1, z0, z1, w, d0, d1, mat):
    for a, b, c, e in ((s0, s0 + w, z0, z1), (s1 - w, s1, z0, z1), (s0 + w, s1 - w, z0, z0 + w), (s0 + w, s1 - w, z1 - w, z1)): f.block(M, a, b, c, e, d0, d1, mat, .5, True)
def drape(M, f, s0, s1, z0, z1, d, mat, amp=.035):
    """curtain with folds"""
    n = max(6, int((s1 - s0) / .06)); P = [(s0 + (s1 - s0) * i / n, d + amp * math.sin(i * 1.7) + .01 * math.sin(i * .6)) for i in range(n + 1)]
    for (a, x), (b, y) in zip(P, P[1:]): M.face(face(f, [f.p(a, z0, x), f.p(b, z0, y), f.p(b, z1, y), f.p(a, z1, x)]), mat)
def room(M, f, s0, s1, z0, z1, d, lit):
    """a little room behind a window: back wall, floor, ceiling, sometimes a lamp"""
    a, b, c, e, x = s0 - .5, s1 + .5, z0 - .5, z1 + .35, d - R.uniform(1.8, 2.8); w = R.choice(['room_a', 'room_b', 'room_c']); M.face(f.quad(a, b, c, e, x), w)
    for P, m in (([f.p(a, c, d), f.p(b, c, d), f.p(b, c, x), f.p(a, c, x)], 'room_floor'), ([f.p(a, e, d), f.p(b, e, d), f.p(b, e, x), f.p(a, e, x)], 'room_ceil'), ([f.p(a, c, d), f.p(a, c, x), f.p(a, e, x), f.p(a, e, d)], w), ([f.p(b, c, d), f.p(b, c, x), f.p(b, e, x), f.p(b, e, d)], w)): M.face(P, m)
    lit and f.block(M, (a + b) / 2 - .5, (a + b) / 2 + .5, e - .06, e - .02, d - 1.25, d - 1.05, 'lamp')
def win(M, f, q, st, lite=False):
    s0, s1, z0, z1 = b = q['b']; w, h = s1 - s0, z1 - z0; dep = .14; cu = st['curtains']; x = R.random(); light = q.get('light')
    if q.get('arch'):
        flat(f, 'frames', loop(grow(b, .02), 1), [loop(grow(b, -.07), 1)], -dep - .05, -dep + .03, 'frame'); M.face(face(f, [f.p(s, z, -dep) for s, z in loop(b, 1)]), 'glass'); r = min(w / 2, h * .55); n = max(2, round(w / .32))
        for i in range(1, n): s = s0 + w * i / n; u = (s - (s0 + s1) / 2) / (w / 2); f.block(M, s - .014, s + .014, z0, z1 - r + r * math.sqrt(max(0, 1 - u * u)), -dep - .02, -dep + .03, 'frame')
        n = max(2, round(h / .45))
        for i in range(1, n): z = z0 + h * i / n; u = max(0, (z - (z1 - r)) / r); k = w / 2 * math.sqrt(max(0, 1 - u * u)); f.block(M, (s0 + s1) / 2 - k, (s0 + s1) / 2 + k, z - .014, z + .014, -dep - .02, -dep + .03, 'frame')
        room(M, f, s0, s1, z0, z1, -dep - .06, x < .15)
        if st['old'] and not lite: flat(f, 'trims', loop(grow(b, .2), 1), [loop(b, 1)], 0, .09, 'trim'); m = (s0 + s1) / 2; f.block(M, m - .12, m + .12, z1 - .05, z1 + .42, 0, .15, 'trim', .5, True)
        return
    frame4(M, f, s0, s1, z0, z1, .05, -dep - .05, -dep + .06, 'frame'); a, e, c, t = s0 + .05, s1 - .05, z0 + .05, z1 - .05; k = st['kind']
    if h > 1.9 and k != 'large': f.block(M, a, e, t - .47, t - .43, -dep - .04, -dep + .04, 'frame', .5, True); M.face(f.quad(a, e, t - .43, t, -dep), 'glass', R.random()); t -= .47      # small panes on top
    if k == 'louvred':
        for i in range(int((t - c) / .1)): z = c + i * .1; M.face(face(f, [f.p(a, z, -dep - .045), f.p(e, z, -dep - .045), f.p(e, z + .1, -dep + .035), f.p(a, z + .1, -dep + .035)]), 'glass', R.random())
    else:
        n = max(1, min(6, round((e - a) / dict(sliding=.8, hinged=.55, large=1.5).get(k, .8)))); n = max(2, n) if k == 'sliding' and e - a > .8 else n
        for i in range(n): u, v = a + (e - a) * i / n - .012, a + (e - a) * (i + 1) / n + .012; y = -dep + (.022 * (-1) ** i if k == 'sliding' else 0); frame4(M, f, u, v, c, t, .035 if k == 'sliding' else .05, y - .016, y + .016, 'frame'); M.face(f.quad(u + .03, v - .03, c + .03, t - .03, y), 'glass', R.random())
    room(M, f, s0, s1, z0, z1, -dep - .08, x < .12); y = -dep - .16; full = cu == 'closed' and x < .8 or cu == 'half' and x < .25 or bool(light)
    if cu == 'blinds' and x < .8:
        for i in range(int((z1 - z0) * R.choice([.5, .8, 1.]) / .06)): z = z1 - .05 - i * .06; M.face(face(f, [f.p(a, z - .045, y), f.p(e, z - .045, y), f.p(e, z, y - .03), f.p(a, z, y - .03)]), 'blind')
    elif full: m = 'curtain' if R.random() < .75 else 'curtain_b'; g = R.uniform(0, .25) * w; drape(M, f, a, a + (w - g) * .5, z0, z1, y, m); drape(M, f, a + (w - g) * .5 + g, e, z0, z1, y, m)
    elif cu != 'none' and x < .7: m = R.choice(['curtain', 'curtain_b']); g = R.uniform(.12, .3) * w; drape(M, f, a, a + g, z0, z1, y, m); drape(M, f, e - g, e, z0, z1, y, m)
    if st['grills'] and h < 3.2:
        n = max(3, round(w / .13)); [f.block(M, a + (e - a) * i / n - .006, a + (e - a) * i / n + .006, z0 + .02, z1 - .02, -.075, -.063, 'grill') for i in range(1, n)]; [f.block(M, s0, s1, z0 + h * u - .008, z0 + h * u + .008, -.08, -.06, 'grill') for u in (.2, .5, .8)]
    if not st['panel'] and h < 3.4: f.block(M, s0 - .07, s1 + .07, z0 - .07, z0, -.1, .06, 'trim', .5, True)
    if st['shade'] and h < 2.6: f.block(M, s0 - .2, s1 + .2, z1 + .08, z1 + .16, 0, .5, st['wall'], .5, True)
GOODS = ['g_red', 'g_yellow', 'g_blue', 'g_green', 'g_white', 'g_orange', 'g_dark', 'g_pink']
def chair(M, f, s, d, z, mat, back=1):
    f.block(M, s - .21, s + .21, z + .44, z + .48, d - .21, d + .21, mat, .5, True); f.block(M, s - .21, s + .21, z + .5, z + .92, d + back * .19 - .015, d + back * .19 + .015, mat, .5, True); [f.block(M, s + a - .012, s + a + .012, z, z + .44, d + b - .012, d + b + .012, 'metal_dark') for a in (-.18, .18) for b in (-.18, .18)]
def interior(M, f, s0, s1, z0, z1, style, dp=5.5, empty=False):
    """what one sees through a big glass front"""
    e = -dp; w, h = s1 - s0, z1 - z0; A, B = s0 - .02, s1 + .02; bk = 'in_accent' if style in ('food', 'goods', 'cloth') else 'in_wall'
    for P, m in ((f.quad(A, B, z0, z1, e), bk), ([f.p(A, z0 + .012, -.2), f.p(B, z0 + .012, -.2), f.p(B, z0 + .012, e), f.p(A, z0 + .012, e)], 'in_floor'), ([f.p(A, z1 - .01, -.2), f.p(B, z1 - .01, -.2), f.p(B, z1 - .01, e), f.p(A, z1 - .01, e)], 'in_ceil'), ([f.p(A, z0, -.2), f.p(A, z0, e), f.p(A, z1, e), f.p(A, z1, -.2)], 'in_wall'), ([f.p(B, z0, -.2), f.p(B, z0, e), f.p(B, z1, e), f.p(B, z1, -.2)], 'in_wall')): M.face(P, m)
    for i in range(max(1, int(w / 2.1))):
        for k in range(max(1, int(dp / 2.2))): s = s0 + w * (i + .5) / max(1, int(w / 2.1)); d = -1.1 - k * 2.2; f.block(M, s - .3, s + .3, z1 - .05, z1 - .02, d - .3, d + .3, 'lamp')
    if empty or w < 1.2 or h < 2.2: return
    if style == 'food':
        a, b = s0 + w * .12, s1 - w * .12; f.block(M, a, b, z0, z0 + 1.02, e + .9, e + 1.5, 'in_accent', .5, True); f.block(M, a - .05, b + .05, z0 + 1.02, z0 + 1.07, e + .85, e + 1.6, 'wood', .5, True); n = max(1, int((b - a) / 1.35))
        for i in range(n): u, v = a + (b - a) * i / n + .04, a + (b - a) * (i + 1) / n - .04; q = f.quad(u, v, z0 + 1.95, min(z1 - .15, z0 + 2.65), e + .12); M.face(q, 'menu', .5, [(i % 3 / 3, 0), ((i % 3 + 1) / 3, 0), ((i % 3 + 1) / 3, 1), (i % 3 / 3, 1)])
        n = max(1, int(w / 1.9))
        for i in range(n):
            s = s0 + w * (i + .5) / n + R.uniform(-.1, .1)
            for d in (-.95, -2.6)[:1 if dp < 4.5 else 2]: f.block(M, s - .35, s + .35, z0 + .72, z0 + .75, d - .35, d + .35, 'wood', .5, True); f.block(M, s - .03, s + .03, z0, z0 + .72, d - .03, d + .03, 'metal_dark'); chair(M, f, s - .52, d, z0, 'in_seat', R.choice([1, -1])); chair(M, f, s + .52, d, z0, 'in_seat', R.choice([1, -1]))
            c = f.p(s, z1 - .95, -.95); tube(M, (c[0], c[1], c[2] + .2), (c[0], c[1], z1), .008, 'metal_dark', 5); turned(M, c, [(.16, 0), (.13, .12), (.03, .2)], 'in_accent', 12); turned(M, (c[0], c[1], c[2] + .01), [(0, 0), (.12, .001)], 'lamp', 12)
    elif style in ('goods', 'cloth'):
        for d in [e + .35] + [x for x in (-1.6, -3.1) if x > e + 1.4]:
            low = d > e + 1; hh = 1.35 if low else min(2.2, h - .3)
            for l in range(int(hh / .42)):
                z = z0 + .12 + l * .42; f.block(M, s0 + .3, s1 - .3, z - .02, z, d - .2, d + .2, 'in_shelf', .5, True); s = s0 + .34
                while s < s1 - .5: u = R.uniform(.12, .34) if style == 'goods' else R.uniform(.05, .1); v = R.uniform(.16, .33); f.block(M, s, s + u, z, z + v, d - .15, d + R.uniform(.08, .16), R.choice(GOODS), .5, True); s += u + (.01 if style == 'goods' else .03)
    else:
        m = (s0 + s1) / 2; f.block(M, m - 1.1, m + 1.1, z0, z0 + 1.05, e + 1.0, e + 1.6, 'wood', .5, True); f.block(M, m - 1.2, m + 1.2, z0 + 1.05, z0 + 1.1, e + .95, e + 1.7, 'in_wall', .5, True)
        for i in range(max(1, int(w / 2.6))): s = s0 + .9 + i * 2.6; f.block(M, s - .7, s + .7, z0 + .1, z0 + .45, -1.9, -1.2, 'in_seat', .5, True); f.block(M, s - .7, s + .7, z0 + .45, z0 + .85, -1.95, -1.8, 'in_seat', .5, True)
def glass_front(M, f, b, style, step=None, dp=5.5, sp=None):
    """big glass front: bars, panes a hair out of line, a real room on every floor"""
    s0, s1, z0, z1 = b; w, h = s1 - s0, z1 - z0; nx = max(2, round(w / (step or 1.3))) if w > 1.6 else 1; fl = max(1, round(h / 3.7)); H = h / fl; Z = [z0]
    for i in range(fl): Z += ([z0 + H * i + min(.95, H * .32)] if H > 2.3 else []) + ([z0 + H * (i + 1) - .55] if fl > 1 else []) + [z0 + H * (i + 1)]
    for i in range(nx + 1): s = s0 + w * i / nx; f.block(M, max(s0, s - .032), min(s1, s + .032), z0, z1, -.17, .03, 'mull', .5, True)
    for z in Z: f.block(M, s0, s1, max(z0, z - .032), min(z1, z + .032), -.17, .02, 'mull', .5, True)
    for a, c in zip(Z, Z[1:]):
        for i in range(nx): t, t2 = R.uniform(-.005, .005), R.uniform(-.004, .004); u, v = s0 + w * i / nx, s0 + w * (i + 1) / nx; M.face(face(f, [f.p(u, a, -.07), f.p(v, a, -.07 + t), f.p(v, c, -.07 + t + t2), f.p(u, c, -.07 + t2)]), sp if sp and c - a < 1.25 and a > .3 else 'glass_f', R.random())      # low rows of a tall front are closed coloured panels
    for i in range(fl):
        a, c = z0 + H * i, z0 + H * (i + 1); interior(M, f, s0, s1, a, c - (.5 if fl > 1 else 0), style if i == 0 or style in ('goods', 'cloth') else 'lobby', dp); fl > 1 and f.block(M, s0, s1, c - .5, c - .02, -dp, -.19, 'slab', .5, True)
def pillar(M, f, q, old, mat='trim'):
    s0, s1, z0, z1 = q['b']; w = min(1.3, max(.26, s1 - s0)); m, h = (s0 + s1) / 2, z1 - z0
    if old:
        r = w * .36; [f.block(M, m - w * a, m + w * a, z0 + b, z0 + c, 0, w * e, mat, .5, True) for a, b, c, e in ((.56, 0, h * .06, .62), (.5, h * .06, h * .09, .54), (.46, h * .90, h * .93, .5), (.52, h * .93, h * .965, .58), (.6, h * .965, h, .68))]; n = 10; pt = lambda i, z, k: f.p(m + r * k * math.cos(math.pi * i / n), z, .06 + r * k * 1.15 * math.sin(math.pi * i / n)); za, zb = z0 + h * .09, z0 + h * .90
        for i in range(n): M.face(face(f, [pt(i + 1, za, 1), pt(i, za, 1), pt(i, zb, .88), pt(i + 1, zb, .88)]), mat)
        for i in range(8): a = math.pi * (i + .5) / 8; c = Vector(f.p(m + r * 1.1 * math.cos(a), z0 + h * .885, .06 + r * 1.2 * math.sin(a))); tube(M, c - Vector((0, 0, h * .035)), c + Vector((0, 0, h * .03)), w * .05, mat, 6, w * .11)
    else: f.block(M, m - w / 2, m + w / 2, z0, z1, 0, min(.6, max(.22, q.get('r', 0) or .28)), mat, .5, True)
def rail(M, f, s0, s1, z0, z1, d, old, mat='metal'):
    h = z1 - z0
    if s1 - s0 < .5: return
    if old:
        f.block(M, s0, s1, z0, z0 + h * .13, d - .3, d, 'trim', .5, True); f.block(M, s0 - .04, s1 + .04, z1 - h * .14, z1, d - .34, d + .05, 'trim', .5, True); n = max(2, int((s1 - s0) / .27)); k = h * .73
        for i in range(n):
            s = s0 + (s1 - s0) * (i + .5) / n; c = f.p(s, z0 + h * .13, d - .15)
            if i % 9 == 8: f.block(M, s - .13, s + .13, z0 + h * .1, z1 - h * .1, d - .3, d + .02, 'trim', .5, True); continue
            turned(M, c, [(.075, 0), (.075, k * .1), (.045, k * .16), (.092, k * .38), (.05, k * .72), (.045, k * .82), (.075, k * .9), (.075, k)], 'trim', 8)
    else: f.block(M, s0, s1, z1 - .05, z1, d - .06, d, mat, .5, True); f.block(M, s0, s1, z0 + .06, z0 + .1, d - .05, d - .01, mat, .5, True); n = int((s1 - s0) / .13); [f.block(M, s0 + (s1 - s0) * i / n - .01, s0 + (s1 - s0) * i / n + .01, z0 + .08, z1 - .03, d - .04, d - .02, mat) for i in range(n + 1)]
def statue(M, f, q):
    s0, s1, z0, z1 = q['b']; m, h = (s0 + s1) / 2, z1 - z0; c = f.p(m, z0, .35); f.block(M, m - h * .2, m + h * .2, z0 - .02, z0 + h * .1, 0, .7, 'trim', .5, True); k = h * .9; c = (c[0], c[1], z0 + h * .1); turned(M, c, [(k * .17, 0), (k * .15, k * .1), (k * .125, k * .45), (k * .15, k * .62), (k * .15, k * .74), (k * .06, k * .82), (k * .05, k * .84), (k * .075, k * .9), (k * .07, k * .97), (0, k)], 'stone', 12); u = Vector((f.nn.x, f.nn.y, 0))
    for a in (-1, 1): p = Vector(c) + Vector((f.du.x, f.du.y, 0)) * a * k * .13 + Vector((0, 0, k * .74)); tube(M, p, p + u * k * .15 - Vector((f.du.x, f.du.y, 0)) * a * k * .03 - Vector((0, 0, k * .19)), k * .045, 'stone', 8, k * .03)
def cross(M, f, q): s0, s1, z0, z1 = q['b']; m, h, w = (s0 + s1) / 2, z1 - z0, max(.09, (z1 - z0) * .07); f.block(M, m - w, m + w, z0 - .5, z1, -.1 - w, -.1 + w, 'cross', .5, True); f.block(M, m - h * .3, m + h * .3, z0 + h * .6, z0 + h * .6 + 2 * w, -.1 - w, -.1 + w, 'cross', .5, True)
def ac(M, f, s, z): f.block(M, s - .42, s + .42, z, z + .6, .08, .42, 'ac', .5, True); f.block(M, s - .36, s + .12, z + .06, z + .54, .42, .43, 'dark'); [f.block(M, s - .36, s + .12, z + .06 + i * .06, z + .07 + i * .06, .43, .44, 'ac') for i in range(8)]; tube(M, f.p(s + .3, z, .1), f.p(s + .3, z - 2.4, .04), .02, 'ac', 6); [f.block(M, s + a - .02, s + a + .02, z - .05, z, 0, .4, 'metal_dark') for a in (-.3, .3)]
def shutter(M, f, b): s0, s1, z0, z1 = b; f.block(M, s0, s1, z1 - .32, z1, -.12, .12, 'shutter', .5, True); M.face(f.quad(s0, s1, z0, z1 - .3, -.1), 'shutter'); [f.block(M, a - .04, a + .04, z0, z1 - .3, -.14, -.02, 'metal_dark') for a in (s0 + .04, s1 - .04)]; f.block(M, s0, s1, z0, z0 + .1, -.12, -.06, 'metal_dark')
def steps(M, f, b): s0, s1, z0, z1 = b; n = max(2, min(9, round(max(.32, z1 - max(0, z0)) / .16))); [f.block(M, s0, s1, 0, .16 * (i + 1), 0, .3 * (n - i), 'steps', .5, True) for i in range(n)]
def stain(M, f, s0, s1, z1, h, holes, mat, d=.005, up=False, step=2.6):
    """dirt picture from the edge downwards (or from the ground upwards)"""
    s = s0
    while s < s1 - .25:
        e = min(s1, s + step * R.uniform(.7, 1.15)); hh = h * R.uniform(.6, 1.1); a, b = (z1, z1 + hh) if up else (z1 - hh, z1); u0 = R.random(); k = (e - s) / step
        for x0, x1, y0, y1 in cuts((s, e, a, b), holes): U = lambda x: u0 + (x - s) / (e - s) * k; V = lambda y: (y - a) / (b - a); M.face(f.quad(x0, x1, y0, y1, d), mat, .5, [(U(x0), V(y0)), (U(x1), V(y0)), (U(x1), V(y1)), (U(x0), V(y1))] if f.du.x * f.nn.y - f.du.y * f.nn.x < 0 else [(U(x1), V(y0)), (U(x0), V(y0)), (U(x0), V(y1)), (U(x1), V(y1))])
        s = e
