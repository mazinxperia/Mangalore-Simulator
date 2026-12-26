"""takes shop boards (and garden walls) out where a real building stands now: triangles inside the zones of drop.json become empty. args: <pylib> <glb names>. Always starts from the kept original (glb/orig_<name>.glb)"""
import sys, json, os, struct, shutil; sys.path[:0] = [sys.argv[1]]; import numpy as np; from scipy.spatial import cKDTree
O = 'C:/Users/YOUR-NAME/Documents/Mangalore simulator/Game Project/NorthernSkyCity/SourceFiles/Mangalore/'; Z = json.load(open(O + 'inst/drop.json'))['zones']
for n in sys.argv[2:]:
    f, o = O + f'glb/{n}.glb', O + f'glb/orig_{n}.glb'; os.path.exists(o) or shutil.copy2(f, o); b = bytearray(open(o, 'rb').read()); jl = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + jl]); base = 20 + jl + 8; V, A = j['bufferViews'], j['accessors']; tot = cut = 0
    for m in j['meshes']:
        for p in m['primitives']:
            a = A[p['attributes']['POSITION']]; v = V[a['bufferView']]; P = np.frombuffer(b, '<f4', a['count'] * 3, base + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, 3); a = A[p['indices']]; v = V[a['bufferView']]; F = np.frombuffer(b, '<u4', a['count'], base + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, 3); F.flags.writeable or None; F = np.ndarray(F.shape, '<u4', b, base + v.get('byteOffset', 0) + a.get('byteOffset', 0)); c = P[F].mean(1); x, y = c[:, 0], -c[:, 2]; T = cKDTree(np.c_[x, y]); k = np.zeros(len(F), bool)
            for z in Z:
                if n.startswith('wall') and z['mode'] not in ('house', 'open') or n.startswith('sign') and z['mode'] == 'open': continue
                co, s = np.cos(z['th']), np.sin(z['th']); mx, my = (z['x0'] + z['x1']) / 2, (z['y0'] + z['y1']) / 2; i = np.array(T.query_ball_point((z['x'] + mx * co - my * s, z['y'] + mx * s + my * co), np.hypot(z['x1'] - z['x0'], z['y1'] - z['y0']) / 2 + .6), int)
                if len(i): dx, dy = x[i] - z['x'], y[i] - z['y']; lx, ly = dx * co + dy * s, -dx * s + dy * co; k[i[(lx > z['x0'] - .3) & (lx < z['x1'] + .3) & (ly > z['y0'] - .5) & (ly < z['y1'] + .3)]] = True
            F[k] = 0; tot += len(F); cut += int(k.sum())
    open(f, 'wb').write(b); print(n, 'triangles', tot, 'taken out', cut)
