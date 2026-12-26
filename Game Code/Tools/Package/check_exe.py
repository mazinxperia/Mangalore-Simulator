"""Runs the test version of the finished exe without a window, visits places by timed commands, takes pictures, prints speed and memory.
args: <picture folder> <list file: name | x,y,z,yaw,pitch | mood>"""
import csv, glob, os, re, subprocess, sys, time; csv.field_size_limit(10**9)
R = os.environ.get('NSC_OUT', r'D:\NorthernSkyCity_Game') + r'\Windows'; X = R + r'\NorthernSkyCity\Binaries\Win64\NorthernSkyCity.exe'; SV = R + r'\NorthernSkyCity\Saved'
out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True); [os.remove(f) for f in glob.glob(out + '/exe_*.png')]
L = [[p.strip() for p in l.split('|')] for l in open(sys.argv[2], encoding='utf-8') if l.strip()]; C = []; f = 450; GAP = 420
for n, pos, mood, *EXTRA in L:      # EXTRA: one command for this place, given again at its end (FlyTest: fly there and back)
    x, y, z, yaw, pit = map(float, pos.split(','))
    C += [f'{f}:BugItGo {x*100:.0f} {-y*100:.0f} {z*100+110:.0f} {pit:.1f} {-yaw:.1f} 0', f'{f+50}:Walk', f'{f+60}:ke * Mood {mood}', f'{f+GAP-20}:Shot showui filename={out}/exe_{n}.png'.replace('\\', '/')]; C += [f'{f+150}:{EXTRA[0]}', f'{f+GAP-6}:{EXTRA[0]}'] if EXTRA else []; f += GAP
cmd = f'"{X}" /Game/Mangalore/Maps/Mangalore -RenderOffscreen -ResX=2560 -ResY=1600 -ForceRes -unattended -log -csvCaptureFrames={f+40} -ExitAfterCsvProfiling -csvExecCmds="{",".join(C)}"'
cmd += ' ' + ' '.join(sys.argv[3:]); t0 = time.time(); p = subprocess.Popen(cmd, creationflags=subprocess.CREATE_NO_WINDOW); peak = 0
while p.poll() is None and time.time() - t0 < 60 + f / 30 * 1.5:
    time.sleep(4); r = subprocess.run(['tasklist', '/FI', f'PID eq {p.pid}', '/FO', 'CSV', '/NH'], capture_output=True, text=True).stdout
    m = re.search(r'"([\d.,]+) K"', r); peak = max(peak, int(re.sub(r'\D', '', m[1])) / 2**20 if m else 0)
late = p.poll() is None
if late: p.kill()
print(f'ran {time.time()-t0:.0f} s, exit {p.poll()}, had to be closed {late}, most memory {peak:.1f} GB'); print('pictures', [os.path.basename(q) for q in sorted(glob.glob(out + '/exe_*'))])
for q in [z for z in sorted(glob.glob(SV + '/Profiling/CSV/*.csv'), key=os.path.getmtime)[-1:] if os.path.getsize(z)]:
    A = list(csv.reader(open(q, errors='replace'))); i = A[0].index('FrameTime'); t = [float(r[i]) for r in A[1:] if len(r) > i and re.fullmatch(r'[\d.]+', r[i])]
    for k, (n, *_) in enumerate(L):
        s = t[450 + k * GAP + 250:450 + k * GAP + 395]
        if s: print(f'{n}: {1000*len(s)/sum(s):.1f} fps, slowest picture {max(s):.0f} ms')
for q in sorted(glob.glob(SV + '/Logs/NorthernSkyCity.log')):
    T = open(q, encoding='utf-8', errors='replace').read().splitlines(); E = {}
    for l in T:
        if re.search(r'Error:|Fatal|Failed to load|Warning: .*(missing|not find|Can.t find)', l): k = re.sub(r'^(\[[^\]]*\])+', '', l)[:210]; E[k] = E.get(k, 0) + 1
    print(len(T), 'log lines, problems', len(E)); [print(v, k) for k, v in list(E.items())[:25]]
