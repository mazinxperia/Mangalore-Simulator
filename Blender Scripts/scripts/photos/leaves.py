"""Leaf and petal cards were plain squares. Now a mask in the surface cuts twigs with small leaves (trees) or round petals (flowers) out of every card. Cards without a place on the picture get one first."""
import bpy, numpy as np
def cards(me, index):
    """picture places 0..1 for every card with this surface (triangles: two of them make a card)"""
    uv = me.uv_layers.active or me.uv_layers.new(name='UVMap'); n = len(me.polygons); mi = np.empty(n, int); me.polygons.foreach_get('material_index', mi); st = np.empty(n, int); me.polygons.foreach_get('loop_start', st); lt = np.empty(n, int); me.polygons.foreach_get('loop_total', lt); lv = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', lv); co = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); U = np.empty(len(me.loops) * 2, 'f4'); uv.data.foreach_get('uv', U); U = U.reshape(-1, 2)
    q = np.flatnonzero((mi == index) & (lt == 4))
    if len(q): L = st[q][:, None] + np.arange(4); U[L] = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], 'f4')
    t = np.flatnonzero((mi == index) & (lt == 3))
    if len(t) and np.ptp(U[st[t][:, None] + np.arange(3)], axis=(0, 1)).max() < .01:
        L = st[t][:, None] + np.arange(3); V = lv[L]; P = co[V]; e = np.stack([np.linalg.norm(P[:, (i + 1) % 3] - P[:, (i + 2) % 3], axis=1) for i in range(3)], 1); k = e.argmax(1); r = np.arange(len(t)); a, b, c = L[r, k], L[r, (k + 1) % 3], L[r, (k + 2) % 3]; va, vb, vc = V[r, k], V[r, (k + 1) % 3], V[r, (k + 2) % 3]; sw = vb > vc; lo = np.where(sw, c, b); hi = np.where(sw, b, c); U[lo] = (0, 0); U[hi] = (1, 1); U[a] = np.where((np.arange(len(t)) % 2 == 0)[:, None], (1, 0), (0, 1))
    uv.data.foreach_set('uv', U.ravel()); me.update()
def shape(m, N, wide, long_):
    t = m.node_tree; L = t.links; out = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL' and q.is_active_output)
    if any(q.name == 'LEAF SHAPE' for q in t.nodes): return
    src = out.inputs['Surface'].links[0].from_socket; M = lambda op, a, b=0.: node('ShaderNodeMath', op, a, b)
    def node(ty, op, a, b):
        d = t.nodes.new(ty); d.operation = op
        for i, v in enumerate((a, b)): L.new(v, d.inputs[i]) if hasattr(v, 'is_output') else setattr(d.inputs[i], 'default_value', v)
        return d.outputs[0]
    u = t.nodes.new('ShaderNodeUVMap'); s = t.nodes.new('ShaderNodeSeparateXYZ'); L.new(u.outputs[0], s.inputs[0]); x, y = M('MULTIPLY', s.outputs[0], N), M('MULTIPLY', s.outputs[1], N); cx, cy = M('FLOOR', x), M('FLOOR', y); wn = t.nodes.new('ShaderNodeTexWhiteNoise'); c = t.nodes.new('ShaderNodeCombineXYZ'); L.new(cx, c.inputs[0]); L.new(cy, c.inputs[1]); L.new(c.outputs[0], wn.inputs[0]); an = M('ADD', M('MULTIPLY', wn.outputs['Value'], 1.5), .1); fx, fy = M('SUBTRACT', M('FRACT', x), .5), M('SUBTRACT', M('FRACT', y), .5); co, si = M('COSINE', an), M('SINE', an); px = M('ADD', M('MULTIPLY', fx, co), M('MULTIPLY', fy, si)); py = M('SUBTRACT', M('MULTIPLY', fy, co), M('MULTIPLY', fx, si)); q = M('DIVIDE', px, long_); w = M('MULTIPLY', M('SUBTRACT', 1., M('MULTIPLY', q, q)), wide); f = M('LESS_THAN', M('ABSOLUTE', py), w); f.node.name = 'LEAF SHAPE'
    tr = t.nodes.new('ShaderNodeBsdfTransparent'); mx = t.nodes.new('ShaderNodeMixShader'); L.new(f, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(src, mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
DO = {'forest1 - SimpleProceduralLeaf': (2, .24, .56), 'forest2 - SimpleProceduralLeaf': (3, .24, .58), 'Flower Yellow': (1, .30, .56), 'Flower Pink': (1, .36, .54), 'Flower White': (1, .36, .54), 'Almond Leaf': (1, .30, .60)}; k = 0; seen = set()
for o in bpy.data.objects:
    if o.type != 'MESH' or o.data.name in seen: continue
    seen.add(o.data.name)
    for i, m in enumerate(o.data.materials):
        if m and m.name in DO: cards(o.data, i); k += 1
for n, a in DO.items(): shape(bpy.data.materials[n], *a)
print('leaf shapes for', k, 'models')
