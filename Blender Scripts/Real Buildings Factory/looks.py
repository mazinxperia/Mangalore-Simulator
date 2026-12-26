"""Real materials for the builder: scanned surfaces in the measured colour, monsoon stains, glass that mirrors a little unevenly"""
from bk import *; from common import load, ROOT
MT = load(ROOT + '/mats.json'); RN = random.Random(5); lum = lambda h: sum(int(h[i:i + 2], 16) for i in (1, 3, 5)) / 3; sat = lambda h: max(int(h[i:i + 2], 16) for i in (1, 3, 5)) - min(int(h[i:i + 2], 16) for i in (1, 3, 5))
def alb(h, k=.7): v = [((int(h[i:i + 2], 16) / 255) ** 2.2 * k) ** (1 / 2.2) for i in (1, 3, 5)]; return '#%02x%02x%02x' % tuple(int(255 * min(1, x)) for x in v)      # a photo is lit, paint is darker than it looks
WB = [1., 1., 1.]
def pho(h, k=1.):
    """colour taken from a photo -> paint: the photo's own white counts as white paint, so cloudy or yellow light goes out"""
    v = [min(.88, ((int(h[i:i + 2], 16) / 255) ** 2.2) * WB[n] * k) for n, i in enumerate((1, 3, 5))]; return '#%02x%02x%02x' % tuple(int(255 * x ** (1 / 2.2)) for x in v)
def pic(p, nc=False):
    i = bpy.data.images.load(p, check_existing=True)
    if nc: i.colorspace_settings.name = 'Non-Color'
    return i
def scale(q, c, k):
    x = q.n('VectorMath', operation='SCALE'); q.put(x.inputs[0], c if not hasattr(c, '__len__') else tuple(c)[:3]); q.put(x.inputs['Scale'], k); return x.outputs[0]
def scan(name, key, col=None, k=.9, bump=.4, rough=1., dirt=0., dcol='#37332a', size=None, macro=.12, metal=0., tint=.12, coat=0., gloss=None, turn=0.):
    """scanned surface; col = its colour is replaced by this one, the structure of the scan stays"""
    a = MT[key]; q = Nodes(name); s = size or a['size']; v = q.n('Mapping', {'Vector': q.n('TexCoord').outputs['Object'], 'Scale': (1 / s,) * 3, 'Location': tuple(RN.random() * 3 for _ in range(3)), 'Rotation': (0, 0, turn)}).outputs[0]; T = lambda p, nc: q.n('TexImage', {'Vector': v}, image=pic(p, nc), projection='BOX', projection_blend=.2).outputs[0]; c = T(a['color'], False)
    if col: g = q.math('DIVIDE', q.n('RGBToBW', {'Color': c}).outputs[0], a['mean']); L = lin(col); m = .2126 * L[0] + .7152 * L[1] + .0722 * L[2]; c = q.mix(tint, scale(q, L, q.math('ADD', q.math('MULTIPLY', g, k), 1 - k)), scale(q, c, m / a['mean']))
    c = q.mix(1., c, q.ramp(q.noise(.16, detail=4), (.3, 1 - macro), (.7, 1.)), 'MULTIPLY'); r = T(a['rough'], True) if a['rough'] and gloss is None else gloss or .6; r = q.math('MULTIPLY', r, rough) if rough != 1. else r
    if dirt: st = q.ramp(q.noise(1.1, (2.6, 2.6, .10), 6, .62), (.48, 0), (.78, 1)); cl = q.ramp(q.noise(.16, (1, 1, 1), 5), (.35, .2), (.7, 1)); kd = q.math('MULTIPLY', q.math('MULTIPLY', st, cl), dirt); c = q.mix(kd, c, lin(dcol))
    q.set(Base_Color=c, Roughness=r, Metallic=metal); coat and q.set(Coat_Weight=coat, Coat_Roughness=.08)
    if a['disp'] and bump: q.put(q.b.inputs['Normal'], q.n('Bump', {'Height': T(a['disp'], True), 'Strength': bump, 'Distance': .012 * s}).outputs[0])
    return q.m
def pane(name, col, wave=.05):
    """window glass: part mirror, part see-through; real panes are never perfectly flat"""
    s = Nodes(name); n = s.n('Bump', {'Height': s.noise(.8, detail=1), 'Strength': wave, 'Distance': .05}).outputs[0]; g = s.n('BsdfGlossy', {'Color': (1, 1, 1, 1), 'Roughness': .015, 'Normal': n}); tr = s.n('BsdfTransparent', {'Color': lin(col)}); fr = s.n('Fresnel', {'IOR': 1.52, 'Normal': n}).outputs[0]; dust = s.ramp(s.noise(1.3, (1, 1, .4), 5), (.45, 0), (.8, .10)); d = s.n('BsdfDiffuse', {'Color': lin('#8f8a80')}); m = s.n('MixShader', {0: s.math('ADD', s.math('MULTIPLY', fr, .95), .05)}); s.t.links.new(tr.outputs[0], m.inputs[1]); s.t.links.new(g.outputs[0], m.inputs[2]); m2 = s.n('MixShader', {0: dust}); s.t.links.new(m.outputs[0], m2.inputs[1]); s.t.links.new(d.outputs[0], m2.inputs[2]); o = next(x for x in s.t.nodes if x.type == 'OUTPUT_MATERIAL'); s.t.links.new(m2.outputs[0], o.inputs[0]); return s.m
def stainm(name, key, k, dark='#23211b'):
    """see-through dirt picture that lies on the wall"""
    a = MT[key]; q = Nodes(name); uv = q.n('TexCoord').outputs['UV']; o = q.n('TexImage', {'Vector': uv}, image=pic(a['opacity'], True)).outputs[0]; q.set(Base_Color=q.mix(.65, q.n('TexImage', {'Vector': uv}, image=pic(a['color'])).outputs[0], lin(dark)), Roughness=.92, Alpha=q.math('MULTIPLY', q.math('MULTIPLY', o, k), q.ramp(q.noise(.45, detail=3), (.35, .15), (.62, 1)))); return q.m
def picm(name, png, glow=0.):
    q = Nodes(name); i = q.n('TexImage', {'Vector': q.n('TexCoord').outputs['UV']}, image=pic(png)).outputs[0]; q.set(Base_Color=i, Roughness=.4); glow and q.set(Emission_Color=i, Emission_Strength=glow); return q.m
