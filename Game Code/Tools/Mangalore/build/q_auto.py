"""In the started game: walk straight into the vehicle next to a place; does he stop? args: <pylib> x y"""
import sys; sys.path[:0]=[sys.argv[1],'.']
import json,re,time,threading,math,numpy as np; from game import G
B='../../../SourceFiles/Mangalore/inst/'; J=json.load(open(B+'index.json')); px,py=float(sys.argv[2])*100,-float(sys.argv[3])*100; best=[]
for e in J['Vehicles']:
    a=np.fromfile(B+e['file']+'.bin',np.float32).reshape(e['n'],-1); d=np.hypot(a[:,0]-px,a[:,1]-py); i=int(d.argmin()); best.append((float(d[i]),e['mesh'],a[i,:10].tolist()))
best.sort(key=lambda q:q[0]); [print(round(b[0]),b[1],[round(q,2) for q in b[2]]) for b in best[:3]]; t=best[0][2]
g=G(); cmd=lambda c:g.call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':c}); L='../../../Saved/Logs/NorthernSkyCity.log'; f=open(L,encoding='utf-8',errors='replace'); f.seek(0,2)
yaw=math.degrees(math.atan2(t[1]-py,t[0]-px)); cmd('BugItGo %.0f %.0f %.0f 0 %.1f 0'%(px,py,t[2]+130,yaw)); time.sleep(1.5); cmd('Walk'); time.sleep(1.2)
def press(): T=lambda n:G().call('WidgetExecutor.WidgetExecutorSubsystem',n,{'request':{'key':'W'}},40); T('KeyDown'); time.sleep(4.5); T('KeyUp')
th=threading.Thread(target=press); th.start()
for k in range(12):
    f.read(); cmd('getall CapsuleComponent RelativeLocation'); time.sleep(.35); z=re.findall(r'BP_Man_C\S*RelativeLocation = \(X=(\S+?),Y=(\S+?),Z=(\S+?)\)',f.read()); 
    if z: q=[float(a) for a in z[-1]]; print('distance to its middle cm',round(math.hypot(q[0]-t[0],q[1]-t[1])),'z',round(q[2]))
th.join()
