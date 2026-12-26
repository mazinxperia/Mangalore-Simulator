"""Presses the real keys inside the running game (also without a window), reads from the game's log where the man is, and takes pictures. Closes the game at the end with Esc twice. args: <scratch folder>"""
import sys,os,time,re,glob,subprocess,threading; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); from game import G
S=sys.argv[1]; T='WidgetExecutor.WidgetExecutorSubsystem'; L=os.path.abspath(D+'/../../../Saved/Logs/NorthernSkyCity.log'); g=G(); cmd=lambda c:g.call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':c}); tool=lambda n,r:G().call(T,n,{'request':r},40)
def press(k,s):
    K=k.split('+'); [tool('KeyDown',{'key':q}) for q in K]; time.sleep(s); [tool('KeyUp',{'key':q}) for q in reversed(K)]
def where():      # the man's place from "getall" in the log, metres
    n=os.path.getsize(L); cmd('getall CapsuleComponent RelativeLocation')
    for _ in range(40):
        time.sleep(.05); f=open(L,'rb'); f.seek(n); b=f.read().decode('utf-8','ignore'); f.close(); m=[l for l in b.splitlines() if 'BP_Man' in l and 'RelativeLocation' in l and 'BP_Person' not in l]
        if m: return [float(v)/100 for v in re.findall(r'[XYZ]=(-?[\d.]+)',m[-1])]
    return None
def pic(n):
    sys.path.insert(0,S+'/pylib'); from PIL import Image
    B=os.path.abspath(D+'/../../../Saved/Shots')+f'/off_{n}_'; [os.remove(q) for q in glob.glob(glob.escape(B)+'*.png')]; cmd('Shot showui filename="%s.png"'%B.replace(chr(92),'/'))
    for _ in range(40):
        time.sleep(.25)
        try: Image.open(glob.glob(glob.escape(B)+'*.png')[0]).convert('RGB').save(f'{S}/{n}.jpg',quality=94); return
        except Exception: pass
    print('no picture',n)
alive=lambda:'UnrealEditor.exe' in subprocess.run(['tasklist','/FI','IMAGENAME eq UnrealEditor.exe'],capture_output=True,text=True).stdout
def moved(k,s):
    a=where(); t=time.time(); press(k,s); t=time.time()-t; b=where(); print('%-12s %.1f s, moved %.1f m = %.1f m/s, height %+.2f m'%(k,s,((a[0]-b[0])**2+(a[1]-b[1])**2)**.5,((a[0]-b[0])**2+(a[1]-b[1])**2)**.5/s,b[2]-a[2]) if a and b else (k,'no place in the log'),flush=True)
def mode():
    n=os.path.getsize(L); cmd('getall CharacterMovementComponent MovementMode'); time.sleep(.5); f=open(L,'rb'); f.seek(n); b=f.read().decode('utf-8','ignore'); f.close(); return [l.split('MovementMode')[-1].strip(' =') for l in b.splitlines() if 'BP_Man' in l and 'MovementMode' in l][-1:]
if len(sys.argv)>2: cmd('Walk'); time.sleep(1.5)      # BugItGo (go= in g5_see.py) puts him into ghost mode: he floats through walls until "Walk"
print('man at',where(),mode()); [moved(k,3) for k in('W','W+LeftShift','S','A','D')]
z0=where(); t=threading.Thread(target=press,args=('SpaceBar',.2)); t.start(); Z=[]
for _ in range(9): Z.append((where() or [0,0,-99])[2]); time.sleep(.03)
t.join(); print('jump: highest %+.2f m, afterwards %+.2f m'%(max(Z)-z0[2],where()[2]-z0[2]))
t=threading.Thread(target=press,args=('M',4)); t.start(); time.sleep(2); pic('k3'); t.join(); press('Escape',.15); time.sleep(.8); pic('k4'); print('open after one Esc:',alive()); time.sleep(4); print('open 4 s later:',alive()); press('Escape',.15); time.sleep(.5)
try: press('Escape',.15)
except Exception as e: print('second Esc:',str(e)[:60])
for i in range(20):
    if not alive(): print('closed %.1f s after the second Esc'%(i*.7)); break
    time.sleep(.7)
else: print('STILL OPEN')
