"""Rain picture (thin falling streaks, repeats without seams) and rain sound (12 s, loops). args: <pylib>"""
import sys,os,wave; sys.path.insert(0,sys.argv[1]); import numpy as np; from PIL import Image
P=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..')+'/SourceFiles/Mangalore/'; rg=np.random.default_rng(7); N=1024; a=np.zeros((N,N))
for n,l,w,s in((260,(60,150),.9,1.),(620,(30,90),.55,.55),(1500,(14,45),.4,.30)):
    for _ in range(n):
        x,y,L,b=rg.uniform(0,N),rg.uniform(0,N),rg.uniform(*l),s*rg.uniform(.35,1.); t=np.arange(int(L)); f=np.sin(np.pi*(t+.5)/len(t))**.7*b
        for dx in(-1,0,1): xi=int(x)+dx; a[(int(y)+t)%N,xi%N]+=f*np.exp(-((xi+.5-x)/w)**2)
Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(P+'T_MG_RainFall.png')
R=44100; n=R*12; f=np.fft.rfftfreq(n,1/R); out=[]
for ch in(0,1):
    q=np.fft.irfft(np.fft.rfft(rg.normal(size=n))*(np.where(f>0,1/np.maximum(f,60)**.42,0)*np.exp(-(f/11000)**2)*(f/(f+180))),n); q/=q.std(); d=np.zeros(n)
    for _ in range(2600): i=rg.integers(0,n); k=rg.integers(90,420); e=np.exp(-np.arange(k)/(k/6))*np.sin(2*np.pi*rg.uniform(1800,6200)*np.arange(k)/R)*rg.uniform(.15,1.); d[(i+np.arange(k))%n]+=e
    out.append(q*.16+d*.13)
s=np.stack(out,1); s/=np.abs(s).max()/.82; w=wave.open(P+'sounds/Rain_Loop.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((s*32767).astype('<i2').tobytes()); w.close(); print('rain ready')
