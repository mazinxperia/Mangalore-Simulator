"""The 13 moods as plain numbers, worked out from the sky photos (skies.json of a100_skies.py). Used by u100_moods.py inside Unreal.
sun, E = light of sun (straight on) and of the whole sky on open ground; az, up = where the sun stands (degrees, 0 = north, clockwise); ex = darker (-) or lighter (+) than a normal photo, in stops"""
import json,math,os
P=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../SourceFiles/Mangalore/skies.json')
D=dict(sun=0.,E=1.,az=250.,up=None,angle=.90,vol=1.,fog=.005,fall=.035,fogk=.70,mist=0.,lamps=0.,pool=0.,night=0.,noon=0.,wet=0.,rain=0.,storm=0.,cloud=0.,dust=0.,wind=1.,ex=0.,sat=1.06,con=1.,bloom=.45,grain=.05,vig=.20,temp=6500.,stars=0.,moon=0.,glow=0.,drift=1.,cap=30.,shaft=0.,bg=0.,bn=0.,bm=0.,bl=.30,br=0.,bw=0.,floor=-9.,vdim=1.)
M=[('Sunrise','Sunrise with river mist',dict(sun=3.2,E=1.45,az=114.,up=6.5,fog=.0105,fogk=.80,mist=.050,lamps=1.,pool=.07,noon=.20,ex=-.15,sat=1.10,bloom=.60,shaft=.02,bg=.40,wind=.5)),
 ('Morning','Winter morning',dict(sun=8.9,E=2.15,az=121.,up=15.5,fog=.0058,mist=.010,noon=.55,ex=0.,sat=1.08,shaft=.008,bg=.30,bn=.30,wind=.7)),
 ('Noon','Sunny winter day',dict(sun=13.6,E=4.1,az=146.,up=43.,fog=.0034,noon=1.,dust=.6,ex=.0,sat=1.08,bn=.55)),
 ('Afternoon','Hot summer afternoon',dict(sun=14.0,E=4.9,az=250.,up=46.,fog=.0048,noon=1.,dust=1.,ex=.10,sat=1.03,bn=.55,temp=6350.)),
 ('Golden','Golden evening',dict(sun=8.1,E=1.95,az=252.,up=11.5,fog=.0062,noon=.35,lamps=.35,ex=-.05,sat=1.10,bloom=.55,shaft=.015,bg=.55)),
 ('Sunset','Sunset over the sea',dict(sun=2.6,E=1.15,az=247.,up=4.2,fog=.0085,fogk=.85,noon=.10,lamps=1.,pool=.08,night=.15,ex=-.30,sat=1.12,bloom=.65,shaft=.02,bg=.55)),
 ('BlueHour','Blue hour',dict(floor=-2.3,sun=0.,E=.36,az=248.,up=3.6,fog=.0080,lamps=1.1,pool=.30,night=.50,ex=-.55,sat=1.08,bloom=.70,grain=.08,stars=.15,bg=.25,bm=.35)),
 ('Drizzle','Monsoon drizzle',dict(sun=0.,E=2.1,az=200.,up=61.,fog=.0125,fogk=.85,noon=.35,wet=1.,rain=.38,cloud=1.,ex=-.10,sat=1.00,con=1.03,bn=.25,bw=.34,wind=1.2)),
 ('HeavyRain','Monsoon heavy rain',dict(floor=-2.4,sun=0.,E=.95,az=200.,up=35.,fog=.0300,fogk=.90,noon=.12,wet=1.,rain=1.,storm=1.,cloud=1.,lamps=1.,pool=.16,night=.20,ex=-.40,sat=.96,con=1.05,bloom=.60,bw=.78,wind=2.2,drift=2.2)),
 ('AfterRain','After the rain',dict(sun=6.9,E=2.35,az=250.,up=13.,fog=.0060,noon=.35,wet=1.,ex=-.08,sat=1.14,bloom=.60,shaft=.015,bg=.45,br=.16,lamps=.35)),
 ('MoonNight','Moonlit night',dict(vdim=.72,floor=-1.55,sun=.34,E=.105,az=120.,up=38.,fog=.0060,fogk=.55,lamps=1.15,pool=1.,night=1.,ex=-.55,sat=1.,bloom=.70,grain=.10,vig=.28,stars=.45,moon=1.,glow=.5,bm=.60)),
 ('DarkNight','Dark night',dict(cap=4.,vdim=.28,floor=-1.65,sun=0.,E=.12,az=120.,up=60.,fog=.0060,fogk=.55,lamps=1.15,pool=.85,night=1.,ex=-.65,sat=1.,bloom=.70,grain=.10,vig=.30,stars=.55,glow=.6,bm=.60)),
 ('RainyNight','Rainy night',dict(vdim=.85,floor=-1.50,sun=0.,E=.14,az=120.,up=38.,fog=.0150,fogk=.75,wet=1.,rain=.75,storm=.45,cloud=1.,lamps=1.15,pool=1.,night=1.,ex=-.55,sat=1.04,bloom=.80,grain=.10,vig=.28,glow=.9,bm=.20,bw=.60,wind=1.4,drift=1.5))]
