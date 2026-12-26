"""Floor tile, door signs and stickers of the clubhouse, drawn here after the owner's videos (nothing copied from them). args: <pylib> <out folder>"""
import sys,os,math; sys.path.insert(0,sys.argv[1]); import numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter
O=sys.argv[2]+'/'; R=np.random.default_rng(5); F=lambda s,b=1: ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if b else 'arial.ttf'),s)
def noise(n,p,seed):
    r=np.random.default_rng(seed); f=np.fft.fftfreq(n)[:,None]**2+np.fft.rfftfreq(n)[None]**2; f[0,0]=1; a=f**(-p/2); a[0,0]=0; x=np.fft.irfft2(a*np.exp(1j*r.uniform(0,2*np.pi,a.shape)),(n,n)); x=(x-x.mean())/x.std(); return np.clip(x*.25+.5,0,1)
# big mottled grey stone tile, 2.4 x 2.4 m of floor (tiles 1.2 x .6, each with its own part of the pattern)
n=2048; a,b,c,d=noise(n,1.9,1),noise(n,1.3,2),noise(n,.7,3),noise(n,2.3,4); v=np.linspace(0,1,n); im=np.zeros((n,n,3)); sh=np.zeros((n,n))
for j in range(4):
    for i in range(2):
        y0,y1=j*n//4,(j+1)*n//4; x0,x1=i*n//2,(i+1)*n//2; q=R.integers(0,n,2); t=lambda m:np.roll(m,q,(0,1))[:y1-y0,:x1-x0]; A,B,C,D=t(a),t(b),t(c),t(d); k=.74+.42*(A-.5)*1.5+.34*(B-.5)+.10*(C-.5)+R.uniform(-.035,.035); vein=np.exp(-((D-.5)/.012)**2)*.10; k=k+vein
        w=np.clip((A-.42)*2.2,0,1)[...,None]; col=np.array([118,116,110])*(1-w)+np.array([139,128,113])*w; g=np.clip((.5-B)*2.4,0,1)[...,None]; col=col*(1-.35*g)+np.array([98,106,102])*.35*g; im[y0:y1,x0:x1]=col*k[...,None]*1.12
Image.fromarray(np.clip(im,0,255).astype('uint8')).save(O+'ClubTile.png'); print('tile mean',(np.clip(im,0,255)/255).mean((0,1)).round(3))
def sign(name,w,h,bg,fn): i=Image.new('RGB',(w,h),bg); fn(ImageDraw.Draw(i),i); i.save(O+name+'.png')
def mid(g,x,y,t,f,c,sp=4): b=g.multiline_textbbox((0,0),t,font=f,spacing=sp,align='center'); g.multiline_text((x-(b[0]+b[2])/2,y-(b[1]+b[3])/2),t,font=f,fill=c,spacing=sp,align='center')
W=(236,236,232)
def hexs(t,s):
    def f(g,i):
        for k in range(6): x,y=256+214*math.cos(math.radians(60*k+30)),256+214*math.sin(math.radians(60*k+30)); k in(0,2,3,5) and g.ellipse([x-13,y-13,x+13,y+13],fill=(150,150,152))
        mid(g,256,262,t,F(s,0),W)
    return f
for t,s,nm in(('GYM',120,'Gym'),('YOGA',104,'Yoga'),('SQUASH',78,'Squash'),('TABLE\nTENNIS',82,'TableTennis'),('SNOOKER',66,'Snooker'),('LADIES',84,'Ladies'),('GENTS',84,'Gents'),('SWIMMING\nPOOL',66,'Pool')): sign('Sign_'+nm,512,512,(17,17,19),hexs(t,s))
def tim(g,i): g.rectangle([10,10,757,501],outline=(240,226,220),width=7); g.line([10,250,757,250],fill=(240,226,220),width=6); mid(g,384,130,'GYM TIMING\n5.30AM to 10.00PM',F(68),(246,240,236),14); mid(g,384,378,'LADIES BATCH TIMING\n10.00AM to 11.30AM',F(60),(246,240,236),14)
sign('Sign_GymTiming',768,512,(196,44,34),tim)
for w in('PULL','PUSH'):
    def f(g,i,w=w): g.rounded_rectangle([8,8,151,503],70,fill=(14,14,15),outline=(236,236,236),width=8); [mid(g,80,82+k*112,c,F(96),W) for k,c in enumerate(w)]
    sign('Sign_'+w,160,512,(40,42,44),f)
def cctv(g,i): g.rectangle([12,12,243,243],outline=(255,255,255),width=5); g.polygon([(70,70),(176,52),(188,96),(82,116)],fill='white'); g.rectangle([96,116,112,150],fill='white'); mid(g,128,198,'CCTV',F(64),'white')
sign('Sign_CCTV',256,256,(206,34,40),cctv)
def emb(g,i): g.ellipse([6,6,505,505],fill=(222,220,214)); g.ellipse([22,22,489,489],outline=(128,30,34),width=16); g.ellipse([112,112,399,399],outline=(128,30,34),width=8); g.polygon([(256,150),(356,322),(306,322),(256,236),(206,322),(156,322)],fill=(128,30,34)); [i.paste(im_,(0,0),im_) for im_ in ring('NORTHERNSKY CITY  •  CLUBHOUSE  •  ')]
def ring(t):
    for k,ch in enumerate(t): l=Image.new('RGBA',(512,512),(0,0,0,0)); mid(ImageDraw.Draw(l),256,70,ch,F(40),(128,30,34,255)); yield l.rotate(-k*360/len(t),Image.BICUBIC,center=(256,256))
sign('Sign_Emblem',512,512,(222,220,214),emb)
def soc(g,i):
    r=np.random.default_rng(3); P=[(x*110+r.integers(-34,34),y*96+r.integers(-30,30)) for y in range(4) for x in range(-1,12)]; w=13
    for y in range(3):
        for x in range(12):
            for T in(((0,0),(1,0),(0,1)),((1,0),(1,1),(0,1))): k=r.uniform(.45,1.25); g.polygon([P[(y+q)*w+x+p] for p,q in T],fill=tuple(int(min(255,c*k)) for c in(18,92,178)))
    g.text((640,150),'SOCCER',font=F(74),fill=(196,226,250))
sign('Sign_Soccer',1024,256,(14,66,140),soc)
def alarm(g,i): g.rectangle([8,8,119,247],outline=(240,210,200),width=3); mid(g,64,60,'FIRE',F(38),W); g.rectangle([30,110,98,190],fill=(232,230,226)); mid(g,64,220,'ALARM',F(24),W)
sign('Sign_FireAlarm',128,256,(190,34,28),alarm)
def club(g,i): mid(g,512,132,'CLUBHOUSE',F(138),(40,40,44))
sign('Sign_Clubhouse',1024,256,(236,234,228),club)
import glob; L=[Image.open(f).convert('RGB').resize((190,190)) for f in sorted(glob.glob(O+'*.png'))]; o=Image.new('RGB',(190*7,190*-(-len(L)//7))); [o.paste(m,(i%7*190,i//7*190)) for i,m in enumerate(L)]; o.save(sys.argv[3]); print(len(L))
