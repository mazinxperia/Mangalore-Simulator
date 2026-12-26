"""All sounds of the game, made by maths (nothing downloaded, free to use). args: <folder with numpy> <output folder>"""
import sys,os,wave
sys.path.insert(0,sys.argv[1]); import numpy as np
OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); SR=48000; R=np.random.default_rng(7); TAU=2*np.pi
def save(name,x,peak=.8):
    x=np.asarray(x,float); x=x/max(np.abs(x).max(),1e-9)*peak; d=(np.clip(x,-1,1)*32767).astype('<i2'); w=wave.open(f'{OUT}/{name}.wav','wb'); w.setnchannels(1 if d.ndim==1 else 2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes()); w.close(); print(name,round(len(d)/SR,2),'s')
def gain(n,lo,hi,o=3): f=np.maximum(np.fft.rfftfreq(n,1/SR),1e-3); return 1/np.sqrt(1+(lo/f)**(2*o))/np.sqrt(1+(f/hi)**(2*o))
def filt(x,lo,hi,o=3): return np.fft.irfft(np.fft.rfft(x)*gain(len(x),lo,hi,o),len(x))
def noise(n,lo,hi,pink=0.,o=3): f=np.maximum(np.fft.rfftfreq(n,1/SR),1.); s=gain(n,lo,hi,o)*f**(-pink)*np.exp(1j*R.uniform(0,TAU,len(f))); x=np.fft.irfft(s,n); return x/x.std()           # goes round without a click
def slow(n,per,lo=0.,hi=1.): k=max(2,int(n/SR/per)); f=np.zeros(n//2+1,complex); m=min(k*2,len(f)-1); f[1:m]=np.exp(1j*R.uniform(0,TAU,m-1)); x=np.fft.irfft(f,n); x=(x-x.min())/(x.max()-x.min()); return lo+(hi-lo)*x
def put(buf,x,at,g=1.,pan=.5):
    i=(np.arange(len(x))+int(at*SR))%len(buf)
    if buf.ndim==1: buf[i]+=x*g
    else: buf[i,0]+=x*g*np.cos(pan*np.pi/2); buf[i,1]+=x*g*np.sin(pan*np.pi/2)
def room(x,sec,wet,lo=200,hi=3500):
    n=len(x); m=min(int(sec*3*SR),n); ir=np.zeros(n); ir[:m]=R.standard_normal(m)*np.exp(-np.arange(m)/SR/sec*3); ir=filt(ir,lo,hi,1); ir/=np.sqrt((ir**2).sum()); return x+wet*np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(ir),n)
def tone(f,dur,harm=((1,1.),),att=.01,rel=.04): f=np.broadcast_to(np.asarray(f,float),(int(dur*SR),)); ph=np.cumsum(f)/SR*TAU; n=len(ph); t=np.arange(n)/SR; e=np.minimum(1,t/att)*np.minimum(1,(dur-t)/rel); return sum(a*np.sin(h*ph) for h,a in harm)*e
damp=lambda f,dec,dur:np.sin(TAU*f*np.arange(int(dur*SR))/SR)*np.exp(-np.arange(int(dur*SR))/SR/dec)
# ---- feet
for i in range(6):
    for kind in('Stone','Tile'):
        n=int(.62*SR); x=np.zeros(n); tile=kind=='Tile'
        for at,g in((0.006,1.),(R.uniform(.075,.105),R.uniform(.35,.5))):
            L=int(.2*SR); t=np.arange(L)/SR; b=damp(R.uniform(88,125),.022,.2)*.9+damp(R.uniform(190,250),.014,.2)*.55+damp(R.uniform(900,1500) if tile else R.uniform(420,600),.007,.2)*(.42 if tile else .3); b+=noise(L,350,2600)*np.exp(-t/.010)*.30; b+=noise(L,2300,7500)*np.exp(-t/.035)*(.05 if tile else .13)*(R.random(L)**6*4); b*=np.minimum(1,t/.0015); put(x,b,at,g)
        if tile: x=room(x,.30,.35)
        t=np.arange(n)/SR; save(f'Step_{kind}_{i+1}',x*np.minimum(1,(t[-1]-t)/.08),R.uniform(.55,.7))
# ---- outside, evening: wind in palms, crickets, birds going home, far road (64 s, goes round)
T=64; n=T*SR; air=np.zeros((n,2)); gust=slow(n,7,.25,1.)
for c in(0,1): air[:,c]+=noise(n,140,900,.45)*gust*.035+noise(n,2400,7600,.2)*(gust**2)*slow(n,.5,.3,1.)*.020+noise(n,38,260,.5)*slow(n,9,.55,1.)*.040
for k in range(9):
    f=R.uniform(3900,5300); cyc=round(R.uniform(1.1,2.3)*T); per=T/cyc; p=R.integers(3,6); u=int(.017*SR); w=np.hanning(u)*np.sin(TAU*f*np.arange(u)/SR); ch=np.zeros(int(p*.034*SR)+u); [ch.__setitem__(slice(int(q*.034*SR),int(q*.034*SR)+u),w*(.6+.4*q/p)) for q in range(p)]; g=R.uniform(.004,.017); pan=R.uniform(.05,.95); on=slow(n,14)>.28
    for q in range(cyc):
        if on[int(q*per*SR)]: put(air,ch,q*per+R.uniform(0,.01),g,pan)
