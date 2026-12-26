"""jumps to streets with shops and people, changes the time of day now and then, stops when the game dies and prints the surface that the graphics card was drawing. args: <pylib> seconds=300 [seed=1]"""
import sys,os,time,re; D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[sys.argv[1],D]; from game import G
import numpy as np, json; from scipy.spatial import cKDTree
O=dict(a.split('=') for a in sys.argv[2:]); P=os.path.abspath(D+'/../../..')+'/'; M=P+'SourceFiles/Mangalore/'; J=json.load(open(M+'inst/index.json')); A=np.concatenate([np.fromfile(M+f"inst/{q['file']}.bin",'<f4').reshape(-1,10+q['cd'])[:,:3] for q in J['People']])/100; R=np.load(M+'road_samples.npz',allow_pickle=True); k=(R['hw']>1.5)&~R['br']; X=np.c_[R['x'][k],R['y'][k]]; z=R['z'][k]; d,i=cKDTree(X).query(np.c_[A[:,0],-A[:,1]]); m=d<9; i=i[m]; B=np.c_[A[m,0],-A[m,1]]; rg=np.random.default_rng(int(O.get('seed',1))); g=G(); T='WidgetExecutor.WidgetExecutorSubsystem'; t0=time.time(); n=0; L=P+'Saved/Logs/NorthernSkyCity.log'
cmd=lambda c:g.call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':c},12)
try:
    cmd('r.ShowMaterialDrawEvents 1'); cmd('t.MaxFPS 60')
    while time.time()-t0<float(O.get('seconds',300)):
        j=rg.integers(len(i)); x,y=X[i[j]]; w=np.degrees(np.arctan2(B[j,0]-x,B[j,1]-y)); cmd('BugItGo %.0f %.0f %.0f -4 %.1f 0'%(x*100,-y*100,z[i[j]]*100+110,-w)) if False else cmd('BugItGo %.0f %.0f %.0f -4 %.1f 0'%(x*100,-y*100,z[i[j]]*100+110,-np.degrees(np.arctan2(B[j,1]-y,B[j,0]-x)))); n+=1; time.sleep(1.4)
        if n%40==0: g.call(T,'KeyDown',{'request':{'key':'T'}},12); time.sleep(.12); g.call(T,'KeyUp',{'request':{'key':'T'}},12); print(n,'places',round(time.time()-t0),'s',flush=True)
    print('ALL FINE',n,'places')
except Exception as e:
    print('GAME DIED after',n,'places at',round(float(x),1),round(float(y),1)); time.sleep(6); s=open(L,errors='replace').read().split('\n'); a=[re.sub(r'^.*?\)\s*','',l)[:150] for l in s if re.search(r'\[\s+Active\]',l)]; print('\n'.join(a[-60:]))
