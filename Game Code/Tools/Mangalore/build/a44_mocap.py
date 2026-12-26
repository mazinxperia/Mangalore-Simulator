"""CMU motion capture -> UE5 mannequin (SK_Man) animation FBX files.
Run:  blender -b --factory-startup -P a44_mocap.py  [-- target=manny|mh_man  skel=x.fbx  out=dir  sheet=out.png]
      A new body (woman, older person): add a line to TARGETS, or give skel= and out= with the closest target=.
Source: mocap.cs.cmu.edu ("free for use ... may include this data in commercially-sold products,
but you may not resell this data directly"). The .asf/.amc files are read as plain numbers only."""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Matrix, Vector, Quaternion
from mathutils.kdtree import KDTree

P_ = r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Game Project\NorthernSkyCity\SourceFiles\Player'
CMU = P_ + r'\mocap\cmu'
ARGS = dict(a.split('=', 1) for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []))
# twist: key the forearm twist bones; flat: standing feet exactly at rest height, toes stay on the floor;
# fingers: relaxed hands on walk/run; faster: also make RunFast and Walk175; body: arm clearance from the mesh
# relax (relax=0 / 1 on the command line): arms hang close to the body, palms to the thighs, relaxed fingers,
#       sitting hands rest on the thighs
TARGETS = dict(
    manny=dict(skel=P_ + r'\SK_Man.fbx', out=P_ + r'\mocap\out', twist=True, flat=False, fingers=False, faster=False, body=False, relax=False),
    mh_man=dict(skel=P_ + r'\mh\Man_Body.fbx', out=P_ + r'\mocap\out_mh', twist=False, flat=True, fingers=True, faster=True, body=True, relax=True))
CFG = dict(TARGETS[ARGS.get('target', 'manny')])
CFG.update({k: ARGS[k] for k in ('skel', 'out') if k in ARGS})
if 'relax' in ARGS: CFG['relax'] = ARGS['relax'] not in ('0', 'no', 'false')
CFG['gap'] = float(ARGS.get('gap', 3.0))          # relax: target distance hand skin to thigh, cm
SKEL, OUT = CFG['skel'], CFG['out']
FPS = 30
A = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)      # CMU (y up, faces +z) -> Blender (z up, faces -y)
UP, FWD = np.array([0., 0, 1]), np.array([0., -1, 0])


# ---------------------------------------------------------------- small maths
def rot(ax, a):
    a = np.radians(np.atleast_1d(a)); c, s = np.cos(a), np.sin(a)
    M = np.tile(np.eye(3), (len(a), 1, 1))
    i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[ax]
    M[:, i, i] = c; M[:, j, j] = c; M[:, i, j] = -s; M[:, j, i] = s
    return M

def ortho(M):
    U, _, Vt = np.linalg.svd(M)
    d = np.sign(np.linalg.det(U @ Vt)); U[..., :, 2] *= d[..., None]
    return U @ Vt

def smooth(x, sigma, cyc=False):
    if sigma <= 0: return x
    r = int(3 * sigma) + 1
    w = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); w /= w.sum()
    n = len(x); idx = np.arange(-r, n + r)
    y = x[idx % n] if cyc else x[np.clip(idx, 0, n - 1)]
    return sum(w[k] * y[k:k + n] for k in range(2 * r + 1))

def align(a, b):
    """minimal rotation taking direction a to b"""
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())

def rz(deg):
    return rot('z', deg)[0]

def mslerp(M0, M1, w):
    q0, q1 = Matrix(M0.tolist()).to_quaternion(), Matrix(M1.tolist()).to_quaternion()
    if q0.dot(q1) < 0: q1.negate()
    return np.array(q0.slerp(q1, float(w)).to_matrix())

def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- CMU reader
def load(s, t):
    bones, par, sec, cur = {}, {}, '', None
    for line in open(os.path.join(CMU, '%02d.asf' % s), encoding='latin-1'):
        l = line.split()
        if not l: continue
        if l[0].startswith(':'): sec = l[0]; continue
        if sec == ':bonedata':
            if l[0] == 'begin': cur = {'dof': []}
            elif l[0] == 'end': bones[cur['name']] = cur
            elif l[0] == 'name': cur['name'] = l[1]
            elif l[0] == 'direction': cur['dir'] = np.array([float(v) for v in l[1:4]])
            elif l[0] == 'length': cur['len'] = float(l[1]) * 0.056444
            elif l[0] == 'axis': cur['axis'] = [float(v) for v in l[1:4]]
            elif l[0] == 'dof': cur['dof'] = l[1:]
        elif sec == ':hierarchy' and l[0] not in ('begin', 'end'):
            for c in l[1:]: par[c] = l[0]
    fr = []
    for line in open(os.path.join(CMU, '%02d_%02d.amc' % (s, t)), encoding='latin-1'):
        l = line.split()
        if not l or l[0][0] in '#:': continue
        if len(l) == 1 and l[0].isdigit(): fr.append({})
        else: fr[-1][l[0]] = [float(v) for v in l[1:]]
    n = len(fr)
    root = np.array([f['root'] for f in fr])
    G = {'root': rot('z', root[:, 5]) @ rot('y', root[:, 4]) @ rot('x', root[:, 3])}
    Pp = {'root': root[:, :3] * 0.056444}

    def solve(b):
        if b in G: return
        p = par[b]; solve(p); bn = bones[b]
        C = rot('z', bn['axis'][2])[0] @ rot('y', bn['axis'][1])[0] @ rot('x', bn['axis'][0])[0]
        M = np.tile(np.eye(3), (n, 1, 1))
        if bn['dof']:
            v = np.array([f.get(b, [0] * len(bn['dof'])) for f in fr])
            for k, d in enumerate(bn['dof']): M = rot(d[1], v[:, k]) @ M
        G[b] = G[p] @ (C @ M @ C.T); Pp[b] = Pp[p] + G[b] @ (bn['dir'] * bn['len'])
    for b in bones: solve(b)
    return dict(n=n, G={k: A @ v @ A.T for k, v in G.items()}, P={k: v @ A.T for k, v in Pp.items()},
                d={k: A @ b['dir'] for k, b in bones.items()},
                leg=bones['lfemur']['len'] + bones['ltibia']['len'])


# ---------------------------------------------------------------- mannequin
def file_axes(path):
    """exporter axis settings that give the same up axis as the skeleton file"""
    from io_scene_fbx import parse_fbx
    root = parse_fbx.parse(path)[0]
    g = next(e for e in root.elems if e.id == b'GlobalSettings')
    up = next(p.props[4] for q in g.elems if q.id == b'Properties70' for p in q.elems if p.props[0] == b'UpAxis')
    return ('Y', 'Z') if up == 2 else ('-Z', 'Y')

def import_skel():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=SKEL)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    bpy.context.view_layer.update()
    return arm

def body_size(man):
    """trunk size from the mesh: only vertices that mainly follow the pelvis, spine or thighs (no arms)"""
    V = []
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        names = [g.name for g in o.vertex_groups]
        for v in o.data.vertices:
            if v.groups and names[max(v.groups, key=lambda g: g.weight).group].startswith(('pelvis', 'spine', 'thigh')):
                V.append(o.matrix_world @ v.co)
    V = np.array(V); z0 = man.h['pelvis'][2]; out = []
    for lo, hi in ((-.12, .08), (.14, .34)):
        b = V[(V[:, 2] > z0 + lo) & (V[:, 2] < z0 + hi)]
        out.append((float(np.percentile(np.abs(b[:, 0]), 99)) + .04, float(np.ptp(b[:, 1])) / 2 + .04))
    print('BODY clearance', np.round(out, 3).tolist())
    return out

