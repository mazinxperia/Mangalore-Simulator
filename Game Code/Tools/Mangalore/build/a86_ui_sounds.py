"""Sounds of the menus, all made by maths: a soft tick, a soft click, a calm pad for the main menu (48 s, loops without a seam). python a86_ui_sounds.py <pylib> -> SourceFiles/Mangalore/ui/*.wav"""
import sys; sys.path[:0]=[sys.argv[1],__file__.replace('\\','/').rsplit('/',1)[0]]
from mlib import *; import wave
O=OUT+'ui/'
def save(n,a,sr):
    a=np.atleast_2d(a.T).T; d=(np.clip(a,-1,1)*32767).astype('<i2')
    with wave.open(O+n,'wb') as f: f.setnchannels(d.shape[1]); f.setsampwidth(2); f.setframerate(sr); f.writeframes(d.tobytes())
    say(n,'%.2f s'%(len(d)/sr),'peak %.2f'%abs(a).max())
S=48000; t=np.arange(int(S*.07))/S; e=np.minimum(t/.0008,1)*np.exp(-t/.0085); save('Menu_Tick.wav',.30*e*(np.sin(2*np.pi*1850*t)+.35*np.sin(2*np.pi*2790*t)),S)
t=np.arange(int(S*.24))/S; e=np.minimum(t/.0015,1); save('Menu_Click.wav',.34*e*(np.exp(-t/.030)*np.sin(2*np.pi*587*t)+.55*np.exp(-t/.045)*np.sin(2*np.pi*880*t)+.16*np.exp(-t/.012)*np.sin(2*np.pi*2350*t)),S)
# the pad: four chords of 12 s that melt into each other, a few high single notes, a long soft room. Everything is laid round a circle, so the end is the beginning
S=32000; L=48; N=S*L; T=np.arange(N)/S; rg=np.random.default_rng(12); out=np.zeros((N,2)); mid=lambda m:440*2**((m-69)/12)
def bell(c,w): d=(T-c+L/2)%L-L/2; return np.where(abs(d)<w,np.cos(np.pi*d/2/w)**2,0)
CH=[(38,50,57,61,64,66),(35,47,54,57,62,66),(43,50,55,59,62,66),(45,52,57,59,64,69)]
for i,c in enumerate(CH):
    g=bell(i*12+6,10.5)
    for m in c:
        for k in range(3):
            f=round(mid(m)*(1+(k-1)*.0016)*L)/L; ph=rg.uniform(0,2*np.pi,3); tr=1+.22*np.sin(2*np.pi*round(rg.uniform(.05,.13)*L)/L*T+ph[2]); v=sum(a*np.sin(2*np.pi*f*q*T+ph[0]*q) for q,a in((1,1.),(2,.22),(3,.07)))*tr*g*(.8 if m<48 else .42)*(1.15-.012*(m-50)); p=.5+.32*rg.uniform(-1,1); out[:,0]+=v*(1-p); out[:,1]+=v*p
for j in range(15):
    s=(j*3.2+rg.uniform(-.9,.9))%L; m=int(rg.choice([74,76,78,81,83,86])); d=(T-s)%L; e=np.minimum(d/.012,1)*np.exp(-d/1.5); f=mid(m); v=e*(np.sin(2*np.pi*f*d)+.18*np.sin(2*np.pi*2*f*d))*.34*rg.uniform(.5,1); p=rg.uniform(.2,.8); out[:,0]+=v*(1-p); out[:,1]+=v*p
r=np.arange(S*7)/S; F=np.fft.rfftfreq(N,1/S); wet=np.zeros_like(out)
for c in(0,1): h=rg.standard_normal(len(r))*np.exp(-r/1.35)*np.minimum(r/.04,1); h/=np.sqrt((h**2).sum()); H=np.fft.rfft(h,N)*(1/(1+(F/2600)**2)); wet[:,c]=np.fft.irfft(np.fft.rfft(out[:,c])*H,N)
m=out/out.std()*.52+wet/wet.std()*.62; m=np.stack([np.fft.irfft(np.fft.rfft(m[:,c])*(1/(1+(F/5200)**4))*np.clip(F/45,0,1)**2,N) for c in(0,1)],1); m*=.085/m.std(); save('Menu_Music.wav',np.tanh(m*1.1)/1.1,S); say('seam',float(abs(m[0]-m[-1]).max()),'peak',float(abs(m).max()))
