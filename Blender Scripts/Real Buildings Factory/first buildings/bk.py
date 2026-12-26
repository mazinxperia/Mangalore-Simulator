"""Small kit for real buildings: walls as frames (place along the wall, height, distance in front), panels, windows, boards, 3D letters, materials with weather. Metres."""
import bpy, math, random, json, os
from mathutils import Vector, Matrix
lin = lambda h: tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))) + (1.,)
class Mesh:
    """collects faces; one object per name, materials by name; 'tint' = random value per panel, uv in metres or 0-1"""
    def __init__(s, name): s.n, s.v, s.f, s.m, s.t, s.u = name, [], [], [], [], []
    def face(s, P, mat, tint=.5, uv=None): k = len(s.v); s.v += [tuple(p) for p in P]; s.f.append(tuple(range(k, k + len(P)))); s.m.append(mat); s.t.append(tint); s.u.append(uv)
    def hexa(s, A, B, mat, tint=.5, back=False, side=None):
        """A = front corners (counter-clockwise from outside), B = same corners at the back"""
        s.face(A, mat, tint); n = len(A)
        for i in range(n): j = (i + 1) % n; s.face([A[i], B[i], B[j], A[j]], side or mat, tint)
        if back: s.face(B[::-1], mat, tint)
    def box(s, x0, x1, y0, y1, z0, z1, mat, tint=.5):
        a = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]; b = [(x, y1, z) for x, _, z in a]; s.hexa(a, b, mat, tint, True)
    def done(s, M, smooth=False):
        me = bpy.data.meshes.new(s.n); me.from_pydata(s.v, [], s.f); names = list(dict.fromkeys(s.m)); [me.materials.append(M[n]) for n in names]; ix = {n: i for i, n in enumerate(names)}
        me.polygons.foreach_set('material_index', [ix[m] for m in s.m]); a = me.attributes.new('tint', 'FLOAT', 'FACE'); a.data.foreach_set('value', s.t); u = me.uv_layers.new(name='UVMap'); d = []
        for f, q in zip(s.f, s.u): d += [c for p in (q or [(0, 0)] * len(f)) for c in p]
        u.data.foreach_set('uv', d); smooth and me.polygons.foreach_set('use_smooth', [True] * len(s.f)); me.validate(); o = bpy.data.objects.new(s.n, me); bpy.context.collection.objects.link(o); return o
class Frame:
    """wall: point(s along the wall, z, d in front). o = start (x, y), du = step per metre, looks to the side n"""
    def __init__(f, o, du, n): f.o, f.du, f.nn = Vector(o), Vector(du), Vector(n).normalized()
    def p(f, s, z, d=0.): q = f.o + f.du * s + f.nn * d; return (q.x, q.y, z)
    def quad(f, s0, s1, z0, z1, d=0.):
        P = [f.p(s0, z0, d), f.p(s1, z0, d), f.p(s1, z1, d), f.p(s0, z1, d)]; return P if f.du.x * f.nn.y - f.du.y * f.nn.x < 0 else [P[1], P[0], P[3], P[2]]
    def block(f, M, s0, s1, z0, z1, d0, d1, mat, tint=.5, back=False): M.hexa(f.quad(s0, s1, z0, z1, d1), f.quad(s0, s1, z0, z1, d0), mat, tint, back)
def cuts(r, H):
    """rectangle minus holes -> rectangles"""
    R = [r]
    for a0, a1, b0, b1 in H:
        N = []
        for s0, s1, z0, z1 in R:
            if a1 <= s0 + 1e-3 or a0 >= s1 - 1e-3 or b1 <= z0 + 1e-3 or b0 >= z1 - 1e-3: N.append((s0, s1, z0, z1)); continue
            if b0 > z0 + 1e-3: N.append((s0, s1, z0, b0))
            if b1 < z1 - 1e-3: N.append((s0, s1, b1, z1))
            y0, y1 = max(z0, b0), min(z1, b1)
            if a0 > s0 + 1e-3: N.append((s0, a0, y0, y1))
            if a1 < s1 - 1e-3: N.append((a1, s1, y0, y1))
        R = N
    return [q for q in R if q[1] - q[0] > .03 and q[3] - q[2] > .03]
