"""Picture tour through the running game that survives a stop of the graphics card: when the game does not answer it is closed, started again and the tour goes on. Every round also warms up the driver.
args: <scratch> <list file> [name=montage] [cols=2] [w=960] [clean=1: no map and keys]   list lines: name | x,y,zfeet,yaw,pitch | mood 0-12 | seconds to wait | more g5_see steps (optional)
-> <scratch>/<name>.jpg (full size) and <scratch>/<montage>.jpg"""
import sys, os, time, subprocess
D = os.path.dirname(os.path.abspath(__file__)); S = sys.argv[1]; O = dict(a.split('=', 1) for a in sys.argv[3:]); sys.path.insert(0, S + '/pylib')
from PIL import Image, ImageDraw
L = [[p.strip() for p in l.split('|')] for l in open(sys.argv[2], encoding='utf-8') if l.strip() and not l.startswith('#')]; stops = 0
def say(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def alive():
    try: return 'answers' in subprocess.run(['python', D + '/gwait.py', '6'], capture_output=True, text=True, timeout=25).stdout
    except Exception: return False
def kill(): subprocess.run(['powershell.exe', '-NoProfile', '-Command', "Get-Process UnrealEditor,CrashReportClientEditor -ErrorAction SilentlyContinue | Stop-Process -Force; Start-Sleep 3"], capture_output=True)
def start():
    kill(); subprocess.run(['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', S + '/rungame.ps1', '-extra', '-RenderOffscreen -ResX=2560 -ResY=1600 -ForceRes'], capture_output=True); time.sleep(32)
    for _ in range(12):
        if alive(): time.sleep(6); see('cmd=ke * Mood 1', 'wait=1'); return True
        time.sleep(3)
    return False
def see(*steps, t=60):
    try: subprocess.run(['python', D + '/g5_see.py', S, *steps], capture_output=True, timeout=t); return True
    except subprocess.TimeoutExpired: return False
if not alive(): say('start', start())
last = None
for q in L:
    nm, pl, mood = q[0], q[1], q[2]; w = q[3] if len(q) > 3 and q[3] else '5'; more = q[4].split() if len(q) > 4 and q[4] else []; f = f'{S}/{nm}.jpg'
    for k in range(4):
        t0 = time.time() - 1; ok = see('go=' + pl, f'cmd=ke * Mood {mood}', 'wait=' + w, *more, ('clean=' if O.get('clean') == '1' else 'pic=') + nm) and os.path.exists(f) and os.path.getmtime(f) > t0
        if ok: say(nm, 'ok'); break
        if alive() and k == 0: continue
        stops += 1; say(nm, 'game stopped, new start', start())
    else: say(nm, 'given up')
c = int(O.get('cols', '2')); wd = int(O.get('w', '960')); R = []
for q in L:
    try: i = Image.open(f'{S}/{q[0]}.jpg').convert('RGB'); i = i.resize((wd, int(wd * i.height / i.width)), Image.LANCZOS); ImageDraw.Draw(i).text((8, 6), q[0] + ' / mood ' + q[2], fill=(255, 255, 90)); R.append(i)
    except Exception: say('missing', q[0])
if R: h = R[0].height; Z = Image.new('RGB', (c * wd, ((len(R) + c - 1) // c) * h)); [Z.paste(i, ((k % c) * wd, (k // c) * h)) for k, i in enumerate(R)]; Z.save(f"{S}/{O.get('name', 'tour')}.jpg", quality=87)
say('TOURDONE pictures', len(R), 'stops', stops)
