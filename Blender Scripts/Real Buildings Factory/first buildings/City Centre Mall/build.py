"""City Centre Mall, Hampankatta, built from the measured plan (measured.json). x = along the front from north to south, y = into the building, z up; 0,0 = north corner of the glass front.
blender -b --python build.py -- [parts]"""
import sys, os, json, math, random; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(D), r'D:\AI Models']
from bk import *; from status import say; from mathutils import Vector, Matrix; R = random.Random(7); J = json.load(open(D + '/measured.json')); g = J['g']; SG = D + '/signs/'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; W = lambda u: g['dW'] + g['sW'] * u; say('Blender', 'working', 'building walls and glass', .15)
TER, LOW = -1.5, -3.9; zG, zE, zB, zU, uB, uU = g['zG'], g['zE'], g['zB'], g['zU'], g['uB'], g['uU']; T0, T1 = g['uT0'], g['uT1']; vt = W(T0) - g['pT']; TL = T1 - T0; YB = 45.
GF = Frame((0, 0), (1, 0), (0, -1)); GL = Frame((0, 0), (0, 1), (-1, 0)); GR = Frame((53.3, 0), (0, 1), (1, 0)); BW = Frame((0, W(0)), (1, g['sW']), (g['sW'], -1)); BL = Frame((uB, 0), (0, 1), (-1, 0)); TF = Frame((T0, vt), (1, 0), (0, -1)); TS = Frame((T0, vt), (0, 1), (-1, 0)); TR = Frame((T1, vt), (0, 1), (1, 0)); RS = Frame((T1, 0), (0, 1), (1, 0))
# ---- 1 the big volumes (also what stands behind the cladding)
V = Mesh('volumes'); V.box(.9, 22.1, .9, W(0), TER, zG - .8, 'core'); V.box(22.1, 53.2, .1, W(40), zE + .25, zG - .8, 'core'); V.box(.05, 53.25, .05, W(0), zG - .8, zG - .7, 'terrace')
V.box(uB + .1, uU, W(uB) + .15, 38, TER - 2.4, zB - 1., 'core'); V.box(uB + .1, uU, W(uB) + .15, 38, zB - 1, zB - .95, 'deck'); V.box(uU + .1, T1 - .1, W(uU) + .3, YB, TER - 2.4, zU - .3, 'core')
pol = [(uB, 38), (98, 40), (98.3, 60.5), (99.2, 75.8), (91.9, 82.5), (69.8, 87.4), (40.5, 121.4), (34.3, 124), (26.7, 116.8), (18.9, 102.3), (14.8, 79), (uB, 78)]
def prism(M, P, z0, z1, side, top):
    n = len(P); M.face([(x, y, z1) for x, y in P], top)
    for i in range(n): a, b = P[i], P[(i + 1) % n]; M.face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], side, R.random())
