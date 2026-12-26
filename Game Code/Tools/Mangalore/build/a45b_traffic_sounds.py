"""Engine loops and a horn for the moving traffic -> sounds/Drive_Car, Drive_Bike, Horn (mono). args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
import numpy as np,wave; from mlib import OUT,say
SR=48000; R=np.random.default_rng(8); TAU=2*np.pi
def noise(n,lo,hi,p=.5): f=np.maximum(np.fft.rfftfreq(n,1/SR),20); g=1/np.sqrt(1+(lo/f)**4)/np.sqrt(1+(f/hi)**4)*f**-p; s=g*np.exp(1j*R.uniform(0,TAU,len(f))); s[0]=0; x=np.fft.irfft(s,n); return x/x.std()
def slow(n,k): f=np.zeros(n//2+1,complex); f[1:k+1]=np.exp(1j*R.uniform(0,TAU,k)); x=np.fft.irfft(f,n); return x/abs(x).max()
def engine(base,sec,rough,road,top):
    n=int(sec*SR); t=np.arange(n)/SR; base=round(base*sec)/sec; j=slow(n,int(sec*5))*rough; x=np.zeros(n)
    for h in range(1,40):
        f=base*h
        if f>top: break
        x+=np.sin(TAU*f*t+j*h+R.uniform(0,TAU))/h**.85*(1.25 if h%2==0 else .8)*np.exp(-f/top*1.6)*(1+.25*slow(n,int(sec*7)))
    x/=x.std(); y=x+noise(n,90,1400)*road+noise(n,1200,5200,.2)*road*.22*(1+.5*np.sin(TAU*base*t)); return y/abs(y).max()*.7
def save(k,x): w=wave.open(OUT+'sounds/'+k+'.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
save('Drive_Car',engine(34,6,.35,.95,900)); save('Drive_Bike',engine(27,6,.6,.35,2600)); n=int(.42*SR); t=np.arange(n)/SR; x=sum(np.sign(np.sin(TAU*f*t))*.3+np.sin(TAU*f*t)+.5*np.sin(TAU*2*f*t)+.35*np.sin(TAU*3*f*t) for f in(415,522)); x*=np.minimum(1,t/.012)*np.minimum(1,(t[-1]-t)/.05); f=np.fft.rfft(x); f/=np.sqrt(1+(np.fft.rfftfreq(n,1/SR)/3400)**4); x=np.fft.irfft(f,n); save('Horn',x/abs(x).max()*.6); say('sounds ALLDONE')
