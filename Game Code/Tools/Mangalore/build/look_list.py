"""starts the game without a window, goes to every place of a list (name | x,y,z,yaw,pitch | mood), makes one picture sheet. args: <list> <out.jpg> [seconds per place=8] [columns=3]"""
import sys,os,time,glob,subprocess; os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=['.','D:/AI Models/programs/py/Lib/site-packages']; from PIL import Image,ImageDraw
L=[[q.strip() for q in l.split('|')] for l in open(sys.argv[1],encoding='utf-8') if l.strip()]; W=float(sys.argv[3]) if len(sys.argv)>3 else 8; C=int(sys.argv[4]) if len(sys.argv)>4 else 3; ROOT=os.path.abspath('../../..'); UE=r'C:\Users\YOUR-NAME\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
p=subprocess.Popen([UE,ROOT+r'\NorthernSkyCity.uproject','/Game/Mangalore/Maps/Mangalore','-game','-nosplash','-RenderOffscreen','-ResX=1280','-ResY=800','-ForceRes','-unattended','-AsyncLoadingThread']); from game import G; t0=time.time(); g=None
while time.time()-t0<150 and p.poll() is None:
    try: g=G(); g.call('Engine.ConsoleSubsystem','GetCVarValue',{'name':'r.ScreenPercentage'},8); break
    except Exception: g=None; time.sleep(2)
cmd=lambda c:G().call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':c},60); time.sleep(13); S=[]; D=ROOT.replace('\\','/')+'/Saved/Shots/'; os.makedirs(D,exist_ok=True); old=None
try:
    for n,q,m in L:
        x,y,z,w,pi=map(float,q.split(',')); cmd(f'BugItGo {x*100:.0f} {-y*100:.0f} {z*100+110:.0f} {pi} {-w} 0'); time.sleep(.6); cmd('Walk')
        if m!=old: cmd('ke * Mood '+m); old=m; time.sleep(3)
        time.sleep(W); [os.remove(f) for f in glob.glob(D+'look_'+n+'*')]; cmd(f'Shot filename="{D}look_{n}_.png"')
        for _ in range(24):
            time.sleep(.3); f=glob.glob(D+'look_'+n+'*')
            if f:
                try: S.append((n,Image.open(f[0]).convert('RGB').resize((640,400),Image.LANCZOS))); break
                except Exception: pass
    cmd('getall BP_Squares_C Loads'); cmd('getall BP_Squares_C Ready'); cmd('getall BP_Squares_C Bad'); time.sleep(.5); cmd('quit')
except Exception as e: print('stopped',str(e)[:100])
time.sleep(3); p.poll() is None and p.kill(); R=(len(S)+C-1)//C; O=Image.new('RGB',(640*C,400*max(R,1)))
for i,(n,im) in enumerate(S): ImageDraw.Draw(im).text((6,4),n,fill=(255,255,0)); O.paste(im,(640*(i%C),400*(i//C)))
O.save(sys.argv[2],quality=86); print(len(S),'pictures in %.0f s'%(time.time()-t0)); U=os.path.expandvars(r'%LOCALAPPDATA%/UnrealEngine/5.9/Saved/Logs/NorthernSkyCity.log'); T=open(U,encoding='utf-8',errors='replace').read().splitlines(); [print(l[-90:]) for l in T if '.Loads =' in l or '.Ready =' in l or '.Bad =' in l]; E={}
for l in T:
    if 'Error:' in l or 'Failed to' in l: k=l.split(']')[-1][:150]; E[k]=E.get(k,0)+1
print(len(E),'kinds of problems',[(v,k) for k,v in list(E.items())[:6]])