prism(V, pol, -6, 28.4, 'plaster_old', 'deck'); V.box(uB + .3, 30, 40, 76, 28.4, 33.2, 'plaster_old'); V.box(uB - .1, 30.4, 39.8, 76.2, 33.2, 33.5, 'plaster_old'); V.box(uU, T1, W(uU) + .1, YB + .3, zU - .3, zU - .1, 'roof_white')
for x in (1, 11, 20.5): V.box(x, x + .8, 39.2, 40.1, zB - 1, 33.2, 'plaster_old')
for x0, x1 in ((2.2, 10.6), (12.2, 20)): V.box(x0, x1, 39.7, 39.95, zB - 1, 31.8, 'dark')
for x, y in ((40, 52), (46, 52), (52, 52), (43, 57), (49, 57)): V.box(x, x + 4.6, y, y + 4.2, 28.4, 32.4, 'concrete')
V.box(30.6, 31, 45, 76, 28.4, 29.6, 'plaster_old'); V.box(60, 75, 60, 75, 28.4, 32.5, 'plaster_old')
# ---- 2 cladding
P = Mesh('glass front'); C = 2.05; US = lines(0, 53.3, C); ZR = [-1.45, .87, 2.48, 4.68, 6.88, 8.87, 11.1, 13.1, 15.3, 17.32, 19.55, zG]; hl = [(24.6, 34.85, 17.32, 19.55), (0, 5.72, 13.1, 15.3), (17.05, 20.6, 13.1, 15.3), (0, 22.15, .87, 2.48)]
panels(P, GF, lines(0, 22.15, C), ZR[:5], 'mint', [h for h in hl if h[3] < 5]); panels(P, GF, US, [zE] + ZR[5:], 'mint', hl[:3] + [(0, 22.15, 0, 8)]); panels(P, GF, lines(0, 22.15, C), [6.88, ZR[5]], 'mint'); LS = lines(0, W(0), C)
panels(P, GL, LS, ZR, 'mint', [(0, 2.9, 13.1, 15.3), (2.3, 3.1, 17.32, 19.3), (0, 6, .87, 2.48)]); panels(P, GR, lines(0, W(53.3), C), [zE] + ZR[5:], 'mint')
window(P, GF, 24.6, 34.85, 17.32, 19.55, 5, 1, inside='blind', back=.03, glass='glass_clear'); window(P, GF, .02, 5.72, 13.1, 15.3, 3, 1, inside='blind', back=.03, glass='glass_clear'); window(P, GF, 17.05, 20.6, 13.1, 15.3, 2, 1, inside='blind_brown', back=.03, glass='glass_clear'); window(P, GL, .02, 2.9, 13.1, 15.3, 1, 1, inside='blind', back=.03, glass='glass_clear'); window(P, GL, 2.3, 3.1, 17.32, 19.3, 1, 1, inside='blind', back=.03, glass='glass_clear'); window(P, GF, .02, 22.1, .87, 2.48, 11, 1, inside='room_warm', depth=.1); window(P, GL, .02, 6, .87, 2.48, 3, 1, inside='room_warm')
for f, a, b in ((GF, -.06, 53.36), (GL, 0, W(0)), (GR, 0, W(53.3))): f.block(P, a, b, zG, zG + .18, -.35, .12, 'blue_cap', .5, True)
GF.block(P, 22.15, 53.3, zE - .1, zE, -.6, .07, 'alu_dark'); P.box(22.15, 53.3, .02, W(53.3), zE - .06, zE + .02, 'soffit')
B = Mesh('blue walls'); BZ = lambda a, b: lines(a, b, 1.12); BS = lines(uB, T0 + .2, 2.24); ZL = BZ(TER - 2.3, zB); panels(B, BW, lines(uB, 0, 2.24), ZL, 'blue'); panels(B, BW, lines(0, uU, 2.24), BZ(zG - .8, zB), 'blue'); panels(B, BW, lines(uU, T0 + .1, 2.24), BZ(zG - .8, zU), 'blue', [(0, 53.3, 0, zG - .8)])
showc = [(55.2, 60.3, TER, 2.3), (64, 69.6, TER, 2.), (73, 79, TER, 2.), (79.5, 90.2, TER, 1.9)]; panels(B, BW, lines(53.4, T0 + .1, 2.24), BZ(TER - .1, zG - .8), 'blue', showc); panels(B, BW, lines(T0 + .1, T1 + 2.2, 2.24), BZ(TER - 2.4, g['zTb'] + .1), 'blue', showc)
panels(B, BL, lines(W(uB), 14.03, 2.24), ZL, 'blue'); panels(B, BL, lines(14.03, 38, 2.24), BZ(TER - 2.3, 16.1), 'blue'); UW = Frame((uU, 0), (0, 1), (-1, 0)); panels(B, UW, lines(W(uU), 27, 2.24), BZ(zB - 1, zU), 'blue'); panels(B, RS, lines(W(T1), YB, 2.24), BZ(TER - 2.4, zU), 'blue')
BW.block(B, uB, uU, zB, zB + .15, -.4, .1, 'blue_cap', .5, True); BL.block(B, W(uB), 38, zB, zB + .15, -.4, .1, 'blue_cap', .5, True); BW.block(B, uU, T0, zU, zU + .18, -.5, .1, 'blue_cap', .5, True)
B.box(uU, uU + .5, 27, YB, zU - 3.2, zU, 'plaster_old'); [B.box(uU, uU + .5, y, y + .6, zB - 1, zU - 3, 'plaster_old') for y in (31, 36, 41)]; B.box(uU + 1, uU + 1.2, 27, YB, zB - 1, zU - 3, 'dark')
# side wing with dark window grids
WS = Frame((-6.58, 0), (0, 1), (-1, 0)); WF = Frame((-6.58, 14.03), (1, 0), (0, -1)); y0, y1, z0, z1 = 14.03, 38.24, 16.08, 29.87; op = [(y0 + 1.3 + i * 7.7, y0 + 1.3 + i * 7.7 + 6.6, z0 + 1. + k * 4.35, z0 + 1. + k * 4.35 + 3.3) for i in range(3) for k in range(3)]
panels(B, WS, lines(y0, y1, 1.21), lines(z0, z1, 1.15), 'beige', op); panels(B, WF, [0, 1.75], BZ(z0, z1), 'blue'); B.box(-6.58, uB, y0, y1, z0 - .1, z0, 'soffit'); B.box(-6.6, uB, y0, y1, z1 - .2, z1, 'deck'); B.box(-5.5, uB, y0, y1, z0, z1, 'dark'); [window(B, WS, *o, 5, 2, depth=.5, bar=.07, inside='dark') for o in op]
# sign tower
TW = Mesh('sign tower'); a, b, m1, m2 = g['o1'], TL - g['o2'], g['m1'], g['m2']; rw = [(g[f'r{i}b'], g[f'r{i}a']) for i in range(1, 7)]; th = (b - a); c3 = [(a, a + .29 * th), (a + .345 * th, a + .655 * th), (a + .71 * th, b)]
OP = [(a, m1, *rw[0]), (m2, b, *rw[0])] + [(x, y, *rw[1]) for x, y in c3] + [(a, b, *r) for r in rw[2:]]; zt, zb = g['zT'], g['zTb']; ZT = lines(zb, zt, 1.07); panels(TW, TF, lines(0, TL, 1.136), ZT, 'beige', OP, tilt=.002); dT = W(T0) - vt
panels(TW, TS, lines(0, dT, 1.2), ZT, 'beige', tilt=.002); panels(TW, TR, lines(0, dT + 1.5, 1.2), ZT, 'beige', tilt=.002); TW.box(T0, T1, vt, vt + dT + 1.4, zb - .06, zb, 'soffit'); TW.box(T0 - .05, T1 + .05, vt - .05, vt + dT + 1.5, zt, zt + .12, 'beige_cap'); TW.box(T0 + .1, T1 - .1, vt + .8, vt + dT + 1.4, zb, zt, 'core')
for s0, s1, q0, q1 in OP:
    for f in ([TF.p(s0, q0, 0), TF.p(s0, q0, -.7), TF.p(s0, q1, -.7), TF.p(s0, q1, 0)], [TF.p(s1, q0, -.7), TF.p(s1, q0, 0), TF.p(s1, q1, 0), TF.p(s1, q1, -.7)], [TF.p(s0, q0, 0), TF.p(s1, q0, 0), TF.p(s1, q0, -.7), TF.p(s0, q0, -.7)], [TF.p(s0, q1, -.7), TF.p(s1, q1, -.7), TF.p(s1, q1, 0), TF.p(s0, q1, 0)]): TW.face(f, 'beige_in')
