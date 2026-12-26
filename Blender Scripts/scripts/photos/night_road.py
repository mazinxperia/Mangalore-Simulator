"""Long exposure on the highway: the driving cars are not drawn, their lamps leave long lines; orange light under every street lamp; windows in different colours. on() and off() switch it for the picture."""
import bpy, numpy as np, random, math
from mathutils import Vector
def strip(name):
    v = bpy.data.objects[name].data.vertices; n = len(v) // 2; a = np.empty(len(v) * 3); v.foreach_get('co', a); a = a.reshape(-1, 3); return a[:n], a[n:2 * n]
def _mat(name, col, k):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = k; o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE' if k < 1 else 'AUTO'; return m
def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in SC.collection.children: SC.collection.children.link(c)
    for o in list(c.objects): bpy.data.objects.remove(o)
    return c
def trails(k=1., y0=-900, y1=1500, seed=4, toward='West', dens=1.):
    """toward = the side whose cars come to the camera (white), the other one shows the red tail lamps"""
    c = col('PHOTO TRAILS'); R = random.Random(seed); W = [_mat('Trail White', (1., .80, .52), 9 * k), _mat('Trail White 2', (.92, .95, 1.), 9 * k)]; T = [_mat('Trail Red', (1., .035, .008), 11 * k)]; A = _mat('Trail Amber', (1., .36, .03), 7 * k)
    for side in ('East', 'West'):
        a, b = strip('NH66 East Side (to Kerala)' if side == 'East' else 'NH66 West Side (to Udupi)'); q = (a[:, 1] > y0) & (a[:, 1] < y1); a, b = a[q], b[q]; head = side == toward; n = len(a)
        for lane in (.24, .52, .78):
            for i in range(int(R.randint(5, 8) * dens)):
                L = R.randint(14, n - 2); s = R.randint(-L // 2, n - 3); e = min(n, s + L); s = max(0, s)
                if e - s < 6: continue
                j = R.uniform(-.055, .055); two = R.random() < .3; z = R.uniform(.55, .8) if head else R.uniform(.7, 1.05); bus = R.random() < .14; drift = R.uniform(-.03, .03)
                for off in ((0.,) if two else (-.62, .62)):
                    cu = bpy.data.curves.new('Trail', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = R.uniform(.022, .05) * (1. if head else .85); cu.bevel_resolution = 1; cu.resolution_u = 2; sp = cu.splines.new('POLY'); P = a[s:e]; Q = b[s:e]; f = lane + j + drift * np.sin(np.linspace(0, 5, e - s)); X = P + (Q - P) * f[:, None]; w = np.linalg.norm(Q - P, axis=1)[:, None]; X = X + (Q - P) / w * off; X[:, 2] += z + (1.1 if bus else 0); sp.points.add(len(X) - 1); sp.points.foreach_set('co', np.c_[X, np.ones(len(X))].ravel()); cu.materials.append(R.choice(W) if head else T[0]); c.objects.link(bpy.data.objects.new('Trail', cu))
                    if bus: cv = cu.copy(); cv.materials[0] = A; o = bpy.data.objects.new('Trail', cv); o.location.z = 1.5; c.objects.link(o)
    print('trails', len(c.objects))
def lamps(center, radius=900., power=420., colour=(1., .47, .13), hwpower=1.5):
    o = bpy.data.objects['Street Lights and Power Poles']; me = o.data; n = len(me.vertices); p = np.empty(n * 3); me.attributes['position'].data.foreach_get('vector', p); p = p.reshape(-1, 3); k = np.empty(n, int); me.attributes['kind'].data.foreach_get('value', k); r = np.empty(n, 'f4'); me.attributes['rot'].data.foreach_get('value', r); print('kinds', dict(zip(*np.unique(k, return_counts=True)))); c = col('PHOTO LAMPS'); a, b = strip('NH66 East Side (to Kerala)'); mid = (a + b) / 2; m = 0
    L = {}
    for nm, f in (('PHOTO LAMP', 1.), ('PHOTO LAMP HIGHWAY', hwpower)): l = bpy.data.lights.get(nm) or bpy.data.lights.new(nm, 'SPOT'); l.energy = power * f; l.color = colour; l.spot_size = math.radians(150); l.spot_blend = .8; l.shadow_soft_size = .18; L[nm] = l
    for i in np.flatnonzero((k == LAMPKIND) & (np.hypot(p[:, 0] - center[0], p[:, 1] - center[1]) < radius)):
        d = np.hypot(mid[:, 0] - p[i, 0], mid[:, 1] - p[i, 1]).min(); q = bpy.data.objects.new('Photo Lamp', L['PHOTO LAMP HIGHWAY' if d < 16 else 'PHOTO LAMP']); q.location = (p[i, 0] + 2.4 * math.cos(r[i]), p[i, 1] + 2.4 * math.sin(r[i]), p[i, 2] + 9.3); c.objects.link(q); m += 1
    print('orange lamps', m)
LAMPKIND = 1
def nocars(y0=-900, y1=1500):
    """without the cars and lamps on the two carriageways (in copies, the originals stay)"""
    S_ = [strip('NH66 East Side (to Kerala)'), strip('NH66 West Side (to Udupi)')]; from mathutils.kdtree import KDTree; M = np.concatenate([(a + b) / 2 for a, b in S_]); W = np.concatenate([np.linalg.norm(b - a, axis=1) / 2 for a, b in S_]); K = KDTree(len(M)); [K.insert(v, i) for i, v in enumerate(M)]; K.balance()
    def onroad(v): q, i, d = K.find(v); e = Vector(v) - Vector(M[i]); return y0 < v[1] < y1 and math.hypot(e.x, e.y) < math.hypot(W[i], 5.2) + .3 and abs(e.z) < 3.
    for n in ('Traffic and Parked Vehicles', 'More Traffic'):
        o = bpy.data.objects[n]; o['was'] = o.get('was') or o.data.name; me = bpy.data.meshes[o['was']].copy(); me.name = o['was'] + ' (photo)'; at = me.attributes['scl']; c = 0
        for i, v in enumerate(me.vertices):
            if onroad(v.co):
                if at.data_type == 'FLOAT': at.data[i].value = 0.
                else: at.data[i].vector = (0, 0, 0)
                c += 1
        bpy.data.meshes[o['was']].use_fake_user = True; o.data = me; print(n, 'taken from the highway', c)
    import bmesh; o = bpy.data.objects['Vehicle Lamps (evening)']; o['was'] = o.get('was') or o.data.name; me = bpy.data.meshes[o['was']].copy(); bpy.data.meshes[o['was']].use_fake_user = True; b = bmesh.new(); b.from_mesh(me); F = [f for f in b.faces if onroad(f.calc_center_median())]; bmesh.ops.delete(b, geom=F, context='FACES'); b.to_mesh(me); b.free(); o.data = me; print('car lamps out', len(F))
def windows_colour():
    r = bpy.data.materials['R Glass'].node_tree.nodes['Color Ramp.001'].color_ramp; r.interpolation = 'CONSTANT'
    while len(r.elements) > 1: r.elements.remove(r.elements[-1])
    r.elements[0].position = 0.; r.elements[0].color = (1., .42, .12, 1)
    for p, cc in ((.24, (1., .60, .27)), (.46, (1., .74, .44)), (.66, (1., .88, .68)), (.80, (.80, .90, 1.)), (.90, (1., .50, .18))): r.elements.new(p).color = (*cc, 1)
def off():
    for n in ('Traffic and Parked Vehicles', 'More Traffic', 'Vehicle Lamps (evening)'):
        o = bpy.data.objects[n]
        if o.get('was'): o.data = bpy.data.meshes[o['was']]
    for n in ('PHOTO TRAILS', 'PHOTO LAMPS'):
        if n in bpy.data.collections: bpy.data.collections[n].hide_render = bpy.data.collections[n].hide_viewport = True