class Man:
    def __init__(s, arm):
        s.arm = arm
        mw = arm.matrix_world
        s.order = [b.name for b in arm.data.bones]                     # parents come first
        s.par = {b.name: b.parent.name if b.parent else None for b in arm.data.bones}
        s.h = {b.name: np.array(mw @ b.head_local) for b in arm.data.bones}
        s.off = {n: s.h[n] - (s.h[p] if p else 0) for n, p in s.par.items()}
        L = lambda a, b: np.linalg.norm(s.h[b] - s.h[a])
        s.l1, s.l2 = L('thigh_l', 'calf_l'), L('calf_l', 'foot_l')
        s.leg = s.l1 + s.l2
        s.heel = {x: np.array([0, 0.055, -s.h['foot_' + x][2] + 0.004]) for x in 'lr'}
        s.ball = {x: s.off['ball_' + x] for x in 'lr'}
        s.clear = [(.215, .17), (.20, .17)]          # hips, chest: half width / half depth the wrists keep out of
        if CFG['body']: s.clear = body_size(s)

SPINE = [('pelvis', 'root', None, 1), ('spine_01', 'lowerback', 'root', .5), ('spine_02', 'lowerback', None, 1),
         ('spine_03', 'upperback', None, 1), ('spine_04', 'thorax', 'upperback', .5), ('spine_05', 'thorax', None, 1),
         ('neck_01', 'lowerneck', None, 1), ('neck_02', 'upperneck', None, 1), ('head', 'head', None, 1)]


