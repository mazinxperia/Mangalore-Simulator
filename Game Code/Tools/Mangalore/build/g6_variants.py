"""Compares settings in the running game at a few places. args: spots "name=cmd;cmd" ... : prints average and slowest pictures per second"""
import sys,json,time,glob,os,csv; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); from game import G
def rd(f):
    import time,csv
    for _ in range(20):
        try: return list(csv.reader(open(f,errors='replace')))
        except PermissionError: time.sleep(.5)
P=os.path.abspath(D+'/../../..')+'/'; g=G(); cmd=lambda c:g.call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':c}); SP={s['name']:s for s in json.load(open(P+'SourceFiles/Mangalore/spots.json'))}; ALL=lambda:glob.glob(os.path.expandvars('%LOCALAPPDATA%/UnrealEngine/5.9/Saved/Profiling/CSV/*.csv'))+glob.glob(P+'Saved/Profiling/CSV/*.csv'); cmd('t.MaxFPS 400')
for sp in sys.argv[1].split(','):
    s=SP[sp]; cmd('BugItGo %.0f %.0f %.0f %.1f %.1f 0'%(s['x']*100,-s['y']*100,s['z']*100+110,-4,-s['yaw'])); time.sleep(3)
    for v in sys.argv[2:]:
        n,c=v.split('=',1); [cmd(q.strip()) for q in c.split(';') if q.strip()]; time.sleep(2.2); old=set(ALL()); cmd('csvprofile start'); time.sleep(2); cmd('csvprofile stop'); f=None
        for _ in range(20):
            time.sleep(.3); q=set(ALL())-old
            if q: f=max(q,key=os.path.getmtime); time.sleep(.5); break
        R=rd(f); i=R[0].index('FrameTime'); t=sorted(float(r[i]) for r in R[1:] if len(r)>=len(R[0])-3 and r[i].replace('.','',1).isdigit()); print(sp,n,'fps',round(1000*len(t)/sum(t)),'slow',round(1000/t[int(len(t)*.98)]),flush=True)
cmd('t.MaxFPS 30')