L=(.2126,.7152,.0722); lum=lambda c:sum(a*b for a,b in zip(c,L))
def rows():
    S=json.load(open(P)); R=[]
    for key,name,o in M:
        q=dict(D,**o); s=S[key]; up=s['sun_up'] if q['up'] is None else q['up']; EH=lum(s['sky']); B=q['E']/EH; mean=q['E']/math.pi
        c=[max(v,1e-4) for v in s['sun']] if lum(s['sun'])>1e-5 else [1.,.98,.95]
        if key=='MoonNight': c=[.62,.78,1.]
        m=max(c); c=[v/m for v in c]; I=q['sun']/lum(c)
        side=[(a+b)*.5*B for a,b in zip(s['horizon_side'],s['horizon_back'])]; toward=[a*B for a in s['horizon_sun']]
        k=min(1.,3.2*mean/max(lum(side),1e-6)); side=[v*k for v in side]; k=min(1.,6.5*mean/max(lum(toward),1e-6)); toward=[v*k for v in toward]      # the haze never burns
        tot=q['sun']*math.sin(math.radians(max(up,0)))+q['E']; ev=math.log2(tot/12.66)+.6-q['ex']; f=q['fogk']
        r=dict(sun=I,sr=c[0],sg=c[1],sb=c[2],az=q['az'],up=up,angle=q['angle'],vol=q['vol'],bright=B,photo=360.*s['sun_u']-270.,elp=s['sun_up'],cap=q['cap']*mean,capr=3.5*mean*1.6,fog=q['fog'],fall=q['fall'],mist=q['mist'],fr=side[0]*f,fg=side[1]*f,fb=side[2]*f,dr=max(toward[0]-side[0],0)*f*.6,dg=max(toward[1]-side[1],0)*f*.6,db=max(toward[2]-side[2],0)*f*.6,hr=side[0],hg=side[1],hb=side[2],tr=toward[0],tg=toward[1],tb=toward[2],gr=.20*tot/math.pi*.5,gg=.155*tot/math.pi*.5,gb=.115*tot/math.pi*.5,exp=-.5,lo=max(ev-1.2,q['floor']),hi=max(ev+.40,.60 if q['night']<.9 else .35))
        r.update({n:q[n] for n in('lamps','pool','night','noon','wet','rain','storm','cloud','dust','wind','sat','con','bloom','grain','vig','temp','stars','moon','glow','drift','shaft','bg','bn','bm','bl','br','bw','vdim')}); R.append((key,name,r))
    return R
if __name__=='__main__':
    for k,n,r in rows(): print('%-10s'%k,' '.join(f'{a}={r[a]:.3g}' for a in('sun','sr','sg','sb','bright','photo','cap','lo','hi','fr','fg','fb','dr','dg','db')))