t=np.arange(n)/SR; air+=(np.sin(TAU*3120*t)*(.5+.5*np.sin(TAU*46*t))*slow(n,12)*.0035)[:,None]
B=np.zeros((n,2))
def koel(at,pan,g):
    for q in range(6): s=1+.035*q; put(B,tone(np.linspace(880,960,int(.15*SR))*s,.15,((1,1),(2,.12)),.03,.05),at+q*.92,g*(.5+.1*q),pan); a=np.linspace(0,1,int(.34*SR)); put(B,tone((1080+560*np.sin(a*np.pi*.62))*s,.34,((1,1),(2,.15)),.04,.12),at+q*.92+.17,g*(.6+.1*q),pan)
def chirps(at,pan,g):
    for q in range(R.integers(3,8)): d=R.uniform(.05,.13); a=np.linspace(0,1,int(d*SR)); f0=R.uniform(2100,3600); put(B,tone(f0+R.uniform(-900,900)*a+260*np.sin(a*TAU*R.uniform(1,3)),d,((1,1),(2,.08)),.01,.03),at,g*R.uniform(.5,1),pan); at+=d+R.uniform(.03,.12)
def crow(at,pan,g):
    for q in range(R.integers(2,4)):
        d=.27; m=int(d*SR); a=np.linspace(0,1,m); ph=np.cumsum(545-85*a+22*np.sin(a*40))/SR*TAU; x=sum(np.sin(h*ph)/h**.35 for h in range(1,9))*(.6+.4*np.sin(TAU*71*a*d)); x=filt(np.r_[x,np.zeros(m)],800,2100,2)[:m]*np.sin(np.pi*np.clip(a*1.05,0,1))**.5; put(B,x,at+q*.47,g*.35,pan)
koel(9,.2,.026); koel(41,.8,.017); [chirps(R.uniform(0,T),R.uniform(.05,.95),R.uniform(.008,.026)) for _ in range(26)]; [crow(R.uniform(0,T),R.uniform(.1,.9),R.uniform(.010,.030)) for _ in range(7)]
for at,pan in((20.5,.35),(21.1,.35),(52,.7)): put(B,tone(np.full(int(.3*SR),428.),.3,((1,1),(1.19,1),(2,.4),(2.38,.4),(3,.3)),.01,.05),at,.0035,pan)                       # far horns
for at,pan in((5,.2),(27,.75),(46,.4)): m=9*SR; put(B,filt(noise(m,180,900,.4),180,900)*np.hanning(m)**1.5,at,.018,pan)                                  # far cars
for c in(0,1): air[:,c]+=room(B[:,c],1.1,.9)
save('Outside_Evening_Loop',air,.62)
# ---- water, rooms, shop
n=16*SR; w=noise(n,350,2600,.4)*slow(n,1.2,.3,1.)*.05
for _ in range(1500): d=R.uniform(.02,.07); f=R.uniform(380,1900); a=np.arange(int(d*4*SR))/SR; put(w,np.sin(TAU*(f*a+f*.9*a*a))*np.exp(-a/d)*np.minimum(1,a/.002),R.uniform(0,16),R.random()**3*.30)
save('Pool_Water_Loop',room(w,.5,.25),.5)
n=12*SR; t=np.arange(n)/SR; rt=noise(n,70,420,.5)*slow(n,4,.85,1.)+.35*np.sin(TAU*100*t)+.12*np.sin(TAU*200*t)+noise(n,900,5000,.6)*.10; save('Inside_Air_Loop',rt,.35)
n=24*SR; t=np.arange(n)/SR; sh=noise(n,60,300,.4)*.5+.5*np.sin(TAU*50*t)+.4*np.sin(TAU*100*t)+.2*np.sin(TAU*150*t)+noise(n,1500,6000,.6)*.12
for at in(4,4.9,6.3,15.2,16.4): put(sh,tone(np.full(int(.09*SR),2150.),.09,((1,1),(3,.15)),.004,.01),at,.55)
save('Shop_Loop',sh,.4)
# ---- lift and door
n=int(2.6*SR); x=np.zeros(n)
for f,at in((987.8,0.),(784.,.42)): [put(x,damp(f*h,.55/h**.7,2.0),at,a) for h,a in((1,1.),(2.005,.35),(3.01,.16),(4.2,.06))]
t=np.arange(n)/SR; save('Lift_Bell',room(x*np.minimum(1,(t[-1]-t)/.3)*np.minimum(1,t/.002),.4,.15),.55)
n=4*SR; t=np.arange(n)/SR; save('Lift_Travel_Loop',sum(np.sin(TAU*f*t+i)*a for i,(f,a) in enumerate(((50,.8),(100,.6),(150,.25),(300,.10),(450,.05))))+noise(n,120,700,.4)*.55*slow(n,1.,.8,1.),.45)
n=int(1.5*SR); t=np.arange(n)/SR; e=np.clip(t/.12,0,1)*np.clip((1.28-t)/.16,0,1); x=noise(n,160,1300,.35)*e*.4+noise(n,2500,6000)*e*.03; put(x,damp(85,.05,.2)+damp(320,.02,.2)*.4,1.25,1.3); save('Lift_Doors',x*np.clip((t[-1]-t)/.05,0,1),.5)
n=int(1.4*SR); t=np.arange(n)/SR; x=np.zeros(n)
for at,g in((.01,1.),(.055,.7)): put(x,damp(2100,.004,.05)+damp(3400,.003,.05)*.6+damp(640,.008,.05)*.5,at,g)
cr=np.zeros(n); q=.22
while q<.95: put(cr,damp(R.uniform(620,760),.006,.04)+damp(1180,.004,.04)*.4,q,.10*np.sin((q-.22)/.73*np.pi)); q+=R.uniform(.011,.017)
x+=cr+noise(n,120,520,.4)*np.exp(-((t-.55)/.28)**2)*.10; save('Flat_Door',room(x,.35,.25)*np.clip((t[-1]-t)/.2,0,1),.6); print('SOUNDS OK')
