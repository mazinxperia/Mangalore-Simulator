"""Mangalore wall surfaces, made completely in Blender (shader nodes, rendered flat from above, 3.2 x 3.2 m, repeat without seams).
blender -b --factory-startup -P scripts/make_walls.py -- [size=1024] [only=Paint_Clean,Laterite_New] [out=folder] [preview]
Every wall gives: _D colour (paint is neutral white, the game tints it), _N normal (DirectX, from the true height in metres), _M packed: R shade in cracks, G roughness, B height, A paint left (1) or bare wall (0).
Height is worked out in real metres, so the light on the walls is right."""
import bpy, sys, os, math, time
import numpy as np
A = dict(a.split('=', 1) if '=' in a else (a, '1') for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = A.get('out', os.path.join(ROOT, 'Free Models', 'Walls made in Blender')); PX = int(A.get('size', 1024)); W = 3.2; TAU = math.tau
os.makedirs(OUT, exist_ok=True)
nt = None


class F:                                        # a number in the node graph; + - * / build the nodes
    def __init__(s, k): s.k = k
    def __add__(s, o): return M('ADD', s, o)
    __radd__ = __add__
    def __sub__(s, o): return M('SUBTRACT', s, o)
    def __rsub__(s, o): return M('SUBTRACT', o, s)
    def __mul__(s, o): return M('MULTIPLY', s, o)
    __rmul__ = __mul__
    def __truediv__(s, o): return M('DIVIDE', s, o)
    def __rtruediv__(s, o): return M('DIVIDE', o, s)
    def __neg__(s): return M('MULTIPLY', s, -1.)


def M(op, a, b=None, c=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, F): nt.links.new(x.k, n.inputs[i])
        else: n.inputs[i].default_value = float(x)
    return F(n.outputs[0])


def sat(x): return M('ADD', x, 0., clamp=True)
def mx(a, b): return M('MAXIMUM', a, b)
def mn(a, b): return M('MINIMUM', a, b)
def fl(a): return M('FLOOR', a)
def ab(a): return M('ABSOLUTE', a)
def pw(a, b): return M('POWER', a, b)
def md(a, b): return M('FLOORED_MODULO', a, b)
def step(a, x): return M('GREATER_THAN', x, a)


def ss(a, b, x):                                # soft step from a to b (also backwards)
    n = nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'
    for i, v in enumerate((x, a, b, 0., 1.)):
        if isinstance(v, F): nt.links.new(v.k, n.inputs[i])
        else: n.inputs[i].default_value = float(v)
    return F(n.outputs[0])


def vec(x, y, z):
    n = nt.nodes.new('ShaderNodeCombineXYZ')
    for i, v in enumerate((x, y, z)):
        if isinstance(v, F): nt.links.new(v.k, n.inputs[i])
        else: n.inputs[i].default_value = float(v)
    return n.outputs[0]


def ring(sx, sy, seed, dx=None, dy=None):       # the flat wall rolled up in four dimensions: every pattern on it repeats after 3.2 m without a seam
    x, y = X, Y
    if dx is not None: x = x + dx
    if dy is not None: y = y + dy
    u, v = x * (TAU / W), y * (TAU / W); r = W / TAU
    return vec(M('COSINE', u) * (r * sx) + seed * 7.31, M('SINE', u) * (r * sx) + seed * 3.17, M('COSINE', v) * (r * sy) + seed * 5.71), M('SINE', v) * (r * sy) + seed * 1.93


def T(scale, detail=4., rough=.5, seed=0., sx=1., sy=1., dist=0., dx=None, dy=None, lac=2.):   # cloud pattern, 0..1, scale = patches per metre
    v, w = ring(sx, sy, seed, dx, dy); n = nt.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'
    nt.links.new(v, n.inputs['Vector']); nt.links.new(w.k, n.inputs['W'])
    for k, q in dict(Scale=scale, Detail=detail, Roughness=rough, Lacunarity=lac, Distortion=dist).items(): n.inputs[k].default_value = q
    return F(n.outputs[0])


def V(scale, seed=0., edge=False, rnd=1., dx=None, dy=None, sx=1., sy=1., color=False):       # cells: distance to the middle, or to the edge (cracks)
    v, w = ring(sx, sy, seed, dx, dy); n = nt.nodes.new('ShaderNodeTexVoronoi'); n.voronoi_dimensions = '4D'; n.feature = 'DISTANCE_TO_EDGE' if edge else 'F1'
    nt.links.new(v, n.inputs['Vector']); nt.links.new(w.k, n.inputs['W']); n.inputs['Scale'].default_value = scale; n.inputs['Randomness'].default_value = rnd
    if color: s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(n.outputs['Color'], s.inputs[0]); return F(n.outputs['Distance']), F(s.outputs[0]), F(s.outputs[1])
    return F(n.outputs['Distance'])


def rnd(a, b, seed):                            # one lucky number for every brick
    n = nt.nodes.new('ShaderNodeTexWhiteNoise'); n.noise_dimensions = '3D'; nt.links.new(vec(a, b, seed), n.inputs['Vector']); return F(n.outputs[0])


def C(r, g, b): return (r, g, b, 1.)


def mix(f, a, b, mode='MIX'):
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode; n.clamp_factor = True
    fi = n.inputs[0]; ai, bi = [i for i in n.inputs if i.name in ('A', 'B') and i.type == 'RGBA']
    if isinstance(f, F): nt.links.new(f.k, fi)
    else: fi.default_value = f
    for i, x in ((ai, a), (bi, b)):
        if isinstance(x, tuple): i.default_value = x
        else: nt.links.new(x, i)
    return next(o for o in n.outputs if o.type == 'RGBA')


def grey(f): return vec(f, f, f)
def mul(c, f): return mix(1., c, grey(f), 'MULTIPLY')
def lerp(a, b, f): return a + (b - a) * f if isinstance(b, F) or isinstance(a, F) else M('MULTIPLY_ADD', f, b - a, a)


def crack(cells, width, seed, wob=.05, region=None):      # thin cracks, width in metres
    q = cells * 2.6; e = V(cells, seed, edge=True, dx=(T(q, 7, .56, seed + 1) - .5) * wob * 4 + (T(q * 9, 3, .5, seed + 5) - .5) * wob * .22, dy=(T(q, 7, .56, seed + 2) - .5) * wob * 4 + (T(q * 9, 3, .5, seed + 6) - .5) * wob * .22) / cells
    c = ss(width, width * .25, e * (.55 + .9 * T(cells * 9, 4, .6, seed + 3))) * ss(.40, .52, T(cells * 1.9, 4, .6, seed + 4)); return c * region if region is not None else c


def bricks(bw, bh, joint, seed, wob=.0, half=True):       # returns 1 on the brick, distance to its edge, row, column, place inside
    dx = (T(5, 4, .55, seed + 11) - .5) * wob * 2; dy = (T(5, 4, .55, seed + 12) - .5) * wob * 2; y = (Y + dy) / bh; r = md(fl(y), round(W / bh)); fy = y - fl(y)
    x = (X + dx) / bw + (md(r, 2.) * .5 if half else 0.); c = md(fl(x), round(W / bw)); fx = x - fl(x); d = mn(mn(fx, 1. - fx) * bw, mn(fy, 1. - fy) * bh) - joint * .5; return d, r, c, fx, fy


# ------------------------------------------------------------------ the walls: colour, height (metres), roughness, paint left
def paint_base(seed):                                      # hand-trowelled plaster with rolled wall paint
    wave = T(.9, 3, .5, seed) * .0040 + T(4.5, 3, .5, seed + 1) * .0011 + T(17, 3, .5, seed + 2, sx=1.7) * .00030; roll = T(150, 3, .6, seed + 3) * .00022 + T(420, 2, .5, seed + 4) * .00007; return wave, roll


def Paint_Clean():
    wave, roll = paint_base(1); reg = ss(.60, .70, T(.55, 3, .5, 9)); cr = crack(1.1, .0011, 5, .09, reg); pits = ss(.0016, .0004, V(26, 6) / 26.) * step(.62, T(9, 2, .5, 7))
    tone = .90 + .13 * T(.8, 5, .55, 10) + .05 * (T(2.2, 4, .6, 11, sx=6., sy=.6) - .5); dust = ss(.52, .78, T(1.6, 6, .62, 12)) * .10
    c = mul(C(.790, .785, .770), tone); c = mix(dust, c, C(.50, .46, .39)); c = mix(cr * .55 + pits * .5, c, C(.25, .235, .21))
    return c, wave + roll - cr * .0009 - pits * .0010, .74 + .14 * T(3, 4, .5, 13), 1. - pits * .4


def Paint_Old():
    wave, roll = paint_base(21); fine = crack(9., .00055, 25, .02, ss(.46, .60, T(.9, 4, .55, 26))); big = crack(.9, .0016, 27, .10, ss(.50, .60, T(.6, 3, .5, 28)))
    n = T(6.5, 9, .66, 29); chip = ss(.612, .624, n + (T(.7, 3, .5, 30) - .5) * .30); rim = ss(.585, .612, n + (T(.7, 3, .5, 30) - .5) * .30) - chip
    mo = ss(.560, .625, T(30, 11, .79, 31) * .74 + T(190, 4, .7, 39) * .26) * ss(.48, .70, T(.85, 5, .6, 32)); wash = T(2., 5, .6, 33, sx=9., sy=.55)
    c = mul(C(.745, .735, .705), .80 + .20 * T(1.1, 6, .6, 34) + .14 * (wash - .5)); c = mix(ss(.50, .80, T(1.3, 6, .62, 35)) * .22, c, C(.43, .38, .30)); c = mix(mo * .62, c, C(.115, .115, .095))
    bare = mul(C(.40, .375, .335), .78 + .40 * T(14, 6, .65, 36)); c = mix(chip, c, bare); c = mix(fine * .45 + big * .75, c, C(.12, .11, .095))
    return c, wave + roll * (1. - chip) + rim * .00025 - chip * (.0007 - .0009 * T(60, 5, .6, 37)) - fine * .0004 - big * .0016, .80 + .12 * T(4, 4, .5, 38) + chip * .06, 1. - chip


def Paint_Peel():
    wave, roll = paint_base(41); n = T(1.55, 11, .63, 42) + (T(.45, 2, .5, 43) - .5) * .20; p1 = ss(.522, .527, n); p2 = ss(.545, .552, n + (T(5, 6, .6, 44) - .5) * .07); rim = ss(.500, .522, n) - p1; hole = ss(.655, .675, n + (T(7, 5, .6, 45) - .5) * .06)
    fine = crack(7., .0007, 46, .025, 1. - p1); mo = ss(.555, .620, T(28, 11, .79, 47) * .74 + T(190, 4, .7, 58) * .26) * ss(.45, .70, T(.8, 5, .6, 48))
    c = mul(C(.735, .725, .690), .80 + .22 * T(1.2, 6, .6, 49)); c = mix(mo * .5, c, C(.12, .12, .095)); c = mix(fine * .5, c, C(.14, .13, .11)); prim = mul(C(.60, .585, .55), .82 + .30 * T(5, 6, .6, 50))
    cem = mul(C(.37, .345, .305), .70 + .52 * T(10, 7, .66, 51)); cem = mix(ss(.55, .72, T(2.2, 6, .6, 52)) * .5, cem, C(.215, .195, .165)); lat = mul(mix(T(26, 6, .65, 53), C(.27, .095, .050), C(.40, .19, .085)), .70 + .5 * T(60, 4, .6, 54))
    c = mix(p1, c, prim); c = mix(p2, c, cem); c = mix(hole, c, lat)
    return c, wave + roll * (1. - p1) + rim * .0009 - p1 * .0006 - p2 * (.0009 - .0016 * T(48, 6, .62, 55)) - hole * (.012 - .006 * T(22, 6, .62, 56)) - fine * .0004, .82 + .12 * T(5, 4, .5, 57), 1. - p2


def Mould_Wall():                                          # white-washed compound wall after many monsoons
    wave, roll = paint_base(61); wave = wave * 1.6 + T(2.2, 5, .55, 60) * .004; run = T(1.5, 8, .62, 62, sx=7., sy=.45); bl = T(1.1, 9, .66, 63); sp = T(34, 12, .80, 64) * .72 + T(210, 4, .7, 74) * .28
    m = sat(ss(.46, .78, bl * .62 + run * .38) * (.45 + .6 * ss(.42, .60, sp)) * .85 + ss(.535, .600, sp + (bl - .5) * .16) * ss(.30, .56, bl) * .9); gr = ss(.52, .72, T(1.9, 7, .64, 65)) * ss(.35, .60, bl); fine = crack(6., .0008, 66, .03, ss(.40, .55, T(.7, 4, .55, 67))); chip = ss(.655, .672, T(4.5, 9, .66, 68))
    c = mul(C(.680, .665, .610), .78 + .26 * T(1.4, 6, .6, 69)); c = mix(ss(.40, .75, run) * .35, c, C(.37, .33, .255)); bare = mul(C(.33, .305, .265), .72 + .5 * T(12, 6, .65, 70)); c = mix(chip, c, bare)
    c = mix(gr * .55, c, C(.155, .165, .080)); c = mix(m * .88, c, mul(C(.075, .076, .066), .7 + .7 * T(40, 5, .65, 71))); c = mix(fine * .7, c, C(.06, .06, .05))
    return c, wave + roll * 1.5 + m * T(90, 5, .65, 72) * .0009 - fine * .0007 - chip * .0015, .86 + .08 * T(6, 4, .5, 73), sat(1. - chip - m * .8)


def Cement_Plaster():                                      # not painted: grey, trowel marks, lime stains
    a = T(3.2, 5, .55, 81, sx=2.6, sy=.8, dist=1.2); b = T(2.6, 5, .55, 82, sx=.8, sy=2.4, dist=1.2); wave = T(.9, 3, .5, 83) * .005 + (a + b) * .0016; sand = T(230, 4, .7, 84) * .00055 + T(75, 4, .65, 85) * .0004; cr = crack(1.3, .0013, 86, .08, ss(.45, .58, T(.7, 3, .5, 87))); fine = crack(10., .0004, 88, .02, ss(.52, .66, T(1., 4, .55, 89)))
    c = mul(C(.385, .368, .340), .74 + .30 * T(1.3, 7, .62, 90) + .16 * (a - b) + .20 * (T(110, 4, .7, 91) - .5)); c = mix(ss(.58, .76, T(1.0, 7, .64, 92, sx=1.8, sy=.7)) * .45, c, C(.56, .54, .505)); c = mix(ss(.55, .78, T(1.7, 7, .64, 93, sx=3., sy=.5)) * .42, c, C(.185, .172, .150)); c = mix(cr * .8 + fine * .35, c, C(.10, .095, .085))
    return c, wave + sand - cr * .0016 - fine * .0003, .84 + .10 * T(8, 4, .55, 94), 0. * X


def laterite(seed, old):                                   # the red block stone of Mangalore with thick mortar
    d, r, c0, fx, fy = bricks(.40, .20, .020 if not old else .024, seed, .010 if not old else .014); k1, k2, k3, k4 = [rnd(r, c0, seed + i * 1.7) for i in range(4)]; edge = ss(-.001, .009, d + (T(30, 7, .66, seed + 1) - .5) * .026)
    big = T(9, 7, .66, seed + 2); hole = ss(.56, .30, V(40, seed + 3, dx=(T(34, 4, .6, seed + 4) - .5) * .034, dy=(T(34, 4, .6, seed + 28) - .5) * .034)) * ss(.36, .54, T(19, 5, .62, seed + 5)); small = ss(.50, .20, V(115, seed + 6, dx=(T(80, 3, .6, seed + 29) - .5) * .012)) * ss(.36, .56, T(46, 4, .6, seed + 7)); tilt = ((fx - .5) * (k3 - .5) * .012 + (fy - .5) * (k4 - .5) * .008)
    face = (k1 - .5) * .006 + tilt + big * .007 + T(70, 6, .68, seed + 8) * .0035 - hole * .0085 - small * .0032; mort = -.006 + T(14, 5, .6, seed + 9) * .006 + T(120, 4, .65, seed + 10) * .0009
    ho = T(17, 6, .62, seed + 11)
    if not old:
        s = mix(ss(.36, .64, ho), C(.310, .070, .028), C(.425, .135, .046)); s = mix(ss(.58, .70, T(33, 5, .62, seed + 12)) * .75, s, C(.52, .29, .115)); s = mix(ss(.60, .72, T(21, 5, .62, seed + 13)) * .7, s, C(.115, .036, .026)); s = mul(s, .74 + .42 * k2); s = mix(sat(hole + small * .6) * .80, s, C(.080, .020, .011)); j = mul(C(.440, .425, .395), .76 + .36 * T(9, 6, .62, seed + 14)); smear = ss(.018, .0, d) * ss(.42, .62, T(16, 6, .65, seed + 15)) * .75; col = mix(edge, j, s); col = mix(smear * edge, col, j); ro = .90 - .05 * (1. - edge)
        return col, lerp(mort, face, edge), ro + 0. * X, 0. * X
    s = mix(ss(.36, .64, ho), C(.150, .058, .034), C(.250, .118, .060)); s = mul(s, .66 + .50 * k2); s = mix(sat(hole + small * .6) * .75, s, C(.040, .020, .014)); crust = ss(.38, .64, T(1.7, 8, .66, seed + 16) * .6 + T(12, 7, .68, seed + 17) * .4); s = mix(crust * .82, s, mul(C(.062, .060, .052), .7 + .7 * T(45, 4, .6, seed + 18)))
    li = ss(.21, .13, V(13, seed + 19, dx=(T(40, 4, .6, seed + 20) - .5) * .02)) * step(.66, T(2.1, 3, .5, seed + 21)); s = mix(li * .75, s, C(.33, .345, .285)); j = mul(mix(ss(.40, .62, T(7, 6, .64, seed + 22)), C(.105, .098, .082), C(.245, .228, .195)), .8 + .3 * T(60, 4, .6, seed + 23)); col = mix(edge, j, s)
    mo = sat(ss(.50, .66, T(2.6, 7, .66, seed + 24) + (1. - edge) * .13 + hole * .06)); col = mix(mo * .86, col, mul(mix(T(30, 5, .6, seed + 25), C(.052, .072, .018), C(.125, .150, .042)), .7 + .6 * T(140, 3, .6, seed + 26)))
    return col, lerp(mort - .005, face, edge) + mo * (.002 + T(150, 4, .7, seed + 27) * .0035), .92 + 0. * X, 0. * X


def Laterite_New(): return laterite(101, False)
def Laterite_Old(): return laterite(141, True)


def Concrete_Block():
    d, r, c0, fx, fy = bricks(.40, .20, .013, 181, .003); k1, k2 = rnd(r, c0, 182.), rnd(r, c0, 183.); edge = ss(0., .004, d + (T(60, 4, .6, 184) - .5) * .004); po = ss(.40, .22, V(150, 185)) * ss(.42, .60, T(40, 4, .6, 186)); sq = ss(.45, .62, T(11, 5, .62, 187)) * ss(-.012, .004, d) * (1. - edge * .55)
    c = mul(C(.400, .392, .372), .74 + .26 * k2 + .28 * T(75, 5, .68, 188)); c = mix(po * .75, c, C(.155, .150, .140)); j = mul(C(.455, .445, .420), .80 + .30 * T(14, 6, .62, 189)); c = mix(edge, j, c); c = mix(sq * .6, c, j); c = mix(ss(.60, .78, T(1.2, 7, .64, 190, sx=2., sy=.7)) * .5, c, C(.66, .655, .635)); c = mix(ss(.56, .78, T(1.5, 7, .64, 191, sx=2.8, sy=.5)) * .45, c, C(.17, .16, .14))
    return c, lerp(-.005 + T(30, 5, .6, 192) * .004, (k1 - .5) * .003 + T(95, 5, .68, 193) * .0016 - po * .0028, edge), .90 + 0. * X, 0. * X


def Stone_Cladding():                                      # split grey stone strips of the new villas
    bh = .08; y = Y / bh; r = md(fl(y), 40.); fy = y - fl(y); q = rnd(r, 0., 201.); n = 8. + 4. * step(.34, q) + 4. * step(.67, q); x = X / W * n + rnd(r, 1., 202.); c0 = md(fl(x), n); fx = x - fl(x); L = W / n; d = mn(mn(fx, 1. - fx) * L, mn(fy, 1. - fy) * bh); k1, k2, k3, k4 = [rnd(r, c0, 203. + i) for i in range(4)]
    edge = ss(.0005, .0065, d + (T(55, 5, .6, 208) - .5) * .006); split = T(13, 8, .60, 209, sx=1., sy=2.6) * .016 + T(60, 6, .62, 210, sx=1., sy=2.2) * .0045; h = (k1 - .5) * .024 + split + (fx - .5) * (k3 - .5) * .016 + (fy - .5) * (k4 - .5) * .010
    c = mix(k2, C(.165, .172, .182), C(.330, .318, .295)); c = mix(step(.80, k3) * .75, c, C(.36, .275, .195)); c = mix(ss(.52, .70, T(9, 7, .64, 211, sx=1., sy=2.4)) * .55, c, C(.085, .088, .092)); c = mul(c, .78 + .42 * T(40, 6, .66, 212)); c = mix(1. - edge, c, C(.030, .029, .027))
    return c, lerp(-.020, h, edge), .74 + .14 * T(20, 4, .6, 213), 0. * X


def Concrete_Cast():                                       # poured concrete with the lines of the boards
    d, r, c0, fx, fy = bricks(1.6, .8, .002, 221, .0015, False); k1, k2 = rnd(r, c0, 222.), rnd(r, c0, 223.); seam = ss(.0035, .0008, d); fin = ss(.007, .002, d) * ss(.50, .62, T(6, 5, .6, 224)); hx, hy = ab(fx - .5) * 1.6 - .5, ab(fy - .5) * .8 - .22; hd = M('SQRT', hx * hx + hy * hy); tie = ss(.0145, .0120, hd); ring_ = ss(.030, .015, hd) - tie; bub = ss(.34, .16, V(42, 225)) * step(.60, T(13, 4, .6, 226)); bub2 = ss(.36, .18, V(110, 227)) * step(.58, T(26, 4, .6, 228))
    c = mul(C(.430, .420, .398), .78 + .16 * k1 + .24 * T(1.8, 8, .64, 229) + .10 * (T(70, 4, .6, 230) - .5)); c = mix(ss(.55, .78, T(1.1, 8, .64, 231, sx=3.4, sy=.45)) * .55, c, C(.200, .188, .165)); c = mix(ss(.62, .80, T(1.5, 7, .62, 232)) * .35, c, C(.60, .59, .565)); c = mix(sat(bub + bub2 * .8 + tie) * .75, c, C(.110, .105, .095)); c = mix(seam * .45, c, C(.20, .19, .17)); c = mix(ring_ * .35, c, C(.26, .25, .23))
    return c, (k2 - .5) * .0022 + T(1.2, 4, .5, 233) * .003 + T(120, 4, .6, 234) * .0003 - bub * .0030 - bub2 * .0013 - tie * .016 - seam * .0008 + fin * .0018, .70 + .20 * T(5, 5, .55, 235), 0. * X


def Tiles_Glazed():                                        # the shiny wall tiles of shops and hotels
    d, r, c0, fx, fy = bricks(.32, .40, .003, 241, 0., False); k1, k2, k3 = [rnd(r, c0, 242. + i) for i in range(3)]; edge = ss(0., .0022, d); vein = ss(.030, .004, ab(T(1.6, 8, .60, 246, dist=1.4, dx=k1 * 3.2, dy=k2 * 3.2) - .5)); dirt = ss(.46, .74, T(2.1, 7, .64, 247, sx=2.2, sy=.7))
    c = mul(C(.690, .680, .650), .93 + .07 * k3); c = mix(vein * .30, c, C(.455, .430, .390)); c = mix(ss(.45, .75, T(3.2, 6, .6, 248, dx=k2 * 3.2)) * .10, c, C(.52, .47, .39)); g = mix(ss(.42, .66, T(5, 6, .62, 249)), C(.355, .335, .300), C(.095, .088, .076)); c = mix(edge, g, c); c = mix(dirt * ss(.030, .0, d) * .5, c, C(.17, .15, .12)); c = mix(dirt * .10, c, C(.30, .26, .20))
    return c, lerp(-.0014, (k1 - .5) * .0007 + (fx - .5) * (k2 - .5) * .0016 + (fy - .5) * (k3 - .5) * .0014, edge) + T(2.5, 2, .5, 250) * .0004, lerp(.80, .10 + .10 * T(9, 5, .6, 251) + dirt * .22, edge), 0. * X


def Granite_Panels():
    d, r, c0, fx, fy = bricks(.80, .80, .004, 261, 0., False); k1, k2, k3 = [rnd(r, c0, 262. + i) for i in range(3)]; edge = ss(0., .0015, d); a, p, q = V(230, 265, color=True); a2, p2, q2 = V(95, 266, color=True); cl = T(6, 6, .62, 267, dx=k1 * 3.2, dy=k2 * 3.2)
    c = mix(p, C(.060, .052, .048), C(.235, .150, .115)); c = mix(step(.80, q) * .85, c, C(.400, .345, .310)); c = mix(step(.66, p2) * .60, c, C(.022, .021, .022)); c = mix(ss(.45, .70, cl) * .35, c, C(.165, .090, .066)); c = mul(c, .86 + .24 * k3); c = mix(edge, C(.045, .042, .038), c)
    return c, lerp(-.0030, (k1 - .5) * .0008 + (fx - .5) * (k2 - .5) * .0010, edge), lerp(.8, .13 + .07 * T(7, 5, .6, 268), edge), 0. * X


# ------------------------------------------------------------------ rain marks: not a wall but a set of four masks the game lays over any wall. Top of the picture = top of the wall (3.2 m)
def Rain_Marks():
    dn = 1. - Y / W                                        # 0 at the top edge, 1 at the ground
    ln = T(3.4, 6, .66, 301, sy=0.); st = T(11, 6, .70, 302, sy=.035); st2 = T(34, 4, .7, 303, sy=.05); run = ss(.44, .66, st * .66 + st2 * .34) * ss(1.05, .0, dn / mx(ln * 1.9 - .42, .05)) * (.55 + .45 * T(24, 6, .7, 304))
    top = ss(.62, .30, dn * 5.2 + (T(2.6, 9, .68, 305) - .5) * 1.7) * (.55 + .6 * T(30, 7, .74, 306)); gro = ss(.70, .28, (1. - dn) * 4.6 + (T(2.2, 9, .66, 307) - .5) * 1.5) * (.55 + .55 * T(20, 7, .72, 308))
    dr = T(19, 3, .5, 309, sy=0.); dl = T(8, 4, .6, 310, sy=0.); drip = ss(.66, .74, dr) * ss(1., .15, dn / mx(dl * 2.2 - .5, .06)); return (run, top, gro, drip)


# ------------------------------------------------------------------ the ground: roads, soil, footpaths (made the same way, seen from above)
def stones(cells, seed, wob, lo=.46, hi=.28):               # small stones: how much stone, two lucky numbers
    d, p, q = V(cells, seed, color=True, dx=(T(cells * .8, 3, .6, seed + .5) - .5) * wob, dy=(T(cells * .8, 3, .6, seed + .7) - .5) * wob); return ss(lo, hi, d), p, q


def asphalt(seed, old):
    a, p, q = stones(100, seed, .014); b, p2, q2 = stones(205, seed + 2, .007); b = b * (1. - a); big = T(1.1, 6, .60, seed + 3); show = ss(.36, .62, big * .45 + T(13, 6, .64, seed + 4) * .55)
    s = mix(p, C(.092, .090, .087), C(.225, .218, .206)); s = mix(step(.85, q) * .8, s, C(.300, .262, .218)); bind = mul(C(.070, .068, .066), .78 + .50 * T(46, 5, .66, seed + 5)); c = mix(a * (.42 + .58 * show), bind, s); c = mix(b * (.30 + .45 * show), c, mul(C(.170, .164, .155), .65 + .7 * p2)); c = mix(ss(.42, .80, T(1.9, 7, .64, seed + 6)) * .34, c, C(.205, .186, .160))
    h = a * (.0009 + .0010 * p) + b * .0005 + T(1.2, 4, .5, seed + 7) * .004 + T(60, 4, .6, seed + 8) * .0005; long = crack(.8, .0030, seed + 9, .16, ss(.44, .58, T(.5, 3, .5, seed + 10)))
    if not old: c = mix(long * .8, c, C(.030, .028, .026)); return c, h - long * .005, .80 + .12 * T(9, 5, .6, seed + 11) - .06 * show, 0. * X
    reg = ss(.42, .60, T(.75, 5, .60, seed + 12)); net = crack(8.5, .0024, seed + 13, .022, reg); lose = ss(.590, .625, T(3.4, 8, .66, seed + 14)); g, p3, q3 = stones(62, seed + 15, .024, .52, .30); base = mix(g, C(.098, .080, .062), mix(p3, C(.120, .108, .096), C(.285, .262, .232)))
    c = mix(lose, c, base); c = mix(ss(.40, .74, T(5, 7, .66, seed + 16)) * .30, c, C(.182, .150, .118)); c = mix(sat(net * .85 + long * .8), c, C(.034, .029, .025)); return c, h * (1. - lose) - lose * (.0085 - g * .0060) - net * .0035 - long * .005, .84 + .10 * T(9, 5, .6, seed + 17), 0. * X


def Asphalt_Road(): return asphalt(401, False)
def Asphalt_Old(): return asphalt(441, True)


def Concrete_Road():
    a, p, q = stones(88, 481, .016, .44, .26); show = ss(.52, .74, T(1.6, 7, .64, 482)); por = ss(.36, .18, V(130, 483)) * step(.56, T(22, 4, .6, 484)); net = crack(2.4, .0013, 485, .07, ss(.46, .60, T(.6, 4, .55, 486))); long = crack(.7, .0026, 487, .15, ss(.52, .64, T(.45, 3, .5, 488)))
    c = mul(C(.352, .338, .312), .76 + .26 * T(1.2, 7, .62, 489) + .20 * T(60, 5, .68, 490)); c = mix(a * show * .8, c, mix(p, C(.185, .176, .162), C(.410, .390, .355))); c = mix(ss(.50, .78, T(2.1, 7, .64, 491)) * .40, c, C(.222, .204, .176)); c = mix(ss(.62, .80, T(4.4, 6, .62, 492)) * .5, c, C(.125, .118, .106)); c = mix(sat(net * .7 + long * .85 + por * .55), c, C(.062, .056, .048))
    return c, T(1., 4, .5, 493) * .004 + T(70, 5, .66, 494) * .0008 + a * show * .0009 - por * .0016 - net * .0010 - long * .005, .78 + .14 * T(7, 5, .6, 495), 0. * X


def soil(seed, gravel):
    g1, p, q = stones(26, seed, .040, .40, .24); g1 = g1 * step(.60 if not gravel else .22, q); g2, p2, q2 = stones(64, seed + 2, .018, .44, .28); g2 = g2 * step(.50 if not gravel else .15, q2) * (1. - g1); g3, p3, q3 = stones(150, seed + 4, .008); g3 = g3 * step(.35, q3) * (1. - g1) * (1. - g2); big = T(1.0, 6, .62, seed + 5); mid = T(7, 7, .66, seed + 6)
    if not gravel: earth = mix(ss(.34, .66, big * .5 + mid * .5), C(.158, .092, .058), C(.268, .166, .106)); A_, B_ = C(.128, .070, .050), C(.330, .205, .132)
    else: earth = mix(ss(.34, .66, big * .5 + mid * .5), C(.150, .118, .088), C(.255, .208, .160)); A_, B_ = C(.150, .140, .128), C(.390, .365, .325)
    c = mul(earth, .72 + .56 * T(120, 5, .70, seed + 7)); c = mix(g3 * .7, c, mix(p3, A_, B_)); c = mix(g2, c, mul(mix(p2, A_, B_), .8 + .4 * T(190, 3, .6, seed + 8))); c = mix(g1, c, mul(mix(p, A_, B_), .75 + .5 * T(130, 4, .65, seed + 9))); c = mix(ss(.55, .75, T(3., 7, .64, seed + 10)) * .30, c, C(.120, .084, .056))
    return c, T(.9, 4, .5, seed + 11) * .012 + mid * .006 + T(110, 5, .68, seed + 12) * .0016 + g1 * (.0050 + .0045 * p) + g2 * (.0022 + .0016 * p2) + g3 * .0008, .92 + 0. * X, 0. * X


def Soil_Red(): return soil(521, False)
def Soil_Gravel(): return soil(561, True)


def Pavers():                                              # interlocking blocks 20 x 10 cm; the game gives the colour (red, grey, yellow)
    d, r, c0, fx, fy = bricks(.20, .10, .0045, 601, .0008); k1, k2, k3, k4 = [rnd(r, c0, 602. + i) for i in range(4)]; edge = ss(0., .0035, d); ch = ss(.0, .0085, d); por = ss(.38, .20, V(160, 606)) * step(.52, T(34, 4, .6, 607)); dirt = ss(.44, .74, T(1.7, 7, .64, 608)); wornp = ss(.50, .72, T(2.6, 7, .64, 609) + (k1 - .5) * .16)
    c = mul(C(.640, .630, .605), .74 + .30 * k2 + .22 * T(80, 5, .68, 610)); c = mix(wornp * .45, c, C(.420, .400, .365)); c = mix(por * .6, c, C(.17, .16, .145)); c = mix(dirt * .42, c, C(.225, .190, .150)); j = mix(ss(.42, .60, T(4., 6, .62, 611)), C(.150, .112, .080), C(.074, .090, .034)); c = mix(edge, j, c); black = ss(.62, .72, T(9, 6, .7, 612)) * .5; c = mix(black, c, C(.095, .088, .078))
    return c, lerp(-.0045 + T(60, 4, .6, 613) * .002, ch * .0024 + (k3 - .5) * .0028 + (fx - .5) * (k4 - .5) * .0030 + T(90, 5, .66, 614) * .0006 - por * .0010, edge), lerp(.92, .76 + .10 * T(11, 5, .6, 615), edge), edge * (1. - dirt * .35) * (1. - wornp * .25)


GROUND = 'Asphalt_Road Asphalt_Old Concrete_Road Soil_Red Soil_Gravel Pavers'.split()
ALL = 'Paint_Clean Paint_Old Paint_Peel Mould_Wall Cement_Plaster Laterite_New Laterite_Old Concrete_Block Stone_Cladding Concrete_Cast Tiles_Glazed Granite_Panels Rain_Marks'.split()

# ------------------------------------------------------------------ flat picture from above
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; P = bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX', 'CUDA'):
    try:
        P.compute_device_type = kind; P.get_devices(); [setattr(d, 'use', d.type == kind) for d in P.devices]
        if any(d.use for d in P.devices): cy.device = 'GPU'; print('works on', [d.name for d in P.devices if d.use]); break
    except Exception as e: print(kind, e)
cy.samples = int(A.get('samples', 6)); cy.use_denoising = False; cy.use_adaptive_sampling = False; cy.max_bounces = 0; cy.pixel_filter_type = 'GAUSSIAN'; cy.filter_width = 1.1
sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '32'; sc.render.resolution_x = sc.render.resolution_y = PX; sc.render.film_transparent = False
bpy.ops.mesh.primitive_plane_add(size=W * 3, location=(W / 2, W / 2, 0)); ob = bpy.context.object; mat = bpy.data.materials.new('flat'); mat.use_nodes = True; ob.data.materials.append(mat)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = W; cam.location = (W / 2, W / 2, 5); sc.collection.objects.link(cam); sc.camera = cam
tmp = os.path.join(OUT, '_part.exr')


def shoot(socket):
    for n in [n for n in nt.nodes if n.type in ('EMISSION', 'OUTPUT_MATERIAL')]: nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(socket, e.inputs[0]); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); sc.render.filepath = tmp; bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(tmp); i.colorspace_settings.name = 'Non-Color'; a = np.empty(PX * PX * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(PX, PX, 4)[:, :, :3].copy()


def save(name, a, srgb):
    if srgb: a = a.copy(); q = np.clip(a[..., :3], 0, 1); a[..., :3] = np.where(q <= .0031308, q * 12.92, 1.055 * q ** (1 / 2.4) - .055)
    b = np.ones((PX, PX, 4), np.float32); b[..., :a.shape[2]] = np.clip(a, 0, 1); i = bpy.data.images.new(name, PX, PX, alpha=True, float_buffer=False); i.colorspace_settings.name = 'Non-Color'; i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(b.ravel()); i.filepath_raw = os.path.join(OUT, name + '.png'); i.file_format = 'PNG'; i.save(); bpy.data.images.remove(i)


def blur(h, s):                                            # soft copy that also repeats at the borders
    f = np.fft.rfft2(h); ky = np.fft.fftfreq(PX)[:, None]; kx = np.fft.rfftfreq(PX)[None, :]; return np.fft.irfft2(f * np.exp(-2 * (math.pi * s) ** 2 * (kx * kx + ky * ky)), s=h.shape).astype(np.float32)


for name in (GROUND if A.get('only') == 'ground' else A['only'].split(',') if 'only' in A else ALL):
    t = time.time(); nt = mat.node_tree; nt.nodes.clear(); g = nt.nodes.new('ShaderNodeNewGeometry'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], s.inputs[0]); X, Y = F(s.outputs[0]), F(s.outputs[1]); r = globals()[name]()
    if name == 'Rain_Marks':
        a = shoot(vec(*r[:3])); b = shoot(vec(r[3], 0., 0.)); save('T_WB_' + name, np.dstack((a, b[..., :1])), False); print(name, 'done', round(time.time() - t, 1), 's', flush=True); continue
    col, h, ro, pa = r; c = shoot(col); q = shoot(vec(h, ro, pa)); H = q[..., 0]; m = W / PX; k = float(A.get('strong', 1.25))
    dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * m) * k; dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / (2 * m) * k; l = np.sqrt(dx * dx + dy * dy + 1); N = np.dstack((-dx / l * .5 + .5, dy / l * .5 + .5, 1 / l * .5 + .5))
    ao = np.ones_like(H)
    for sig, st in ((.004, .55), (.014, .55), (.05, .45)): B = blur(H, sig / m); ao *= 1 - st * np.clip((B - H) / (sig * .9), 0, 1)
    lo, hi = np.percentile(H, .5), np.percentile(H, 99.5); save('T_WB_' + name + '_D', c, True); save('T_WB_' + name + '_N', N, False); save('T_WB_' + name + '_M', np.dstack((ao, q[..., 1], (H - lo) / max(hi - lo, 1e-6), q[..., 2])), False)
    print(name, 'done', round(time.time() - t, 1), 's, mean colour', [round(float(v), 3) for v in c.reshape(-1, 3).mean(0)], 'height', round(float(hi - lo) * 1000, 1), 'mm', flush=True)
