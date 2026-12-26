"""Packs the whole game into a Windows exe on D:. Runs alone; writes status.json for the progress window.
Ends with code 0 (finished) or 1 (short note in error_note.txt). Usage: python build_exe.py"""
import collections, json, os, queue, re, shutil, subprocess, sys, threading, time
P = r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Game Project\NorthernSkyCity'
UE = r'C:\Users\YOUR-NAME\Epic Games\UE_5.9\Engine'
OUT = os.environ.get('NSC_OUT', r'D:\NorthernSkyCity_Game'); WORK = r'D:\NorthernSkyCity_BuildFiles'
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.join(HERE, 'status.json')
LOG = os.path.join(HERE, 'build.log'); NOTE = os.path.join(HERE, 'error_note.txt')
MAPS = '/Game/Mangalore/Maps/Menu+/Game/Mangalore/Maps/Mangalore'
T0 = time.time(); S = dict(step='Starting', pct=0.0, detail='', start=T0, state='running', note='')
BAD = re.compile(r'(\bError:|\bERROR:|error C\d+|error LNK\d+|Fatal error|Unhandled Exception|Ran out of memory|BUILD FAILED|ExitCode=[1-9])')
COOK = re.compile(r'Cooked packages (\d+) Packages Remain (\d+) Total (\d+)'); PC = re.compile(r'\b(\d{1,3}(?:\.\d+)?)%')
PHASE = (('BUILD COMMAND STARTED', 'Step 1 of 3: checking the game code', 1), ('COOK COMMAND STARTED', 'Step 2 of 3: preparing the city', 3),
         ('STAGE COMMAND STARTED', 'Step 3 of 3: packing the game', 86), ('PACKAGE COMMAND STARTED', 'Step 3 of 3: packing the game', 98))

def save(**k):
    S.update(k); S['now'] = time.time()
    try:
        with open(ST + '.t', 'w', encoding='utf-8') as f: json.dump(S, f)
        os.replace(ST + '.t', ST)
    except OSError: pass

def cpu():
    c = "(Get-Process UnrealEditor-Cmd,ShaderCompileWorker,UnrealPak,cl,link,dotnet,AutomationTool -ErrorAction Ignore | Measure-Object CPU -Sum).Sum"
    try: return float(subprocess.run(['powershell', '-NoProfile', '-Command', c], capture_output=True, text=True, timeout=60).stdout.strip() or 0)
    except Exception: return -1

def free(d): return shutil.disk_usage(d).free / 2**30

def run(light):
    """first prepare the city, then pack it. Unreal writes the prepared files into the folder it is given, but looks for them one folder deeper (Windows)"""
    r = one(light, True)
    return r if r[0] or r[1] else one(light, False)

def one(light, cook):
    """one try; returns (code, why, bad lines, last lines)"""
    unused = 80 if light else 50     # part of the processor threads left alone: each drawing program worker needs memory
    a = [UE + r'\Build\BatchFiles\RunUAT.bat', 'BuildCookRun', f'-project={P}\\NorthernSkyCity.uproject', '-noP4', '-utf8output', '-nocompileeditor', '-nocompileuat', '-unrealexe=UnrealEditor-Cmd.exe',
         '-platform=Win64', '-clientconfig=Shipping+Development', f'-map={MAPS}', '-unattended',
         *(['-build', '-cook', f'-CookOutputDir={WORK}\\Cooked\\Windows'] if cook else ['-skipcook', '-stage', '-pak', '-iostore', '-compressed', '-prereqs', '-nodebuginfo', f'-stagingdirectory={OUT}', f'-CookOutputDir={WORK}\\Cooked']),
         f'-AdditionalCookerOptions=-ini:Engine:[DevOptions.Shaders]:PercentageUnusedShaderCompilingThreads={unused}']
    p = subprocess.Popen(a, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW)
    q = queue.Queue(); threading.Thread(target=lambda: ([q.put(l) for l in p.stdout], q.put(None)), daemon=True).start()
    bad = collections.OrderedDict(); last = collections.deque(maxlen=25); base = 0 if cook else 86; quiet = time.time(); look = 0; seen = None; why = ''
    def stop(w):
        subprocess.run(['taskkill', '/T', '/F', '/PID', str(p.pid)], capture_output=True); return w
    with open(LOG, 'a', encoding='utf-8') as lg:
        lg.write(f'\n===== try, light={light}, {time.ctime()}\n')
        while True:
            try: l = q.get(timeout=5)
            except queue.Empty: l = ''
            if l is None: break
            if l:
                quiet = time.time(); seen = None; l = l.decode('utf-8', 'replace').rstrip(); lg.write(l + '\n'); last.append(l[:400])
                if BAD.search(l) and len(bad) < 400: bad[re.sub(r'^\[[^\]]*\]\[[^\]]*\]', '', l)[:400]] = 1
                for w, n, b in PHASE:
                    if w in l: base = b; S.update(step=n, pct=max(S['pct'], b) if not light else b, detail='')
                m = COOK.search(l)
                if m:
                    d, r, t = map(int, m.groups()); S.update(detail=f'{d:,} of {t:,} files', pct=round(3 + 82 * d / max(t, 1), 1))
                elif base >= 86:
                    m = PC.search(l)
                    if m and float(m[1]) <= 100: S.update(pct=round(max(S['pct'], 86 + .12 * float(m[1])), 1))
            if time.time() - look > 15:
                look = time.time(); lg.flush(); save()
                if free('C:\\') < 15 or free('D:\\') < 8: why = stop(f'Disk nearly full: C {free("C:")} GB, D {free("D:")} GB'); break
            if time.time() - quiet > 1200:          # silent for 20 minutes: is it still calculating?
                c = cpu()
                if seen is not None and c >= 0 and c - seen < 60: why = stop('Nothing moved for more than 20 minutes'); break
                seen = c; quiet = time.time() - 900
    return p.wait(), why, list(bad), list(last)

def fail(why, bad, last):
    t = [f'WHY: {why}', f'STEP: {S["step"]}  {S["pct"]}%  {S["detail"]}', f'--- {len(bad)} error lines, first 25'] + bad[:25] + ['--- last lines'] + last[-12:]
    open(NOTE, 'w', encoding='utf-8').write('\n'.join(t)); save(state='failed', note=why); print('\n'.join(t)); sys.exit(1)

if __name__ == '__main__':
    for f in (LOG, NOTE):
        if os.path.exists(f): os.replace(f, f + '.old')
    save()
    if 'UnrealEditor' in subprocess.run(['tasklist'], capture_output=True, text=True).stdout: fail('Unreal or the game is open, close it first', [], [])
    os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    code, why, bad, last = run(False)
    if code and not why and any(re.search('out of memory|paging file|0xC0000017|bad_alloc', x, re.I) for x in bad + last):
        save(step='Memory was full: trying again in a lighter way', detail=''); time.sleep(20); code, why, bad, last = run(True)
    if code or why: fail(why or f'Unreal stopped with code {code}', bad, last)
    ex = [os.path.join(d, f) for d, _, fs in os.walk(OUT) for f in fs if f.lower().endswith('.exe')]
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(OUT) for f in fs) / 2**30
    if not ex: fail('Finished, but there is no exe', bad, last)
    save(step='Finished', pct=100, detail=f'{size:.1f} GB', state='done')
    print(f'DONE in {(time.time()-T0)/60:.0f} min, {size:.1f} GB, C free {free("C:"):.0f}, D free {free("D:"):.0f}\n' + '\n'.join(ex)); print(f'{len(bad)} error lines that did not stop it:', *bad[:12], sep='\n')
