"""Finished building models -> plain arrays for the game (triangles, colours, places of the shared parts). Runs in Blender without a window: blender -b --python r1_extract.py -- <id> <id> ...   -> work/<id>/game.npz + game.json"""
import bpy, sys, os, json, re, numpy as np
from mathutils import Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); FAC = os.path.dirname(HERE); MT = json.load(open(FAC + '/mats.json')); KEY = {os.path.basename(v['color']).lower(): k for k, v in MT.items() if v.get('color')}
ROOMY = re.compile(r'^(room_|curtain|blind|paper$)'); LUM = np.array([.2126, .7152, .0722])
def ev(s, d=0):
    """middle colour or number of a socket"""
    if d > 14: return np.array([.5] * 3)
    if not s.links:
        v = getattr(s, 'default_value', .5); v = np.array(list(v)[:3], float) if hasattr(v, '__len__') else np.full(3, float(v)); return v if len(v) == 3 else np.resize(v, 3)
    n = s.links[0].from_node; t = n.bl_idname[10:]; I = n.inputs
    if t == 'Mix':
        f = ev(I[0], d + 1).mean(); a, b = (ev(I[6], d + 1), ev(I[7], d + 1)) if n.data_type == 'RGBA' else (ev(I[2], d + 1), ev(I[3], d + 1)); return a * (1 - f) + (a * b if n.blend_type == 'MULTIPLY' else b) * f
    if t == 'ValToRGB': return np.array(list(n.color_ramp.evaluate(float(np.clip(ev(I[0], d + 1).mean(), 0, 1))))[:3])
    if t == 'VectorMath': return ev(I[0], d + 1) * (ev(I['Scale'], d + 1).mean() if n.operation == 'SCALE' else 1)
    if t == 'Math':
        a, b = ev(I[0], d + 1), ev(I[1], d + 1); return {'ADD': a + b, 'MULTIPLY': a * b, 'DIVIDE': a / np.maximum(b, 1e-3), 'SUBTRACT': a - b}.get(n.operation, a)
    if t == 'RGBToBW': return np.full(3, float(ev(I[0], d + 1) @ LUM))
    if t == 'TexImage': k = KEY.get(os.path.basename(n.image.filepath).lower()) if n.image else None; return np.full(3, MT[k]['mean'] if k else .5)
    if t == 'VertexColor' or t == 'Attribute': return np.full(3, .5)
    return np.full(3, .5)
