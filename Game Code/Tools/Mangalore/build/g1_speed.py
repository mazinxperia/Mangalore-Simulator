"""Speed test in the running game (no editor): goes to the places of spots.json, measures 3 s each. args: [pic] [only=a,b] [first console commands ...]"""
import sys,json,time,glob,os,csv,math; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); from game import G
P=os.path.abspath(D+'/../../..')+'/'; g=G(); C='Engine.ConsoleSubsystem'; cmd=lambda c:g.call(C,'RunConsoleCommand',{'command':c}); SP=json.load(open(P+'SourceFiles/Mangalore/spots.json')); only=next((a[5:].split(',') for a in sys.argv if a.startswith('only=')),None); out={}
def newest():
    F=glob.glob(os.path.expandvars('%LOCALAPPDATA%/UnrealEngine/5.9/Saved/Profiling/CSV/*.csv'))+glob.glob(P+'Saved/Profiling/CSV/*.csv'); return max(F,key=os.path.getmtime) if F else None
for c in('t.MaxFPS 400','r.VSync 0')+tuple(a for a in sys.argv[1:] if a!='pic' and not a.startswith('only=')): cmd(c)
for s in SP:
    if only and s['name'] not in only: continue
    r=cmd('BugItGo %.0f %.0f %.0f %.1f %.1f 0'%(s['x']*100,-s['y']*100,s['z']*100+110,-4,-s['yaw'])); time.sleep(5); old=newest(); cmd('csvprofile start'); time.sleep(3); cmd('csvprofile stop'); f=None
    for k in range(20):
        time.sleep(.3); f=newest()
        if f and f!=old: time.sleep(.6); break
    R=list(csv.reader(open(f,errors='replace'))); H=R[0]
    def num(v):
        try: return float(v)
        except Exception: return None
    def col(n): i=H.index(n) if n in H else -1; return [num(q[i]) for q in R[1:] if i>=0 and len(q)>i and num(q[i]) is not None and len(q)>=len(H)-3]
    ft=sorted(col('FrameTime')); av=lambda n:round(sum(col(n))/max(len(col(n)),1),1) if n in H else None; out[s['name']]=dict(fps=round(1000/(sum(ft)/len(ft))),low1=round(1000/ft[int(len(ft)*.99)]),gpu=av('GPUTime'),game=av('GameThreadTime'),render=av('RenderThreadTime'),mb=av('MemoryUsedMB') or av('PhysicalUsedMB')); print(s['name'],out[s['name']],flush=True)
    if 'pic' in sys.argv: cmd('HighResShot 1 filename="%sSaved/Shots/r_%s.png"'%(P,s['name'])); time.sleep(1.5)