# penthouse on the glass front
H = Mesh('penthouse'); PF = Frame((g['uP0'], g['vP']), (1, g['rP']), (g['rP'], -1)); L_ = g['uP1'] - g['uP0']; zr = zG - .75; pw = 1.; bay = (L_ - pw) / 5; PL = Frame((g['uP0'], g['vP']), (0, 1), (-1, 0)); PR = Frame((g['uP1'], g['vP'] + g['rP'] * L_), (0, 1), (1, 0))
panels(H, PF, lines(0, L_, 1.5), [g['zP'] - 1.6, g['zP']], 'beige', tilt=.002); PF.block(H, 0, L_, g['zP'] - 1.6, g['zP'] - 1.55, -.8, .0, 'beige_in'); PF.block(H, 0, L_, g['zP'], g['zP'] + .1, -4.4, .1, 'deck', .5, True)
for i in range(6): s = i * bay; PF.block(H, s, s + pw, zr, g['zP'] - 1.6, -.8, .02, 'beige_in')
for i in range(5): window(H, PF, i * bay + pw, (i + 1) * bay, zr, g['zP'] - 1.6, 6, 3, depth=.4, bar=.06, frame='alu_green', glass='glass_green' if i < 2 else 'glass_clear', inside='room_dim' if i < 2 else 'curtain', back=.35 if i < 2 else .08)
window(H, PL, .6, 4.2, zr, g['zP'] - 1.6, 3, 3, depth=.1, frame='alu_green', glass='glass_green', inside='room_dim'); panels(H, PL, [0, 1.5, 3, 4.3], [g['zP'] - 1.6, g['zP']], 'beige', tilt=.002); panels(H, PR, [0, 1.5, 3, 4.3], [g['zP'] - 1.6, g['zP']], 'beige', tilt=.002); window(H, PR, .6, 4.2, zr, g['zP'] - 1.6, 3, 3, depth=.1, frame='alu_green', glass='glass_green', inside='curtain')
# ---- 3 entrance
E = Mesh('entrance'); E.box(22.15, 53.2, .3, W(22), TER - .02, TER, 'granite'); E.box(22.1, 22.35, .3, W(22), TER, zE, 'stone_beige')
def room(x0, x1, y0, y1, z0, z1, wall='room_warm', shelves=0, lamps=3):
    E.face([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], wall); E.face([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], wall); E.face([(x1, y1, z0), (x1, y0, z0), (x1, y0, z1), (x1, y1, z1)], wall); E.box(x0, x1, y0, y1, z1 - .05, z1, 'ceiling')
    for i in range(int((x1 - x0) / 2.2) + 1):
        for j in range(lamps): x, y = x0 + .8 + i * 2.2, y0 + .8 + j * (y1 - y0) / lamps; E.box(x, x + .5, y, y + .5, z1 - .07, z1 - .055, 'lamp')
    for i in range(shelves): x = R.uniform(x0 + .4, x1 - 1.6); y = R.uniform(y0 + .6, y1 - .6); h = R.uniform(.9, 1.7); E.box(x, x + R.uniform(.7, 1.6), y, y + .5, z0, z0 + h, R.choice(['goods_a', 'goods_b', 'goods_c', 'goods_d'])); E.box(x, x + .5, y - .1, y + .1, z0 + h, z0 + h + .35, R.choice(['goods_a', 'goods_c']))
room(22.4, 33.2, 8.4, W(28) + 6, TER, 3.2, shelves=9); room(22.4, 33.2, 8.4, W(28) + 6, 3.35, zE - .1, shelves=3); room(34.3, 53.1, 3.2, 8, TER, 2.3, shelves=16); room(34.3, 53.1, 3.2, 8, 3.55, zE - .1, shelves=8)
E.box(22.4, 33.2, 8.3, 8.5, 3.2, 3.6, 'alu_dark'); E.box(34.2, 53.2, 3., 3.3, 2.3, 3.6, 'teal_band'); EF = Frame((0, 8.3), (1, 0), (0, -1)); SF = Frame((0, 3.), (1, 0), (0, -1)); window(E, EF, 22.4, 33.2, TER, 3.2, 8, 2, depth=.05, bar=.07); window(E, EF, 22.4, 33.2, 3.6, zE - .06, 8, 1, depth=.05); window(E, SF, 34.3, 53.1, TER, 2.3, 10, 2, depth=.05, glass='glass_green'); window(E, SF, 34.3, 53.1, 3.6, zE - .06, 10, 2, depth=.05, glass='glass_green')
for x, y in ((33.1, 1.1), (43, 1.4), (52, 1.4), (22.6, 1.1)): E.box(x, x + 1.1, y, y + 1.1, TER, zE, 'stone_beige')
for x in range(24, 53, 3):
    for y in (1.2, 3.8, 6.4): (y < 3 or x < 33) and E.box(x, x + .22, y, y + .22, zE - .09, zE - .065, 'lamp')