def panels(M, f, S, Z, mat, holes=(), gap=.012, thick=.05, tilt=.004, rnd=random.Random(1), d=0.):
    """cladding: grid lines S (along) and Z (up). Every panel is its own thin box, a hair out of true like in reality (that breaks up the reflections)"""
    for a, b in zip(S, S[1:]):
        for c, e in zip(Z, Z[1:]):
            t = rnd.random()
            for s0, s1, z0, z1 in cuts((a, b, c, e), holes):
                g = gap / 2; k = [rnd.uniform(-tilt, tilt) for _ in range(3)]; s0, s1, z0, z1 = s0 + g, s1 - g, z0 + g, z1 - g; q = lambda s, z, x: f.p(s, z, d + thick + (k[0] + k[1] * (s - s0) / (s1 - s0) + k[2] * (z - z0) / (z1 - z0) if x else -thick))
                A = [q(s0, z0, 1), q(s1, z0, 1), q(s1, z1, 1), q(s0, z1, 1)]; B = [q(s0, z0, 0), q(s1, z0, 0), q(s1, z1, 0), q(s0, z1, 0)]
                if f.du.x * f.nn.y - f.du.y * f.nn.x >= 0: A, B = [A[i] for i in (1, 0, 3, 2)], [B[i] for i in (1, 0, 3, 2)]
                M.hexa(A, B, mat, t)
    for r in cuts((S[0], S[-1], Z[0], Z[-1]), holes): M.face(f.quad(*r, d - .02), 'joint')
def lines(a, b, step, start=None):
    x = [a]; q = (start if start is not None else a) + step
    while q < b - step * .25: q > a + step * .25 and x.append(q); q += step
    return x + [b]
def window(M, f, s0, s1, z0, z1, cols, rows, depth=.12, bar=.05, frame='alu_dark', glass='glass', inside=None, d=0., back=.35):
    """opening with frame bars, glass and something behind"""
    for a, b, c, e in ((s0, s0 + bar, z0, z1), (s1 - bar, s1, z0, z1), (s0, s1, z0, z0 + bar), (s0, s1, z1 - bar, z1)): f.block(M, a, b, c, e, d - depth - .05, d + .02, frame)
    for i in range(1, cols): x = s0 + (s1 - s0) * i / cols; f.block(M, x - bar / 2, x + bar / 2, z0, z1, d - depth - .05, d - depth + .05, frame)
    for i in range(1, rows): y = z0 + (z1 - z0) * i / rows; f.block(M, s0, s1, y - bar / 2, y + bar / 2, d - depth - .05, d - depth + .05, frame)
    for i in range(cols):
        for j in range(rows): M.face(f.quad(s0 + (s1 - s0) * i / cols, s0 + (s1 - s0) * (i + 1) / cols, z0 + (z1 - z0) * j / rows, z0 + (z1 - z0) * (j + 1) / rows, d - depth), glass, random.random())
    if inside: M.face(f.quad(s0, s1, z0, z1, d - depth - back), inside)
def board(M, f, s0, s1, z0, z1, img, d0=.0, d1=.22, rim=.07, side='alu_grey'):
    """sign box: metal frame and picture"""
    f.block(M, s0, s1, z0, z1, d0, d1, side); q = f.quad(s0 + rim, s1 - rim, z0 + rim, z1 - rim, d1 + .012); M.face(q, 'sign_' + img, .5, [(0, 0), (1, 0), (1, 1), (0, 1)])
def letters(name, loops, mat, side, f, s0, z0, w=None, h=None, thick=.12, d=.1):
    """every outer outline with its own holes is one piece: parts of a Kannada letter may overlap"""
    ar = lambda l: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(l, l[1:] + l[:1])) / 2; L = [l for l in loops if len(l) > 2]; big = max(L, key=lambda l: abs(ar(l))); sg = 1 if ar(big) > 0 else -1; X = [p[0] for l in L for p in l]; Y = [p[1] for l in L for p in l]; bx = (min(X), max(X), min(Y), max(Y)); out = [l for l in L if ar(l) * sg > 0]
    def within(p, l): return sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(l, l[1:] + l[:1])) % 2
    G = {i: [l] for i, l in enumerate(out)}
    for l in L:
        if ar(l) * sg < 0: c = [i for i, q in enumerate(out) if within(l[0], q)]; c and G[min(c, key=lambda i: abs(ar(out[i])))].append(l)
    return [_piece(f'{name} {i}', q, bx, mat, side, f, s0, z0, w, h, thick + .003 * (i % 3), d) for i, q in G.items()]
