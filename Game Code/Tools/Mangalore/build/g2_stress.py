"""Hard test of the running game: jumps to many random road places and looks around. Stops when the game died. args: <pylib> [n=150] [wait=1.3] [seed=1]"""
import sys,os,time,json,glob; D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[sys.argv[1],D]; from game import G
import numpy as np
O=dict(a.split('=') for a in sys.argv[2:] if '=' in a); N=int(O.get('n',150)); W=float(O.get('wait',1.3)); P=os.path.abspath(D+'/../../..')+'/'; q=np.load(P+'SourceFiles/Mangalore/road_samples.npz',allow_pickle=True); x,y,z,nx,ny,c,br,hw=[q[k] for k in('x','y','z','nx','ny','c','br','hw')]; rg=np.random.default_rng(int(O.get('seed',1))); ok=np.flatnonzero((np.hypot(x,y)<4900)&~br&(hw>1.3)&(c<9)); J=rg.choice(ok,N,replace=False); g=G(); cmd=lambda c_,t=30:g.call('Engine.ConsoleSubsystem','RunConsoleCommand',{'command':c_},t); L=os.path.expandvars('%LOCALAPPDATA%/UnrealEngine/5.9/Saved/Logs/NorthernSkyCity.log'); t0=time.time(); i=0
try:
    for i,j in enumerate(J):
        yaw=float(np.degrees(np.arctan2(nx[j],ny[j])))+(180 if rg.random()<.5 else 0); cmd('BugItGo %.0f %.0f %.0f -4 %.1f 0'%(x[j]*100,-y[j]*100,z[j]*100+110,yaw)); time.sleep(W); cmd('BugItGo %.0f %.0f %.0f 2 %.1f 0'%(x[j]*100,-y[j]*100,z[j]*100+110,yaw+120)); time.sleep(W*.6)
        if i%25==24: print(i+1,'places',round(time.time()-t0),'s',flush=True)
    print('ALL FINE',N,'places')
except Exception as e: print('GAME DIED at place',i,(round(float(x[J[i]]),1),round(float(y[J[i]]),1)),str(e)[:200])
s=open(L,errors='replace').read(); print('crash lines:',[l[:160] for l in s.splitlines() if 'GPU crash' in l or 'Fatal error' in l or 'Out of video memory' in l][:3])
