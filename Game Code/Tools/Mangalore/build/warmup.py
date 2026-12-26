"""After surfaces were changed: jumps through the whole city in changing moods until the game survives <secs> without a stop of the graphics card; starts it again when it stops. args: <scratch> <secs=420> <most starts=8>. Last line: WARM or NOT YET"""
import sys, time, json, random, subprocess, os
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); S = sys.argv[1]; SEC = float(sys.argv[2]) if len(sys.argv) > 2 else 420; MOST = int(sys.argv[3]) if len(sys.argv) > 3 else 8
from game import G
P = json.load(open(D + '/../../../SourceFiles/Mangalore/fall_test.json')); SP = json.load(open(D + '/../../../SourceFiles/Mangalore/spots.json'))
say = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)
def alive():
    try: return 'answers' in subprocess.run(['python', D + '/gwait.py', '6'], capture_output=True, text=True, timeout=25).stdout
    except Exception: return False
def start():
    subprocess.run(['powershell.exe', '-NoProfile', '-Command', "Get-Process UnrealEditor,CrashReportClientEditor -ErrorAction SilentlyContinue | Stop-Process -Force; Start-Sleep 3"], capture_output=True)
    subprocess.run(['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', S + '/rungame.ps1', '-extra', '-RenderOffscreen -ResX=2560 -ResY=1600 -ForceRes'], capture_output=True); time.sleep(32)
    for _ in range(14):
        if alive(): time.sleep(8); return True
        time.sleep(3)
    return False
def run():
    g = G(); cmd = lambda c: g.call('Engine.ConsoleSubsystem', 'RunConsoleCommand', {'command': c}, 15); T = lambda a, b: g.call('WidgetExecutor.WidgetExecutorSubsystem', a, {'request': {'key': b}}, 15); t0 = time.time(); n = 0
    try:
        while time.time() - t0 < SEC:
            p = random.choice(P if random.random() < .7 else SP)
            if n % 12 == 0: cmd('ke * Mood %d' % ((n // 12 * 5 + 1) % 13))
            cmd('BugItGo %.0f %.0f %.0f 0 %d 0' % (p['x'] * 100, -p['y'] * 100, p['z'] * 100 + 130, random.randrange(360))); time.sleep(.4); cmd('Walk'); T('KeyDown', 'W'); time.sleep(1.4); T('KeyUp', 'W'); n += 1
        say('SURVIVED', n, 'jumps'); return True
    except Exception as e: say('stopped after', n, 'jumps, %.0f s' % (time.time() - t0)); return False
for k in range(MOST):
    if k or not alive(): say('start', k + 1, start())
    if run(): say('WARM'); break
else: say('NOT YET')
