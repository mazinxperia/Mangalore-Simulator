"""Runs the test version from start map city, without a window, records every picture and Unreal's own timing, and lists the long stops. args: <frames> [extra game options]"""
import csv, glob, os, re, subprocess, sys, time
csv.field_size_limit(10**9); G = r'D:\NorthernSkyCity_Game\Windows\NorthernSkyCity'; X = G + r'\Binaries\Win64\NorthernSkyCity.exe'; W = r'D:\NSC_Check'
N = int(sys.argv[1]); tr = W + r'\run.utrace'; os.path.exists(tr) and os.remove(tr)
p = subprocess.Popen(f'"{X}" /Game/Mangalore/Maps/Mangalore -RenderOffscreen -ResX=1280 -ResY=800 -ForceRes -unattended -log -csvCaptureFrames={N} -ExitAfterCsvProfiling -trace=cpu,frame,bookmark,log -tracefile={tr} ' + ' '.join(sys.argv[2:]), creationflags=subprocess.CREATE_NO_WINDOW); t0 = time.time()
while p.poll() is None and time.time() - t0 < 60 + N / 30 * 1.6: time.sleep(1)
print('ran', int(time.time() - t0), 's', p.poll()); p.poll() is None and p.kill()
f = max(glob.glob(G + '/Saved/Profiling/CSV/*.csv'), key=os.path.getmtime); A = list(csv.reader(open(f, errors='replace'))); H = A[0]; i = H.index('FrameTime'); t = 0
num = lambda s: float(s) if re.fullmatch(r'-?[\d.]+', s or '') else 0
for n, r in enumerate(A[1:]):
    if len(r) <= i: continue
    d = num(r[i]); t += d
    if d > 400:
        top = sorted(((num(v), H[k]) for k, v in enumerate(r) if k < len(H) and k != i and num(v) > d * .3 and num(v) < d * 1.2), reverse=True)[:8]
        print(f'picture {n} at {t/1000:.1f} s: {d/1000:.1f} s', [(b, round(a)) for a, b in top])
L = open(G + '/Saved/Logs/NorthernSkyCity.log', encoding='utf-8', errors='replace').read().splitlines(); T = lambda l: (lambda m: m and int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000)(re.match(r'\[\d{4}\.\d\d\.\d\d-(\d\d)\.(\d\d)\.(\d\d):(\d{3})\]', l)); q = None
print('gaps in the log:')
for k, l in enumerate(L):
    x = T(l)
    if x and q and x - q > 1.5: print(f' {x-q:.1f} s before:', l[:190], '\n     after:', L[k - 1][:190])
    q = x or q