def mat(m):
    """what a surface is: scan (key + colour), sign (picture), glass, lamp, metal, plain, dirt"""
    nm = re.sub(r'\.\d+$', '', m.name); o = dict(name=nm, kind='plain', col=[.5] * 3, rough=.6, metal=0.)
    if not m.use_nodes: o['col'] = list(m.diffuse_color)[:3]; return o
    N = m.node_tree.nodes; ims = [n.image for n in N if n.bl_idname == 'ShaderNodeTexImage' and n.image]; b = next((n for n in N if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None); ks = [re.sub(r'(_Diffuse_2k|_2K-JPG_Color|_Color|_diff_2k|_Diffuse|_col).*$', '', os.path.basename(i.filepath)) for i in ims if re.search(r'assets[/\\]+(ambientcg|polyhaven)', bpy.path.abspath(i.filepath)) and re.search(r'(Diffuse|Color|diff|_col)', os.path.basename(i.filepath))]
    if nm.startswith('rain') or nm.startswith('st_'): o['kind'] = 'dirt'; return o
    if any(n.bl_idname == 'ShaderNodeBsdfTransparent' for n in N) and any('Glossy' in n.bl_idname or 'Anisotropic' in n.bl_idname for n in N):
        o['kind'] = 'glass'; tr = next(n for n in N if n.bl_idname == 'ShaderNodeBsdfTransparent'); df = next((n for n in N if n.bl_idname == 'ShaderNodeBsdfDiffuse'), None); o['col'] = [float(x) for x in ev((df or tr).inputs['Color'])]; o['mirror'] = bool(df); return o
    if not b: return o
    o['rough'] = float(ev(b.inputs['Roughness']).mean()); o['metal'] = float(ev(b.inputs['Metallic']).mean()); e = float(ev(b.inputs['Emission Strength']).mean()); o['glow'] = e if (b.inputs['Emission Color'].links or sum(ev(b.inputs['Emission Color'])) > 0) else 0.
    if ks:
        o.update(kind='scan', key=ks[0]); q = [n for n in N if n.bl_idname == 'ShaderNodeVectorMath' and n.operation == 'SCALE' and not n.inputs[0].links]; o['col'] = [float(x) for x in list(q[0].inputs[0].default_value)[:3]] if q else [0., 0., 0.]
        mp = [n for n in N if n.bl_idname == 'ShaderNodeMapping' and abs(n.inputs['Scale'].default_value[0] - n.inputs['Scale'].default_value[2]) < 1e-6 and n.inputs['Scale'].default_value[0] < .999]; o['size'] = float(1 / mp[0].inputs['Scale'].default_value[0]) if mp else 2.; o['pics'] = [bpy.path.abspath(i.filepath).replace('\\', '/') for i in ims]; return o
    if ims: o.update(kind='sign', image=bpy.path.abspath(ims[0].filepath).replace('\\', '/'), packed=bool(ims[0].packed_file), size=list(ims[0].size)); return o
    o['col'] = [float(x) for x in np.clip(ev(b.inputs['Base Color']), 0, 1)]
    if o['glow'] > .3: o['kind'] = 'lamp'
    elif o['metal'] > .5: o['kind'] = 'metal'
    return o
for ID in sys.argv[sys.argv.index('--') + 1:]:
    D = f'{FAC}/work/{ID}'; OLD = {'P050': os.path.dirname(FAC) + '/Build/City Centre Mall/City Centre Mall.blend'}.get(ID); os.makedirs(D, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=OLD or D + '/kit/model.blend', load_ui=False); dg = bpy.context.evaluated_depsgraph_get(); L = [o for o in (bpy.data.objects if OLD else bpy.data.collections['building'].all_objects) if not (OLD and (o.type != 'MESH' or o.name.startswith(('outside', 'ground', 'road', 'sky')) or max(o.dimensions) > 190))]; mats, mi, PP, NN, UU, MM, OO, kits, wins, cache = [], {}, [], [], [], [], [], [], [], {}
    def midx(m):
        k = m.name if m else ''
        if k not in mi: mi[k] = len(mats); mats.append(mat(m) if m else dict(name='', kind='plain', col=[.5] * 3, rough=.6, metal=0.))
        return mi[k]
    for on, o in enumerate(L):
        n = o.data.name if o.data else ''; M = np.array(o.matrix_world)
        if n.startswith('kit sliding window'): wins.append(M.tolist()); [midx(m) for m in o.data.materials if m and m.name.startswith('frame')]; continue
        if n.startswith('kit '): kits.append([n[4:], M.tolist(), [float(x) for x in o.dimensions]]); continue
        if n.startswith('dirt') or o.type not in('MESH', 'FONT', 'CURVE'): continue
        key = o.data.name + o.type
        if key not in cache:
            e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); t = len(me.loop_triangles); k = me.materials
            if not t: cache[key] = None; e.to_mesh_clear(); continue
            li = np.empty(t * 3, 'i4'); me.loop_triangles.foreach_get('loops', li); vi = np.empty(t * 3, 'i4'); me.loop_triangles.foreach_get('vertices', vi); ma = np.empty(t, 'i4'); me.loop_triangles.foreach_get('material_index', ma); co = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', co); no = np.empty(len(me.loops) * 3, 'f4'); me.corner_normals.foreach_get('vector', no); u = me.uv_layers.active; uv = np.zeros(len(me.loops) * 2, 'f4'); u and u.data.foreach_get('uv', uv)
            mm = [midx(x) for x in k] or [midx(None)]; mm = np.array(mm)[np.clip(ma, 0, len(mm) - 1)]; keep = np.array([mats[x]['kind'] != 'dirt' and not (n.startswith('window') and ROOMY.match(mats[x]['name'])) for x in mm]); cache[key] = (co.reshape(-1, 3)[vi].reshape(-1, 3, 3)[keep], no.reshape(-1, 3)[li].reshape(-1, 3, 3)[keep], uv.reshape(-1, 2)[li].reshape(-1, 3, 2)[keep], mm[keep]); e.to_mesh_clear()
        c = cache[key]
        if c is None or not len(c[0]): continue
        P, N, U, m = c; P = P @ M[:3, :3].T + M[:3, 3]; R = np.linalg.inv(M[:3, :3]).T; N = N @ R.T; N = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        if np.linalg.det(M[:3, :3]) < 0: P, N, U = P[:, ::-1], N[:, ::-1], U[:, ::-1]
        PP.append(P); NN.append(N); UU.append(U); MM.append(m); OO.append(np.full(len(m), on))
    P = np.concatenate(PP); F = {} if OLD else json.load(open(D + '/kit/form.json')); OLD and P.__setitem__((..., 2), P[..., 2] + 3.95); w = P[np.isin(np.concatenate(MM), [i for i, m in enumerate(mats) if m['name'].startswith(('wall', 'side', 'back'))])]; w = w if len(w) else P
    np.savez_compressed(D + '/game.npz', P=P.astype('f4'), N=np.concatenate(NN).astype('f4'), U=np.concatenate(UU).astype('f4'), M=np.concatenate(MM).astype('i2'), O=np.concatenate(OO).astype('i4'))
    json.dump(dict(id=ID, mats=mats, kits=kits, wins=wins, left=F.get('left'), right=F.get('right'), depth=F.get('depth'), recipe=F.get('recipe'), age=(F.get('answers') or {}).get('age'), glass=(F.get('answers') or {}).get('glass'), box=[P.reshape(-1, 3).min(0).tolist(), P.reshape(-1, 3).max(0).tolist()], body=[w.reshape(-1, 3).min(0).tolist(), w.reshape(-1, 3).max(0).tolist()]), open(D + '/game.json', 'w')); print('GG', ID, 'triangles', len(P), 'windows', len(wins), 'parts', len(kits), 'surfaces', len(mats))