def _piece(name, loops, bx, mat, side, f, s0, z0, w, h, thick, d):
    """real 3D letters from outlines, lower left corner at (s0, z0)"""
    x0, x1, y0, y1 = bx; k = w / (x1 - x0) if w else h / (y1 - y0); c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = thick / 2; c.bevel_depth = .012; c.bevel_resolution = 1
    for l in loops:
        if len(l) < 3: continue
        s = c.splines.new('POLY'); s.points.add(len(l) - 1); s.use_cyclic_u = True
        for q, p in zip(s.points, l): q.co = ((p[0] - x0) * k, (y1 - p[1]) * k, 0, 1)
    o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o); u = Vector((f.du.x, f.du.y, 0)).normalized(); n = Vector((f.nn.x, f.nn.y, 0)); o.matrix_world = Matrix.Translation(Vector(f.p(s0, z0, d + thick / 2))) @ Matrix((u, Vector((0, 0, 1)), n)).transposed().to_4x4()
    bpy.context.view_layer.update(); e = bpy.data.meshes.new_from_object(o); mw = o.matrix_world.copy(); bpy.data.objects.remove(o); e.materials.clear(); e.materials.append(mat); e.materials.append(side)
    for p in e.polygons: p.material_index = 0 if p.normal.z > .9 else 1
    o = bpy.data.objects.new(name, e); bpy.context.collection.objects.link(o); o.matrix_world = mw; return o
# ---------------------------------------------------------------- materials
class Nodes:
    def __init__(s, name):
        m = bpy.data.materials.new(name); m.use_nodes = True; s.m, s.t = m, m.node_tree; s.b = next(n for n in s.t.nodes if n.type == 'BSDF_PRINCIPLED')
    def n(s, kind, inp=None, **kw):
        x = s.t.nodes.new('ShaderNode' + kind); [setattr(x, k, v) for k, v in kw.items()]
        for k, v in (inp or {}).items(): s.put(x.inputs[k], v)
        return x
    def put(s, i, v):
        if hasattr(v, 'bl_rna') and hasattr(v, 'links'): s.t.links.new(v, i)
        else: i.default_value = v
    def set(s, **kw): [s.put(s.b.inputs[k.replace('_', ' ')], v) for k, v in kw.items()]; return s
    def noise(s, scale, stretch=(1, 1, 1), detail=4, rough=.55, vec=None): p = vec or s.n('TexCoord').outputs['Object']; q = s.n('Mapping', {'Vector': p, 'Scale': stretch}).outputs[0]; return s.n('TexNoise', {'Vector': q, 'Scale': scale, 'Detail': detail, 'Roughness': rough}).outputs[0]
    def ramp(s, v, *pts): r = s.n('ValToRGB', {'Fac': v}); e = r.color_ramp.elements; [e.new(.5) for _ in pts[2:]]; [(setattr(q, 'position', p), setattr(q, 'color', c if hasattr(c, '__len__') else (c, c, c, 1))) for q, (p, c) in zip(e, pts)]; return r.outputs[0]
    def mix(s, f, a, b, how='MIX'): x = s.n('Mix', data_type='RGBA', blend_type=how); s.put(x.inputs[0], f); s.put(x.inputs[6], a); s.put(x.inputs[7], b); return x.outputs[2]
    def math(s, op, a, b=0., c=0.): x = s.n('Math', operation=op); [s.put(i, v) for i, v in zip(x.inputs, (a, b, c))]; return x.outputs[0]
    def bump(s, h, k=.2, dist=.02): s.put(s.b.inputs['Normal'], s.n('Bump', {'Height': h, 'Strength': k, 'Distance': dist}).outputs[0]); return s
