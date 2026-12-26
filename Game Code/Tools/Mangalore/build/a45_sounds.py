"""Air of the city, all made by maths: long stereo loops and foot steps -> sounds/*.wav (48 kHz, 16 bit, peak -3 dB).
args: <python libs> [names]. Loops are seamless because every filter, echo and event goes round the end."""
import sys,os,wave,json,zlib
sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import OUT,say
import numpy as np
D=OUT+'sounds'; os.makedirs(D,exist_ok=True); SR=48000; TAU=2*np.pi; PEAK=10**(-3/20); R=np.random.default_rng(1)
U=lambda a,b:float(R.uniform(a,b))
def T(d): return np.arange(int(d*SR))/SR
def gain(n,lo,hi,o=2): f=np.maximum(np.fft.rfftfreq(n,1/SR),1e-3); return 1/np.sqrt(1+(lo/f)**(2*o))/np.sqrt(1+(f/hi)**(2*o))
def filt(x,lo,hi,o=2):
    m=len(x); return np.fft.irfft(np.fft.rfft(x)*gain(m,lo,hi,o),m)
def sfilt(x,lo,hi,o=2):                                   # one-shot: padded, so the tail does not come round to its own start
    m=len(x); L=1<<int(np.ceil(np.log2(m+4096))); return np.fft.irfft(np.fft.rfft(x,L)*gain(L,lo,hi,o),L)[:m]
def noise(n,lo,hi,pink=0.,o=2):
    f=np.maximum(np.fft.rfftfreq(n,1/SR),20.); s=gain(n,lo,hi,o)*f**(-pink)*np.exp(1j*R.uniform(0,TAU,len(f))); s[0]=0; x=np.fft.irfft(s,n); return x/x.std()
