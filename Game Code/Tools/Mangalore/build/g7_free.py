"""runs through the city with the 30 pictures lock on, like the player, and counts late pictures. args: spots [seconds]. "Walk" after the jump: BugItGo leaves him in ghost mode (floats through walls)"""
import sys,json,time,glob,os,csv,threading; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); from game import G
from manpos import where
P=os.path.abspath(D+'/../../..')+'/'; g=G(); cmd=lambda c:g.call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':c}); T='WidgetExecutor.WidgetExecutorSubsystem'; key=lambda n,k:G().call(T,n,{'request':{'key':k}},40); SP={s['name']:s for s in json.load(open(P+'SourceFiles/Mangalore/spots.json'))}; SEC=float(sys.argv[2]) if len(sys.argv)>2 else 12
ALL=lambda:glob.glob(P+'Saved/Profiling/CSV/*.csv')+glob.glob(os.path.expandvars('%LOCALAPPDATA%/UnrealEngine/5.9/Saved/Profiling/CSV/*.csv')); cmd('t.MaxFPS 120')
for n in sys.argv[1].split(','):
    s=SP[n]; cmd('BugItGo %.0f %.0f %.0f -4 %.1f 0'%(s['x']*100,-s['y']*100,s['z']*100+110,-s['yaw'])); time.sleep(3); cmd('Walk'); time.sleep(1.5); a=where(); old=set(ALL()); cmd('csvprofile start'); [key('KeyDown',k) for k in('W','LeftShift')]; time.sleep(SEC); [key('KeyUp',k) for k in('LeftShift','W')]; cmd('csvprofile stop'); b=where(); f=None
    for _ in range(30):
        time.sleep(.5); new=[q for q in ALL() if q not in old]
        if new:
            f=new[0]
            try: R=list(csv.reader(open(f,errors='replace')))
            except PermissionError: continue
            if len(R)>50: break
    i=R[0].index('FrameTime'); t=[float(r[i]) for r in R[1:] if len(r)>i and r[i].replace('.','',1).isdigit()][5:]; late=[v for v in t if v>40]; print(n,'ran %.0f m,'%(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5 if a and b else -1),'pictures',len(t),'average fps %.1f'%(1000*len(t)/sum(t)),'late (over 40 ms)',len(late),'worst ms',round(max(t)),'over 60 ms',sum(v>60 for v in t),flush=True)