def clad(name, col, rough=.35, metal=0., vary=.06, dirt=.35, dcol='#5b5546', coat=0., hue=None):
    """painted or glass cladding: every panel a little different, rain streaks down, dust, uneven gloss"""
    s = Nodes(name); t = s.n('Attribute', attribute_name='tint').outputs['Fac']; c = s.mix(s.math('MULTIPLY', t, vary * 4), lin(col), lin(hue or col)); c = s.mix(1., c, s.ramp(t, (0, 1 - vary * 1.6), (.5, 1.), (1, 1 - vary * .5)), 'MULTIPLY')
    st = s.ramp(s.noise(1.1, (2.6, 2.6, .10), 6, .62), (.46, 0), (.74, 1)); cl = s.ramp(s.noise(.16, (1, 1, 1), 5), (.35, .25), (.7, 1)); k = s.math('MULTIPLY', s.math('MULTIPLY', st, cl), dirt); c = s.mix(k, c, lin(dcol)); f = s.noise(9., (1, 1, 1), 3)
    s.set(Base_Color=c, Metallic=metal, Roughness=s.math('ADD', s.math('MULTIPLY', k, .5), s.math('ADD', rough, s.math('MULTIPLY', f, .10)))); coat and s.set(Coat_Weight=coat, Coat_Roughness=.03); return s.m
def plain(name, col, rough=.5, metal=0., bump=0., scale=8., vary=.15, emit=0.):
    s = Nodes(name); f = s.noise(scale); s.set(Base_Color=s.mix(1., lin(col), s.ramp(f, (.3, 1 - vary), (.7, 1.)), 'MULTIPLY'), Roughness=rough, Metallic=metal); bump and s.bump(f, bump)
    if emit: s.set(Emission_Color=lin(col), Emission_Strength=emit)
    return s.m
def glassm(name, col, rough=.02, trans=.75):
    """window glass without refraction: part mirror, part see-through"""
    s = Nodes(name); g = s.n('BsdfGlossy', {'Color': (1, 1, 1, 1), 'Roughness': rough}); tr = s.n('BsdfTransparent', {'Color': lin(col)}); fr = s.n('Fresnel', {'IOR': 1.55}).outputs[0]; m = s.n('MixShader', {0: s.math('ADD', s.math('MULTIPLY', fr, .9), .06)}); s.t.links.new(tr.outputs[0], m.inputs[1]); s.t.links.new(g.outputs[0], m.inputs[2]); o = next(n for n in s.t.nodes if n.type == 'OUTPUT_MATERIAL'); s.t.links.new(m.outputs[0], o.inputs[0]); return s.m
def signm(name, png, glow=0., rough=.32):
    s = Nodes(name); i = s.n('TexImage', image=bpy.data.images.load(png)); d = s.ramp(s.noise(.9, (3, 3, .3), 5), (.5, 1.), (.8, .82)); s.set(Base_Color=s.mix(1., i.outputs[0], d, 'MULTIPLY'), Roughness=rough); glow and s.set(Emission_Color=i.outputs[0], Emission_Strength=glow); return s.m

FREE = r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Game Project\NorthernSkyCity\SourceFiles\Mangalore' + '\\'
def asset(kind, name):
    """our own plants and vehicles, hidden, ready to be copied"""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=FREE + (f'free\\glb\\{name}.glb' if kind == 'free' else f'glb\\v2_{name}.glb')); O = [o for o in bpy.data.objects if o not in old]; K = []
    for o in O:
        if o.type != 'MESH' or 'GlassFar' in o.name: continue
        for sl in o.material_slots:
            m = sl.material; n = m.name.split('.')[0]; key = 'A_' + n
            if key in bpy.data.materials: sl.material = bpy.data.materials[key]; continue
            q = Nodes(key); f = FREE + (f'free\\tex\\{n}_D.png' if kind == 'free' else f'tex\\T_MG_{n}_D.png')
            if os.path.exists(f):
                i = q.n('TexImage', image=bpy.data.images.load(f)); q.set(Base_Color=i.outputs[0], Roughness=.6); kind == 'free' and 'leaf' in n + 'leaves' * ('leaves' in n) and q.set(Alpha=i.outputs[1])
            elif 'Glass' in n: q.set(Base_Color=(.01, .012, .014, 1), Roughness=.04)
            else: q.set(Base_Color=q.n('VertexColor').outputs[0], Roughness=.3, Coat_Weight=.5)
            sl.material = q.m
        K.append((o.data, o.matrix_world.copy()))
    [bpy.data.objects.remove(o) for o in O]; return K
def put(K, x, y, z, turn=0., size=1.):
    for me, mw in K: o = bpy.data.objects.new('outside', me); bpy.context.collection.objects.link(o); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(size, 4) @ mw