cz0, cz1, fv = 4.93, 5.45, -6.4; nose = [(fv + .3 * (1 - math.cos(t)) - .0, (cz0 + cz1) / 2 - (cz1 - cz0) / 2 * math.sin(t)) for t in [math.pi * (i / 10 - .5) for i in range(11)]]; x0, x1 = 23.1, 33.2
E.box(x0, x1, fv + .3, 3.2, cz0, cz1, 'canopy'); [E.face([(x0, *p), (x0, *q), (x1, *q), (x1, *p)], 'canopy') for p, q in zip([(fv + .3 - .3 * math.cos(t), (cz0 + cz1) / 2 + (cz1 - cz0) / 2 * math.sin(t)) for t in [math.pi * (i / 10 - .5) for i in range(11)]], [(fv + .3 - .3 * math.cos(t), (cz0 + cz1) / 2 + (cz1 - cz0) / 2 * math.sin(t)) for t in [math.pi * (i / 10 - .5) for i in range(1, 11)]])]
for i in range(1, 5): E.box(x0 + i * 2.02 - .008, x0 + i * 2.02 + .008, fv + .1, 3, cz0 - .004, cz0, 'joint')
for j in range(1, 4): E.box(x0, x1, fv + j * 2.3, fv + j * 2.3 + .016, cz0 - .004, cz0, 'joint')
for i in range(5):
    for j in range(4): E.box(x0 + 1 + i * 2.02, x0 + 1.16 + i * 2.02, fv + 1.2 + j * 2.2, fv + 1.36 + j * 2.2, cz0 - .012, cz0, 'lamp')
def rod(M, p, q, r, mat, n=8):
    p, q = Vector(p), Vector(q); a = (q - p).normalized(); u = a.orthogonal().normalized(); w = a.cross(u); c = [(u * math.cos(t) + w * math.sin(t)) * r for t in [2 * math.pi * i / n for i in range(n)]]
    for i in range(n): j = (i + 1) % n; M.face([p + c[i], p + c[j], q + c[j], q + c[i]], mat)
    M.face([p + k for k in c[::-1]], mat); M.face([q + k for k in c], mat)
for u, x in ((25.45, 26.3), (27.8, 28.), (28.8, 29.8), (31., 32.2)): rod(E, (u, -.06, 12.1), (x, -5.4, cz1), .018, 'alu_dark', 6)
# shop windows in the blue wall, McDonald's corner
for (s0, s1, q0, q1), st in zip(showc, ('hc_strip', 'ls_strip', 'ls_strip', None)):
    window(E, BW, s0, s1, q0, q1 - (.5 if st else 0), max(2, int((s1 - s0) / 1.8)), 1, depth=.15, glass='glass'); y = W((s0 + s1) / 2)
    x = lambda s: s; E.face([(s0, y + 2.6, q0), (s1, y + 2.6, q0), (s1, y + 2.6, q1), (s0, y + 2.6, q1)], 'room_warm'); [E.box(s0 + .3 + i * 1.7, s0 + 1.2 + i * 1.7, y + .9 + .4 * (i % 2), y + 1.5, q0, q0 + R.uniform(.8, 1.9), R.choice(['goods_a', 'goods_b', 'goods_c', 'goods_d'])) for i in range(int((s1 - s0) / 1.75))]; [E.box(s0 + .6 + i * 1.6, s0 + .9 + i * 1.6, y + 1., y + 1.3, q1 - .62, q1 - .6, 'lamp') for i in range(int((s1 - s0) / 1.6))]
    st and board(E, BW, s0, s1, q1 - .5, q1, st, .0, .14, .02)
