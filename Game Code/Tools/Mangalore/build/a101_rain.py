"""Rain that stands in the world: a cloud of thin drops and a carpet of splashes (both moved by their surface, u101_rain.py), three thunder sounds. args: <pylib>"""
import sys; sys.path.insert(0,sys.argv[1]); import numpy as np,wave
from mlib import *
rg=np.random.default_rng(7); G=GLB()
def quads(n,box,hx,hz,tier):
    c=(rg.random((n,3))-.5)*np.array(box); k=np.array([[-1,-1],[1,-1],[1,1],[-1,1]],float); P=np.repeat(c,4,0); q=np.tile(k,(n,1)); P[:,0]+=q[:,0]*hx; P[:,2]+=q[:,1]*hz; r=np.repeat(rg.random((n,2)),4,0); r[:,0]+=tier*2; i=np.arange(n)[:,None]*4
    return P,np.concatenate([i+[0,1,2],i+[0,2,3]]),np.tile([0.,-1.,0.],(4*n,1)),(q+1)/2,r
def put(name,L,mat):
    o=0; Ps,Fs,Ns,A,B=[],[],[],[],[]
    for P,F,N,u,r in L: Ps.append(P); Fs.append(F+o); Ns.append(N); A.append(u); B.append(r); o+=len(P)
    P=np.concatenate(Ps); G.add(name,[dict(mat=mat,P=P,F=np.concatenate(Fs),N=np.concatenate(Ns),UV=[np.concatenate(A),np.concatenate(B)],C=np.ones((len(P),4)))]); say(name,len(P)//4)
put('SM_MG_Rain_Drops',[quads(4200,(10,10,7),.004,.06,0),quads(7000,(26,26,14),.004,.06,1)],'Rain_Drops'); put('SM_MG_Rain_Splash',[quads(1500,(14,14,.02),.03,.02,0)],'Rain_Splash'); G.save(OUT+'glb/rain.glb')
SR=44100
def save(n,x): x=x/np.abs(x).max()*.92; f=wave.open(OUT+'sounds/'+n+'.wav','wb'); f.setnchannels(x.shape[1]); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x*32767).astype('<i2').tobytes()); f.close(); say(n,round(len(x)/SR,1),'s')
from scipy.signal import butter,sosfilt
def lp(x,f): return sosfilt(butter(2,f/(SR/2),output='sos'),x,axis=0)
for k,(dur,near) in enumerate(((8.,1.),(10.,.35),(12.,.1))):      # near crack, middle, far rumble
    n=int(dur*SR); t=np.arange(n)/SR; x=np.zeros((n,2))
    for _ in range(int(9+7*near)):
        a=rg.random()**1.6*dur*.55; d=.25+rg.random()*1.7; e=np.where(t>a,np.exp(-(t-a)/d)*np.minimum((t-a)/(.004+.03*(1-near)+.05*rg.random()),1),0); z=lp(np.cumsum(rg.standard_normal((n,2)),0)*.0+rg.standard_normal((n,2)),60+rg.random()*(130+260*near)); pan=rg.random()*.6+.2; x+=z*e[:,None]*np.array([pan,1-pan])*(.4+rg.random())*1.5
    if near>.3: e=np.where(t>.03,np.exp(-(t-.03)/.16),0); x+=lp(rg.standard_normal((n,2)),3800*near+500)*e[:,None]*.16*near*(.5+.5*np.sign(np.sin(t*190+6*np.sin(t*37))))[:,None]
    x*=np.minimum((dur-t)/2.5,1)[:,None]; save(f'Thunder_{k+1}',x)
