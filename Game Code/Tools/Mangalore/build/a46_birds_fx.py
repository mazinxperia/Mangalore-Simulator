"""Birds (crow, brahminy kite, egret standing and flying, pigeon) -> glb/birds.glb, birds.json; smoke flip-book, moon, lamp glow -> tex/
Vertex colour R = wing weight (0 body .. 1 wing tip) for the flapping shader; paint is in the material slots. args: <python libs>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; import json,os; from PIL import Image
rg=np.random.default_rng(46)
# ================================================================ bird building
class Bird:
    def __init__(s): s.p=[]
    def add(s,mats,P,F,w=None,closed=True):
        """one closed part; mats = name, or one name per face"""
        P=np.asarray(P,float); F=np.asarray(F); a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]
        if (a*np.cross(b,c)).sum()<0: F=F[:,::-1]                  # signed volume: look outwards
        area=np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1); k=area>1e-9
        mats=np.array([mats]*len(F) if isinstance(mats,str) else mats); s.p.append((mats[k],P,F[k],np.zeros(len(P)) if w is None else np.asarray(w,float)))
    def tube(s,mat,path,radii,n=10,w=None,flat=None):
        """rings along a path; radii = (rx, rz) per ring; ends closed. mat may be a function of the ring number"""
        path=np.asarray(path,float); m=len(path); r=np.asarray(radii,float); r=np.repeat(r[:,None],2,1) if r.ndim==1 else r; t=np.gradient(path,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]
        P=[]
        for i in range(m):
            u=np.cross(t[i],[0,0,1.]) if abs(t[i][2])<.95 else np.cross(t[i],[0,-1,0.]); u/=np.linalg.norm(u); v=np.cross(u,t[i]); a=np.arange(n)/n*2*np.pi
            P.append(path[i]+np.cos(a)[:,None]*u*r[i,0]+np.sin(a)[:,None]*v*r[i,1])
        P=np.concatenate(P+[path[:1],path[-1:]]); F=[]; M=[]; name=mat if callable(mat) else (lambda i:mat)
        for i in range(m-1):
            for j in range(n): a,b=i*n+j,i*n+(j+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]; M+=[name(i)]*2
        for j in range(n): F+=[(m*n,(j+1)%n,j),(m*n+1,(m-1)*n+j,(m-1)*n+(j+1)%n)]; M+=[name(0),name(m-2)]
        W=None if w is None else np.r_[np.repeat(w,n),w[0],w[-1]]
        s.add(M,P,F,W)
    def blade(s,mat,le,te,th,w,nc=4,camber=.0):
        """wing / tail / feather: stations along the span, each with leading and trailing edge point; real thickness"""
        le=np.asarray(le,float); te=np.asarray(te,float); m=len(le); th=np.broadcast_to(th,(m,)); u=np.linspace(0,1,nc+1); base=le[:,None,:]+(te-le)[:,None,:]*u[None,:,None]
        prof=np.sin(np.pi*u**.6); P=[]
        for sd in(1,-1):
            q=base.copy(); q[:,:,2]+=sd*th[:,None]/2*prof[None,:]+camber*np.sin(np.pi*u)[None,:]; P.append(q.reshape(-1,3))
        k=m*(nc+1); P=np.concatenate(P); F=[]; M=[]; name=mat if callable(mat) else (lambda i,j:mat)
        for i in range(m-1):
            for j in range(nc):
                a=i*(nc+1)+j; b=a+1; c=a+nc+2; d=a+nc+1; F+=[(a,d,c),(a,c,b),(k+a,k+c,k+d),(k+a,k+b,k+c)]; M+=[name(i,j)]*4
        for i,rev in((0,False),(m-1,True)):                       # close the root and the tip
            for j in range(nc):
                a=i*(nc+1)+j; q=[(a,a+1,k+a+1),(a,k+a+1,k+a)]; F+=[f[::-1] for f in q] if rev else q; M+=[name(min(i,m-2),j)]*2
        P2=P.copy(); W=np.tile(np.repeat(w,nc+1),2); F=np.array(F)
        a,b,c=P2[F[:,0]],P2[F[:,1]],P2[F[:,2]]
        if (a*np.cross(b,c)).sum()<0: F=F[:,::-1]
        area=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-10; s.p.append((np.array(M)[area],P,F[area],W))
    def wings(s,x0,y0,z0,half,stations,thick,mat,dihedral,fingers=0,fmat=None,fl=.2,fsweep=.0):
        """stations: (span 0..1, leading edge y, trailing edge y) (y: minus = front). Mirrored both sides"""
        st=np.array(stations,float)
        for sd in(-1,1):
            X=x0*sd+sd*st[:,0]*(half-x0); Z=z0+dihedral*st[:,0]**1.4*(half-x0); le=np.stack([X,y0+st[:,1],Z],1); te=np.stack([X,y0+st[:,2],Z],1)
            s.blade(mat,le,te,thick*(1-.7*st[:,0]),st[:,0]*(.9 if fingers else 1.),nc=5,camber=.008)
            if fingers:                                         # spread primary feathers at the tip
                a=np.array([X[-1],le[-1,1],Z[-1]]); b=np.array([X[-1],te[-1,1],Z[-1]])
                for i in range(fingers):
                    f=(i+.5)/fingers; base=a+(b-a)*f+[-sd*.012,0,0]; ang=-.28+.9*f+fsweep; L=fl*(1-.45*abs(f-.3)); d=np.array([sd*math.cos(ang),math.sin(ang),dihedral*1.5]); side=np.array([-sd*math.sin(ang),math.cos(ang),0.])*np.linalg.norm(b-a)/fingers*.52*sd*sd
                    side=np.array([0,1.,0])*np.linalg.norm(b-a)/fingers*.62
                    t=np.array([0,.35,.75,1.])[:,None]; wd=np.array([.85,.95,.7,.12])[:,None]; mid=base+d*L*t
                    s.blade(fmat or mat,mid-side*wd,mid+side*wd,np.array([.006,.005,.003,.001]),.9+.1*t[:,0],nc=2)
    def eyes(s,y,z,x,r):
        for sd in(-1,1): s.tube('Bird_Black',[(sd*(x-r*.6),y,z),(sd*x,y,z),(sd*(x+r*.6),y,z)],[r*.5,r,r*.4],6)
    def legs(s,x,y,ztop,zbot,r,toe,mat):
        for sd in(-1,1):
            s.tube(mat,[(sd*x,y+.01,ztop),(sd*x,y+.025,(ztop+zbot)/2),(sd*x,y,zbot+r)],[r*1.5,r,r],6)
            for dx,dy in((0,-1),(.55,-.8),(-.55,-.8),(0,.6)): s.tube(mat,[(sd*x,y,zbot+r),(sd*x+dx*toe*.6,y+dy*toe*.6,zbot+r*.8),(sd*x+dx*toe,y+dy*toe,zbot+r*.4)],[r*.8,r*.6,r*.25],5)
    def mesh(s):
        prims={}
        for M,P,F,W in s.p:
            for mat in np.unique(M):
                f=F[M==mat]; use,inv=np.unique(f,return_inverse=True); V=P[use]; f=inv.reshape(-1,3); N=normals(V,f); uv=np.stack([V[:,0],V[:,1]+V[:,2]],1); C=np.zeros((len(V),4)); C[:,0]=W[use]; C[:,3]=1
                prims.setdefault(str(mat),[]).append((V,f,N,uv,C))
        out=[]
        for mat,L in prims.items():
            o=np.cumsum([0]+[len(q[0]) for q in L]); out.append(dict(mat=mat,P=np.concatenate([q[0] for q in L]),F=np.concatenate([q[1]+o[i] for i,q in enumerate(L)]),N=np.concatenate([q[2] for q in L]),UV=[np.concatenate([q[3] for q in L])],C=np.concatenate([q[4] for q in L])))
        return out
def body(b,mat,cz,stations,n=12):
    """stations: (y, z above cz, half width, half height)"""
    st=np.array(stations); b.tube(mat,np.stack([0*st[:,0],st[:,0],cz+st[:,1]],1),st[:,2:],n)
def beak(b,y,z,L,r,droop,mat='Bird_Beak',hook=0.):
    b.tube(mat,[(0,y,z),(0,y-L*.45,z-droop*.3),(0,y-L*.8,z-droop*.7),(0,y-L,z-droop-hook)],[(r,r),(r*.66,r*.7),(r*.36,r*.42),(r*.05,r*.05)],8)
def tail(b,mat,y0,z0,L,w0,w1,round_=.3):
    k=np.linspace(-1,1,7); le=np.stack([k*w0,np.full(7,y0),np.full(7,z0)],1); te=np.stack([k*w1,y0+L*(1-round_*k*k),np.full(7,z0-.006)],1); b.blade(mat,le,te,.008,np.zeros(7),nc=3)
def crow():
    b=Bird(); c=.07                                              # house crow: black, grey neck collar; span 0.78
    body(b,'Bird_Black',c,[(.14,0,.012,.01),(.10,-.002,.035,.03),(.04,0,.058,.052),(-.02,.004,.062,.058),(-.075,.012,.05,.05),(-.10,.022,.038,.04)])
    body(b,'Bird_Grey',c,[(-.085,.016,.045,.046),(-.115,.03,.036,.037),(-.14,.042,.032,.034)])
    body(b,'Bird_Black',c,[(-.128,.038,.030,.031),(-.155,.05,.033,.034),(-.18,.052,.027,.027),(-.197,.05,.015,.016)])
    beak(b,-.19,c+.048,.062,.015,.006,'Bird_Black',.006); b.eyes(-.17,c+.062,.027,.0055)
    b.wings(.04,-.02,c+.025,.32,[(0,-.07,.085),(.2,-.078,.085),(.45,-.085,.07),(.7,-.062,.068),(.85,-.045,.062),(1,-.03,.055)],.022,'Bird_Black',.10,6,fl=.10)
    tail(b,'Bird_Black',.095,c+.005,.14,.022,.055); b.legs(.022,.015,c-.04,0,.005,.03,'Bird_Black'); return b
def kite():
    b=Bird(); c=.10                                              # brahminy kite: chestnut, white head and breast, black wing tips; span 1.25
    body(b,'Bird_Brown',c,[(.19,0,.016,.012),(.12,-.002,.052,.042),(.04,0,.078,.07),(-.04,.004,.082,.076)])
    body(b,'Bird_White',c,[(-.035,.004,.081,.075),(-.10,.012,.068,.068),(-.145,.024,.045,.046),(-.18,.036,.040,.040),(-.215,.04,.036,.035),(-.24,.038,.022,.022)])
    beak(b,-.232,c+.038,.05,.016,.008,'Bird_Beak',.018); b.eyes(-.205,c+.05,.033,.007)
    b.wings(.055,-.03,c+.03,.48,[(0,-.10,.115),(.15,-.115,.13),(.35,-.13,.125),(.55,-.115,.125),(.75,-.095,.115),(.9,-.08,.105),(1,-.065,.095)],.030,'Bird_Brown',.13,6,'Bird_Black',.20)
    tail(b,'Bird_Brown',.14,c+.008,.20,.035,.115,.35); b.legs(.03,.06,c-.05,c-.095,.006,.028,'Bird_Beak'); return b
def pigeon():
    b=Bird(); c=.065                                             # blue rock pigeon: grey, dark bars; span 0.66
    body(b,'Bird_Grey',c,[(.125,0,.012,.008),(.085,0,.034,.028),(.03,0,.058,.052),(-.025,.004,.062,.06),(-.075,.014,.045,.048)])
    body(b,'Bird_Black',c,[(-.065,.012,.047,.05),(-.095,.03,.030,.032),(-.115,.045,.024,.026)])
    body(b,'Bird_Grey',c,[(-.105,.04,.022,.023),(-.128,.056,.027,.028),(-.15,.058,.021,.021),(-.164,.056,.010,.010)])
    beak(b,-.160,c+.054,.028,.008,.006,'Bird_Beak'); b.tube('Bird_White',[(0,-.158,c+.062),(0,-.168,c+.061),(0,-.176,c+.056)],[.006,.007,.003],6); b.eyes(-.142,c+.066,.022,.005)
    st=[(0,-.06,.07),(.22,-.07,.075),(.48,-.072,.062),(.72,-.052,.052),(.88,-.035,.042),(1,-.018,.032)]
    b.wings(.04,-.015,c+.022,.29,st,.02,'Bird_Grey',.10,4,'Bird_Black',.06,.35)
    for sd in(-1,1):                                             # two dark bars on each wing
        for y in(.015,.045):
            X=sd*np.linspace(.05,.19,4); z=c+.022+.10*(np.linspace(0,.5,4)**1.4)*.29+.021; le=np.stack([X,np.full(4,y-.02),z],1); b.blade('Bird_Black',le,le+[0,.012,0],.003,np.linspace(0,.5,4),nc=1)
    tail(b,'Bird_Grey',.085,c+.004,.09,.022,.045,.15); tail(b,'Bird_Black',.155,c+.0,.028,.036,.044,.15); b.legs(.022,.01,c-.04,0,.0045,.026,'Bird_Beak'); return b
def egret(fly):
    b=Bird(); c=.52 if not fly else .12                           # great white egret
    if not fly:
        body(b,'Bird_White',c,[(.22,-.10,.008,.008),(.15,-.055,.035,.04),(.06,-.01,.068,.08),(-.03,.015,.075,.09),(-.10,.035,.05,.062),(-.135,.055,.03,.038)])
        S=[(0,-.11,c+.05),(0,-.16,c+.10),(0,-.175,c+.16),(0,-.135,c+.215),(0,-.105,c+.265),(0,-.115,c+.32),(0,-.15,c+.355),(0,-.19,c+.36),(0,-.215,c+.355)]
        b.tube('Bird_White',S,[.035,.026,.020,.018,.017,.018,.026,.025,.012],10); beak(b,-.21,c+.355,.125,.012,.02); b.eyes(-.19,c+.367,.022,.0045)
        for sd in(-1,1):                                         # folded wings lie along the sides
            y=np.array([-.09,-.03,.05,.13,.22,.29]); x=sd*np.array([.06,.08,.078,.055,.028,.008]); top=np.array([.075,.09,.065,.02,-.045,-.095]); bot=np.array([.0,-.045,-.055,-.06,-.085,-.105])
            a=np.stack([x,y,c+top],1); d=np.stack([x*1.02,y,c+bot],1); P=[]
            for o in(.008,-.004):
                m=(a+d)/2+[sd*(o+.006),0,0]; P+= [a+[sd*o,0,0],m,d+[sd*o,0,0]]
            P=np.stack(P,0).transpose(1,0,2).reshape(-1,3); F=[]
            for i in range(5):
                q=i*6;
                for j in(0,1):
                    for k,flip in((0,False),(3,True)):
                        t=[(q+k+j,q+k+j+1,q+k+j+7),(q+k+j,q+k+j+7,q+k+j+6)]; F+=[f[::-1] for f in t] if flip else t
                for j,flip in((0,True),(2,False)):
                    t=[(q+j,q+j+6,q+j+9),(q+j,q+j+9,q+j+3)]; F+=[f[::-1] for f in t] if flip else t
            for q,flip in((0,True),(30,False)):
                t=[(q,q+1,q+4),(q,q+4,q+3),(q+1,q+2,q+5),(q+1,q+5,q+4)]; F+=[f[::-1] for f in t] if flip else t
            b.add('Bird_White',P,F)
        for sd in(-1,1):
            b.tube('Bird_Black',[(sd*.028,.02,c-.06),(sd*.03,.05,c-.16),(sd*.032,.075,c-.26),(sd*.032,.05,c-.38),(sd*.032,.02,.01)],[.012,.007,.0085,.0058,.0058],7)
            for dx,dy in((0,-1),(.6,-.75),(-.6,-.75),(0,.55)): b.tube('Bird_Black',[(sd*.032,.02,.01),(sd*.032+dx*.045,.02+dy*.045,.006),(sd*.032+dx*.08,.02+dy*.08,.003)],[.0055,.004,.0015],5)
        tail(b,'Bird_White',.18,c-.085,.09,.015,.028,.2)
    else:
        body(b,'Bird_White',c,[(.19,0,.01,.008),(.12,0,.04,.035),(.03,0,.065,.062),(-.06,.005,.06,.062),(-.12,.015,.04,.042)])
        b.tube('Bird_White',[(0,-.10,c+.01),(0,-.17,c+.02),(0,-.175,c+.075),(0,-.12,c+.085),(0,-.19,c+.10),(0,-.245,c+.095),(0,-.27,c+.09)],[.035,.022,.02,.02,.025,.024,.012],10); beak(b,-.265,c+.09,.12,.012,.012); b.eyes(-.243,c+.104,.021,.0045)
        b.wings(.045,-.02,c+.025,.62,[(0,-.085,.11),(.18,-.10,.12),(.4,-.115,.11),(.62,-.095,.105),(.8,-.075,.10),(1,-.05,.085)],.026,'Bird_White',.12,6,fl=.17)
        tail(b,'Bird_White',.17,c,.10,.025,.055,.3)
        for sd in(-1,1): b.tube('Bird_Black',[(sd*.022,.09,c-.04),(sd*.02,.25,c-.035),(sd*.018,.47,c-.03),(sd*.018,.55,c-.04)],[.008,.0065,.0055,.002],6)
    return b
G=GLB(); tris={}; size={}; meshes={'SM_Bird_Crow':crow(),'SM_Bird_Kite':kite(),'SM_Bird_Egret':egret(False),'SM_Bird_Egret_Fly':egret(True),'SM_Bird_Pigeon':pigeon()}
for nm,b in meshes.items():
    pr=b.mesh(); G.add(nm,pr); P=np.concatenate([q['P'] for q in pr]); tris[nm]=int(sum(len(q['F']) for q in pr)); size[nm]=[round(float(v),3) for v in np.ptp(P,axis=0)]
G.save(OUT+'glb/birds.glb'); say('birds',tris,size)
# ================================================================ where they fly and stand
Z=np.load(OUT+'ground.npy'); W0=np.load(OUT+'water.npz'); WL=float(W0['WL'])
def gz(x,y): return Z[np.clip(np.round((E-np.asarray(y))/ST),0,N-1).astype(int),np.clip(np.round((np.asarray(x)+E)/ST),0,N-1).astype(int)]
heaps=[]
for i in range(3):
    f=OUT+f'inst/heap_{i}.bin'
    if os.path.exists(f): a=np.fromfile(f,'<f4').reshape(-1,10); heaps+=list(np.stack([a[:,0]/100,-a[:,1]/100],1))
heaps=np.array(heaps)
# river / harbour bank: dry cells (every 10 m) that touch water at river level
step=8; H=Z[::step,::step]; wet=H<WL-.05
from scipy.ndimage import binary_dilation
r,c=np.nonzero(binary_dilation(wet,iterations=1)&~wet); bank=np.stack([c*step*ST-E,E-r*step*ST],1); bank=bank[(np.hypot(*bank.T)<4700)]
r,c=np.nonzero(wet); river=np.stack([c*step*ST-E,E-r*step*ST],1); river=river[(np.hypot(*river.T)<4800)]
loops=[]
def clearance(x,y,rad,z):
    a=np.linspace(0,2*np.pi,64); return float((z-np.maximum(gz(x+rad*np.cos(a),y+rad*np.sin(a)),WL)).min())
def loop(kind,mesh,where,x,y,rad,h,sp,count):
    z=max(float(gz(x,y)),WL)+h
    for _ in range(40):
        if clearance(x,y,rad,z)>=10: break
        z+=2
    z=min(z,max(float(gz(x,y)),WL)+60)
    loops.append(dict(kind=kind,mesh=mesh,near=where,x=round(float(x),1),y=round(float(y),1),radius=round(float(rad),1),height=round(float(z-max(float(gz(x,y)),WL)),1),z=round(float(z),2),speed=round(float(sp),1),count=int(count),dir=int(rg.choice([-1,1])),phase=round(float(rg.random()),3)))
U=lambda a,b:float(rg.uniform(a,b))
markets=[('Central Market',-3290,262),('State Bank Fish Market',-3443,-166),('Kadri Market',-1139,1594),('Urwa Market',-4188,2788),('Jeppu Market',-2094,-1715),('Dhakke Fish Market',-3824,-1026),('Bunder',-3789,-40)]
for nm,x,y in markets:
    for k in range(3 if nm in('Central Market','State Bank Fish Market') else 2): loop('crow','SM_Bird_Crow',nm,x+U(-45,45),y+U(-45,45),U(12,45),U(12,30),U(7,10),rg.integers(4,10))
hp=heaps[np.hypot(*heaps.T)<1500] if len(heaps) else heaps
for i,k in enumerate(rg.choice(len(hp),10,replace=False)): loop('crow','SM_Bird_Crow','rubbish heap',hp[k,0],hp[k,1],U(8,25),U(12,22),U(6,9),rg.integers(3,7))
for nm,x,y in(('NorthernSky towers',0,0),('Central Market',-3290,262),('Kadri Market',-1139,1594),('Bunder',-3789,-40),('State Bank',-3400,-100),('Hampankatta',-3277,405),('Kankanady',-1352,772),('Jeppu Market',-2094,-1715)):
    loop('pigeon','SM_Bird_Pigeon',nm,x+U(-60,60),y+U(-60,60),U(18,50),U(14,35) if nm!='NorthernSky towers' else 52,U(11,15),rg.integers(8,18))
def spread(P,n,gap):
    out=[]
    for i in rg.permutation(len(P)):
        if all(np.hypot(*(P[i]-q))>gap for q in out): out.append(P[i])
        if len(out)==n: break
    return out
west=river[(river[:,0]<-3900)&(np.abs(river[:,1])<2200)]; south=river[river[:,1]<-1800]
har=spread(west,10,250); riv=spread(south,60-len(loops)-10 if 60-len(loops)-10>0 else 0,350)
for q in har[:max(0,min(10,60-len(loops)))]: loop('kite','SM_Bird_Kite','harbour',q[0],q[1],U(45,120),U(30,60),U(8,12),rg.integers(1,4))
for q in spread(river,200,220):
    if len(loops)>=60: break
    loop('kite','SM_Bird_Kite','river',q[0],q[1],U(50,140),U(28,60),U(8,12),rg.integers(1,4))
# egrets standing: stream sides and the river bank
stand=[]
def egrets(where,x,y,z): stand.append(dict(kind='egret',mesh='SM_Bird_Egret',near=where,x=round(float(x),2),y=round(float(y),2),z=round(float(z),2),yaw=round(U(-180,180),1),scale=round(U(.85,1.1),2)))
segs=[]
for k,w,a,b in zip(W0['kind'],W0['w'],W0['off'][:-1],W0['off'][1:]):
    if k in('stream','canal'):
        p=W0['p'][a:b]
        for i in range(len(p)-1):
            if np.hypot(*p[i,:2])<2000: segs.append((p[i],p[i+1],w))
for i in rg.permutation(len(segs)):
    p,q,w=segs[i]
    if any(np.hypot(p[0]-s['x'],p[1]-s['y'])<60 for s in stand): continue
    t=q[:2]-p[:2]; t/=max(np.linalg.norm(t),1e-6); o=p[:2]+np.array([-t[1],t[0]])*float(rg.choice([-1,1]))*(w/2*U(.5,.9))
    for j in range(int(rg.integers(1,4))):
        e=o+rg.normal(0,1.2,2) if j else o; egrets('stream',e[0],e[1],max(float(gz(*e)),float(p[2])-.08))
    if len(stand)>=40: break
for q in spread(bank[np.hypot(*bank.T)<4500],18,180):
    for j in range(int(rg.integers(1,4))): e=q+rg.normal(0,2.,2) if j else q; egrets('river bank',e[0],e[1],max(float(gz(*e)),WL-.1))
json.dump(dict(note='metres, x east y north z up; loop = circle of radius at level z; dir +1 counter-clockwise; phase 0..1',loops=loops,standing=stand),open(OUT+'birds.json','w'),indent=0)
from collections import Counter
say('loops',len(loops),Counter(l['kind'] for l in loops),'birds',sum(l['count'] for l in loops),'egrets standing',len(stand),'height',min(l['height'] for l in loops),max(l['height'] for l in loops),'min clear',round(min(clearance(l['x'],l['y'],l['radius'],l['z']) for l in loops),1))
# ================================================================ textures
def pnoise(shape,beta,cut=None,seed=0):
    """noise that repeats on every axis; spectrum 1/k^beta; unit spread"""
    r=np.random.default_rng(seed); F=np.fft.fftn(r.standard_normal(shape)); k=np.sqrt(sum(np.meshgrid(*[(np.fft.fftfreq(n)*n)**2 for n in shape],indexing='ij'))); k[(0,)*len(shape)]=1; F*=k**(-beta)*(np.exp(-(k/cut)**2) if cut else 1); F[(0,)*len(shape)]=0; x=np.fft.ifftn(F).real; return (x-x.mean())/x.std()
from scipy.ndimage import map_coordinates
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
n=256; T=64                                                     # noise cube: height, width, time (periodic)
A=pnoise((n,n,32),2.35,26,1); Bn=pnoise((n,n,32),2.0,18,2); Cn=pnoise((n,n,32),1.7,50,3)
yy,xx=np.mgrid[0:n,0:n]+.5; u=(xx-n/2)/(n/2); v=(yy-n/2)/(n/2); sheet=np.zeros((1024,1024))
for fr in range(16):
    ph=fr/16; tz=ph*32; dy=ph*n                                   # the smoke rises one whole tile in one loop, so frame 15 meets frame 0
    def s(a,x,y,t): return map_coordinates(a,[y%n,x%n,np.full(x.shape,t%32)],order=1,mode='grid-wrap')
    wx=s(Bn,xx,yy+dy,tz)*9; wy=s(Cn,xx,yy+dy,tz)*9; d=s(A,xx+wx,yy+wy+dy,tz)
    rr=np.hypot(u*1.05,v*.95)+.13*s(Cn,xx*1.0+80,yy+dy,tz+9)
    a=smooth(.96,.12,rr)*np.clip(.60+.20*d,0,1)*smooth(1.,.82,np.maximum(np.abs(u),np.abs(v)))
    sheet[fr//4*n:(fr//4+1)*n,fr%4*n:(fr%4+1)*n]=np.clip(a*1.12,0,1)
os.makedirs(OUT+'tex',exist_ok=True); Image.fromarray((sheet*255+.5).astype(np.uint8),'L').save(OUT+'tex/T_MG_Smoke_M.png')
# moon
n=1024; yy,xx=np.mgrid[0:n,0:n]+.5; R0=n*.47; u=(xx-n/2)/R0; v=(yy-n/2)/R0; rr=np.hypot(u,v); zz=np.sqrt(np.clip(1-rr*rr,0,1))
P=np.stack([u,v,zz],-1)
cube=pnoise((96,96,96),1.7,None,5); fine=pnoise((128,128,128),.9,None,6)
def n3(a,scale,off=0.): m=a.shape[0]; return map_coordinates(a,[(P[...,i]*scale+off+i*17.3)%m for i in range(3)],order=1,mode='grid-wrap')
warp=n3(fine,40,3)*.04
sea=np.zeros((n,n))
for cx,cy,rad,k in((-.34,-.45,.30,1.),(.20,-.38,.20,.95),(.42,-.12,.22,.9),(.66,-.30,.11,1.),(.48,.20,.16,.8),(-.55,-.02,.34,.75),(-.28,.30,.22,.7),(.02,-.12,.13,.55),(-.62,-.35,.18,.6),(.12,-.62,.09,.6)):
    d=np.hypot(u-cx,v-cy)+n3(cube,34,cx*40)*.055+n3(fine,30,cy*30)*.018; sea=np.maximum(sea,k*smooth(rad*1.18,rad*.62,d))
alb=.70+.055*n3(cube,22,11)+.035*n3(fine,45,7)+.02*n3(fine,120,9); alb=alb*(1-sea*(.50+.05*n3(cube,50,23)))
h=np.zeros((n,n))
rc=np.random.default_rng(12)
for i in range(1700):                                            # craters on the ball
    while True:
        p=rc.normal(0,1,3); p/=np.linalg.norm(p)
        if p[2]>.05: break
    rad=float(min(.075,.005*(1-rc.random())**(-.55))); cx,cy=p[0]*R0+n/2,p[1]*R0+n/2; m=int(rad*R0*2.6)+3
    x0,x1,y0,y1=max(0,int(cx)-m),min(n,int(cx)+m),max(0,int(cy)-m),min(n,int(cy)+m)
    if x1<=x0 or y1<=y0: continue
    Q=P[y0:y1,x0:x1]-p; d=np.linalg.norm(Q,axis=-1)/rad*(1+warp[y0:y1,x0:x1]*1.5); age=float(rc.random()); depth=rad*(1-.7*age)
    h[y0:y1,x0:x1]+=depth*np.where(d<1,(d*d-1)*.55+.22*d**4,.22*np.exp(-(d-1)*3.2))*smooth(2.4,1.6,d)
    if age<.10: alb[y0:y1,x0:x1]+=.11*np.exp(-((d-1)/.45)**2)*(1-.3*(d<1))
for cx,cy,rad,streak,L in((-.10,.66,.045,46,1.1),(-.33,.05,.038,30,.45),(-.62,-.22,.022,22,.3),(.36,.02,.018,18,.22)):      # young craters with rays
    p=np.array([cx,cy,math.sqrt(1-cx*cx-cy*cy)]); Q=P-p; d=np.linalg.norm(Q,axis=-1); t1=np.cross(p,[0,0,1.]); t1/=np.linalg.norm(t1); t2=np.cross(p,t1); ang=np.arctan2(Q@t2,Q@t1)
    ray=pnoise((512,),.35,streak*2.2,int(rad*1e4)); ang_i=((ang/(2*np.pi)+.5)*512+n3(fine,20,5)*3)%512; q=np.clip(map_coordinates(ray,[ang_i],order=1,mode='grid-wrap')-.4,0,3)
    alb+=.085*q*np.exp(-d/(L*.55))*smooth(rad,rad*2.2,d)*np.clip(.7+.5*n3(cube,60,31),0,1.3)+.20*np.exp(-(d/(rad*1.6))**2)
    h+=rad*.5*np.where(d<rad,(d/rad)**2-.8,.2*np.exp(-(d/rad-1)*3))
h=h+n3(fine,90,41)*.0007
gy,gx=np.gradient(h*R0); light=np.clip(1-(gx*-.55+gy*-.35)*.22,.90,1.10)
col=np.clip(alb*light*(.80+.20*zz**.5),0,1)
rgb=np.stack([col*1.0,col*.985,col*.945],-1); rgb=rgb*(1-.05*sea[...,None]*np.array([1.,.3,-.6]))
alpha=np.clip((1-rr)*R0+.5,0,1); Image.fromarray((np.clip(np.concatenate([rgb,alpha[...,None]],-1),0,1)*255+.5).astype(np.uint8),'RGBA').save(OUT+'tex/T_MG_Moon_D.png')
# lamp glow
n=256; yy,xx=np.mgrid[0:n,0:n]+.5; u=(xx-n/2)/(n/2); v=(yy-n/2)/(n/2); r=np.hypot(u,v); th=np.arctan2(v,u)
halo=.62*np.exp(-(r/.075)**2)+.30*np.exp(-(r/.24)**1.6)+.16*np.exp(-r/.33)
st=pnoise((720,),.4,70,21); st2=pnoise((720,),.3,24,22); k=(th/(2*np.pi)%1)*720; s=np.clip(map_coordinates(st,[k],order=1,mode='grid-wrap')*.5+map_coordinates(st2,[k],order=1,mode='grid-wrap')*.5,0,3)
g=(halo+.11*s*np.exp(-r/.34)*smooth(.03,.14,r))*smooth(1.,.55,r); Image.fromarray((np.clip(g,0,1)*255+.5).astype(np.uint8),'L').save(OUT+'tex/T_MG_Glow_M.png')
# ---------------- check picture of the smoke frames, moon and glow
pic=Image.new('RGB',(1000,500),(28,40,70)); sm=Image.fromarray((sheet*255).astype(np.uint8),'L').resize((500,500)); pic.paste(Image.new('RGB',(500,500),(205,205,205)),(0,0),sm)
mo=Image.open(OUT+'tex/T_MG_Moon_D.png').resize((340,340)); pic.paste(mo,(580,5),mo); gl=Image.open(OUT+'tex/T_MG_Glow_M.png').resize((150,150)); pic.paste(Image.new('RGB',(150,150),(255,205,130)),(675,348),gl)
pic.save(OUT+'tex/check_smoke_moon_glow.png'); say('textures ALLDONE; smoke edge max',float(max(sheet[::256].max(),sheet[:,::256].max())),'loop step',round(float(np.abs(sheet[768:,768:]-sheet[:256,:256]).mean()),4),'next step',round(float(np.abs(sheet[:256,256:512]-sheet[:256,:256]).mean()),4))