yM = W(85); E.box(78.9, 91.2, yM - 4.3, yM - .05, 1.72, 2.5, 'mcd_grey'); E.box(78.8, 91.3, yM - 4.4, yM - .05, 2.5, 2.56, 'alu_dark'); E.box(79.2, 91, yM - 4.2, yM - .1, 1.68, 1.72, 'ceiling'); [E.box(x, x + .16, yM - 4.2, yM - 4.04, TER, 1.72, 'white_paint') for x in (79.1, 90.9)]; [E.box(80 + i * 1.9, 80.3 + i * 1.9, yM - 2.5, yM - 2.2, 1.665, 1.68, 'lamp') for i in range(6)]
E.box(78.6, 91.6, yM - 4.6, yM, TER - .16, TER, 'granite'); E.box(78.55, 91.65, yM - 4.66, yM - 4.6, TER - .2, TER + .02, 'red_strip'); [rod(E, (78.7, yM - 4.55, z), (88.6, yM - 4.55, z), .025, 'steel') for z in (TER + .45, TER + 1.0)]; [rod(E, (78.7 + i * 1.65, yM - 4.55, TER), (78.7 + i * 1.65, yM - 4.55, TER + 1.02), .025, 'steel') for i in range(7)]
for i in range(6): x = 80 + i * 1.6; E.box(x, x + .9, yM - 3.2, yM - 2.5, TER + .68, TER + .72, 'goods_c'); E.box(x + .4, x + .5, yM - 2.9, yM - 2.8, TER, TER + .7, 'alu_dark')
for i in range(12): E.box(88.8, 91.5, yM - 4.66 - .32 * (i + 1), yM - 4.66 - .32 * i, LOW, TER - .2 * (i + 1), 'granite')
# ---- 4 boards and letters
N = Mesh('boards'); bd = lambda f, s0, s1, z0, z1, n, **k: board(N, f, s0, s1, z0, z1, n, **k); FL = dict(d0=.05, d1=.1, rim=.0)
for s0, s1, q0, q1, n in ((2., 9.5, 8.87, 11.1, 'avantra1'), (13.3, 20.7, 8.87, 11.1, 'avantra2'), (5.8, 17, 4.7, 6.86, 'westside'), (.2, 3.9, 4.7, 6.86, 'bombay'), (18.9, 22.1, 4.7, 6.86, 'lov'), (.25, 1.95, .95, 2.42, 'kfc'), (2.6, 8.1, .95, 2.42, 'burgers'), (13.2, 17.1, .95, 2.42, 'burgers')): bd(GF, s0, s1, q0, q1, n, **FL)
bd(GL, 1.6, 9., 8.87, 11.1, 'avantra1', **FL); bd(GL, .1, 4, 4.7, 6.86, 'westside', **FL); UF = Frame((0, .5), (1, 0), (0, -1))
for s0, s1, q0, q1, n in ((33.95, 37.4, 3.95, 6.85, 'fit'), (37.45, 41.75, 3.95, 6.85, 'men'), (41.8, 50.1, 1.3, 6.85, 'homebed'), (50.6, 53.3, 4.6, 6.85, 'brown')): bd(UF, s0, s1, q0, q1, n)
for s0, s1, q0, q1, n in ((54.8, 60.9, 15.8, 19.35, 'homecentre'), (54.8, 60.9, 11.5, 15.05, 'rnb'), (54.8, 60.9, 7.1, 10.65, 'styleunion'), (54.8, 60.8, 2.9, 6.45, 'max'), (63.7, 70.1, 17.8, 19.45, 'pizzahut'), (63.7, 70.1, 16., 17.65, 'burgerking'), (63.7, 70.1, 13.3, 14.95, 'trendsf'), (63.7, 70.1, 11.6, 13.25, 'digital'), (63.7, 70.1, 9., 10.65, 'trends'), (63.4, 70.2, 7.25, 8.85, 'savoury'), (63.7, 69.9, 4.7, 6.45, 'pantaloons'), (63.7, 69.9, 2.85, 4.55, 'soch'), (60.6, 63.3, -.9, 2.2, 'kobe'), (69.7, 72.6, -.8, 2.1, 'savoury2'), (72.7, 79, 2.9, 6.2, 'ghoomar'), (82, 88, 2.75, 6.25, 'spar_kn')): bd(BW, s0, s1, q0, q1, n)
for (s0, s1, q0, q1), n in zip(OP, ('lifestyle', 'spar', 'film0', 'film1', 'film2', 'cine_back', 'home_sofa', 'mochi', 'pantaloons_top')): board(N, TF, s0 + .05, s1 - .05, q0 + .05, q1 - .05, n, -.75, -.5, .04)
bd(Frame((-5.2, 1), (1, 0), (0, -1)), 0, 5, 1.4, 2.4, 'daytoday')
# ---- 5 outside
O = Mesh('ground'); O.box(-1.5, 70, -9.7, W(0), TER - 2.4, TER, 'paving'); O.box(-9, 100, -17, -9.7, LOW - 1, LOW, 'paving_red'); O.box(70, 100, -9.7, W(70), LOW - 1, LOW, 'paving'); O.box(-160, 230, -40.5, -17.25, LOW - 1.2, LOW - .17, 'asphalt'); O.box(-160, 230, -17.25, -17, LOW - 1, LOW + .02, 'concrete'); O.box(-160, 230, -46, -40.5, LOW - 1, LOW, 'paving_red'); O.box(-160, -16, -17, 130, LOW - 1, LOW - .05, 'earth'); O.box(100, 230, -17, 130, LOW - 1, LOW - .05, 'earth'); O.box(-160, 230, -130, -46, LOW - 1, LOW - .05, 'earth'); O.box(-16, -8.6, -17, 130, LOW - 1, LOW - .1, 'asphalt'); O.box(-8.6, uB, 4, 90, LOW - 1, LOW + .25, 'earth'); O.box(-9, -1.5, -9.7, 4, LOW - 1, LOW, 'asphalt'); O.box(-160, 230, 78, 230, LOW - 1, LOW - .06, 'earth')
for i in range(120): x = -60 + i * 1.25; O.box(x, x + 1.22, -29.4, -28.9, LOW - .17, LOW + .16, 'kerb_y' if i % 2 else 'kerb_b')
for i in range(26): O.box(-60 + i * 7, -57 + i * 7, -23.2, -23.05, LOW - .17, LOW - .162, 'line'); O.box(-60 + i * 7, -57 + i * 7, -34.6, -34.45, LOW - .17, LOW - .162, 'line')
for i in range(8): O.box(12.5, 19.5, -9.7 - .34 * (i + 1), -9.7 - .34 * i, LOW, TER - .3 * (i + 1), 'granite'); O.box(35.5, 40.5, -9.7 - .34 * (i + 1), -9.7 - .34 * i, LOW, TER - .3 * (i + 1), 'granite')
planters = [(-1, 12.2, -9.6, -8.4), (20, 35.2, -9.6, -8.4), (41, 60, -9.6, -8.2), (1, 22, -1.6, -.4), (35, 53, -1.4, -.3), (55, 69, -4.6, -3.2), (62, 78, -13, -11)]
for x0_, x1_, a_, b_ in planters: z = LOW if a_ < -10 else TER; O.box(x0_, x1_, a_, b_, z, z + .5, 'terracotta'); O.box(x0_ + .1, x1_ - .1, a_ + .1, b_ - .1, z + .5, z + .52, 'earth')
O.box(20.2, 35.2, -9.95, -9.6, LOW, TER + .02, 'teal_sign'); O.box(-5.2, -.2, 1.2, 8, TER - 2.4, 1.5, 'white_paint'); [O.box(-5.5 + i * .18, -5.5 + i * .18 + .1, .6, 8.4, 2.42, 2.5, 'roof_brown') for i in range(32)]; O.box(-5.5, .2, .6, 8.4, 2.36, 2.43, 'roof_brown'); O.box(-7.6, -6.2, -7.2, -6.7, LOW, 3.6, 'white_paint'); board(O, Frame((-7.6, -7.2), (1, 0), (0, -1)), .1, 1.3, -2, 3.4, 'ad1', 0, .05, .02)
def lamp(x, y, z=LOW, h=8.5, two=True):
    rod(O, (x, y, z), (x, y, z + h), .09, 'steel', 10); [rod(O, (x, y, z + h - .1), (x, y + s * 2.2, z + h + .55), .04, 'steel', 8) or O.box(x - .16, x + .16, y + s * 2.2 - .35, y + s * 2.2 + .35, z + h + .5, z + h + .62, 'alu_dark') or O.box(x - .12, x + .12, y + s * 2.2 - .28, y + s * 2.2 + .28, z + h + .48, z + h + .5, 'street_lamp') for s in ((1, -1) if two else (1,))]; f = Frame((x, y), (0, 1), (-1, 0)); board(O, f, .15, 1.35, z + 3.4, z + 5.4, 'ad2', -.05, .05, .02)