def slow(n,per,lo=0.,hi=1.):
    """smooth random curve that goes round; per = seconds between turns"""
    k=max(3,int(n/SR/per)); f=np.zeros(n//2+1,complex); f[1:k+1]=np.exp(1j*R.uniform(0,TAU,k))*R.uniform(.4,1,k); x=np.fft.irfft(f,n); x=(x-x.min())/(x.max()-x.min()); return lo+(hi-lo)*x
def fade(x,a=.004,r=.02):
    m=len(x); i=min(int(a*SR),m//2); j=min(int(r*SR),m//2); x=x.copy()
    if i: x[:i]*=np.linspace(0,1,i)
    if j: x[-j:]*=np.linspace(1,0,j)
    return x
class Mix:
    def __init__(s,sec): s.n=int(sec*SR); s.sec=sec; s.d=np.zeros((s.n,2)); s.w=np.zeros((s.n,2))     # dry, echo send
    def put(s,x,at,g=1.,pan=.5,wet=0.):
        i=(np.arange(len(x))+int(at*SR))%s.n
        for c,k in((0,np.cos(pan*np.pi/2)),(1,np.sin(pan*np.pi/2))): np.add.at(s.d[:,c],i,x*g*k); np.add.at(s.w[:,c],i,x*g*k*wet)
    def far(s,x,at,dist,pan,g=1.,wet=None):
        """a thing 'dist' metres off: duller, quieter, more echo"""
        y=sfilt(np.r_[x,np.zeros(2400)],60+dist*.6,14000/(1+dist/45.),1); s.put(y,at,g*12/(12+dist),pan,min(2.5,dist/70.) if wet is None else wet)
    def bed(s,lo,hi,pink,level,mod=None,wide=True):
        a=noise(s.n,lo,hi,pink); b=noise(s.n,lo,hi,pink) if wide else a
        m=1 if mod is None else mod; s.d[:,0]+=a*m*level; s.d[:,1]+=b*m*level
    def room(s,sec,level,lo=150,hi=4500,pre=.03):
        m=int(sec*1.6*SR); t=T(sec*1.6)[:m]
        for c in(0,1):
            ir=np.zeros(s.n); p=int(pre*SR); e=R.standard_normal(m)*np.exp(-6.9*t/sec)*np.minimum(1,t/.02); ir[p:p+m]=e
            for _ in range(9): ir[p//2+int(U(.004,.12)*SR)]+=U(-4,4)
            ir=filt(ir,lo,hi,1); ir/=np.sqrt((ir**2).sum()); s.d[:,c]+=level*np.fft.irfft(np.fft.rfft(s.w[:,c])*np.fft.rfft(ir),s.n)
def stats(name,x,loop):
    mono=x.mean(1) if x.ndim>1 else x; pk=20*np.log10(np.abs(x).max()); rms=20*np.log10(np.sqrt((x**2).mean())+1e-12)
    S=np.abs(np.fft.rfft(mono))**2; f=np.fft.rfftfreq(len(mono),1/SR); tot=S.sum(); bands=[round(float(100*S[(f>=a)&(f<b)].sum()/tot)) for a,b in((0,150),(150,600),(600,2000),(2000,6000),(6000,24000))]
    q=dict(sec=round(len(x)/SR,2),peak_db=round(float(pk),2),rms_db=round(float(rms),1),centroid_hz=int((S*f).sum()/tot),bands_pct=bands)
    if loop:
        d=np.abs(np.diff(x,axis=0)); q['seam_step_over_p999']=round(float(np.abs(x[0]-x[-1]).max()/(np.percentile(d,99.9)+1e-9)),2)
        w=SR//2; r=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-12); q['end_vs_start_db']=round(float(r(x[-w:])-r(x[:w])),1)
        e=np.sqrt((mono[:len(mono)//4800*4800].reshape(-1,4800)**2).mean(1)); e=e-e.mean(); A=np.fft.irfft(np.abs(np.fft.rfft(e))**2,len(e)); A/=A[0]; q['max_repeat_corr']=round(float(A[30:len(e)//2].max()),2)
    return q
def write(name,x):
    d=(np.clip(x,-1,1)*32767).round().astype('<i2'); w=wave.open(f'{D}/{name}.wav','wb'); w.setnchannels(1 if d.ndim==1 else 2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes()); w.close()
def finish(name,M,rms_db):
    x=M.d-M.d.mean(0)
    x=np.stack([filt(x[:,c],28,18500,3) for c in(0,1)],1); x*=10**(rms_db/20)/np.sqrt((x**2).mean())
    k=.35; a=np.abs(x); x=np.where(a>k,np.sign(x)*(k+(PEAK-k)*np.tanh((a-k)/(PEAK-k))),x); x*=PEAK/np.abs(x).max()
    write(name,x); q=stats(name,x,True); say(name,q); return q
# ================================================================ things that make noise
def harm(f,amp,hmax=9000.):
    """f: pitch curve; amp(h,freqs)->strength of harmonic h"""
    ph=np.cumsum(f)/SR*TAU; fm=float(np.mean(f)); x=np.zeros(len(f))
    for h in range(1,max(2,int(hmax/fm))): x+=amp(h,h*fm)*np.sin(h*ph+h*h*.7)
    return x
res=lambda f,pk:sum(g/(1+((f-c)/w)**2) for c,w,g in pk)
def caw(pitch=None):
    d=U(.2,.38); t=T(d); a=t/d; f0=(pitch or U(440,560))*(1.06-.18*a+.05*np.sin(a*3.1))*(1+.012*noise(len(t),20,90))
    x=harm(f0,lambda h,f:res(f,((1150,220,1.),(1800,300,.8),(3000,500,.3))),6000)
    x*=1+.55*np.sin(TAU*U(55,95)*t+noise(len(t),10,60))*.9; x+=sfilt(noise(len(t),800,3500),800,3500)*.35*np.abs(x).mean()
    return x/np.abs(x).max()*np.clip(np.sin(np.pi*np.clip(a,0,1)),0,1)**.45
def crows(M,n,dist=(15,120)):
    for _ in range(n):
        at=U(0,M.sec); d=U(*dist); pan=U(.05,.95); p=U(430,580)
        for q in range(int(R.integers(1,5))): M.far(caw(p*U(.97,1.03)),at,d,pan,.5); at+=U(.34,.62)
def myna(M,n):
    for _ in range(n):
        at=U(0,M.sec); d=U(8,60); pan=U(.05,.95); motif=None
        for q in range(int(R.integers(4,12))):
            if motif is None or R.random()<.45: motif=(U(.04,.14),U(1400,3600),U(-1200,1400),U(0,500),U(.5,2.5),R.random()<.25)
            du,f0,sl,vb,vn,rough=motif; t=T(du*U(.85,1.15)); a=t/t[-1]; f=f0+sl*a+vb*np.sin(a*TAU*vn); x=harm(f,lambda h,f:(1,.35,.2,.08)[h-1] if h<5 else 0,12000)
            if rough: x*=1+.8*np.sin(TAU*140*t)
            M.far(fade(x,.008,.02),at,d,pan,.22*U(.5,1)); at+=len(t)/SR+U(.02,.13)
def chirps(M,n):
    for _ in range(n):
        at=U(0,M.sec); d=U(10,70); pan=U(0,1); f0=U(3200,6000)
        for q in range(int(R.integers(1,7))):
            t=T(U(.02,.07)); a=t/t[-1]; M.far(fade(np.sin(TAU*np.cumsum(f0+U(-1500,1500)*a)/SR),.004,.012),at,d,pan,.16); at+=U(.07,.2)
def engine(dur,rate,kind):
    """rate: firing strokes per second (curve)"""
    n=len(rate); ph=np.cumsum(rate*(1+.025*noise(n,3,30)))/SR; k=np.floor(ph).astype(int); frac=ph-k; amp=R.uniform(.65,1.25,k.max()+2)[k]
    pulse=np.exp(-frac/(rate*.0035+1e-9))*amp
    x=pulse*(noise(n,70,4200 if kind=='scooter' else 2600,.45)*.55+1)
    for f,w,g in{'auto':((110,40,1.6),(320,90,1.2),(900,250,.6)),'scooter':((190,60,1.2),(620,180,1.),(1700,400,.6)),'car':((75,30,1.6),(190,60,.8),(480,150,.3)),'truck':((60,25,2.),(140,45,1.2),(420,140,.5))}[kind]:
        x=x+g*sfilt(x,max(30,f-w),f+w,2)
    return x/x.std()
def passby(M,kind,at,dist=None):
    """a vehicle goes by: nearer then farther, pitch falls, moves from one side to the other"""
    dur=U(8,15); t=T(dur); n=len(t); dist=dist or U(14,90); v=U(5,11); x0=t-dur/2; dx=v*x0; r=np.hypot(dx,dist); dop=1-(v*dx/r)/343.
    base=dict(auto=U(24,38),scooter=U(52,85),car=U(48,70),truck=U(28,42))[kind]; gear=1+.14*np.interp(t,np.linspace(0,dur,7),R.uniform(-1,1,7))
    x=engine(dur,base*gear*dop,kind)*.5
    x+=noise(n,200,2600 if kind!='car' else 3800,.35)*(.55 if kind=='car' else .2)
    near=sfilt(x,50,4200/(1+dist/70),1); far=sfilt(x,50,500,2); w=np.clip(dist/r,0,1)**2; y=(near*w+far*(1-w))*(dist/r)**1.5*np.sin(np.pi*t/dur)**.8*12/(12+dist)
    side=R.choice([-1,1]); pan=.5+.45*side*dx/r; i=(np.arange(n)+int(at*SR))%M.n
    for c,g in((0,np.cos(pan*np.pi/2)),(1,np.sin(pan*np.pi/2))): np.add.at(M.d[:,c],i,y*g*.13); np.add.at(M.w[:,c],i,y*g*.13*min(1.2,dist/90))
def traffic(M,kinds,count):
    step=M.sec/count
    for i in range(count): passby(M,str(R.choice(kinds[0],p=kinds[1])),i*step+U(-.45,.45)*step)
def hum(M,level,hi=260):
    """the far road: many engines you cannot tell apart"""
    for c in(0,1): M.d[:,c]+=(noise(M.n,35,hi,.6)*slow(M.n,7,.6,1.)+.35*noise(M.n,200,900,.6)*slow(M.n,4,.2,1.))*level
    for _ in range(int(M.sec/3.5)):
        d=U(5,11); t=T(d); rate=np.linspace(U(25,75),U(25,75),len(t)); M.put(sfilt(engine(d,rate,str(R.choice(['auto','scooter','car'])))*np.hanning(len(t))**1.4,40,U(280,700)),U(0,M.sec),level*U(.3,.9),U(0,1),.6)
def horn(M,n,dist=(60,300)):
    for _ in range(n):
        at=U(0,M.sec); d=U(*dist); pan=U(0,1); f=U(330,620); ratio=U(1.18,1.3)
        for q in range(int(R.integers(1,4))):
            du=U(.09,.55) if R.random()<.85 else U(.7,1.1); t=T(du); x=harm(np.full(len(t),f),lambda h,fr:res(fr,((900,400,.6),(2200,700,1.)))+.3/h)+.8*harm(np.full(len(t),f*ratio),lambda h,fr:res(fr,((900,400,.6),(2200,700,1.)))+.3/h)
            M.far(fade(x/np.abs(x).max(),.012,.03),at,d,pan,.45); at+=du+U(.06,.25)
def bell(M,at,f,g,pan,dist):
    t=T(6.); x=sum(a*np.sin(TAU*f*m*(1+U(-.002,.002))*t+U(0,6))*np.exp(-t/dc) for m,a,dc in((.5,.25,3.5),(1,1,2.6),(1.183,.5,1.9),(1.506,.4,1.5),(2,.6,1.2),(2.74,.3,.7),(3.76,.22,.45),(5.4,.12,.25)))
    x+=sfilt(noise(len(t),1500,7000),1500,7000)*np.exp(-t/.006)*.3; M.far(fade(x,.001,.6),at,dist,pan,g)
def babble(M,voices,g,dist=(3,30),talk=.7,wet=.3):
    """people talking with no words: a buzzing voice through changing mouth shapes"""
    V=[(730,1090,2440),(270,2290,3010),(300,870,2240),(530,1840,2480),(570,840,2410),(440,1020,2240),(660,1720,2410),(390,1990,2550)]
    for v in range(voices):
        fem=R.random()<.4; f0=U(180,250) if fem else U(95,160); d=U(*dist); pan=U(.03,.97); at=U(0,M.sec); end=at+M.sec; loud=U(.5,1.)
        while at<end-.3:
            plen=U(.8,3.5); stop=min(at+plen,end); buf=np.zeros(int((plen+.5)*SR)); p=0.; pit=f0*U(.9,1.2); start=at
            while at<stop:
                du=U(.09,.24); t=T(du); m=len(t); a=t/du; F=np.array(V[R.integers(len(V))],float)*(1.15 if fem else 1.)*R.uniform(.92,1.08,3)
                pit=np.clip(pit*U(.88,1.13),f0*.75,f0*1.5); fr=pit*(1+U(-.14,.14)*a)*(1+.01*np.sin(TAU*5*t))
                x=harm(fr,lambda h,f:res(f,((F[0],90,1.),(F[1],120,.55),(F[2],180,.25)))/h**.25,3800); x*=np.sin(np.pi*a)**.6/(np.abs(x).max()+1e-9)*U(.4,1.)
                if R.random()<.35: k=int(U(.02,.06)*SR); c=U(2200,5000); x[:k]+=sfilt(noise(k,c,c*1.7),c,c*1.7)*np.hanning(k)*.12
                i=int((at-start)*SR); e=min(len(buf),i+m); buf[i:e]+=x[:e-i]; at+=du*U(.75,1.05)+(U(.05,.18) if R.random()<.15 else 0)
            M.far(buf,start,d,pan,g*loud,wet); at+=U(.15,1.2)+(U(1,7) if R.random()>talk else 0)
def clink(f,dec,n=5):
    t=T(dec*5); x=sum(U(.3,1)*np.sin(TAU*f*m*t+U(0,6))*np.exp(-t/(dec/m**.5)) for m in([1,1.53,2.31,3.11,4.2,5.4][:n]) if f*m<17000); return fade(x/np.abs(x).max(),.0008,.02)
def clinks(M,n,f=(1100,3200),dec=(.04,.16),g=.25,dist=(3,25),group=(1,4)):
    for _ in range(n):
        at=U(0,M.sec); d=U(*dist); pan=U(0,1); ff=U(*f); dc=U(*dec)
        for q in range(int(R.integers(*group))): M.far(clink(ff*U(.92,1.08),dc),at,d,pan,g*U(.3,1)); at+=U(.03,.22)
def coins(M,n,g=.14):
    for _ in range(n):
        at=U(0,M.sec); d=U(2,10); pan=U(.1,.9)
        for q in range(int(R.integers(3,12))): M.far(clink(U(4200,7200),U(.02,.07),3),at,d,pan,g*U(.3,1)); at+=U(.015,.09)
def knock(f,dec,bright):
    t=T(dec*7); x=np.sin(TAU*f*t)*np.exp(-t/dec)+.6*np.sin(TAU*f*2.76*t)*np.exp(-t/dec*2.2)+.4*sfilt(noise(len(t),400,bright),400,bright)*np.exp(-t/(dec*.35)); return fade(x/np.abs(x).max(),.001,.02)
def hammer(M,n):
    for _ in range(n):
        at=U(0,M.sec); d=U(50,160); pan=U(0,1); f=U(380,1100); per=U(.38,.75)
        for q in range(int(R.integers(4,14))): M.far(knock(f*U(.96,1.04),U(.03,.08),6000),at,d,pan,.55*U(.6,1),.8); at+=per*U(.88,1.14)
def kite_call(M,at,pan,d):
    t=T(U(1.3,2.0)); a=t/t[-1]; f=U(2700,3200)*(1.02+.1*np.sin(np.pi*np.clip(a*2.2,0,1))-.3*a)+np.where(a>.3,110*np.sin(TAU*U(11,16)*t),0)
    x=harm(f,lambda h,fr:(1,.25,.1)[h-1] if h<4 else 0,11000)+.12*noise(len(t),2500,4500)*1.
    M.far(fade(x,.06,.35)*(1-.5*a),at,d,pan,.3,.6)
def cooker(M,at,pan,d):
    du=U(1.6,2.8); t=T(du); a=t/du; f=U(2100,2700)*(.9+.1*np.clip(a*5,0,1))*(1+.004*noise(len(t),2,30))
    x=harm(f,lambda h,fr:(1,.35,.15)[h-1] if h<4 else 0,11000)*.6+noise(len(t),1800,8000)*.45
    M.far(fade(x*(1+.25*noise(len(t),5,40)),.15,.5),at,d,pan,.28,.6)
def cricket(M,f,pan,g,dist):
    cyc=int(round(M.sec*U(.9,2.6))); per=M.sec/cyc; p=int(R.integers(3,9)); gap=U(.018,.042); u=T(gap*.65); w=np.hanning(len(u))*np.sin(TAU*f*u)
    ch=np.zeros(int(p*gap*SR)+len(u))
    for q in range(p): i=int(q*gap*SR); ch[i:i+len(u)]+=w*(.55+.45*np.sin(np.pi*(q+.5)/p))
    on=slow(M.n,U(5,14))
    for q in range(cyc):
        at=q*per+U(-.03,.03)
        if on[int(at*SR)%M.n]>.3: M.put(ch,at,g*U(.7,1)*12/(12+dist),pan,.15)
def frog_call(kind):
    if kind==0:                                             # croak: a rattle of pulses
        du=U(.12,.45); t=T(du); pr=U(28,75); f=U(480,1300); fr=(t*pr)%1; x=np.sin(TAU*f*(fr/pr))*np.exp(-fr/pr/.006)+.5*np.sin(TAU*f*2.1*(fr/pr))*np.exp(-fr/pr/.004)
    else:                                                   # peep
        du=U(.06,.14); t=T(du); f=U(900,2100)*(1+.25*t/du); x=harm(f,lambda h,fr:(1,.3)[h-1] if h<3 else 0,9000)
    return fade(x,.01,.03)
def frogs(M,n):
    for _ in range(n):
        at=U(0,M.sec); d=U(8,70); pan=U(0,1); c=frog_call(int(R.random()<.4)); per=len(c)/SR+U(.12,.7)
        for q in range(int(R.integers(2,11))): M.far(c*U(.6,1),at,d,pan,.3); at+=per*U(.85,1.2)
def bark(f0):
    du=U(.11,.24); t=T(du); a=t/du; f=f0*(.8+.5*np.sin(np.pi*np.clip(a*1.25,0,1)))
    x=harm(f,lambda h,fr:res(fr,((750,200,1.),(1500,350,.6),(2700,600,.25))),5000); x+=noise(len(t),400,2500)*.35*np.abs(x).mean()*(1+a)
    return x/np.abs(x).max()*np.sin(np.pi*np.clip(a,0,1))**.55*np.minimum(1,t/.008)
def dogs(M,n):
    for _ in range(n):
        at=U(0,M.sec); d=U(70,280); pan=U(0,1); f=U(260,620)
        for q in range(int(R.integers(2,9))):
            M.far(bark(f*U(.93,1.08)),at,d,pan,1.0,1.4); at+=U(.2,.55)+(U(.5,1.2) if R.random()<.2 else 0)
        if R.random()<.2:
            t=T(U(1.4,2.4)); a=t/t[-1]; x=harm(f*(1+.45*np.sin(np.pi*a**.6))*(1+.01*np.sin(TAU*6*t)),lambda h,fr:res(fr,((800,250,1.),(1600,400,.3))),4000); M.far(fade(x/np.abs(x).max(),.2,.6),at+.4,d,pan,.55,1.5)
def train(M,at,pan):
    for du,off in((2.6,0.),(1.0,3.3),(3.2,4.8)):
        t=T(du); f=311*(1-.008*t/du)*(1+.002*noise(len(t),1,8)); x=sum(g*harm(f*k,lambda h,fr:1/h**1.1,3500) for k,g in((1,1.),(1.189,.8),(1.498,.5))); M.far(fade(x/np.abs(x).max(),.25,.7),at+off,420,pan,3.2,2.2)
def drop(kind):
    if kind=='water': t=T(U(.04,.11)); f=U(450,2100); x=np.sin(TAU*(f*t+f*U(1.5,6)*t*t))*np.exp(-t/U(.008,.025)); x+=.25*sfilt(noise(len(t),3000,9000),3000,9000)*np.exp(-t/.002)
    elif kind=='leaf': t=T(.06); c=U(900,3500); x=sfilt(noise(len(t),c*.6,c*1.6),c*.6,c*1.6)*np.exp(-t/U(.004,.012))
    elif kind=='tin': t=T(.25); f=U(700,1900); x=(np.sin(TAU*f*t)+.6*np.sin(TAU*f*2.32*t))*np.exp(-t/U(.02,.06))
    else: t=T(.05); x=sfilt(noise(len(t),1500,9000),1500,9000)*np.exp(-t/U(.002,.006))+.6*np.sin(TAU*U(180,420)*t)*np.exp(-t/.008)
    return fade(x/np.abs(x).max(),.0006,.01)
def stepz(M,n):                                             # other people's feet far off
    for _ in range(n):
        at=U(0,M.sec); d=U(5,35); pan=U(0,1); per=U(.45,.62)
        for q in range(int(R.integers(5,16))): M.far(knock(U(110,240),U(.012,.022),U(2500,6000)),at,d,pan+.02*q*(1 if pan<.5 else -1),.3); at+=per*U(.95,1.05)
# ================================================================ the loops
def City_Evening():
    M=Mix(57); hum(M,.028,240); traffic(M,(['auto','scooter','car','truck'],[.42,.34,.19,.05]),9); crows(M,11); myna(M,10); chirps(M,26); horn(M,6,(90,320))
    g=U(8,14)
    for k in range(7): bell(M,g+k*1.35+U(-.08,.08),742,.9,.78,240)
    bell(M,g+31,742,.5,.78,260); babble(M,4,.35,(30,80),.4,.8); stepz(M,3); M.bed(900,6000,.6,.0022,slow(M.n,6,.3,1))
    for k in range(5): cricket(M,U(4000,5600),U(0,1),.012*U(.5,1),20)
    M.room(1.6,.55); return finish('City_Evening',M,-23)
def City_Afternoon():
    M=Mix(59); hum(M,.036,300); traffic(M,(['auto','scooter','car','truck'],[.36,.34,.2,.1]),17); crows(M,13); myna(M,3); chirps(M,8); horn(M,13,(50,300))
    kite_call(M,U(7,12),.3,70); kite_call(M,U(14,16),.36,90); kite_call(M,U(38,45),.7,120)
    cooker(M,U(18,22),.82,75); cooker(M,U(47,52),.2,110); hammer(M,5); babble(M,6,.35,(25,80),.45,.7); M.bed(1500,8000,.4,.0028,slow(M.n,3,.4,1))
    M.room(1.0,.4); return finish('City_Afternoon',M,-22)
def City_Night():
    M=Mix(60); hum(M,.010,170); traffic(M,(['scooter','car','auto','truck'],[.4,.3,.2,.1]),4)
    for f in(3100,3550,4150,4300,4700,5200,5900,6600):
        for k in range(2): cricket(M,f*U(.97,1.03),U(0,1),.045*U(.35,1),U(2,30))
    for f,amp,pan in((2850,.0022,.2),(4480,.0016,.75)): M.d+=(np.sin(TAU*round(f*M.sec)/M.sec*T(M.sec))*(.55+.45*np.sin(TAU*round(43*M.sec)/M.sec*T(M.sec)))*slow(M.n,11,.1,1)*amp)[:,None]*[1-pan,pan]
    frogs(M,30); dogs(M,7); train(M,U(20,30),.22); t=T(M.sec)
    x=sum(a*np.sin(TAU*f*t+U(0,6)) for f,a in((100,1),(200,.55),(300,.35),(400,.12),(600,.07)))*slow(M.n,9,.8,1); M.d+=x[:,None]*[.0055,.0025]
    M.bed(1200,7000,.7,.0016,slow(M.n,5,.3,1)); M.room(2.2,.5,200,3500,.06); return finish('City_Night',M,-27)
def Market_Murmur():
    M=Mix(53); babble(M,22,1.0,(3,22),.75,.35); babble(M,12,.6,(25,60),.8,.9); M.bed(150,1800,.6,.006,slow(M.n,4,.6,1))
    clinks(M,34); clinks(M,14,(500,1100),(.02,.06),.3); coins(M,7); stepz(M,9); horn(M,4,(50,150)); crows(M,3,(15,50))
    for _ in range(12): M.far(knock(U(120,420),U(.02,.06),3000),U(0,M.sec),U(3,20),U(0,1),.4)
    for _ in range(14):                                     # sacks, bags, paper
        d=U(.2,.8); t=T(d); M.far(fade(noise(len(t),1500,7000)*np.clip(slow(len(t),.06,-.6,1),0,1),.05,.1),U(0,M.sec),U(3,14),U(0,1),.06)
    M.room(.9,.5,200,4000,.015); return finish('Market_Murmur',M,-21)
def Petrol_Pump():
    M=Mix(47); t=T(M.sec); hum(M,.011,220); traffic(M,(['auto','scooter','car','truck'],[.4,.3,.2,.1]),5)
    for k,pan in((0,.35),(1,.68),(2,.5)):                    # dispensers: motor, gear whine, flow, litre clicks
        at=k*M.sec/3+U(0,5)
        du=U(8,14); u=T(du); n=len(u); run=np.clip(u/.4,0,1)*np.clip((du-u)/.25,0,1)
        x=sum(a*np.sin(TAU*f*u) for f,a in((100,.5),(150,.25),(290,.3),(485,.12),(970,.05)))*.8+noise(n,800,3800,.3)*.32*(1+.15*noise(n,2,12))+noise(n,90,500,.5)*.25
        M.far(x*run,at,5,pan,.12,.1); q=.5
        while q<du-.3: M.far(knock(U(2300,2500),.004,8000),at+q,5,pan,.08); q+=U(.16,.19)
        for tt,g in((-.9,.35),(du+.1,.5),(du+1.4,.3)): M.far(knock(U(600,900),.02,6000),at+tt,5,pan,g); M.far(clink(U(1800,2600),.06),at+tt+.05,5,pan,g*.5)
        for q in range(2): M.far(fade(np.sin(TAU*2150*T(.09)),.004,.01),at-2+q*.16,7,pan,.12)
        v=T(U(4,7)); e=engine(len(v)/SR,np.full(len(v),U(19,23))*(1+.06*slow(len(v),1,-1,1)),str(R.choice(['auto','scooter','car'])))*np.clip(v/.3,0,1)*np.clip((v[-1]-v)/1.2,0,1); M.far(sfilt(e,40,1500),at-U(4,7),8,pan,.11,.2)
    babble(M,6,.55,(5,25),.45,.4); coins(M,3,.1); clinks(M,5,(900,2200),(.05,.2),.2); horn(M,4,(40,160)); crows(M,3)
    M.d+=(np.sin(TAU*100*t)+.4*np.sin(TAU*300*t))[:,None]*.0025; M.room(.8,.45); return finish('Petrol_Pump',M,-22)
def Drip_After_Rain():
    M=Mix(49)
    for _ in range(46):                                     # leaks that drip again and again from one place
        kind=str(R.choice(['water','water','leaf','tin','stone'],p=[.3,.2,.2,.06,.24])); d=U(1,18); pan=U(0,1); per=U(.45,3.2); base=drop(kind); at=U(0,per); g=U(.08,.55)*(.55 if kind=='tin' else 1); thin=slow(M.n,U(8,20))
        while at<M.sec:
            if thin[int(at*SR)]>.2: M.far(base*U(.7,1),at+U(-.02,.02),d,pan,g,.25+d/60)
            at+=per*U(.93,1.08)
    for _ in range(1100): M.far(drop(str(R.choice(['water','leaf','stone'],p=[.25,.45,.3]))),U(0,M.sec),U(3,40),U(0,1),U(.02,.22))
    for _ in range(2600):                                   # water running in a gutter
        t=T(U(.008,.03)); f=U(500,2600); M.put(fade(np.sin(TAU*(f*t+f*4*t*t))*np.exp(-t/.008),.001,.004),U(0,M.sec),.006*U(.2,1),.15+U(-.1,.1))
    M.bed(600,3500,.5,.0028,slow(M.n,3,.6,1)); frogs(M,6); chirps(M,9); crows(M,2,(60,140))
    for at,pan in((U(8,14),.8),(U(30,38),.25)): passby(M,'car',at,45); M.far(fade(noise(int(4*SR),900,6000,.3)*np.hanning(int(4*SR))**2,.1,.1),at+4,20,pan,.05)
    M.room(.9,.4,300,6000,.01); return finish('Drip_After_Rain',M,-27)
def Leaves_Wind():
    M=Mix(51); gust=slow(M.n,8,.06,1.); side=slow(M.n,13,.25,.75)
    for c in(0,1):
        g=np.clip(gust*(1+.3*slow(M.n,2.5,-1,1)),0.02,1.3); M.d[:,c]+=noise(M.n,1800,8500,.25)*g**1.7*(.35+.65*slow(M.n,.18))*.030+noise(M.n,500,2200,.5)*g**1.3*slow(M.n,.5,.5,1)*.014+noise(M.n,45,420,.7)*g*slow(M.n,1.4,.4,1)*.030
    kinds=[fade(sfilt(noise(int(U(.004,.02)*SR),c0,c0*2.2),c0,c0*2.2),.0008,.006) for c0 in np.exp(R.uniform(np.log(1400),np.log(6500),60))]
    pr=gust**2/(gust**2).sum()
    for i in R.choice(M.n,5200,p=pr): k=kinds[R.integers(60)]; M.put(k/np.abs(k).max(),i/SR,.05*U(.1,1)**2*(.3+gust[i]),float(np.clip(side[i]+U(-.45,.45),0,1)),.05)
    for _ in range(9):                                      # a palm frond or a dry branch knocks
        at=U(0,M.sec)
        for q in range(int(R.integers(2,6))): M.far(knock(U(240,700),U(.008,.02),4000),at,U(6,20),U(0,1),.14); at+=U(.05,.3)
    chirps(M,14); crows(M,2,(50,120)); myna(M,2); M.room(.7,.3); return finish('Leaves_Wind',M,-26)
def Station_Air():
    M=Mix(55); M.bed(60,500,.6,.010,slow(M.n,8,.7,1)); babble(M,16,.55,(12,55),.65,1.3); babble(M,4,.6,(4,12),.35,.7); stepz(M,18); clinks(M,10,(600,1800),(.05,.25),.25,(10,40))
    def chime(at,pan):
        for k,f in enumerate((587.3,740.,880.,740.) ):
            t=T(1.6); x=(np.sin(TAU*f*t)+.25*np.sin(TAU*2*f*t)+.1*np.sin(TAU*3.01*f*t))*np.exp(-t/.55); M.put(fade(x,.006,.3),at+k*.36,.10,pan,1.6)
    a=U(5,9); chime(a,.3); chime(a+29,.66)
    for at in(a+2.6,a+31.6):                                # a voice on the horn speaker, no words
        B=Mix(5); babble(B,1,3.0,(2,3),.95,0.); y=sfilt(B.d.sum(1),350,3000,3); y=np.tanh(y*3/(np.abs(y).max()+1e-9)); M.put(fade(y,.05,.6),at,.055,.45,1.8)
    for _ in range(4):                                      # trolley / suitcase wheels
        d=U(3,7); t=T(d); x=noise(len(t),70,900,.4)*.5; q=0.; per=U(.11,.22)
        while q<d-.1: k=knock(U(160,400),.008,4000); i=int(q*SR); e=min(len(x),i+len(k)); x[i:e]+=k[:e-i]*2; q+=per*U(.95,1.05)
        M.far(x*np.hanning(len(t)),U(0,M.sec),U(5,25),U(0,1),.12,.7)
    for at in(U(18,24),U(44,50)): t=T(3.5); M.far(fade(noise(len(t),2500,9000)*np.exp(-t/1.1),.05,.4),at,60,U(0,1),.5,1.5)
    crows(M,2,(40,90)); M.room(2.8,.85,120,3800,.05); return finish('Station_Air',M,-24)
def Fridge_Hum():
    M=Mix(43); t=T(M.sec)
    for c in(0,1):
        x=sum(a*(1+.08*np.sin(TAU*round(U(.2,2)*M.sec)/M.sec*t+U(0,6)))*np.sin(TAU*f*t+p) for f,a,p in((50,.35,0),(100,1.,1),(150,.28,2),(200,.42,.5),(300,.2,1.7),(400,.09,.2),(500,.05,2.5),(700,.02,1))); M.d[:,c]+=x*.03*slow(M.n,7,.88,1)*(1 if c==0 else .85)
    M.bed(80,900,.7,.0045,slow(M.n,5,.8,1)); M.bed(2000,9000,.3,.0006)
    for _ in range(14):                                     # gas gurgle
        at=U(0,M.sec); pan=U(.3,.7)
        for q in range(int(R.integers(5,30))): u=T(U(.015,.06)); f=U(250,900); M.put(fade(np.sin(TAU*(f*u+f*3*u*u))*np.exp(-u/.015),.003,.01),at,.008*U(.2,1),pan,.2); at+=U(.01,.11)
    for _ in range(11): M.put(knock(U(1500,3800),U(.003,.012),9000),U(0,M.sec),.012*U(.3,1),U(.25,.75),.6)
    M.room(.4,.3,100,5000,.005); return finish('Fridge_Hum',M,-29)
def Tube_Light_Buzz():
    M=Mix(41); t=T(M.sec); fl=slow(M.n,.9,.75,1)*slow(M.n,6,.8,1)
    for c in(0,1):
        x=sum((1./(k**.75))*res(100*k,((100,80,1.),(1200,500,.5),(3400,1200,.45),(120,4000,.12)))*np.sin(TAU*100*k*t+U(0,6)) for k in range(1,90)); x/=x.std(); M.d[:,c]+=x*fl*.014*(1 if c==0 else .9)
    M.bed(3000,11000,.2,.0016,(np.abs(np.sin(TAU*50*t))**6)*fl+.15); M.bed(100,600,.7,.0012)
    for _ in range(16):
        at=U(0,M.sec)
        for q in range(int(R.integers(1,6))): M.put(knock(U(2500,6000),U(.001,.004),11000),at,.028*U(.2,1),U(.35,.65),.3); at+=U(.02,.15)
    M.room(.35,.25,200,7000,.004); return finish('Tube_Light_Buzz',M,-28)
# ================================================================ feet (one-shots, mono so the game can place them)
def put1(x,k,at,g):
    i=int(at*SR); e=min(len(x),i+len(k)); x[i:e]+=k[:e-i]*g
def thud(f,dec): t=T(.2); return fade(np.sin(TAU*f*t*(1-.8*t))*np.exp(-t/dec),.0015,.03)
def burst(lo,hi,dec,d=.2): t=T(d); x=sfilt(noise(len(t),lo,hi),lo,hi)*np.exp(-t/dec); return fade(x/np.abs(x).max(),.001,.02)
def step(kind):
    n=int(.62*SR); x=np.zeros(n); toe=U(.085,.13)
    for at,g in((.012,1.),(toe,U(.4,.65))):
        if kind=='Tile':
            put1(x,thud(U(95,140),.018),at,g*.55); put1(x,thud(U(230,330),.008),at,g*.3); put1(x,knock(U(1100,2100),U(.004,.008),9000),at,g*.9); put1(x,burst(2500,10000,.005),at,g*.8)
        elif kind=='DryRoad':
            put1(x,thud(U(75,110),.024),at,g*.8); put1(x,thud(U(180,260),.011),at,g*.35); put1(x,burst(300,2600,.012),at,g*.5)
            for _ in range(int(R.integers(25,55))): put1(x,burst(U(1500,3500),U(5000,10000),U(.0006,.003),.02),at+abs(float(R.normal(0,.022))),g*U(.02,.22)**1)
        elif kind=='WetRoad':
            put1(x,thud(U(75,105),.022),at,g*.7); put1(x,burst(250,1800,.018),at,g*.45); put1(x,burst(1200,7500,U(.025,.05),.25),at+.004,g*.34)
            for _ in range(int(R.integers(18,40))):
                t=T(.02); f=U(900,4200); put1(x,fade(np.sin(TAU*(f*t+f*12*t*t))*np.exp(-t/U(.0015,.005)),.0005,.004),at+abs(float(R.normal(.02,.035))),g*U(.02,.16))
            put1(x,burst(2500,9000,.03,.15),at+U(.07,.1),g*.12)          # the sole peels off the water
        else:
            put1(x,thud(U(70,100),.022),at,g*.45)
            for _ in range(int(R.integers(90,160))):
                c=float(np.exp(U(np.log(700),np.log(6000)))); dt=abs(float(R.normal(0,.045))); put1(x,burst(c,c*1.9,U(.0008,.005),.03),at+dt,g*U(.03,.55)**1.5*np.exp(-dt/.09))
    d=U(.3,.42); u=T(d); c=U(1100,1900); cl=sfilt(noise(len(u),c*.5,c*3),c*.5,c*3)*np.sin(np.pi*u/d)**2*np.clip(slow(len(u),.04,.2,1),0,1); put1(x,cl/np.abs(cl).max(),U(.14,.2),U(.035,.07))       # trousers brush
    if kind=='Tile':
        m=int(.25*SR); t=np.arange(m)/SR; ir=R.standard_normal(m)*np.exp(-t/.05); ir=sfilt(ir,300,5000,1); ir/=np.sqrt((ir**2).sum()); x=x+.28*np.fft.irfft(np.fft.rfft(x,2*n)*np.fft.rfft(ir,2*n))[:n]
    x=sfilt(x,45,15000,2); t=np.arange(n)/SR; return x*np.clip((t[-1]-t)/.08,0,1)*np.minimum(1,t/.002)
def Steps():
    out={}
    for kind in('WetRoad','DryRoad','Gravel','Tile'):
        for i in range(1,7):
            x=step(kind); x*=PEAK/np.abs(x).max(); write(f'Step_{kind}_{i}',x); out[f'Step_{kind}_{i}']=stats('',x,False)
        q=[out[f'Step_{kind}_{i}'] for i in range(1,7)]; say(kind,'peak',[v['peak_db'] for v in q][:2],'rms',[v['rms_db'] for v in q],'centroid',[v['centroid_hz'] for v in q])
    return out
# ================================================================ the areas (24 Dec 2026)
def Sea_Surf():
    M=Mix(58); M.bed(45,900,.7,.020,slow(M.n,9,.6,1)); q=0.
    while q<M.sec-3:                                        # a wave runs in, breaks and hisses back
        d=U(5.5,8.5); t=T(d); p=U(.30,.42)*d; env=np.where(t<p,(t/p)**2.6,np.exp(-(t-p)/U(1.3,2.0))); pan=U(.2,.8); M.put(fade(noise(len(t),60,1800,.55)*env,.2,.8),q,.050,pan,.25); h=np.where(t<p*.9,0,np.exp(-(t-p*.9)/U(1.8,2.8)))*np.minimum(1,np.maximum(t-p*.9,0)/.5); M.put(fade(noise(len(t),1800,9500,.35)*h,.2,.8),q,.020,1-pan,.15); q+=U(4.2,6.8)
    M.room(1.2,.2,200,5000); return finish('Sea_Surf',M,-21)
def River_Lap():
    M=Mix(46); M.bed(120,2200,.6,.0035,slow(M.n,6,.5,1))
    for _ in range(170):                                    # small waves under a boat and at stones
        t=T(U(.12,.45)); f=U(260,900); x=np.sin(TAU*(f*t+U(60,340)*t*t))*np.exp(-t/U(.04,.13))+.5*noise(len(t),400,3500)*np.exp(-t/.06); M.put(fade(x,.01,.05),U(0,M.sec),U(.010,.045),U(.1,.9),.2)
    for _ in range(7): t=T(U(.5,1.1)); M.far(fade(noise(len(t),70,420,.4)*np.hanning(len(t)),.05,.1),U(0,M.sec),U(4,14),U(.2,.8),.35,.6)      # wood knocks on wood
    M.room(.8,.25,200,5000); return finish('River_Lap',M,-27)
def Harbour_Air():
    M=Mix(62); M.bed(40,600,.6,.010,slow(M.n,9,.7,1))
    for k in range(3):                                      # wooden fishing boats with one-cylinder engines
        d=U(22,34); t=T(d); r=U(5.2,7.5); ph=np.cumsum(r*(1+.03*np.sin(TAU*.4*t+U(0,6))))/SR; x=np.exp(-((ph%1)/.10))*np.sin(TAU*U(62,85)*t)+.35*noise(len(t),90,900,.4)*np.exp(-((ph%1)/.16)); M.far(fade(x*np.sin(np.pi*t/d)**.6,.5,1.5),k*19+U(0,4),U(40,110),U(.1,.9),.62,.6)
    babble(M,7,.5,(18,60),.4,.8); clinks(M,14,(500,1700),(.06,.3),.3,(12,50)); hammer(M,2)
    for k in range(9): kite_call(M,U(0,M.sec),U(0,1),U(50,140))
    crows(M,5,(20,90)); M.room(1.8,.45,150,4200); return finish('Harbour_Air',M,-23)
def Temple_Bells():
    M=Mix(64); M.bed(90,900,.6,.0035,slow(M.n,8,.6,1)); babble(M,6,.35,(8,25),.3,.8)
    for at in(6.,9.,11.6,30.,47.,49.4,51.8): bell(M,at+U(0,.6),U(560,640),.30,U(.35,.65),U(9,16))      # people ring once when they come in
    for i in range(26): bell(M,19.+i*.36+U(-.02,.02),1180+U(-6,6),.055,.45,12)                       # the small hand bell of the priest
    for at in(24.,58.): t=T(3.6); f=233.; x=sum(np.sin(TAU*f*k*t*(1+.004*np.sin(TAU*4.6*t)))/k**1.15 for k in(1,2,3,4,5,6,7)); M.far(fade(x*np.minimum(1,t/.35)*.45,.1,.6),at,18,.55,.45,1.2)      # conch
    chirps(M,10); crows(M,3,(30,80)); M.room(2.0,.6,150,4500); return finish('Temple_Bells',M,-25)
def Hill_Birds():
    M=Mix(60); M.bed(700,5200,.9,.004,slow(M.n,5,.3,1)); chirps(M,46); myna(M,6); crows(M,3,(40,110))
    for k in range(3): cricket(M,U(4300,5200),U(.1,.9),.10,U(10,30))
    for k in range(4): kite_call(M,U(0,M.sec),U(0,1),U(70,160))
    M.room(1.0,.3,300,6000); return finish('Hill_Birds',M,-27)
def Field_Frogs():
    M=Mix(50); M.bed(1500,6500,.8,.0022,slow(M.n,6,.4,1)); frogs(M,60)
    for k in range(9): cricket(M,U(3600,5400),U(.05,.95),.16,U(4,30))
    M.room(1.0,.25,300,6000); return finish('Field_Frogs',M,-24)
def Roof_Rain():                                            # rain on a tin sheet, heard from below
    M=Mix(38); M.bed(500,7500,.45,.022,slow(M.n,3,.75,1)); M.bed(120,700,.5,.012,slow(M.n,4,.7,1))
    for _ in range(2600): t=T(U(.03,.09)); f=U(900,3300); M.put(fade((np.sin(TAU*f*t)+.5*np.sin(TAU*f*1.53*t))*np.exp(-t/U(.006,.022)),.0006,.01),U(0,M.sec),U(.004,.030),U(0,1),.12)
    M.room(.35,.3,250,6000,.004); return finish('Roof_Rain',M,-23)
ALL=['City_Evening','City_Afternoon','City_Night','Market_Murmur','Petrol_Pump','Drip_After_Rain','Leaves_Wind','Station_Air','Fridge_Hum','Tube_Light_Buzz','Steps']
if __name__=='__main__':
    for nm in (sys.argv[2:] or ALL):
        R=np.random.default_rng(zlib.crc32(nm.encode())); globals()[nm]()
    say('SOUNDS OK')
