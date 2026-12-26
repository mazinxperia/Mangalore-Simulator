"""Before/after test without a window: starts the game in the city, measures the start, then runs through straight streets (run_test.json) and lists every long picture. args: <name> [streets=2] [secs per street=32] [extra game options]. Result: Saved/run_test/<name>.json"""
import sys,os,time,json,subprocess,csv,glob,re; os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'.')
NAME=sys.argv[1]; NS=int(sys.argv[2]) if len(sys.argv)>2 else 2; SEC=float(sys.argv[3]) if len(sys.argv)>3 else 32; EX=sys.argv[4:]; ROOT=os.path.abspath('../../..'); UE=r'C:\Users\YOUR-NAME\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'; J=json.load(open('../../../SourceFiles/Mangalore/run_test.json')); LOG=ROOT+r'\Saved\Logs\NorthernSkyCity.log'; OUT=ROOT+r'\Saved\run_test'; os.makedirs(OUT,exist_ok=True); csv.field_size_limit(10**9)
if b'UnrealEditor.exe' in subprocess.run(['tasklist','/FI','IMAGENAME eq UnrealEditor.exe','/NH'],capture_output=True).stdout: raise SystemExit('NOT STARTED: Unreal is open')
t0=time.time(); p=subprocess.Popen([UE,ROOT+r'\NorthernSkyCity.uproject','/Game/Mangalore/Maps/Mangalore','-game','-nosplash','-RenderOffscreen','-ResX=1280','-ResY=800','-ForceRes','-unattended','-csvCaptureFrames=60000','-csvNoProcessingThread','-AsyncLoadingThread','-AsyncPostLoad']+EX); from game import G
mem=[]; 
def look():
    r=subprocess.run(['powershell','-NoProfile','-Command',f"$p=Get-Process -Id {p.pid} -EA Ignore; if($p){{[math]::Round($p.PrivateMemorySize64/1GB,2);[math]::Round($p.WorkingSet64/1GB,2)}}"],capture_output=True,text=True).stdout.split(); v=subprocess.run(['nvidia-smi','--query-gpu=memory.used,utilization.gpu','--format=csv,noheader,nounits'],capture_output=True,text=True).stdout.strip().split(','); 
    if len(r)==2: mem.append((round(time.time()-t0),float(r[0]),float(r[1]),int(v[0]),int(v[1])))
g=None
while time.time()-t0<240 and p.poll() is None:
    try: g=G(); g.call('Engine.ConsoleSubsystem','GetCVarValue',{'name':'r.ScreenPercentage'},8); break
    except Exception: look(); time.sleep(1.5)
ans=time.time()-t0; print('game answers after %.0f s'%ans,flush=True); cmd=lambda c:g.call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':c},60); K=lambda a,k:g.call('WidgetExecutor.WidgetExecutorSubsystem',a,{'request':{'key':k}},60)
for i in range(9): look(); time.sleep(2.2)
marks=[]
for q in J[:NS]:
    cmd('BugItGo %.0f %.0f %.0f 0 %.1f 0'%(q['x']*100,-q['y']*100,q['z']*100+140,q['yaw'])); time.sleep(.5); cmd('Walk'); t=time.time()
    while time.time()-t<9: look(); time.sleep(1.5)
    marks.append(time.time()-t0); K('KeyDown','LeftShift'); K('KeyDown','W'); t=time.time()
    while time.time()-t<SEC: look(); time.sleep(2.5)
    K('KeyUp','W'); K('KeyUp','LeftShift')
try: cmd('csvprofile stop'); time.sleep(6); 
except Exception as e: print('stop',e)
try: g.call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':'quit'},8)
except Exception: pass
for _ in range(20):
    if p.poll() is not None: break
    time.sleep(1)
p.poll() is None and p.kill()
json.dump(dict(mem=mem,ans=ans,marks=marks,NS=NS,SEC=SEC),open(OUT+f'/{NAME}_raw.json','w')); subprocess.run([sys.executable,'run_read.py',NAME])