[lamp(x, -29.15) for x in (-45, -12, 21, 57, 108, 140)]; [lamp(x, -16.4, h=7, two=False) for x in (29, 63)]
for z in (5.0, 5.7): [rod(O, (-60 + 30 * i, -16.6, z - (.0 if i % 1 else 0)), (-30 + 30 * i, -16.6, z), .012, 'cable', 4) for i in range(6)]
[rod(O, (x, -16.6, LOW), (x, -16.6, 6.2), .13, 'concrete', 10) for x in (-60, 0, 60, 120)]
X = Mesh('neighbours'); ctx = json.load(open(D + '/context.json'))
for q in ctx: p = q['p']; ar = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))); prism(X, p if ar > 0 else p[::-1], LOW - 2, LOW + q['h'], R.choice(['nb_a', 'nb_b', 'nb_c', 'nb_d']), 'deck')
# ---- materials
say('Blender', 'working', 'materials and weather', .4); s = {}
s['mint'] = clad('mint', '#86b9ab', .05, 0, .10, .5, '#55665e', 1., '#a3cdc4'); s['blue'] = clad('blue', '#5f88ad', .34, .1, .07, .5, '#3d4753', .15, '#557fa6'); s['blue_cap'] = clad('blue_cap', '#4f789e', .35, .1); s['beige'] = clad('beige', '#b99a6c', .36, .15, .05, .35, '#6b5a40', .15, '#b39366'); s['beige_cap'] = clad('beige_cap', '#bfa379', .4); s['beige_in'] = clad('beige_in', '#b99d72', .45, 0, .03, .3, '#5a4c36')
for n, c, r, k in (('joint', '#16191b', .8, {}), ('core', '#8c8f8f', .85, {}), ('dark', '#0c0e10', .6, {}), ('terrace', '#a8817a', .8, dict(bump=.2, vary=.35)), ('soffit', '#a7a9a8', .5, {}), ('alu_dark', '#23272a', .35, dict(metal=.7)), ('alu_grey', '#8d9196', .35, dict(metal=.6)), ('alu_green', '#5f9e8c', .35, dict(metal=.3)), ('blind', '#b9b7ae', .8, dict(vary=.2, scale=3)), ('blind_brown', '#8d6a4c', .8, dict(vary=.3, scale=3)), ('curtain', '#5a5b61', .8, dict(vary=.35, scale=4)), ('stone_beige', '#b8a78c', .3, dict(vary=.12)), ('granite', '#5b5a58', .25, dict(vary=.4, scale=60)), ('canopy', '#9c9a98', .32, dict(metal=.4, vary=.12, scale=2)), ('teal_band', '#4b9c86', .15, {}), ('teal_sign', '#1c8a7c', .4, {}), ('mcd_grey', '#4d5054', .4, dict(metal=.3)), ('white_paint', '#dcdcd6', .5, {}), ('red_strip', '#a8242a', .4, {}), ('steel', '#a9adb0', .25, dict(metal=.9)), ('cable', '#111111', .6, {}), ('terracotta', '#8c4a34', .7, dict(vary=.3)), ('earth', '#6b4c37', .95, dict(vary=.4, bump=.4, scale=4)), ('concrete', '#a09d95', .85, dict(vary=.3, bump=.2)), ('kerb_y', '#c9a51e', .6, dict(vary=.35)), ('kerb_b', '#1d1d1d', .6, dict(vary=.35)), ('line', '#cfccc2', .6, dict(vary=.4)), ('roof_brown', '#7d6a58', .6, dict(vary=.2)), ('roof_white', '#d8d8d2', .6, dict(vary=.15, scale=.5)), ('ceiling', '#d9d6cf', .7, {}), ('goods_a', '#a63a3a', .5, {}), ('goods_b', '#33527a', .5, {}), ('goods_c', '#c9b48c', .5, {}), ('goods_d', '#2c2c30', .5, {})): s[n] = plain(n, c, r, **k)
for n, c, e in (('lamp', '#fff2dc', 14.), ('street_lamp', '#fff0d0', 1.), ('room_warm', '#8a6a48', .55), ('room_dim', '#3a4a42', .06)): s[n] = plain(n, c, .6, emit=e)
s['glass'] = glassm('glass', '#aebcb8'); s['glass_clear'] = glassm('glass_clear', '#e4e8e6'); s['glass_green'] = glassm('glass_green', '#5fae94')
for n, c, d in (('plaster_old', '#cfcac0', .95), ('nb_a', '#d9cfb8', .55), ('nb_b', '#c9d0cf', .55), ('nb_c', '#d8bfa8', .55), ('nb_d', '#b9b2a4', .6), ('deck', '#b3a794', .5)): s[n] = clad(n, c, .8, 0, .05, d, '#3c3a34')
def paving(n, c1, c2, w, h, off, mortar='#4a4642', rough=.75):
    q = Nodes(n); v = q.n('Mapping', {'Vector': q.n('TexCoord').outputs['Object']}).outputs[0]; k = q.n('TexBrick', {'Vector': v, 'Color1': lin(c1), 'Color2': lin(c2), 'Mortar': lin(mortar), 'Scale': 1., 'Mortar Size': .008, 'Brick Width': w, 'Row Height': h}, offset=off); d = q.ramp(q.noise(.5, detail=6), (.35, .55), (.65, 1.)); q.set(Base_Color=q.mix(1., k.outputs[0], d, 'MULTIPLY'), Roughness=rough); return q.m