if os.path.exists(tmp): os.remove(tmp)

# ------------------------------------------------------------------ show them: every wall as a real panel in low sun
if 'preview' in A:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'GPU'; cy.samples = 48; cy.use_denoising = True; NM = [n for n in (GROUND if A.get('only') == 'ground' else ALL) if n != 'Rain_Marks' and os.path.exists(os.path.join(OUT, 'T_WB_' + n + '_D.png'))]; TINT = dict(Pavers=(.62, .22, .15), Paint_Clean=(.93, .84, .62), Paint_Old=(.95, .74, .36), Paint_Peel=(.62, .80, .82), Mould_Wall=(1., .96, .84))
    for i, n in enumerate(NM):
        bpy.ops.mesh.primitive_plane_add(size=3.2, location=((i % 4) * 3.35, 0, -(i // 4) * 3.35), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; mt = bpy.data.materials.new(n); mt.use_nodes = True; o.data.materials.append(mt); t_ = mt.node_tree; bs = next(x for x in t_.nodes if x.type == 'BSDF_PRINCIPLED'); I = {}
        for k in 'DNM':
            q = t_.nodes.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(os.path.join(OUT, f'T_WB_{n}_{k}.png')); q.image.alpha_mode = 'CHANNEL_PACKED'
            if k != 'D': q.image.colorspace_settings.name = 'Non-Color'
            I[k] = q
        sp = t_.nodes.new('ShaderNodeSeparateColor'); t_.links.new(I['M'].outputs[0], sp.inputs[0]); x = t_.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; t_.links.new(I['M'].outputs[1], x.inputs[0]); ai, bi = [q for q in x.inputs if q.name in ('A', 'B') and q.type == 'RGBA']; t_.links.new(I['D'].outputs[0], ai); bi.default_value = (*TINT.get(n, (1, 1, 1)), 1); t_.links.new(next(q for q in x.outputs if q.type == 'RGBA'), bs.inputs['Base Color']); t_.links.new(sp.outputs[1], bs.inputs['Roughness'])
        c_ = t_.nodes.new('ShaderNodeSeparateColor'); t_.links.new(I['N'].outputs[0], c_.inputs[0]); iv = t_.nodes.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; t_.links.new(c_.outputs[1], iv.inputs[1]); j = t_.nodes.new('ShaderNodeCombineColor'); t_.links.new(c_.outputs[0], j.inputs[0]); t_.links.new(iv.outputs[0], j.inputs[1]); t_.links.new(c_.outputs[2], j.inputs[2]); nm = t_.nodes.new('ShaderNodeNormalMap'); t_.links.new(j.outputs[0], nm.inputs['Color']); t_.links.new(nm.outputs[0], bs.inputs['Normal'])
    rows = -(-len(NM) // 4); w = sc.world = bpy.data.worlds.new('w'); w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.52, .68, 1, 1); bg.inputs[1].default_value = .42; l = bpy.data.lights.new('s', 'SUN'); l.energy = 13.; l.color = (1, .90, .76); l.angle = math.radians(.6); lo = bpy.data.objects.new('s', l); sc.collection.objects.link(lo); lo.rotation_euler = (math.radians(50), 0, math.radians(-66))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(4 * 3.35, rows * 3.35); cam.location = (1.5 * 3.35, -9, -(rows - 1) / 2 * 3.35); cam.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(cam); sc.camera = cam; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = -.35; sc.render.resolution_x = int(A.get('pw', 2000)); sc.render.resolution_y = int(sc.render.resolution_x * rows / 4); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; sc.render.filepath = os.path.join(OUT, 'Preview ground.jpg' if A.get('only') == 'ground' else 'Preview.jpg'); bpy.ops.render.render(write_still=True); print('preview', NM)