def retarget(man, c, idx):
    """per bone: world rotation change from the mannequin rest pose, frames idx of clip c"""
    G, P, d, n = c['G'], c['P'], c['d'], len(idx)
    D = {}
    for bone, src, frm, w in SPINE:
        if frm is None: D[bone] = G[src][idx]
        else: D[bone] = np.array([mslerp(G[frm][i], G[src][i], w) for i in idx])
    for x in 'lr':
        D['clavicle_' + x] = G[x + 'clavicle'][idx]
        ue = lambda a, b: man.h[b + x] - man.h[a + x]
        # arms: swing the A pose onto the source rest direction, child keeps the parent's roll
        q1 = align(ue('upperarm_', 'lowerarm_'), d[x + 'humerus'])
        q2 = align(q1 @ ue('lowerarm_', 'hand_'), d[x + 'radius']) @ q1
        D['upperarm_' + x] = G[x + 'humerus'][idx] @ q1
        D['lowerarm_' + x] = G[x + 'radius'][idx] @ q2
        hand = np.array([mslerp(G[x + 'wrist'][i], G[x + 'hand'][i], .35) for i in idx])
        D['hand_' + x] = hand @ q2
        q3 = align(ue('thigh_', 'calf_'), d[x + 'femur'])
        q4 = align(q3 @ ue('calf_', 'foot_'), d[x + 'tibia']) @ q3
        D['thigh_' + x] = G[x + 'femur'][idx] @ q3
        D['calf_' + x] = G[x + 'tibia'][idx] @ q4
        # feet: calibrate on the frames where the recorded foot stands flat
        an = P[x + 'tibia']; spd = np.linalg.norm(np.gradient(an, axis=0), axis=1) * 120
        st = np.where((an[:, 2] < np.percentile(an[:, 2], 15) + .03) & (spd < .25))[0]
        if len(st) < 3: st = np.argsort(an[:, 2] + .1 * spd)[:20]
        qs = []
        head = man.ball[x]; h0 = math.atan2(head[0], -head[1])
        for i in st[::max(1, len(st) // 40)]:
            f = G[x + 'foot'][i] @ d[x + 'foot']
            yaw = math.degrees(math.atan2(f[0], -f[1]) - h0)
            q = Matrix((G[x + 'foot'][i].T @ rz(yaw)).tolist()).to_quaternion()
            if qs and q.dot(qs[0]) < 0: q.negate()
            qs.append(q)
        qm = Quaternion([sum(q[k] for q in qs) / len(qs) for k in range(4)]); qm.normalize()
        Q = np.array(qm.to_matrix())
        D['foot_' + x] = G[x + 'foot'][idx] @ Q
        D['ball_' + x] = D['foot_' + x].copy()
    pos = P['root'][idx] * (man.leg / c['leg'])
    return D, pos


def fk(man, D, pelvis, names):
    pos = {'pelvis': pelvis}
    for b in names:
        p = man.par[b]
        pos[b] = pos[p] + D[p] @ man.off[b]
    return pos

LEGB = ['thigh_l', 'calf_l', 'foot_l', 'thigh_r', 'calf_r', 'foot_r']
ARMB = ['spine_01', 'spine_02', 'spine_03', 'spine_04', 'spine_05'] + [b + x for x in '_' for b in ()] + \
       ['clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r']

def feet_points(man, D, pos, x):
    a, R = pos['foot_' + x], D['foot_' + x]
    return a + R @ man.heel[x], a + R @ man.ball[x]


# ---------------------------------------------------------------- clean up
def arms_out(man, D, pelvis, cyc):
    """rotate the upper arm outwards until wrist and forearm are outside a body-shaped ellipse"""
    n = len(pelvis); worst = 0
    for x, sgn in (('l', 1), ('r', -1)):
        ang = np.zeros(n)
        for i in range(n):
            Di = {k: v[i] for k, v in D.items()}
            fw = Di['spine_03'] @ FWD; yaw = math.degrees(math.atan2(fw[0], -fw[1])); Y = rz(yaw)
            for a in range(0, 31, 2):
                Q = Y @ rot('y', -sgn * a)[0] @ Y.T      # abduct about the body's forward axis
                E = dict(Di)
                for b in ('upperarm_', 'lowerarm_', 'hand_'): E[b + x] = Q @ Di[b + x]
                pos = fk(man, E, pelvis[i], ARMB)
                wr, el = pos['hand_' + x], pos['lowerarm_' + x]
                hit = False
                for p in (wr, (wr + el) / 2, wr + (wr - el) * .3):
                    z = p[2] - pelvis[i][2]
                    if not -.30 < z < .50: continue
                    lp = Y.T @ (p - pelvis[i])
                    wa, dp = man.clear[0] if z < .08 else man.clear[1]
                    if (lp[0] / wa) ** 2 + ((lp[1]) / dp) ** 2 < 1: hit = True
                if not hit: break
            ang[i] = a
        wide = np.array([ang[[(i + k) % n if cyc else min(max(i + k, 0), n - 1) for k in range(-3, 4)]].max() for i in range(n)])
        ang = smooth(wide, 2.0, cyc); worst = max(worst, ang.max())
        for i in range(n):
            fw = D['spine_03'][i] @ FWD; Y = rz(math.degrees(math.atan2(fw[0], -fw[1])))
            Q = Y @ rot('y', -sgn * ang[i])[0] @ Y.T
            for b in ('upperarm_', 'lowerarm_', 'hand_'): D[b + x][i] = Q @ D[b + x][i]
    return worst


def flat_feet(man, D, pelvis, travel, cyc):
    """a foot that stands (low, slow, nearly level) gets exactly the rest pose pitch, so it rests at rest height;
    with the heel up and the ball on the floor the toes stay level"""
    n = len(pelvis)
    pos = [fk(man, {k: v[i] for k, v in D.items()}, pelvis[i], LEGB) for i in range(n)]
    low = np.percentile([min(p['foot_l'][2], p['foot_r'][2]) for p in pos], 20)
    for x in 'lr':
        ank = np.array([p['foot_' + x] for p in pos]) + travel[:n]
        sp = np.linalg.norm(np.gradient(ank[:, :2], axis=0), axis=1) * FPS
        w = np.zeros(n); wt = np.zeros(n); level = []
        for i in range(n):
            M = D['foot_' + x][i]; head = man.ball[x]
            f = M @ head
            Y = rz(math.degrees(math.atan2(f[0], -f[1]) - math.atan2(head[0], -head[1])))
            tilt = math.degrees(math.acos(max(-1, min(1, (M @ Y.T @ UP)[2] if False else (Y.T @ M @ UP)[2]))))
            h = ank[i, 2] - low
            w[i] = ease((.06 - h) / .03) * ease((22 - tilt) / 12) * ease((.9 - sp[i]) / .5)
            wt[i] = ease((.11 - h) / .05)
            level.append(Y)
        w = smooth(w, 1.0, cyc); wt = smooth(wt, 1.0, cyc)
        for i in range(n):
            Y = level[i]
            if w[i] > .02: D['foot_' + x][i] = mslerp(D['foot_' + x][i], Y, min(w[i] * 1.15, 1))
            M = D['foot_' + x][i]
            heel_up = (M @ man.ball[x])[2] < man.ball[x][2] - .012          # toe end pointing down
            D['ball_' + x][i] = mslerp(M, Y, wt[i]) if heel_up else M.copy()

def plant(man, D, pelvis, travel, cyc, vmax, lock=True, force=None):
    """feet on the floor: contact points stay still on the ground (ground moves by -travel when in place)"""
    n = len(pelvis)
    allpos = [fk(man, {k: v[i] for k, v in D.items()}, pelvis[i], LEGB) for i in range(n)]
    pts = {x: np.array([feet_points(man, {k: v[i] for k, v in D.items()}, allpos[i], x) for i in range(n)]) for x in 'lr'}
    hz = np.array([.004, man.h['ball_l'][2]])
    # floor height
    low = np.array([min((pts[x][i][:, 2] - hz).min() for x in 'lr') for i in range(n)])
    dz = np.percentile(low, 20)
    pelvis[:, 2] -= dz
    for x in 'lr': pts[x][:, :, 2] -= dz
    reps = 3 if cyc else 1
    step = travel[n] - travel[0] if cyc else None
    ankle_t, contact = {}, {}
    for x in 'lr':
        W = np.concatenate([pts[x] + (travel[:n] + (step * r if cyc else 0))[:, None, :] for r in range(reps)])
        m = len(W)
        z = W[:, :, 2] - hz
        sp = np.linalg.norm(np.gradient(W[:, :, :2], axis=0), axis=2) * FPS
        con = ((z < .045) & (sp < vmax)).any(1) if lock else np.zeros(m, bool)
        if force: con = np.tile(force[x], reps)
        for i in range(1, m - 1):                      # close one-frame holes
            if not con[i] and con[i - 1] and con[i + 1]: con[i] = True
        cor = np.zeros((m, 3)); w = np.zeros(m); i = 0
        while i < m:
            if not con[i]: i += 1; continue
            j = i
            while j < m and con[j]: j += 1
            c = np.zeros((j - i, 3))
            for k in range(i + 1, j):
                bias = .024 if CFG['flat'] else 0             # with both on the floor, hold the ball still
                piv = 0 if z[k, 0] + z[k - 1, 0] + bias < z[k, 1] + z[k - 1, 1] else 1
                c[k - i, :2] = c[k - i - 1, :2] - (W[k, piv, :2] - W[k - 1, piv, :2])
            c[:, :2] -= c[:, :2].mean(0)
            c[:, 2] = -z[i:j].min(1)
            cor[i:j] = c; w[i:j] = 1; i = j
        # ease the correction in and out around each contact
        out = cor.copy(); R = 5
        for i in range(m):
            if con[i]: continue
            acc = np.zeros(3); s = 0; mx = 0
            for k in range(1, R + 1):
                for j in (i - k, i + k):
                    if 0 <= j < m and con[j]:
                        f = ease(1 - k / (R + 1)); acc += cor[j] * f; s += f; mx = max(mx, f)
            if s: out[i] = acc / s * mx
        base = n if cyc else 0
        out = out[base:base + n]; contact[x] = con[base:base + n]
        for i in range(n):                             # never below the floor
            zi = (pts[x][i][:, 2] - hz).min()
            if zi + out[i, 2] < 0: out[i, 2] = -zi
            elif contact[x][i]: out[i, 2] = -zi
        ankle_t[x] = np.array([allpos[i]['foot_' + x] - [0, 0, dz] for i in range(n)]) + out
    # lower the pelvis where a leg would have to stretch too far
    need = np.zeros(n)
    for i in range(n):
        for x in 'lr':
            hip = pelvis[i] + D['pelvis'][i] @ man.off['thigh_' + x]
            v = ankle_t[x][i] - hip; h = np.linalg.norm(v[:2]); mx = man.leg * .997
            if np.linalg.norm(v) > mx and h < mx:
                need[i] = max(need[i], -v[2] - math.sqrt(mx * mx - h * h))
    wide = np.array([need[[(i + k) % n if cyc else min(max(i + k, 0), n - 1) for k in range(-3, 4)]].max() for i in range(n)])
    pelvis[:, 2] -= smooth(wide, 1.5, cyc)
    for i in range(n):
        for x in 'lr':
            T, C, Ft = 'thigh_' + x, 'calf_' + x, 'foot_' + x
            hip = pelvis[i] + D['pelvis'][i] @ man.off[T]
            knee = hip + D[T][i] @ man.off[C]; ank = knee + D[C][i] @ man.off[Ft]
            v = ankle_t[x][i] - hip; dist = min(np.linalg.norm(v), (man.l1 + man.l2) * .9995); u = v / np.linalg.norm(v)
            old = (ank - hip) / np.linalg.norm(ank - hip)
            side = (knee - hip) - old * np.dot(knee - hip, old)
            if np.linalg.norm(side) < .015: side = D[T][i] @ FWD
            side = align(old, u) @ side; side -= u * np.dot(side, u); side /= np.linalg.norm(side)
            ca = (man.l1 ** 2 + dist ** 2 - man.l2 ** 2) / (2 * man.l1 * dist)
            nk = hip + man.l1 * (u * ca + side * math.sqrt(max(0, 1 - ca * ca)))
            na = hip + u * dist
            D[T][i] = align(knee - hip, nk - hip) @ D[T][i]
            D[C][i] = align(D[C][i] @ man.off[Ft], na - nk) @ D[C][i]
    return contact


# ---------------------------------------------------------------- clip builders
def smoothed(c, sigma=1.5):
    for k in c['G']: c['G'][k] = ortho(smooth(c['G'][k], sigma))
    c['P']['root'] = smooth(c['P']['root'], sigma)
    return c

def yaw_of(c):
    f = c['G']['root'] @ FWD
    return np.degrees(np.unwrap(np.arctan2(f[:, 0], -f[:, 1])))

def turn_world(D, pos, deg):
    Y = rz(deg)
    return {k: Y @ v for k, v in D.items()}, pos @ Y.T

def pose_vec(D, pos):
    keys = ['pelvis', 'spine_05', 'thigh_l', 'calf_l', 'foot_l', 'thigh_r', 'calf_r', 'foot_r', 'upperarm_l', 'lowerarm_l', 'upperarm_r', 'lowerarm_r']
    return np.concatenate([D[k].reshape(len(pos), 9) for k in keys], 1)

def blend_frame(Da, pa, Db, pb, w):
    return {k: mslerp(Da[k], Db[k], w) for k in Da}, pa * (1 - w) + pb * w

def crossfade_loop(D, pos, a, per, N):
    """frames a..a+per; the last N slide into what came just before a, so the end meets the start"""
    out = {k: D[k][a:a + per].copy() for k in D}; pp = pos[a:a + per].copy()
    for j in range(N):
        i = per - N + j; w = ease((j + 1) / (N + 1)); src = a - N + j
        d, p = blend_frame({k: out[k][i] for k in D}, pp[i], {k: D[k][src] for k in D}, pos[src], w)
        for k in D: out[k][i] = d[k]
        pp[i] = p
    return out, pp


def build_gait(man, s, t, lo_s, hi_s, N=8, window=None, stretch=1.0):
    """walk or run loop: one stride, in place"""
    c = smoothed(load(s, t))
    if window:       # straightest, steadiest stretch of a long recording
        L = int(window * 120); r = c['P']['root'][:, :2]; best = None
        for a in range(0, c['n'] - L, 30):
            seg = r[a:a + L]; chord = np.linalg.norm(seg[-1] - seg[0]); path = np.linalg.norm(np.diff(seg[::12], axis=0), axis=1).sum()
            sc = chord * (chord / max(path, 1e-6)) ** 6
            if best is None or sc > best[0]: best = (sc, a)
        a = best[1]
        for k in c['G']: c['G'][k] = c['G'][k][a:a + L]
        for k in c['P']: c['P'][k] = c['P'][k][a:a + L]
        c['n'] = L
    idx = np.arange(0, c['n'], 120 // FPS)
    D, pos = retarget(man, c, idx)
    vel = pos[-1] - pos[0]; yaw = math.degrees(math.atan2(vel[0], -vel[1]))
    D, pos = turn_world(D, pos, -yaw)
    n = len(pos); V = pose_vec(D, pos - np.outer(np.arange(n), (pos[-1] - pos[0]) / (n - 1)))
    feet = np.array([[fk(man, {k: v[i] for k, v in D.items()}, pos[i], LEGB)['foot_' + x] - pos[i] for x in 'lr'] for i in range(n)]).reshape(n, 6)
    V = np.concatenate([V * .5, feet * 4, pos[:, 2:] * 4], 1)
    best = None
    for per in range(int(lo_s * FPS), int(hi_s * FPS) + 1):
        for a in range(N, n - per):
            sc = np.linalg.norm(V[a] - V[a + per]) + .6 * np.linalg.norm((V[a + 1] - V[a]) - (V[a + per] - V[a + per - 1]))
            if best is None or sc < best[0]: best = (sc, a, per)
    _, a, per = best
    step = pos[a + per] - pos[a]; step[2] = 0
    vel = step / per
    flat = pos - np.outer(np.arange(n) - a, vel)
    flat[:, :2] -= flat[a:a + per, :2].mean(0)
    D, pp = crossfade_loop(D, flat, a, per, min(N, a))
    speed = float(np.linalg.norm(vel) * FPS) * stretch
    # play slower / faster (stretch) by resampling the cycle
    m = int(round(per / stretch))
    if m != per:
        t_ = np.arange(m) * per / m; i0 = t_.astype(int); f = t_ - i0; i1 = (i0 + 1) % per
        D = {k: np.array([mslerp(D[k][i], D[k][j], w) for i, j, w in zip(i0, i1, f)]) for k in D}
        pp = pp[i0] * (1 - f[:, None]) + pp[i1] * f[:, None]
    travel = np.outer(np.arange(m + 1), FWD * speed / FPS)
    return dict(D=D, pos=pp, travel=travel, cyc=True, speed=speed, src='%02d_%02d' % (s, t))


def build_still(man, s, t, seconds, kind, N=30, step=4):
    """idle / talking / sitting loop picked from a long take"""
    c = smoothed(load(s, t), 2.0)
    L = int(seconds * 120); NN = N * step              # step 3 = played at 0.75x
    r = c['P']['root']; wr = [c['P'][x + 'wrist'] - r for x in 'lr']; yw = yaw_of(c)
    best = None
    for a in range(NN, max(NN + 1, c['n'] - L), 40):
        b = min(a + L, c['n'])
        travel = np.ptp(r[a:b, 0]) + np.ptp(r[a:b, 1]); turn = np.ptp(yw[a:b])
        hands = np.mean([np.linalg.norm(np.diff(w[a:b:4], axis=0), axis=1).sum() for w in wr])
        high = max(np.percentile(w[a:b, 2], 90) for w in wr)
        seam = sum(np.linalg.norm(c['G'][k][a] - c['G'][k][b - 1]) for k in c['G'])
        if kind == 'idle': sc = travel * 8 + turn * .15 + max(high - .05, 0) * 20 + seam * .4 + hands * .2
        elif kind == 'talk': sc = travel * 6 + turn * .03 + seam * .4 - min(hands, 6) * 1.2
        else:                                        # sit: the hips must stay down the whole time
            down = max(np.max(r[a - NN:b, 2]) - np.percentile(r[:, 2], 10) - .05, 0) * 100
            sc = down + travel * 8 + seam * .4 + hands * .1
        if best is None or sc < best[0]: best = (sc, a, b)
    _, a, b = best
    idx = np.arange(a - NN, b, step)
    D, pos = retarget(man, c, idx)
    n = len(idx) - N
    f = sum(D['pelvis'][i] @ FWD for i in range(N, len(idx)))
    D, pos = turn_world(D, pos, -math.degrees(math.atan2(f[0], -f[1])))
    pos[:, :2] -= pos[N:, :2].mean(0)
    D, pp = crossfade_loop(D, pos, N, n, N)
    return dict(D=D, pos=pp, travel=np.zeros((n + 1, 3)), cyc=True, speed=0.0, src='%02d_%02d' % (s, t))


def build_turn(man, s, t, sign):
    """one 90 degree turn in place cut from a take with several; sign +1 = left"""
    c = smoothed(load(s, t), 3.0)
    yw = yaw_of(c) * sign; rate = smooth(np.gradient(yw) * 120, 8)
    mv = rate > 12
    runs, i = [], 0
    while i < c['n']:
        if mv[i]:
            j = i
            while j < c['n'] and mv[j]: j += 1
            a, b = max(i - 24, 0), min(j + 36, c['n'] - 1)
            runs.append((abs((yw[b] - yw[a]) - 90) + 8 * abs((j - i) / 120 - 1.1), a, b, yw[b] - yw[a]))
            i = j
        else: i += 1
    _, a, b, got = min(runs)
    idx = np.arange(a, b, 4)
    D, pos = retarget(man, c, idx)
    f = D['pelvis'][0] @ FWD
    D, pos = turn_world(D, pos, -math.degrees(math.atan2(f[0], -f[1])))
    n = len(idx)
    p0 = pos[0].copy(); pos[:, :2] -= p0[:2]
    drift = pos[-1, :2].copy()
    y = yw[idx] - yw[idx[0]]; prog = np.clip(y / y[-1], 0, 1)
    for i in range(n):
        pos[i, :2] -= drift * prog[i]
        Y = rz(sign * (90 - got) * prog[i])
        for k in D: D[k][i] = Y @ D[k][i]
        pos[i] = Y @ pos[i]
    return dict(D=D, pos=pos, travel=np.zeros((n + 1, 3)), cyc=False, speed=0.0, src='%02d_%02d' % (s, t),
                yaw_deg=90 * sign, raw_yaw_deg=round(float(got), 1))


def build_move(man, s, t, which, walk, idle, step=4):
    """walk start (idle -> walk loop frame 0) or walk stop (walk loop frame 0 -> idle)"""
    c = smoothed(load(s, t))
    idx = np.arange(0, c['n'], step)                # step 5 = played 1.25x faster
    D, pos = retarget(man, c, idx)
    r = pos[:, :2]; spd = smooth(np.linalg.norm(np.gradient(r, axis=0), axis=1) * FPS, 3)
    n = len(pos); top = int(np.argmax(spd)); vw = spd[top]
    a = top
    while a > 0 and spd[a] > .12: a -= 1
    b = top
    while b < n - 1 and spd[b] > .08: b += 1
    fast = np.where(spd[a:b] > .85 * min(vw, walk['speed']))[0] + a
    V = lambda i, src, j: sum(np.linalg.norm(D[k][i] - src[k][j]) for k in ('thigh_l', 'thigh_r', 'calf_l', 'calf_r'))
    head = math.degrees(math.atan2(*((pos[min(top + 5, n - 1)] - pos[max(top - 5, 0)])[:2] * [1, -1])))
    D, pos = turn_world(D, pos, -head)
    W = walk['D']; per = len(walk['pos'])
    if which == 'start':
        lo, hi = fast[0], min(fast[0] + 36, b)
        best = min((V(i, W, j), i, j) for i in range(lo, hi) for j in range(per))
        i0, i1 = max(a - 6, 0), best[1] + 1
    else:
        hi = fast[-1]; lo = max(hi - 36, a)
        best = min((V(i, W, j), i, j) for i in range(lo, hi + 1) for j in range(per))
        i0, i1 = best[1], min(b + 24, n)
    phase = best[2]
    D = {k: D[k][i0:i1].copy() for k in D}; seg = pos[i0:i1].copy(); m = i1 - i0
    # distance travelled along the walking direction; the pose itself stays in place
    s_ = np.maximum.accumulate(smooth((seg - seg[0]) @ FWD, 2)); s_ -= s_[0]
    pp = seg - np.outer(s_, FWD)
    pp[:, 0] -= pp[:, 0].mean(); pp[:, 1] -= np.median(pp[:, 1])
    I = idle
    def mix(i, src, sp, j, w):
        d, p = blend_frame({k: D[k][i] for k in D}, pp[i], {k: src[k][j] for k in D}, sp[j], w)
        for k in D: D[k][i] = d[k]
        pp[i] = p
    N = min(12, m - 2)
    if which == 'start':
        for i in range(N): mix(i, I['D'], I['pos'], 0, ease(1 - i / N))
        for j in range(N): mix(m - N + j, W, walk['pos'], (phase - (N - 1 - j)) % per, ease((j + 1) / N))
    else:
        for j in range(N): mix(j, W, walk['pos'], (phase + j) % per, ease(1 - j / N))
        N2 = min(16, m - 2)
        for j in range(N2): mix(m - N2 + j, I['D'], I['pos'], 0, ease((j + 1) / N2))
    # ease the travel speed into / out of the walk loop's speed, so the hand over has no jerk
    dv = np.diff(s_); K = min(15, len(dv)); v1 = walk['speed'] / FPS
    for j in range(K):
        k = len(dv) - K + j if which == 'start' else K - 1 - j
        dv[k] += (v1 - dv[k]) * ease((j + 1) / K)
    s_ = np.concatenate([[0], np.cumsum(dv)]); dv = np.append(dv, dv[-1])
    travel = np.outer(np.concatenate([s_, [s_[-1] + dv[-1]]]), FWD)
    out = dict(D=D, pos=pp, travel=travel, cyc=False, speed=walk['speed'], src='%02d_%02d' % (s, t),
               travel_m=[round(float(v), 3) for v in s_])
    out['walk_loop_frame'] = int(phase)
    return out


def build_gesture(man, s, t, seconds, idle):
    """a short hand-over gesture: the part where one hand reaches furthest forward"""
    c = smoothed(load(s, t), 2.0)
    r = c['P']['root']; fw = c['G']['root'] @ FWD
    reach = np.max([np.einsum('ij,ij->i', c['P'][x + 'wrist'] - r, fw) for x in 'lr'], axis=0)
    L = int(seconds * 120); peak = int(np.argmax(reach))
    a = max(0, min(peak - int(L * .45), c['n'] - L))
    idx = np.arange(a, min(a + L, c['n']), 4)
    D, pos = retarget(man, c, idx)
    f = D['pelvis'][0] @ FWD
    D, pos = turn_world(D, pos, -math.degrees(math.atan2(f[0], -f[1])))
    pos[:, :2] -= pos[:, :2].mean(0)
    return dict(D=D, pos=pos, travel=np.zeros((len(idx) + 1, 3)), cyc=False, speed=0.0, src='%02d_%02d' % (s, t))


# ---------------------------------------------------------------- finish, measure, export
# ---------------------------------------------------------------- relaxed hanging arms (option "relax")
def skin_points(man):
    """mesh points grouped by the driven bone they follow (rigid skinning is close enough for distances)"""
    driven = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'spine_04', 'spine_05']
    for x in 'lr':
        driven += [b + x for b in ('thigh_', 'calf_', 'upperarm_', 'lowerarm_', 'hand_')]
        driven += ['%s_0%d_%s' % (f, k, x) for f in FINGERS for k in (1, 2, 3)]
    out = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        names = [g.name for g in o.vertex_groups]
        nm = o.matrix_world.to_3x3()
        for v in o.data.vertices:
            if not v.groups: continue
            b = names[max(v.groups, key=lambda g: g.weight).group]
            while b and b not in driven: b = man.par.get(b)
            if b: out.setdefault(b, []).append((np.array(o.matrix_world @ v.co), np.array((nm @ v.normal).normalized())))
    for b, v in out.items():                          # thin out: about 1.5 to 2 cm spacing is enough
        most = 600 if b.startswith(('pelvis', 'spine', 'thigh', 'calf')) else 160
        out[b] = v[::max(1, len(v) // most)]
    return {b: (np.array([p for p, _ in v]), np.array([n for _, n in v])) for b, v in out.items()}


def hang_arms(man, c, running):
    D, pelvis, n, cyc = c['D'], c['pos'], len(c['pos']), c['cyc']
    pts = man.skin
    body = [b for b in pts if b == 'pelvis' or b.startswith(('spine', 'thigh'))]
    nominal, most = (5, 5) if running else (8, 14)
    gaps = []
    for x, sgn in (('l', 1), ('r', -1)):
        up, lo, ha = 'upperarm_' + x, 'lowerarm_' + x, 'hand_' + x
        fingers = [b for b in D if b.endswith('_' + x) and b.split('_')[0] in FINGERS]
        meshed = [b for b in fingers if b in pts]
        names = [b for b in man.order if b in D]
        rest_palm = np.cross(man.h['middle_01_' + x] - man.h[ha], man.h['index_01_' + x] - man.h['pinky_01_' + x])
        rest_palm /= np.linalg.norm(rest_palm)
        if rest_palm[0] * sgn > 0: rest_palm = -rest_palm
        ang = np.zeros(n); beside = []; closest = []
        for i in range(n):
            Di = {k: v[i] for k, v in D.items()}
            pos = fk(man, Di, pelvis[i], [b for b in names if b != 'pelvis'])
            fw = Di['spine_03'] @ FWD; Y = rz(math.degrees(math.atan2(fw[0], -fw[1])))
            # palm towards the thigh: roll about the forearm, only while the hand hangs low
            low = ease((pelvis[i][2] + .28 - pos[ha][2]) / .16)
            axis = pos[ha] - pos[lo]; axis /= np.linalg.norm(axis)
            now = Di[ha] @ rest_palm; want = Y @ np.array([-sgn, 0, 0.])
            now = now - axis * (now @ axis); want = want - axis * (want @ axis)
            if low > 0 and np.linalg.norm(now) > .2 and np.linalg.norm(want) > .2:
                roll = math.atan2(float(np.cross(now, want) @ axis), float(now @ want))
                roll = max(-1.4, min(1.4, roll)) * low
                for b, k in [(lo, .5), (ha, 1.0)] + [(f, 1.0) for f in fingers]:
                    D[b][i] = np.array(Matrix.Rotation(roll * k, 3, Vector(axis))) @ D[b][i]
                Di = {k: v[i] for k, v in D.items()}
                pos = fk(man, Di, pelvis[i], [b for b in names if b != 'pelvis'])
            # how far can the upper arm come in before the hand or sleeve meets the body?
            B = np.concatenate([pos[b] + (pts[b][0] - man.h[b]) @ Di[b].T for b in body])
            N = np.concatenate([pts[b][1] @ Di[b].T for b in body])
            tree = KDTree(len(B))
            for k, q in enumerate(B): tree.insert(q, k)
            tree.balance()
            hand = np.concatenate([pos[b] + (pts[b][0] - man.h[b]) @ Di[b].T for b in [ha] + meshed])[::5]
            F = pos[lo] + (pts[lo][0] - man.h[lo]) @ Di[lo].T
            fore = F[((F - pos[lo]) @ axis) > .14][::3]
            S = pos[up]

            def gap(a, P):
                Q = Y @ rot('y', sgn * a)[0] @ Y.T; best = 1.0
                for q in S + (P - S) @ Q.T:
                    co, k, d = tree.find(q)
                    best = min(best, d if (q - B[k]) @ N[k] >= 0 else -d)
                return best

            core = (pos[ha] + (pts[ha][0] - man.h[ha]) @ Di[ha].T)[::2]          # palm and back of the hand
            tips = np.concatenate([pos[b] + (pts[b][0] - man.h[b]) @ Di[b].T for b in meshed])[::4]
            want = CFG['gap'] / 100

            def fits(a):                                      # nothing of the hand or sleeve inside the body
                return gap(a, core) >= .006 and gap(a, tips) >= .003 and gap(a, fore) >= .008
            a = nominal
            hanging = pos[ha][2] < pelvis[i][2] + .12 and abs((Y.T @ (pos[ha] - pelvis[i]))[1]) < .2
            if hanging:                                       # hand skin ends about `gap` cm from the thigh
                while a < most and gap(a, core) > want + .006 and fits(a + 1): a += 1
                while a > -10 and gap(a, core) < want - .002: a -= 1
            while a > -30 and not fits(a): a -= 1
            ang[i] = a
        # smooth, but never come in further than any nearby frame allows
        tight = np.array([ang[[(i + k) % n if cyc else min(max(i + k, 0), n - 1) for k in range(-4, 5)]].min() for i in range(n)])
        ang = smooth(tight, 1.0, cyc)
        for i in range(n):
            fw = D['spine_03'][i] @ FWD; Y = rz(math.degrees(math.atan2(fw[0], -fw[1])))
            Q = Y @ rot('y', sgn * ang[i])[0] @ Y.T
            for b in [up, lo, ha] + fingers: D[b][i] = Q @ D[b][i]
            Di = {k: v[i] for k, v in D.items()}
            pos = fk(man, Di, pelvis[i], [b for b in names if b != 'pelvis'])
            hand = np.concatenate([pos[b] + (pts[b][0] - man.h[b]) @ Di[b].T for b in [ha] + meshed])
            leg = np.concatenate([pos[b] + (pts[b][0] - man.h[b]) @ Di[b].T for b in ('pelvis', 'thigh_' + x)])
            ln = np.concatenate([pts[b][1] @ Di[b].T for b in ('pelvis', 'thigh_' + x)])
            tree = KDTree(len(leg))
            for k, q in enumerate(leg): tree.insert(q, k)
            tree.balance()
            best = 1.0
            for q in hand[::3]:
                co, k, d = tree.find(q)
                best = min(best, d if (q - leg[k]) @ ln[k] >= 0 else -d)
            rel_ = Y.T @ (pos[ha] - pelvis[i])
            if abs(rel_[1]) < .12 and rel_[2] < .12:               # only while the hand passes the thigh
                near = 1.0
                for q in (pos[ha] + (pts[ha][0] - man.h[ha]) @ Di[ha].T)[::2]:
                    co, k, d = tree.find(q)
                    near = min(near, d if (q - leg[k]) @ ln[k] >= 0 else -d)
                beside.append(near)
            closest.append(best)
        beside = beside or [min(closest)]
        gaps.append((min(closest), float(np.median(beside)), float(ang.mean())))
    c['hand_gap_cm'] = dict(min=round(min(g[0] for g in gaps) * 100, 1), median_left_right=[round(g[1] * 100, 1) for g in gaps])
    c['arm_in_deg'] = [round(g[2], 1) for g in gaps]


def hands_on_thighs(man, c):
    """sitting: two bone reach so that each palm rests on top of its thigh, near the knee"""
    D, pelvis, pts = c['D'], c['pos'], man.skin
    for x, sgn in (('l', 1), ('r', -1)):
        up, lo, ha, th = 'upperarm_' + x, 'lowerarm_' + x, 'hand_' + x, 'thigh_' + x
        fingers = [b for b in D if b.endswith('_' + x) and b.split('_')[0] in FINGERS]
        l1 = np.linalg.norm(man.off[lo]); l2 = np.linalg.norm(man.off[ha])
        along0 = man.h['middle_01_' + x] - man.h[ha]; along0 /= np.linalg.norm(along0)
        palm0 = np.cross(along0, man.h['index_01_' + x] - man.h['pinky_01_' + x]); palm0 /= np.linalg.norm(palm0)
        if palm0[0] * sgn > 0: palm0 = -palm0
        side0 = np.cross(along0, palm0); F0 = np.column_stack([along0, palm0, side0])
        rel = {f: D[ha][0].T @ D[f][0] for f in fingers}          # keep the relaxed finger curl
        for i in range(len(pelvis)):
            Di = {k: v[i] for k, v in D.items()}
            pos = fk(man, Di, pelvis[i], ['spine_01', 'spine_02', 'spine_03', 'spine_04', 'spine_05',
                                          'clavicle_' + x, up, th, 'calf_' + x])
            hip, knee = pos[th], pos['calf_' + x]
            u = (knee - hip) / np.linalg.norm(knee - hip)
            top = UP - u * (UP @ u); top /= np.linalg.norm(top)
            T = pos[th] + (pts[th][0] - man.h[th]) @ Di[th].T
            t = (T - hip) @ u; spot = .66
            near = T[np.abs(t - spot * np.linalg.norm(knee - hip)) < .07]
            height = float(np.max((near - hip) @ top)) if len(near) else .09
            wrist = hip + u * np.linalg.norm(knee - hip) * spot + top * (height + .033)
            S = pos[up]; v = wrist - S; dist = min(np.linalg.norm(v), (l1 + l2) * .998); w = v / np.linalg.norm(v)
            pole = rz(0) @ np.array([sgn * .8, .6, -.1]); pole -= w * (pole @ w); pole /= np.linalg.norm(pole)
            ca = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
            elbow = S + l1 * (w * ca + pole * math.sqrt(max(0, 1 - ca * ca)))
            end = S + w * dist
            D[up][i] = align(D[up][i] @ man.off[lo], elbow - S) @ D[up][i]
            fingers_dir = u + np.array([-sgn * .25, 0, 0]); fingers_dir -= top * (fingers_dir @ top)
            fingers_dir /= np.linalg.norm(fingers_dir)
            F1 = np.column_stack([fingers_dir, -top, np.cross(fingers_dir, -top)])
            hand = F1 @ F0.T
            fore = align(D[lo][i] @ man.off[ha], end - elbow) @ D[lo][i]
            # forearm takes half of the hand's roll
            ax = (end - elbow) / np.linalg.norm(end - elbow)
            q = Matrix((hand @ fore.T).tolist()).to_quaternion()
            if q.w < 0: q.negate()
            tw = 2 * math.atan2(float(np.dot([q.x, q.y, q.z], ax)), q.w)
            D[lo][i] = np.array(Matrix.Rotation(tw * .5, 3, Vector(ax))) @ fore
            D[ha][i] = hand
            for f in fingers: D[f][i] = hand @ rel[f]
    c['arm_in_deg'] = 'hands on thighs'


FINGERS = dict(index=(12, 18, 10), middle=(15, 22, 12), ring=(18, 24, 12), pinky=(20, 26, 14), thumb=(4, 10, 10))

def relaxed_hands(man, D):
    """half open hand: each finger joint curls towards the palm; the wrist bends less than recorded"""
    n = len(D['pelvis'])
    for x, sgn in (('l', 1), ('r', -1)):
        h = lambda b: man.h[b + '_' + x]
        for i in range(n): D['hand_' + x][i] = mslerp(D['lowerarm_' + x][i], D['hand_' + x][i], .55)
        palm = np.cross(h('middle_01') - h('hand'), h('index_01') - h('pinky_01')); palm /= np.linalg.norm(palm)
        if palm[0] * sgn > 0: palm = -palm
        for finger, ang in FINGERS.items():
            if finger != 'thumb': D['%s_metacarpal_%s' % (finger, x)] = D['hand_' + x].copy()
            total = 0
            for k in range(3):
                b = '%s_0%d_%s' % (finger, k + 1, x)
                tip = man.h['%s_0%d_%s' % (finger, min(k + 2, 3), x)] - man.h['%s_0%d_%s' % (finger, min(k + 1, 2), x)]
                axis = np.cross(tip, palm); axis /= np.linalg.norm(axis)
                total += ang[k] * (.25 if CFG['relax'] else 1)
                R = np.array(Matrix.Rotation(math.radians(total), 3, Vector(axis)))
                D[b] = np.array([D['hand_' + x][i] @ R for i in range(n)])


def faster(man, base, speed, frames, fwd, back, bounce, longest=0):
    """same cycle with a longer stride: more thigh swing and bounce, a new cadence and ground speed.
    Contacts are taken from the base clip so that the feet stay locked at the new speed."""
    per = len(base['pos']); t_ = np.arange(frames) * per / frames; i0 = t_.astype(int); f = t_ - i0; i1 = (i0 + 1) % per
    D = {k: np.array([mslerp(v[i], v[j], w) for i, j, w in zip(i0, i1, f)]) for k, v in base['D'].items()}
    pos = base['pos'][i0] * (1 - f[:, None]) + base['pos'][i1] * f[:, None]
    pos[:, 2] = pos[:, 2].mean() + (pos[:, 2] - pos[:, 2].mean()) * bounce
    for x in 'lr':
        for i in range(frames):
            v = D['thigh_' + x][i] @ man.off['calf_' + x]
            pitch = math.atan2(-v[1], -v[2])                       # + = knee in front of the hip
            R = rot('x', -math.degrees(pitch * ((fwd if pitch > 0 else back) - 1)))[0]
            for b in ('thigh_', 'calf_', 'foot_', 'ball_'): D[b + x][i] = R @ D[b + x][i]
    near = np.round(t_).astype(int) % per
    c = dict(D=D, pos=pos, travel=np.outer(np.arange(frames + 1), FWD * speed / FPS), cyc=True, speed=speed, src=base['src'])
    force = {x: base['contact'][x][near].copy() for x in 'lr'}
    if longest:                                      # shorter ground contact = longer flight
        for x in 'lr':
            con = force[x]; start = [i for i in range(frames) if con[i] and not con[i - 1]]
            for a in start:
                L = 0
                while L < frames and con[(a + L) % frames]: L += 1
                for k in range(L):
                    if not (L - longest) // 2 <= k < (L - longest) // 2 + longest and L > longest: con[(a + k) % frames] = False
    print('CONTACT', {x: int(force[x].sum()) for x in 'lr'}, 'of', frames, 'base', {x: int(base['contact'][x].sum()) for x in 'lr'}, per)
    return c, force


def knee_top(man, c):
    return max(max(fk(man, {k: v[i] for k, v in c['D'].items()}, c['pos'][i], LEGB)['calf_' + x][2] for x in 'lr') for i in range(len(c['pos'])))


def head_up(c, target=-5.0):
    """the recordings tend to hang the head; lift it until the average gaze is nearly level"""
    D = c['D']
    f = np.array([M @ FWD for M in D['head']])
    pitch = float(np.degrees(np.arcsin(np.clip(f[:, 2], -1, 1))).mean())
    if pitch >= target: return
    for i in range(len(f)):
        side = np.cross(f[i], UP); side /= np.linalg.norm(side)
        for bone, k in (('neck_01', .3), ('neck_02', .65), ('head', 1.0)):
            D[bone][i] = np.array(Matrix.Rotation(math.radians((target - pitch) * k), 3, Vector(side))) @ D[bone][i]

def finish(man, c, vmax, lock=True, arms=True, head=True, hands=False, force=None, sit=False, running=False):
    D, pos = c['D'], c['pos']
    if head: head_up(c)
    if (hands and CFG['fingers']) or CFG['relax']: relaxed_hands(man, D)
    c['arm_fix_deg'] = float(arms_out(man, D, pos, c['cyc'])) if arms else 0.0
    if CFG['flat']: flat_feet(man, D, pos, c['travel'], c['cyc'])
    c['contact'] = plant(man, D, pos, c['travel'], c['cyc'], vmax, lock, force)
    if CFG['relax']:                                  # arms only, legs and feet are already final
        if sit: hands_on_thighs(man, c)
        else: hang_arms(man, c, running)
    return c

def measure(man, c):
    """foot height above floor and sliding of the planted point while in contact"""
    D, pos, tr = c['D'], c['pos'], c['travel']; n = len(pos)
    hz = np.array([.004, man.h['ball_l'][2]])
    pts = []
    for i in range(n):
        Di = {k: v[i] for k, v in D.items()}; p = fk(man, Di, pos[i], LEGB)
        pts.append([np.array(feet_points(man, Di, p, x)) for x in 'lr'])
    pts = np.array(pts)                               # n,2,2,3
    W = pts + tr[:n][:, None, None, :]
    if c['cyc']: W = np.concatenate([W, pts[:1] + tr[n]])
    else: W = np.concatenate([W, W[-1:]])
    hs, sl = [], []
    for k, x in enumerate('lr'):
        con = c['contact'][x]
        for i in range(n):
            z = pts[i, k][:, 2] - hz
            if not con[i]: continue
            hs.append(z.min())
            j = (i + 1) % n
            if (c['cyc'] or i + 1 < n) and con[j]:
                piv = 0 if z[0] + (pts[j, k][0, 2] - hz[0]) < z[1] + (pts[j, k][1, 2] - hz[1]) else 1
                sl.append(np.linalg.norm(W[i + 1, k, piv, :2] - W[i, k, piv, :2]))
    lowest = float((pts[..., 2] - hz).min())
    if not hs: return {}
    hs, sl = np.abs(hs), np.array(sl) if sl else np.zeros(1)
    return dict(contact_frames=len(hs), foot_height_mean_cm=round(float(hs.mean()) * 100, 2),
                foot_height_max_cm=round(float(hs.max()) * 100, 2), slide_mean_cm_per_frame=round(float(sl.mean()) * 100, 2),
                slide_max_cm_per_frame=round(float(sl.max()) * 100, 2), lowest_point_cm=round(lowest * 100, 2))


def write_action(man, c, name):
    arm = man.arm; D, pos = c['D'], c['pos']; n = len(pos)
    frames = n + 1 if c['cyc'] else n
    mw = arm.matrix_world; mwi = mw.inverted()
    rest = {b.name: b.matrix_local.copy() for b in arm.data.bones}
    restW = {k: np.array((mw @ m).to_3x3().normalized()) for k, m in rest.items()}
    scale = mw.to_scale()[0]
    arm.animation_data_clear()
    act = bpy.data.actions.new(name); arm.animation_data_create(); arm.animation_data.action = act
    prev = {}
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
    ik = ('ik_foot_l', 'ik_foot_r', 'ik_hand_gun', 'ik_hand_l', 'ik_hand_r')
    keyed = [b for b in man.order if b in D or b in ik or (CFG['twist'] and b.startswith('lowerarm_twist'))]
    for f in range(frames):
        i = f % n
        Di, ph = {}, {}
        for b in man.order:
            p = man.par[b]
            if b in D: Di[b] = D[b][i]
            else: Di[b] = Di[p] if p else np.eye(3)
            if b == 'pelvis': ph[b] = pos[i]
            else: ph[b] = ph[p] + Di[p] @ man.off[b] if p else man.h[b].copy()
            if CFG['twist'] and b.startswith('lowerarm_twist'):
                x = b[-1]; L = 'lowerarm_' + x; H = 'hand_' + x
                if H in D:
                    ax = D[L][i] @ (man.h[H] - man.h[L]); ax /= np.linalg.norm(ax)
                    q = Matrix((D[H][i] @ D[L][i].T).tolist()).to_quaternion()
                    if q.w < 0: q.negate()
                    tw = 2 * math.atan2(float(np.dot([q.x, q.y, q.z], ax)), q.w)
                    k = .65 if 'twist_01' in b else .3
                    Di[b] = np.array(Matrix.Rotation(tw * k, 3, Vector(ax))) @ D[L][i]
        # ik helper bones follow the real feet and hands
        for ik, src in (('ik_foot_l', 'foot_l'), ('ik_foot_r', 'foot_r'), ('ik_hand_gun', 'hand_r'),
                        ('ik_hand_l', 'hand_l'), ('ik_hand_r', 'hand_r')):
            if ik in Di and src in ph: ph[ik] = ph[src]; Di[ik] = Di[src]
        pose = {}
        for b in man.order:
            p = man.par[b]
            M = Matrix((Di[b] @ restW[b]).tolist()).to_4x4()
            M.translation = Vector(ph[b].tolist())
            A_ = mwi @ M                                   # armature space (cm)
            loc, q, _ = A_.decompose()
            A_ = Matrix.LocRotScale(loc, q, Vector((1, 1, 1)))
            pose[b] = A_
            if b not in keyed: continue                  # stays at rest relative to its parent
            if p: basis = (rest[p].inverted() @ rest[b]).inverted() @ pose[p].inverted() @ A_
            else: basis = rest[b].inverted() @ A_
            l, q, _ = basis.decompose()
            if b in prev and q.dot(prev[b]) < 0: q.negate()
            prev[b] = q
            pb = arm.pose.bones[b]
            pb.rotation_quaternion = q; pb.location = l
            pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
    # a rest-pose key just before the clip: the exporter takes the file's reference pose from the current frame
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    for pb in (arm.pose.bones[b] for b in keyed):
        pb.keyframe_insert('rotation_quaternion', frame=-1); pb.keyframe_insert('location', frame=-1)
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = frames - 1
    sc.frame_set(-1)
    return frames

def export(man, name, frames):
    arm = man.arm
    bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    path = os.path.join(OUT, 'AN_%s.fbx' % name)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'ARMATURE'}, add_leaf_bones=False,
                             primary_bone_axis='Y', secondary_bone_axis='X', axis_forward=man.axes[0], axis_up=man.axes[1],
                             apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', bake_anim=True,
                             bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False,
                             bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.0)
    return path


def sheet(man, c, path):
    """8 poses of a loop seen from the side (walking to the left)"""
    arm = man.arm
    write_action(man, c, 'sheet')
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    n = len(c['pos']); sc = bpy.context.scene; made = []
    for k in range(8):
        sc.frame_set(int(round(k * n / 8))); dg = bpy.context.evaluated_depsgraph_get()
        for o in meshes:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
            ob = bpy.data.objects.new('pose%d' % k, me); sc.collection.objects.link(ob)
            ob.matrix_world = Matrix.Translation((0, k * 1.15, 0)) @ o.matrix_world
            made.append(ob)
    for o in meshes: o.hide_render = True
    arm.hide_render = True
    fl = bpy.data.meshes.new('floor')
    fl.from_pydata([(-.6, -1, 0), (-.6, 9.2, 0), (-.6, 9.2, -.015), (-.6, -1, -.015)], [], [(0, 1, 2, 3)])
    sc.collection.objects.link(bpy.data.objects.new('floor', fl))
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 9.6
    co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co)
    co.location = (20, 4.02, .95); co.rotation_euler = (math.pi / 2, 0, math.pi / 2); sc.camera = co
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'SINGLE'
    sc.display.shading.single_color = (.55, .6, .68); sc.display.shading.show_cavity = True
    sc.render.resolution_x = 1000; sc.render.resolution_y = 240
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    man = Man(import_skel()); man.axes = file_axes(SKEL)
    if CFG['relax']: man.skin = skin_points(man)
    clips = {}
    w = clips['Walk'] = finish(man, build_gait(man, 7, 1, .85, 1.4), .45, hands=True)
    run = clips['Run'] = finish(man, build_gait(man, 9, 1, .55, .85, N=6), 1.3, hands=True, running=True)
    if CFG['faster']:
        for name, base, args in (('RunFast', run, (4.8, 21, 1.21, 1.3, 1.2, 5)), ('Walk175', w, (1.75, 30, 1.1, 1.12, 1.05))):
            c, force = faster(man, base, *args)
            clips[name] = finish(man, c, 9.0, head=False, force=force, running=name == 'RunFast')
            print('KNEE', name, round(knee_top(man, clips[name]), 3), 'base', round(knee_top(man, base), 3),
                  'hip %.3f/%.3f' % (clips[name]['pos'][:, 2].mean(), base['pos'][:, 2].mean()))
    clips['WalkCalm'] = finish(man, build_gait(man, 16, 15, .9, 1.55), .4)
    clips['WalkOld'] = finish(man, build_gait(man, 137, 33, 1.0, 2.4, window=7.0), .3, head=False)
    idle = clips['Idle'] = finish(man, build_still(man, 139, 2, 10.0, 'idle', step=3), .15)
    clips['WalkStart'] = finish(man, build_move(man, 82, 11, 'start', w, idle, step=5), .4)
    clips['WalkStop'] = finish(man, build_move(man, 16, 33, 'stop', w, idle), .4)
    clips['TurnLeft90'] = finish(man, build_turn(man, 69, 16, 1), .25)
    clips['TurnRight90'] = finish(man, build_turn(man, 69, 18, -1), .25)
    clips['Talk'] = finish(man, build_still(man, 18, 8, 10.0, 'talk'), .15)
    clips['SitStool'] = finish(man, build_still(man, 13, 4, 5.0, 'sit', N=20), .15, arms=False, head=False, sit=True)
    clips['HandOver'] = finish(man, build_gesture(man, 22, 13, 4.0, idle), .15, head=False)
    info, stats = [], {}
    for name, c in clips.items():
        frames = write_action(man, c, name); export(man, name, frames)
        stats[name] = measure(man, c)
        d = dict(name='AN_' + name, seconds=round((frames - 1) / FPS, 3), frames=frames, fps=FPS, loop=c['cyc'],
                 speed=round(c['speed'], 2), source='CMU ' + c['src'])
        if 'hand_gap_cm' in c: print('GAP', name, c['hand_gap_cm'], c['arm_in_deg'])
        for k in ('yaw_deg', 'travel_m', 'walk_loop_frame'):
            if k in c: d[k] = c[k]
        if name == 'SitStool': d['note'] = 'sitting on a stool/high seat; place the seat under the pelvis'
        info.append(d)
        print('CLIP', name, d['seconds'], d['speed'], c['src'], 'armfix %.0f' % c['arm_fix_deg'],
              'pelvis z %.2f-%.2f' % (c['pos'][:, 2].min(), c['pos'][:, 2].max()), c.get('raw_yaw_deg', ''), stats[name])
    json.dump(dict(licence='Motion data: mocap.cs.cmu.edu (CMU Graphics Lab), NSF EIA-0196217. Do not resell the data itself.',
                   clips=info, foot_check=stats), open(os.path.join(OUT, 'clips.json'), 'w'), indent=1)
    if 'sheet' in ARGS: sheet(man, clips[ARGS.get('clip', 'Walk')], ARGS['sheet'])


main()