s['paving'] = paving('paving', '#8f8a83', '#7a7670', .6, .3, .5); s['paving_red'] = paving('paving_red', '#8a5a52', '#6f6a68', .4, .4, 0)
q = Nodes('asphalt'); n1, n2 = q.noise(120, detail=2), q.noise(.35, detail=7); q.set(Base_Color=q.mix(q.ramp(n2, (.4, 0), (.62, 1)), lin('#4c4a48'), lin('#6a625a')), Roughness=.85); q.bump(n1, .25, .01); s['asphalt'] = q.m
for m in [V, P, B, TW, H, E, N, O, X]:
    for n in set(m.m):
        if n.startswith('sign_') and n not in s: s[n] = signm(n, SG + n[5:] + '.png')
G = {m.n: m.done(s) for m in (V, P, B, TW, H, E, N, O, X)}
# 3D letters
LT = json.load(open(SG + 'letters.json', encoding='utf-8-sig')); red, redside = plain('cc_red', '#d4552f', .3, vary=.05), plain('cc_side', '#9a3a20', .4); org = plain('kn_orange', '#e0641e', .35, vary=.05); grey3 = plain('l_grey', '#d8dadd', .3, metal=.3); dk = plain('l_dark', '#33373c', .4); wh = plain('l_white', '#f0f0ee', .3, vary=.03); yel = plain('l_yellow', '#f2b51d', .35, vary=.05); gold = plain('l_gold', '#d9b56a', .35)
def L3(k, mat, f, s0, z0, side=None, **kw): o = letters('letters ' + k, LT[k], mat, side or dk, f, s0, z0, **kw); return o
L3('C', red, GF, 40.05, 13.35, redside, h=2.95, thick=.3, d=.12); L3('ENTRE', red, GF, 42.75, 13.5, redside, w=6.5, thick=.28, d=.12); L3('Ci', red, GF, 43.05, 15.35, redside, h=1.65, thick=.26, d=.12); L3('ITY', red, GF, 44.6, 15.45, redside, w=1.95, thick=.24, d=.12)
SU = Mesh('sun'); cu, cz = 47.95, 16.65; ring = lambda r, d, n=36: [GF.p(cu + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n), d) for i in range(n)]
def disc(r, d0, d1, mat): a, b = ring(r, d1), ring(r, d0); SU.hexa(a, b, mat)
disc(.86, .08, .36, 'cc_side'); disc(.72, .36, .42, 'cc_red')
for i in range(22):
    t = 2 * math.pi * i / 22; r1 = 1.42 if i % 2 else 1.2; pt = lambda r, q, d: GF.p(cu + r * math.cos(t + q), cz + r * math.sin(t + q), d); A = [pt(.88, -.09, .3), pt(.88, .09, .3), pt(r1, .035, .3), pt(r1, -.035, .3)]; Bk = [pt(.88, -.09, .1), pt(.88, .09, .1), pt(r1, .035, .1), pt(r1, -.035, .1)]; SU.hexa(A, Bk, 'cc_side')
s['cc_side'], s['cc_red'] = redside, red; SU.done(s); L3('C', wh, GF, cu - .3, cz - .36, h=.72, thick=.05, d=.43)
L3('kn1', org, GF, 4.35, 7.85, h=.95, thick=.18); L3('kn2', org, GF, 2.5, 6.95, w=4.6, thick=.18); L3('moh', dk, GF, 48.6, 8.45, w=2.6, thick=.06)
z = OP[5]; w_ = z[1] - z[0]; IN = Frame((T0, vt), (1, 0), (0, -1)); L3('cine', wh, IN, z[0] + 6.4, z[2] + .5, w=10.6, thick=.25, d=-.45); ST = Mesh('star'); pc = lambda a_, r: IN.p(z[0] + 4.6 + r * math.cos(a_), (z[2] + z[3]) / 2 + r * math.sin(a_), -.12)
sp = [pc(math.pi / 2 + i * math.pi / 5 + .25, 1.25 if i % 2 == 0 else .55) for i in range(10)]; ST.hexa(sp, [(x, y + .3, zz) for x, y, zz in sp], 'l_yellow'); s['l_yellow'] = yel; ST.done(s)
z = OP[0]; L3('lifekn', wh, IN, z[0] + 1.6, z[2] + 2.55, w=5.6, thick=.14, d=-.45); L3('life', wh, IN, z[0] + 1.1, z[2] + .55, w=6.9, thick=.16, d=-.45)
MC = Frame((0, yM - 4.3), (1, 0), (0, -1)); L3('mcd', wh, MC, 81.6, 1.85, w=5.6, thick=.12, d=.05); L3('M', yel, MC, 79.4, 1.8, w=1., thick=.14, d=.05)
print('objects', len(bpy.data.objects), 'faces', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'))
# ---- cameras exactly where the photographers stood
def cam(name, c, wh):
    f, a, b, r, cu_, cv, cz_ = c; ca, sa, cb, sb, cc, ss = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(r), math.sin(r); F = Vector((sa * cb, ca * cb, sb)); Rr = Vector((ca, -sa, 0)); U = Rr.cross(F); r2, u2 = cc * Rr + ss * U, -ss * Rr + cc * U
    k = bpy.data.cameras.new(name); k.sensor_width = 36; k.sensor_fit = 'HORIZONTAL'; k.lens = f * 36; k.clip_end = 2000; o = bpy.data.objects.new(name, k); sc.collection.objects.link(o); o.matrix_world = Matrix.Translation((cu_, cv, cz_)) @ Matrix((r2, u2, -F)).transposed().to_4x4(); o['wh'] = wh
[cam('photo ' + n, J['c'][n], J['wh'][n]) for n in J['c']]
def look(name, p, q, lens): k = bpy.data.cameras.new(name); k.lens = lens; k.clip_end = 2000; o = bpy.data.objects.new(name, k); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o['wh'] = (1600, 900)
look('eye front', (6, -36, LOW + 1.65), (38, 0, 10), 19); look('eye entrance', (14.5, -9, TER + 1.65), (34, 4, 4.5), 20); look('eye tower', (100, -41, LOW + 1.65), (68, 0, 14.5), 21)
say('Blender', 'working', 'trees, plants, cars', .5); fr = lambda *n: [asset('free', q) for q in n]; BU = fr('bush_leafy_a', 'bush_leafy_b', 'bush_broadleaf_a', 'bush_roundleaf_a'); PA = fr('areca_palm_a', 'areca_palm_b'); TR = fr('neem_tree', 'tree_round', 'mango_tree_a'); CP = fr('coconut_palm_bent', 'palm_tall'); r = R.uniform; T2 = 2 * math.pi
for x0_, x1_, a_, b_ in planters:
    z = (LOW if a_ < -10 else TER) + .5; x = x0_ + .6
    while x < x1_ - .4: K = R.choice(BU + PA[:1]); put(K, x, (a_ + b_) / 2 + r(-.2, .2), z, r(0, T2), r(.55, .85)); x += r(.5, .8)
for i in range(38): put(R.choice(BU), r(-8.2, -6.4), 6 + i * 1.5, LOW + .25, r(0, T2), r(.6, 1.05))
for i in range(12): put(PA[i % 2], -7.4 + r(-.4, .4), 9 + i * 5.5, LOW + .25, r(0, T2), r(1.1, 1.6))
for i in range(22): put(R.choice(BU + PA), 24 + i * 1.12 + r(-.2, .2), 1.6 + r(-.3, 1.2), zG - .7, r(0, T2), r(.45, .75))
for x, y, z, k, q in ((9, -13.4, LOW, 0, .95), (24, -14.6, LOW, 0, .6), (46, -13.4, LOW, 0, .72), (69, -14.6, LOW, 0, .5), (97, 6, LOW, 2, 1.5), (-20, -14, LOW, 1, 1.5), (-34, -13, LOW, 0, 1.8)): put(TR[k], x, y, z, r(0, T2), q)
for i in range(46): x = r(-150, 210); y = R.choice([r(-130, -62), r(95, 200)]); put(R.choice(TR + CP), x, y, LOW, r(0, T2), r(1.4, 2.2))
SW, AU, ET, DU, PU = (asset('car', n) for n in ('swift', 'auto', 'etios', 'duster', 'pulsar')); [put(K, x, y, LOW - .17, t + r(-.03, .03)) for K, x, y, t in ((SW, 33, -26, 0), (AU, 61, -19, math.pi), (AU, 64.2, -19, math.pi), (AU, 67.4, -19.1, math.pi), (ET, 5, -32.5, 0), (DU, 74, -32, 0), (SW, -24, -21, math.pi), (AU, 16, -36.5, 0), (ET, 96, -20.5, math.pi))]; [put(PU, 40 + i * .95, -16., LOW, math.pi / 2 + r(-.1, .1)) for i in range(7)]
w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; nt = w.node_tree; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Blender Models\assets\polyhaven\hdri\kloofendal_43d_clear_puresky_2k.hdr'); mp = nt.nodes.new('ShaderNodeMapping'); mp.name = 'turn'; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], next(n for n in nt.nodes if n.type == 'BACKGROUND').inputs[0])
bpy.ops.wm.save_as_mainfile(filepath=D + '/City Centre Mall.blend', compress=True); print('saved')
