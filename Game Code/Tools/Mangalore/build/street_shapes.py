"""The shapes of the things that stand in the streets, without their places: gates, poles, street lamps, transformer, fuel stations, stalls, bus stop, rubbish heaps, road boards.
Real construction (frames, plates, bolts, hinges, folds). a10, a12, a15, a17, a18 take them from here; a90_models_again.py writes their .glb files without touching any place."""
from kit import *
import colorsys
PI=math.pi; I3=np.eye(3); V3=lambda *a:np.array(a,float)
def rotz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def rotx(a): c,s=math.cos(a),math.sin(a); return np.array([[1.,0,0],[0,c,-s],[0,s,c]])
def roty(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1.,0],[-s,0,c]])
def T4(R=I3,o=(0,0,0)): return np.c_[R,np.asarray(o,float)]
def grid(m,mat,G,col=None,back=0.,uv=None):
    """surface over a grid of points (rows, columns, 3), smooth; back>0 adds the other side at that distance"""
    G=np.asarray(G,float); a,b=G.shape[:2]; du=np.gradient(G,axis=1); dv=np.gradient(G,axis=0); N=np.cross(du,dv); l=np.linalg.norm(N,axis=2)
    for r in np.flatnonzero((l<1e-12).any(1)):                                             # points that fall together (tip of an umbrella, bottom of a sack): look like the row beside them
        q=r+1 if r<a-1 and l[min(r+1,a-1)].min()>1e-12 else r-1; t=l[r]<1e-12; N[r][t]=N[q][t] if t.sum()<b else np.tile(N[q].mean(0),(b,1)); l[r]=np.linalg.norm(N[r],axis=1)
    N/=np.maximum(l,1e-12)[...,None]; i=(np.arange(b-1)+np.arange(a-1)[:,None]*b).ravel(); F=np.concatenate([np.stack([i,i+1,i+b+1],1),np.stack([i,i+b+1,i+b],1)]); c=None if col is None else np.asarray(col,float).reshape(-1,4) if np.ndim(col)>1 else col; m.put(mat,G.reshape(-1,3),F,N.reshape(-1,3),c,uv)
    if back: m.put(mat,(G-N*back).reshape(-1,3),F,-N.reshape(-1,3),c,uv)
def weld(m,mat,p,q,r=.0035,col=None):
    """uneven bead of a weld from p to q"""
    p,q=np.asarray(p,float),np.asarray(q,float); n=max(3,int(np.linalg.norm(q-p)/.006)); g=np.random.default_rng(int(abs(p.sum()*1e4))%9999); m.tube(mat,[p+(q-p)*i/n for i in range(n+1)],[r*float(g.uniform(.7,1.2)) for _ in range(n+1)],5,col,False)
def spear(m,mat,x,y,z,h=.09,col=None): m.lathe(mat,(x,y,z),[(.013,0),(.013,.010),(.0075,.016),(.0075,.024),(.0125,.030),(.0085,.036),(.0165,.052),(0,h)],8,col,soft=30)
def rosette(m,mat,c,r,col=None,y=-1):
    """cast flower in a ring, seen from both sides"""
    c=np.asarray(c,float); m.ring(mat,c,r*.93,r*.075,(0,1,0),28,8,col); m.lathe(mat,c-[0,r*.16,0],[(0,0),(r*.12,r*.01),(r*.20,r*.06),(r*.22,r*.16),(r*.20,r*.26),(r*.12,r*.31),(0,r*.32)],14,col,(0,1,0))
    for i in range(8): a=i*PI/4; d=V3(math.cos(a),0,math.sin(a)); m.tube(mat,[c+d*r*u for u in(.20,.32,.50,.70,.88)],[r*.05,r*.10,r*.15,r*.10,r*.03],8,col,False)
# ================================================================ compound gates. Colours come from the copy: G_Paint the gate, G_Accent the ornaments
PILLAR={1.15:.14,3.2:.17,4.4:.21}                                                          # so far the gate pillars reach into the width of the gate
def pressed(m,mat,x0,x1,z0,z1,y,amp=.007,pitch=.12):
    """thin steel sheet with pressed upright ribs, both sides"""
    n=max(1,round((x1-x0-.05)/pitch)); p=(x1-x0-.05)/n; X=[x0];Y=[0.]
    for i in range(n): X+=[x0+.025+p*(i+f) for f in(.26,.34,.40,.60,.66,.74)]; Y+=[0,amp*.25,amp,amp,amp*.25,0]
    X.append(x1); Y.append(0.); X,Y=np.array(X),np.array(Y); zz=(z0,z0+.03,z0+.042,z1-.042,z1-.03,z1); k=(0,0,1,1,0,0); grid(m,mat,[[(x,y-v*f,z) for x,v in zip(X,Y)] for z,f in zip(zz,k)],back=.0016)
def leaf(w,h,kind,big):
    """one leaf: hinge side at x=0, x to the free side, -y outside"""
    t=MB(1); G,A='G_Paint','G_Accent'; s=.045; z0=.06; B=lambda L,mat=G,**k:t.boxes(mat,L,**k) if len(L) else None
    B([(0,s,-.02,.02,z0,h),(w-s,w,-.02,.02,z0,h)],r=.006); B([(s,w-s,-.02,.02,z0,z0+.04),(s,w-s,-.02,.02,h-.045,h)],r=.006,flat='rl')
    for x,sx in((s,1),(w-s,-1)):
        for z in(z0+.04,h-.045): weld(t,G,(x+sx*.001,-.0195,z),(x+sx*.001,.0195,z)); weld(t,G,(x+sx*.0005,-.0205,z-(.034 if z<.5 else 0)),(x+sx*.0005,-.0205,z+(.0 if z<.5 else .038)),.0028)
    B([(-.004+0,.049,-.024,.024,h-.001,h+.004)] if kind in(1,2,4) else [],r=.0015); B([(w-.049,w+.004,-.024,.024,h-.001,h+.004)] if kind in(1,2,4) else [],r=.0015)
    zi,ztop=z0+.04,h-.045; xs=np.linspace(s,w-s,max(3,round((w-2*s)/.115))+1)[1:-1]
    def bars(X,a,b): B([(v-.0075,v+.0075,-.0075,.0075,a,b) for v in X],flat='tb',r=.0025)
    def rail_(z): B([(s,w-s,-.015,.015,z-.015,z+.015)],flat='rl')
    if kind in(0,3): [spear(t,A,v,0,h) for v in np.linspace(.03,w-.03,max(3,int(w/.17)+1))]
    if kind==0:
        za,zb=h*.35,h*.72; [rail_(z) for z in(za,zb,zb+.115)]; bars(xs,zi,za-.015); bars(xs,za+.015,zb-.015); bars(xs,zb+.13,ztop); e=np.concatenate([[s],xs,[w-s]])
        for a,b in zip(e,e[1:]): t.ring(A,((a+b)/2,0,zb+.0575),.0375,.0055,(0,1,0),14,5)
        for v in xs[::2]: t.lathe(A,(v,0,(za+zb)/2-.03),[(.0095,0),(.017,.012),(.0185,.03),(.017,.048),(.0095,.06)],10)
    if kind in(1,4):
        zs=h*.45 if kind==1 else ztop; pressed(t,G,s-.002,w-s+.002,zi-.002,zs,-.003)
        for a,b,c,d in((s,w-s,zi,zi+.022),(s,w-s,zs-.022,zs),(s,s+.022,zi+.022,zs-.022),(w-s-.022,w-s,zi+.022,zs-.022)): B([(a,b,-.0085,-.0035,c,d)],r=.0012)
        for i in range(max(3,int(w/.16))): x=s+.03+(w-2*s-.06)*i/(max(3,int(w/.16))-1); [t.lathe(G,(x,-.0085,z),[(.0055,0),(.0045,.0025),(0,.0035)],8,ax=(0,-1,0)) for z in(zi+.011,zs-.011)]
    if kind==1: rail_(h*.5); bars(xs,h*.5+.015,ztop); B([(s,w-s,-.0085,.0085,h*.5+.16,h*.5+.176)],flat='rl'); [t.ring(G,((a+b)/2,0,h*.5+.0875),.05,.0055,(0,1,0),14,5) for a,b in zip(np.concatenate([[s],xs]),np.concatenate([xs,[w-s]]))]
    if kind==2:
        k=int((h-.2)/.13); B([(s,w-s,-.0125,.0125,.12+i*.13,.20+i*.13) for i in range(k)],flat='rl',r=.0045)
        for i in range(k):
            for x in(s+.001,w-s-.001): weld(t,G,(x,-.0135,.125+i*.13),(x,-.0135,.195+i*.13),.0025)
        if w>.9: B([(w/2-.018,w/2+.018,.0125,.0185,zi,ztop)],r=.0015)
    if kind==3:
        rail_(h*.5); a,b=w*.3,w*.7; bars([v for v in xs if v<a-.03 or v>b+.03],zi,ztop); B([(v-.0125,v+.0125,-.0125,.0125,zi,ztop) for v in(a,b)],flat='tb',r=.004); B([(a+.0125,b-.0125,-.0015,.0015,zi,ztop)]); r=min(.105,(b-a)/2-.03)
        for f in(.3,.55,.8): z=h*f; rosette(t,A,(w/2,-.004,z),r); [weld(t,G,(w/2+sx*(r+.004),-.003,z),(w/2+sx*(r+.012),-.003,z),.003) for sx in(-1,1)]
    if kind==4:
        nb=5
        for i in range(nb): x=w*(i+.5)/nb; t.boxes(A,[(x-.018,x+.018,-.019,-.007,.2,h*.88)],r=.004); [t.lathe(A,(x,-.0125,z),[(.024,-.012),(.024,.012)],12) for z in()]; t.plate(A,[(.018*math.cos(q),.018*math.sin(q)) for q in np.linspace(0,PI,9)],-.019,-.007,M=np.array([[1.,0,0,x],[0,0,1,0],[0,1,0,h*.88]]) if False else T4(np.array([[1.,0,0],[0,0,-1],[0,1,0]]),(x,-.026,h*.88)),c=.003)
        B([(s,w-s,.0,.022,h*.5-.012,h*.5+.012)],flat='rl')
    if big: x=w-.16; t.cyl(G,(x,.012,.040),(x,.040,.040),.038,18); t.boxes(G,[(x-.022,x+.022,.006,.011,.03,z0+.03),(x-.022,x+.022,.041,.046,.03,z0+.03),(x-.022,x+.022,.006,.046,z0+.03,z0+.036)],r=.001); t.cyl(G,(x,.0,.040),(x,.052,.040),.007,8)
    return t
def hinge_lug(m,x0,x1,z,mat='G_Paint',sx=1):
    """flat iron out of the pillar with the eye and pin of the hinge at x1"""
    a,b=sorted((x0,x1-sx*.012)); m.boxes(mat,[(a,b,-.019,.019,z-.004,z+.004)],r=.0015); m.cyl(mat,(x1,0,z-.052),(x1,0,z-.018),.0135,14); m.cyl(mat,(x1,0,z-.016),(x1,0,z+.016),.0135,14); m.cyl(mat,(x1,0,z+.018),(x1,0,z+.052),.0135,14); m.lathe(mat,(x1,0,z+.050),[(.0075,0),(.0075,.008),(.010,.010),(.010,.016),(.006,.020),(0,.021)],12)
def gate(w,h,kind,seed,opened=0.):
    m=MB(seed); n=2 if w>2 else 1; px=PILLAR.get(w,.17); G='G_Paint'; piv=px+.013; gap=.016; x1=w/2-.007 if n==2 else w-.02-px-.014; lw=x1-(piv+gap); zl=h*.52 if h>1.4 else h*.58
    for q in range(n):
        t=leaf(lw,h,kind,w>4)
        for z in(.06+.22,h-.27): t.boxes(G,[(-gap,.13,-.0265,-.0205,z-.010,z+.010),(-gap,.10,.0205,.0265,z-.010,z+.010)],r=.0015); [t.bolt((x,-.0265,z),(0,-1,0),.0045,G) for x in(.022,.105)]
        # handle on both sides, sliding bolt outside, upright bolt inside
        xh=lw-.085 if n==2 else lw-.0225; [t.tube(G,[(lw-.0225,sy*.019,zl-.20),(lw-.0225,sy*.062,zl-.19),(lw-.0225,sy*.062,zl-.06),(lw-.0225,sy*.019,zl-.05)],.0065,8,bend=.016) for sy in(-1,1)]
        if q==0:
            L=.085 if n==2 else .045; t.cyl(G,(lw-.26,-.034,zl),(lw+L,-.034,zl),.0075,10); t.boxes(G,[(lw-.225,lw-.004,-.0255,-.0205,zl-.022,zl+.022)],r=.0015); t.tube(G,[(lw-.17,-.034,zl),(lw-.17,-.060,zl-.004),(lw-.17,-.064,zl-.060)],.006,8,bend=.012)
            for x in(-.205,-.10,-.02): t.tube(G,[(lw+x,-.024,zl-.017),(lw+x,-.043,zl-.015),(lw+x,-.043,zl+.015),(lw+x,-.024,zl+.017)],.0045,5,bend=.012,k=2,cap=False)
            t.boxes(G,[(lw-.194,lw-.146,-.071,-.053,zl-.118,zl-.070)],r=.005); t.tube(G,[(lw-.184,-.062,zl-.072),(lw-.184,-.062,zl-.034),(lw-.156,-.062,zl-.034),(lw-.156,-.062,zl-.072)],.0038,8,bend=.013,cap=False)
        elif True:
            t.boxes(G,[(lw-.10,lw-.004,-.0255,-.0205,zl-.022,zl+.022)],r=.0015); [t.tube(G,[(lw+x,-.024,zl-.017),(lw+x,-.043,zl-.015),(lw+x,-.043,zl+.015),(lw+x,-.024,zl+.017)],.0045,5,bend=.012,k=2,cap=False) for x in(-.03,-.075)]
            t.cyl(G,(lw-.0225,.032,.012),(lw-.0225,.032,.50),.0075,10); t.tube(G,[(lw-.0225,.032,.50),(lw-.0225,.034,.53),(lw-.0225,.075,.535)],.0075,10,bend=.02); t.boxes(G,[(lw-.04,lw-.005,.020,.0445,z,z+.022) for z in(.13,.40)],r=.002)
        th=opened*(1 if q==0 else -1); sx=1 if q==0 else -1; R=rotz(th)@np.diag([sx,1.,1.]); o=V3(sx*(-w/2+piv),0,0); m.turned(t,R=R,o=o+R@V3(gap,0,0))
        for z in(.06+.22,h-.27): hinge_lug(m,sx*-w/2,sx*(-w/2+piv),z,sx=sx)
    if n==1: x=w/2; m.boxes(G,[(x-.02-px-.004,x-.02,-.019,.019,zl-.012,zl-.006),(x-.02-px-.006,x-.02-px+.004,-.045,.019,zl-.020,zl+.020)],r=.0015)
    return m
GATES=[(w,kd,op) for w in(1.15,3.2,4.4) for kd in range(5) for op in((0.,1.25) if kd<3 else (0.,))]
def gates_glb(fn):
    G_=GLB(); T=[]
    for i,(w,kd,op) in enumerate(GATES): m=gate(w,{1.15:1.25,3.2:1.5,4.4:1.9}[w],kd,kd,op); G_.add(f'SM_Gate_{i:02d}',m.merged(order=['G_Paint','G_Accent'])); T.append(m.tris())
    G_.save(fn); return T

# ================================================================ electric poles, street lamps, transformer (front = -y, the wires run along y at x of LT / HT / CB)
LT=[(.17,7.75),(.17,7.45),(.17,7.15),(.17,6.85)]; HT=[(-.85,9.35),(0.,9.62),(.85,9.35)]
def width_at(z,h,b,t): f=np.clip((z+.5)/(h+.5),0,1); return b[0]+(t[0]-b[0])*f,b[1]+(t[1]-b[1])*f
def psc(m,h,b=(.27,.17),t=(.17,.12)):
    """cast concrete pole, a little thinner at the top, edges broken, with the earth wire and small holes of the mould"""
    C=[[[(sx*b[0]/2 if k==0 else sx*t[0]/2,sy*b[1]/2 if k==0 else sy*t[1]/2,-.5 if k==0 else h) for k in(0,1)] for sy in(-1,1)] for sx in(-1,1)]; m.hexa('P_Concrete',C,.018,col=[float(m.r.random()),0,0,1])
    w=lambda z:width_at(z,h,b,t); zz=np.linspace(-.3,h-.4,9); m.tube('P_Rust',[(w(z)[0]/2-.03+.006*math.sin(z*5),w(z)[1]/2+.004,z) for z in zz],.004,6)
    for z in np.arange(1.0,h-1.2,1.5): d=w(z)[1]/2; [m.lathe('P_Rust',(.02,sy*(d-.0005),z),[(.011,0),(.008,.0008),(0,.0008)],10,ax=(0,sy,0)) for sy in(-1,1)]
def clamp(m,h,b,t,z,hh=.05,mat='P_Rust',th=.006):
    """flat iron band round a pole with its two bolts"""
    w,d=width_at(z,h,b,t); w,d=w/2+.001,d/2+.001; m.boxes(mat,[(-w-th,w+th,-d-th,-d,z-hh/2,z+hh/2),(-w-th,w+th,d,d+th,z-hh/2,z+hh/2),(-w-th,-w,-d,d,z-hh/2,z+hh/2),(w,w+th,-d,d,z-hh/2,z+hh/2)],r=.0013); [m.bolt((sx*(w-.03),-d-th,z),(0,-1,0),.007,mat) for sx in(-1,1)]
def shackle(m,x,z,dx=0.):
    """spool insulator on its bolt in a U of flat iron, the wire lies in the groove (wire along y)"""
    m.lathe('P_Insulator',(x,-.035,z),[(0,0),(.028,0),(.035,.006),(.035,.020),(.024,.030),(.024,.040),(.035,.050),(.035,.064),(.028,.07),(0,.07)],14,ax=(0,1,0)); m.cyl('P_Rust',(x,-.058,z),(x,.058,z),.0055,8)
    for sy in(-1,1): a,b=sorted((sy*.040,sy*.044)); m.boxes('P_Rust',[(min(x-dx,x+.022),max(x-dx,x+.022),a,b,z-.014,z+.014)],r=.001)
def pin_insulator(m,x,z,y=0.):
    """brown porcelain with three skirts on a steel pin"""
    m.cyl('P_Rust',(x,y,z-.10),(x,y,z+.02),.009,10); m.lathe('P_Rust',(x,y,z-.022),[(.019,0),(.019,.012),(.013,.016)],6,soft=1); m.lathe('P_Insulator',(x,y,z),[(.028,.0),(.044,.004),(.046,.012),(.034,.030),(.030,.034),(.050,.040),(.052,.047),(.036,.066),(.031,.070),(.058,.076),(.060,.083),(.042,.102),(.027,.108),(.022,.112),(.022,.120),(.030,.126),(.026,.138),(0,.142)],18,soft=48)
def lamp(m,z,x,ln=1.4,pw=.10):
    """bracket arm and flat street light; the shining side stays where it was"""
    a,b=V3(0,0,z),V3(x*ln,0,z+.35); m.tube('P_Galv',[V3(x*pw*.5,0,z-.04),V3(x*pw*1.2,0,z+.015),a+(b-a)*.55+[0,0,.05],b+[0,0,.0]],.024,14,bend=.35); u0,u1=sorted((x*ln,x*(ln+.5))); s=1 if x>0 else -1; X=lambda f:x*(ln+f)
    G=[]
    for f,hw,zt in((.0,.030,.386),(.03,.055,.392),(.10,.075,.392),(.18,.088,.388),(.40,.090,.374),(.47,.080,.366),(.50,.060,.358)): G.append([(X(f),yy*hw,z+zz) for yy,zz in((-1.,.336),(-1.,zt-.022),(-.86,zt-.006),(-.5,zt),(0,zt+.002),(.5,zt),(.86,zt-.006),(1.,zt-.022),(1.,.336))])
    grid(m,'P_Galv',G if s<0 else [g[::-1] for g in G]); P=np.array([g[0] for g in G]+[g[-1] for g in G[::-1]]); m.put('P_Galv',P,[(0,i,i+1) for i in range(1,len(P)-1)],(0,0,-1))
    for f,g_ in((0,G[0]),(.5,G[-1])): Q=np.array(g_); m.put('P_Galv',Q,[(0,i,i+1) for i in range(1,len(Q)-1)],(-s if f==0 else s,0,0))
    for i in range(7): f=.16+i*.034; m.boxes('P_Galv',[(min(X(f),X(f)+x*.008),max(X(f),X(f)+x*.008),-.070,.070,z+.372,z+.396-.0012*i)],r=.0015,flat='b')
    m.cyl('P_Galv',(X(-.06),0,z+.350),(X(.03),0,z+.350),.031,16); [m.bolt((X(-.02),.030,z+.35+dz),(0,1,0),.004) for dz in(-.012,.012)]
    a,b=sorted((x*(ln+.05),x*(ln+.46))); m.boxes('P_Light',[(a,b,-.07,.07,z+.318,z+.33)],col=[1.,.93,.78,1],r=.003); m.boxes('P_Galv',[(a-.012,b+.012,yy0,yy1,z+.320,z+.338) for yy0,yy1 in((-.082,-.0705),(.0705,.082))],r=.002)
def cable_coil(m,x,y,z,R=.17,n=3,ax=(1,0,0)):
    """spare loops of cable, tied together (in P_Paint: P_Cable grows with the distance and would make a black disc of them)"""
    BK=[.012,.012,.013,1]
    g=np.random.default_rng(int(z*100)); a=np.asarray(ax,float)
    for i in range(n): m.ring('P_Paint',(x+a[0]*.02*i,y+a[1]*.02*i,z+float(g.uniform(-.02,.02))),R*float(g.uniform(.86,1.08)),.0085,a+[float(g.uniform(-.12,.12)),float(g.uniform(-.12,.12)),float(g.uniform(-.1,.1))],22,6,BK)
    m.tube('P_Paint',[(x-a[0]*.02,y-a[1]*.02,z+R*.96),(x+a[0]*.06,y+a[1]*.06,z+R*.96)],.021,8,BK)
def number_plate(m,h,b,t,z0,z1,w,col):
    d=width_at((z0+z1)/2,h,b,t)[1]/2; m.boxes('P_Paint',[(-w/2,w/2,-d-.012,-d-.009,z0,z1)],col=col,r=.001); [clamp(m,h,b,t,z,.018,th=.0085) for z in(z0+.05,z1-.05)]
    for i,(u,v) in enumerate(((-.25,.62),(.05,.62),(.32,.62),(-.12,.28),(.18,.28))): m.boxes('P_Paint',[(w*u-.012,w*u+.012,-d-.0128,-d-.012,z0+(z1-z0)*v-.035,z0+(z1-z0)*v+.035)],col=[.02,.02,.02,1])
def box_on_pole(m,z0,z1,y1,w=.34,dp=.18,mat='P_Galv',cable=('P_Cable',None)):
    """switch box: folded sheet with a door, hinges, lock, rain hood, cable pipes"""
    x=w/2; y0=y1-dp; m.boxes(mat,[(-x,x,y0+.012,y1,z0,z1)],r=.006); m.boxes(mat,[(-x+.006,x-.006,y0,y0+.012,z0+.006,z1-.03)],r=.004); C=[[[(sx*(x+.012),yy,z1-.012+dz+(.022 if yy>y0 else 0)) for dz in(0,.006)] for yy in(y0-.03,y1)] for sx in(-1,1)]; m.hexa(mat,C,.001)
    for z in(z0+.07,z1-.10): m.cyl(mat,(-x+.002,y0-.003,z-.025),(-x+.002,y0-.003,z+.025),.006,8)
    m.boxes(mat,[(x-.055,x-.030,y0-.010,y0,(z0+z1)/2-.03,(z0+z1)/2+.03)],r=.003); m.cyl(mat,(x-.042,y0-.016,(z0+z1)/2),(x-.042,y0-.010,(z0+z1)/2),.009,10)
    for i in range(4): m.boxes(mat,[(-x+.05,x-.12,y0-.003,y0,z1-.12-i*.018,z1-.112-i*.018)],r=.001)
    for xx in(-.07,.03): m.tube(cable[0],[(xx,y1-dp*.4,z0+.01),(xx,y1-dp*.4,z0-.25),(xx*.6,y1-.01,z0-.6),(xx*.6,y1-.005,.02)],.013,8,cable[1],bend=.15)
def pole(k,lmp):
    m=MB(k*7+lmp); R='P_Rust'
    if k==1:
        h,b,t=9.6,(.32,.2),(.2,.14); psc(m,h,b,t); d=width_at(9.28,h,b,t)[1]/2                                            # 11 kV: channel arm, two stays, three insulators
        m.boxes(R,[(-1.,1.,-d-.060,-d-.054,9.24,9.33),(-1.,1.,-d-.054,-d-.004,9.324,9.33),(-1.,1.,-d-.054,-d-.004,9.24,9.246)],r=.0013); clamp(m,h,b,t,9.285,.05); [m.bolt((sx*.07,-d-.060,9.285),(0,-1,0),.009,R) for sx in(-1,1)]
        for sx in(-1,1): m.hexa(R,[[[(sx*(.10+f*.38)+u,-d-.066+v,8.72+f*.55) for f in(0,1)] for v in(0,.006)] for u in(-.02,.02)],.001); m.bolt((sx*.10,-d-.066,8.735),(0,-1,0),.007,R); m.bolt((sx*.47,-d-.066,9.262),(0,-1,0),.007,R)
        clamp(m,h,b,t,8.735,.045)
        for x,z in HT: pin_insulator(m,x,z-.02+(.0 if x else -.0),-d-.03 if x else 0.)
        m.boxes(R,[(-.03,.03,-.03,.03,9.5,9.506)],r=.001); clamp(m,h,b,t,9.50,.04)
    elif k==2:
        h,b,t=8.4,(.17,.17),(.11,.11); P=[(.085,-.5),(.085,2.93),(.080,2.97),(.070,3.0),(.070,5.73),(.064,5.77),(.055,5.8),(.055,8.36),(.058,8.365),(.058,8.39),(.035,8.40),(0,8.405)]; m.lathe(R,(0,0,0),P,20); [m.lathe(R,(0,0,z),[(r_,0),(r_+.012,.006),(r_+.012,.05),(r_,.056)],18) for z,r_ in((.0,.085),(2.88,.085),(5.68,.070))]
        m.boxes(R,[(-.35,.35,-.080,-.074,7.95,8.02),(-.35,.35,-.074,-.030,8.014,8.02)],r=.0013); m.ring(R,(0,0,7.985),.062,.006,(0,0,1),20,6); [m.bolt((sx*.09,-.08,7.985),(0,-1,0),.008,R) for sx in(-1,1)]
    else: h,b,t=8.4,(.27,.17),(.17,.12); psc(m,h,b,t)
    for _,z in LT:                                                                    # four low wires on spools at the right side
        w,d=width_at(z,h,b,t); m.boxes(R,[(-.05,.16,yy-.003,yy+.003,z-.03,z) for yy in(-d/2-.004,d/2+.004)],r=.001); shackle(m,.17,z+.02,.03); m.boxes(R,[(.140,.150,-d/2-.004,d/2+.004,z-.03,z+.034)],r=.001)
        if k==2: m.ring(R,(0,0,z-.015),t[0]/2+.006,.006,(0,0,1),18,5)
        else: [m.bolt((sx,-d/2-.007,z-.015),(0,-1,0),.006,R) for sx in(-.035,.10)]
    if k==2: m.lathe('P_Paint',(0,0,1.7),[(.0855,0),(.0875,.002),(.0875,.298),(.0855,.30)],20,[.45,.33,.03,1]); [m.boxes('P_Paint',[(-.045+i*.032,-.025+i*.032,-.0885,-.080,1.80,1.88)],col=[.02,.02,.02,1]) for i in range(3)]; m.boxes('P_Paint',[(-.12,.12,-.095,-.088,1.7,1.72)],col=[.45,.33,.03,1]) if False else None
    else: number_plate(m,h,b,t,1.7,2.05,.26 if k in(0,1) else .22,[.45,.33,.03,1] if k!=3 else [.5,.5,.48,1])
    r=m.r; w,d=width_at(5.9,h,b,t); m.tube('P_Cable',[(.05,d/2+.03,5.4),(.09,d/2+.035,5.6),(.10,d/2+.04,6.0),(.09,d/2+.04,6.35)],[.018,.045,.05,.016],10); cable_coil(m,-.02,d/2+.05,5.72,.18,4,(0,1,0)); [m.tube('P_Cable',[(x0,d/2+.03,z0),((x0+x1)/2,d/2+.055,z0+.03),(x1,d/2+.05,z0-.02)],.014,6,bend=.1,cap=False) for x0,x1,z0 in((-.2,.22,5.95),(-.16,.2,5.7),(-.22,.18,6.12))]; m.boxes('P_Paint',[(-.10,.02,d/2+.01,d/2+.075,6.16,6.34)],col=[.02,.02,.02,1],r=.008)
    if (k,lmp) in((0,1),(3,0),(3,1)): d2=width_at(1.4,h,b,t)[1]/2; box_on_pole(m,1.15,1.65,-d2-.012); [clamp(m,h,b,t,z,.03) for z in(1.25,1.55)]
    if lmp: z=5.2 if k!=1 else 6.4; lamp(m,z,-1.,1.5,width_at(z,h,b,t)[0]); [clamp(m,h,b,t,zz,.03) if k!=2 else m.ring(R,(0,0,zz),width_at(zz,h,b,t)[0]/2+.004,.006,(0,0,1),18,5) for zz in(z-.05,z+.05)]
    return m
def transformer():
    m=MB(3); C,R,P,I='P_Concrete','P_Rust','P_Paint','P_Insulator'; gy=[.17,.19,.20,1]; gd=[.15,.17,.18,1]; BK=[.02,.02,.022,1]; h=8.6
    for sx in(-1,1):                                                                  # two poles, channels between them
        x=sx*1.39; m.hexa(C,[[[(x+u*(.11 if k==0 else .085),v*(.10 if k==0 else .075),-.5 if k==0 else h) for k in(0,1)] for v in(-1,1)] for u in(-1,1)],.016,col=[.5,0,0,1]); m.tube(R,[(x-sx*.03,.103-.0025*i,-.3+i*1.05) for i in range(8)],.004,6)
        for z in(3.0,3.10,6.24,7.85): m.boxes(R,[(x-.12,x+.12,-.112,-.106,z-.025,z+.025),(x-.12,x+.12,.106,.112,z-.025,z+.025),(x-.12,x-.114,-.106,.106,z-.025,z+.025),(x+.114,x+.12,-.106,.106,z-.025,z+.025)],r=.0013)
    def channel(y0,y1,z0,z1,x0=-1.7,x1=1.7):
        o=1 if y1>0 else -1; ya,yb=(y0,y0+.007) if o<0 else (y1-.007,y1); m.boxes(R,[(x0,x1,ya,yb,z0,z1),(x0,x1,min(y0,ya),max(y1,yb),z1-.007,z1),(x0,x1,y0,y1,z0,z0+.007)],r=.0014)
    channel(-.5,-.42,3.0,3.1); channel(.42,.5,3.0,3.1)
    for z0,z1 in((7.8,7.9),(6.2,6.28)): channel(-.19,-.12,z0,z1); channel(.12,.19,z0,z1); [m.cyl(R,(sx*1.52,-.21,(z0+z1)/2),(sx*1.52,.21,(z0+z1)/2),.008,8) for sx in(-1,1)]
    for x in np.linspace(-1.2,1.15,5): m.boxes(R,[(x,x+.08,-.5,.5,3.1,3.107),(x,x+.007,-.5,.5,3.107,3.16)],r=.0014)
    for sx in(-1,1): [m.cyl(R,(sx*1.62,sy*.46,3.05),(sx*1.18,sy*.46,3.05),.009,8) for sy in(-1,1)]; m.hexa(R,[[[(sx*(1.27-f*.55)+u,sy*.46+v,2.45+f*.56) for f in(0,1)] for v in(-.004,.004)] for u in(-.03,.03) for sy in(-1,)],.001)
    # tank with stiffened walls, lid with bolts, cooling fins on both long sides
    T=MB(4); T.plate(P,[(.62-.05+.05*math.cos(a),.40-.05+.05*math.sin(a)) for a in np.linspace(0,PI/2,5)]+[(-.57+.05*math.cos(a),.35+.05*math.sin(a)) for a in np.linspace(PI/2,PI,5)]+[(-.57+.05*math.cos(a),-.35+.05*math.sin(a)) for a in np.linspace(PI,1.5*PI,5)]+[(.57+.05*math.cos(a),-.35+.05*math.sin(a)) for a in np.linspace(1.5*PI,2*PI,5)],3.20,4.35,gy,c=.006,soft=True); m.turned(T)
    m.boxes(P,[(-.70,.70,-.46,.46,4.35,4.362),(-.70,.70,-.46,.46,4.368,4.382)],col=gy,r=.002); [m.bolt((x,sy*.435,4.382),(0,0,1),.008,P,gd) for x in np.linspace(-.64,.64,11) for sy in(-1,1)]; [m.bolt((sx*.675,y,4.382),(0,0,1),.008,P,gd) for y in np.linspace(-.33,.33,6) for sx in(-1,1)]
    m.boxes(P,[(-.60,.60,sy*.29-.04,sy*.29+.04,3.107,3.20) for sy in(-1,1)],col=gd); [m.cyl(R,(sx*.45,sy*.24,3.15),(sx*.45,sy*.34,3.15),.045,16) for sx in(-1,1) for sy in(-1,1)]
    for sy in(-1,1):
        for x in np.linspace(-.52,.52,12): a,b=sorted((sy*.40,sy*.56)); m.plate(P,[(a,3.42),(b-(.0 if sy>0 else .0),3.45),(b,4.10),(a,4.16)] if sy>0 else [(a,3.45),(b,3.42),(b,4.16),(a,4.10)],-.006,.006,gd,M=np.array([[0,0,1.,x],[1,0,0,0],[0,1,0,0]]),c=.002)
        for z in(3.46,4.09): m.cyl(P,(-.55,sy*.50,z),(.55,sy*.50,z),.022,12,col=gd)
    # conservator with sight glass, pipe and breather
    m.lathe(P,(-.55,0,4.72),[(0,0),(.09,.004),(.125,.02),(.13,.04),(.13,1.06),(.125,1.08),(.09,1.096),(0,1.10)],24,gy,(1,0,0)); m.boxes(P,[(x-.02,x+.02,-.10,.10,4.382,4.62) for x in(-.35,.35)],col=gd); m.tube(P,[(.2,0,4.60),(.2,.0,4.50),(.2,.12,4.46),(.2,.12,4.38)],.018,10,gd,bend=.04); m.lathe(P,(-.552,0,4.72),[(.05,0),(.05,-.012),(.04,-.014)][::-1],16,[.5,.5,.5,1],(1,0,0)); m.tube(P,[(-.45,.10,4.68),(-.45,.44,4.66),(-.45,.47,4.2)],.010,8,gd,bend=.05); m.lathe(P,(-.45,.47,4.02),[(0,0),(.03,.005),(.034,.02),(.034,.15),(.028,.17),(0,.175)],14,[.25,.10,.04,1])
    def bushing(x,y,z,l,r,n,lean=(0,0,1)):
        p=[(r*.9,0)]
        for i in range(n): a=l*(i+.15)/n; p+=[(r*.62,a),(r,a+l*.18/n),(r*.98,a+l*.30/n),(r*.62,a+l*.62/n)]
        p+=[(r*.55,l),(r*.30,l+.01),(r*.30,l+.05),(0,l+.055)]; m.lathe(I,(x,y,z),p,16,ax=lean,soft=48)
    for x in(-.4,0,.4): bushing(x,-.22,4.382,.42,.062,6,(x*.12,-.18,1.)); [m.cyl(R,(x*1.02,-.22,4.37),(x*1.02,-.22,4.395),.05,14)]
    for x in(-.36,-.12,.12,.36): bushing(x,.26,4.382,.14,.045,2)
    # fuses and arresters on the upper channels, jumper wires down to the bushings
    for x in(-.8,0,.8):
        pin_insulator(m,x,7.92,-.155); pin_insulator(m,x,7.92,.155); m.cyl(P,(x,-.155,8.06),(x,.155,8.06),.006,6,col=BK); bushing(x,-.155,6.28,.30,.05,5); bushing(x,.155,6.28,.30,.05,5); m.cyl(P,(x,-.155,6.63),(x,.155,6.63),.012,8,col=[.35,.33,.28,1]); m.tube(P,[(x,-.155,6.63),(x*.8,-.32,6.0),(x*.55,-.36,5.3),(x*.5*1.02,-.30,4.86)],.007,6,BK,bend=.3); m.tube(P,[(x,.155,6.64),(x*1.05,.19,7.1),(x,.155,7.94)],.007,6,BK,bend=.3)
    # low tension box on its own legs, cables from the transformer
    B=MB(6); box_on_pole(B,1.0,2.1,-.45,1.0,.30,cable=(P,BK)); m.turned(B); m.boxes(R,[(sx*.46-.02,sx*.46+.02,y-.02,y+.02,-.1,1.0) for sx in(-1,1) for y in(-.72,-.48)],flat='tb'); m.boxes(R,[(-.44,.44,y-.015,y+.015,.35,.38) for y in(-.72,-.48)],flat='rl'); m.boxes(C,[(sx*.46-.12,sx*.46+.12,-.80,-.40,-.2,.08) for sx in(-1,1)],col=[.5,0,0,1])
    for i,x in enumerate((-.36,-.12,.12,.36)): m.tube(P,[(x,.26,4.55),(x,.62,4.5),(x*.5+.75,.60,3.4),(x*.3+.72,.1,2.6),(x*.3+.30,-.50,2.3),(x*.3+.30,-.52,2.09)],.016,8,BK,bend=.25)
    # danger plate, plate with the numbers
    for z,x in((2.55,-1.39),(2.55,1.39)): m.boxes(P,[(x-.10,x+.10,-.128,-.124,z,z+.25)],col=[.62,.60,.55,1],r=.001); m.plate(P,[(-.055,0),(.055,0),(0,.095)],0,.001,[.45,.02,.015,1],M=np.array([[1.,0,0,x],[0,0,-1,-.128],[0,1,0,z+.11]]),c=0); m.boxes(P,[(x-.075,x+.075,-.1288,-.128,z+.03+i*.03,z+.045+i*.03) for i in range(2)],col=[.45,.02,.015,1])
    m.boxes(P,[(.18,.42,-.405,-.402,3.78,3.96)],col=[.55,.55,.52,1],r=.001); return m
def street_lamp(arms):
    """hot dip galvanised lamp pole: eight sides, foot plate with anchor bolts and gussets, service door, one or two arms"""
    m=MB(5); G='P_Galv'; r=lambda z:.095-.045*z/9.; n=8; a=np.linspace(0,2*PI,n+1)+PI/8
    for z0,z1 in((.30,4.5),(4.5,9.)):
        for i in range(n):
            A,B=a[i],a[i+1]; P=np.array([(r(z0)*math.cos(A),r(z0)*math.sin(A),z0),(r(z0)*math.cos(B),r(z0)*math.sin(B),z0),(r(z1)*math.cos(B),r(z1)*math.sin(B),z1),(r(z1)*math.cos(A),r(z1)*math.sin(A),z1)]); f=.80; nn=lambda t:(math.cos(t),math.sin(t),0); mid=(A+B)/2; Q=[P[0]*[1,1,1]]
            U=lambda t,z:(r(z)*((1-t)*math.cos(A)+t*math.cos(B)),r(z)*((1-t)*math.sin(A)+t*math.sin(B)),z); V_=np.array([U(t,z) for z in(z0,z1) for t in(0,.13,.87,1)]); NN=[nn(q) for _ in(0,1) for q in(A,mid,mid,B)]; m.put(G,V_,[(j,j+1,j+5) for j in range(3)]+[(j,j+5,j+4) for j in range(3)],NN,None,[(t*.07+i*.07,z) for z in(z0,z1) for t in(0,.13,.87,1)])
    m.boxes('P_Concrete',[(-.25,.25,-.25,.25,-.5,.28)],r=.02); m.boxes(G,[(-.19,.19,-.19,.19,.292,.310)],r=.004); m.boxes('P_Concrete',[(-.17,.17,-.17,.17,.27,.295)])
    for sx in(-1,1):
        for sy in(-1,1): x,y=sx*.15,sy*.15; m.cyl(G,(x,y,.28),(x,y,.375),.011,10); m.lathe(G,(x,y,.310),[(.027,0),(.027,.003),(0,.003)],14); m.lathe(G,(x,y,.313),[(.0195,0),(.0195,.016),(.017,.019),(0,.019)],6,soft=1); m.lathe(G,(x,y,.335),[(.0195,0),(.0195,.016),(.017,.019),(0,.019)],6,soft=1)
    for i in range(4): c,s=math.cos(i*PI/2),math.sin(i*PI/2); m.hexa(G,[[[(c*(.088+f*u)-s*w,s*(.088+f*u)+c*w,.310+k*(.13 if f==0 else .02)) for k in(0,1)] for w in(-.005,.005)] for f,u in((0,0.),(1,.085))],.0012)
    m.boxes('P_Paint',[(-.047,.047,-.0985,-.080,.9,1.35)],col=[.35,.35,.34,1],r=.004); [m.cyl('P_Paint',(-.049,-.097,z),(-.049,-.097,z+.04),.005,8,col=[.3,.3,.3,1]) for z in(.96,1.25)]; m.cyl('P_Paint',(.03,-.100,1.12),(.03,-.0975,1.12),.009,8,col=[.05,.05,.05,1]); m.boxes('P_Paint',[(-.045,.045,-.094,-.091,2.0,2.10)],col=[.45,.33,.03,1],r=.001)
    m.lathe(G,(0,0,8.98),[(r(9.)+.012,0),(r(9.)+.012,.05),(.040,.075),(.018,.085),(0,.088)],16); m.lathe(G,(0,0,8.62),[(r(8.7)+.003,0),(r(8.7)+.014,.006),(r(8.7)+.014,.19),(r(8.7)+.003,.196)],16); [m.bolt((0,-r(8.7)-.012,8.62+d),(0,-1,0),.006) for d in(.05,.15)]
    for s in arms: lamp(m,8.75,s,1.9,.10)
    return m
def poles_glb(fn):
    O=['P_Concrete','P_Rust','P_Insulator','P_Paint','P_Cable','P_Galv','P_Light']; G=GLB(); T={}
    for n,m in [(f'SM_Pole_{k}_{l}',pole(k,l)) for k in range(4) for l in(0,1)]+[('SM_Transformer',transformer()),('SM_Lamp_Single',street_lamp((1,))),('SM_Lamp_Double',street_lamp((1,-1)))]: G.add(n,m.merged()); T[n]=m.tris()
    G.save(fn); return T

# ================================================================ fruit stalls, bus stop, rubbish. Colours sit in the points
hsv=lambda h,s,v:[c**2.2 for c in colorsys.hsv_to_rgb(h%1,s,v)]+[1.]
def umbrella(m,x,y,z,r,cols,g,ribs=8):
    """market umbrella: cloth sags between the ribs, hanging edge, ribs and stays, pole in two pieces with a pin"""
    top=.62; n=ribs*6; t=np.linspace(0,2*PI,n+1); rr=np.linspace(0,1,7); zr=lambda f:z+top*(1-f)**1.12*(1-.10*np.sin(f*PI)); tilt=rotx(float(g.uniform(-.05,.05)))@roty(float(g.uniform(-.05,.05))); o=V3(x,y,z); P0=lambda p:(np.asarray(p,float)-o)@tilt.T+o
    s=np.abs(np.sin(t*ribs/2)); drop=np.stack([-.075*r/1.4*f**1.6*s**1.3 for f in rr]); rad=np.stack([r*f*(1-.045*s*f) for f in rr]); G=np.stack([x+rad*np.cos(t),y+rad*np.sin(t),zr(rr)[:,None]+drop],-1)
    for k in range(ribs):                                                              # one piece of cloth from rib to rib, so each keeps its colour and its seam
        a=k*6; c=cols[k%len(cols)]; w=np.array([c]*(7*7)); w[:,:3]*=float(g.uniform(.86,1.05)); grid(m,'P_Cloth',P0(G[:,a:a+7][:, ::-1]),w); e=G[-1,a:a+7]; H=np.stack([e,e-[0,0,.055]+np.stack([np.cos(t[a:a+7]),np.sin(t[a:a+7]),0*t[a:a+7]],1)*.004,e-np.stack([0*s[a:a+7],0*s[a:a+7],.10+.035*np.abs(np.sin(t[a:a+7]*ribs*1.5))],1)]); grid(m,'P_Cloth',P0(H[:, ::-1]),[v*.92 for v in c[:3]]+[1])
        A=t[a]; d=V3(math.cos(A),math.sin(A),0); m.tube('P_Galv',[P0(o+d*r*f+[0,0,float(zr(f))-z-.012]) for f in(.02,.33,.66,1.0)],.0045,4,cap=False); m.tube('P_Galv',[P0(o+[0,0,.02]+d*.03),P0(o+d*r*.52+[0,0,float(zr(.52))-z-.016])],.004,5,cap=False); m.lathe('P_Galv',P0(o+d*(r*1.0)+[0,0,float(zr(1.))-z-.012]),[(0,-.012),(.008,-.008),(.008,.006),(0,.01)],8)
    m.cyl('P_Galv',(x,y,-.05),(x,y,1.25),.0225,16); m.cyl('P_Galv',(x,y,1.2),P0((x,y,z+top-.02)),.0175,14); m.lathe('P_Galv',(x,y,1.19),[(.0225,0),(.029,.004),(.029,.075),(.019,.082)],14); m.cyl('P_Galv',(x-.05,y,1.245),(x+.03,y,1.245),.004,6); m.lathe('P_Galv',P0((x,y,z+.0)),[(.019,-.03),(.035,-.025),(.035,.015),(.019,.02)],14); m.lathe('P_Galv',P0((x,y,z+top-.02)),[(.03,0),(.03,.012),(.012,.02),(.010,.055),(0,.062)],12)
def board(m,x0,x1,y0,y1,z0,z1,g,col=None): m.boxes('P_Wood',[(x0+float(g.uniform(-.008,.008)),x1+float(g.uniform(-.008,.008)),y0,y1,z0,z1+float(g.uniform(-.002,.002)))],r=.004,col=col)
_FR=None
def fruit_shapes():
    """a round fruit with dimple and stalk, a long one, a banana; made once"""
    global _FR
    if _FR is None:
        _FR={}; a=MB(1); a.lathe('x',(0,0,0),[(0,-.92),(.66,-.74),(1.,-.05),(.80,.62),(.30,.92),(0,.80)],8,soft=180); _FR['round']=a; b=MB(1); b.lathe('x',(0,0,0),[(0,-1.25),(.60,-1.0),(1.,-.10),(.80,.75),(.25,1.22),(0,1.27)],8,soft=180); _FR['long']=b; c=MB(1); u=np.linspace(-1,1,6); c.tube('x',[(0,1.9*v,-.75*(1-v*v)) for v in u],[.10,.40,.53,.52,.36,.09],6,cap=False); _FR['banana']=c
    return _FR
def fruit(m,kind,p,s,R,col):
    for P,F,uv,u1,c,N in fruit_shapes()[kind].d['x']: P2=P*s@R.T+p; m.add('P_Fruit',P2,F,uv,np.stack([P2[:,2],np.full(len(P2),9.)],1),col,N@R.T)
def rot3(g): a,b,c=g.uniform(-.5,.5),g.uniform(-.5,.5),g.uniform(0,6.28); return rotz(c)@roty(b)@rotx(a)
KINDS=dict(orange=('round',.041,.075,.88,.86),apple=('round',.039,.985,.80,.55),lime=('round',.027,.27,.80,.55),mango=('long',.041,.125,.85,.80),guava=('round',.040,.22,.62,.62),tomato=('round',.034,.01,.88,.62),chikoo=('round',.034,.075,.55,.36),pear=('long',.036,.18,.70,.66),onion=('round',.034,.94,.45,.45))
def tray(m,x,y,z,w,d,kind,g,wood=True,h=.075,slope=0.):
    """shallow box with paper and a heap of fruit; -y edge lower with slope"""
    R=rotx(slope); o=V3(x,y,z); t=MB(1); c=[float(g.uniform(.3,.7)),0,0,1]
    if wood: t.boxes('P_Wood',[(-w/2,w/2,-d/2,-d/2+.012,0,h),(-w/2,w/2,d/2-.012,d/2,0,h),(-w/2,-w/2+.012,-d/2+.012,d/2-.012,0,h),(w/2-.012,w/2,-d/2+.012,d/2-.012,0,h)],col=c,r=.0025); t.boxes('P_Wood',[(-w/2+.012,w/2-.012,-d/2+.012,d/2-.012,0,.010)],col=c,flat='frlktb')
    else: cc=hsv(float(g.random()),.6,.55); t.boxes('P_Plastic',[(-w/2,w/2,-d/2,-d/2+.006,0,h),(-w/2,w/2,d/2-.006,d/2,0,h),(-w/2,-w/2+.006,-d/2,d/2,0,h),(w/2-.006,w/2,-d/2,d/2,0,h),(-w/2,w/2,-d/2,d/2,0,.006),(-w/2-.008,w/2+.008,-d/2-.008,-d/2+.004,h-.012,h),(-w/2-.008,w/2+.008,d/2-.004,d/2+.008,h-.012,h)],col=cc,r=.002)
    sh,s,hh,ss,vv=KINDS[kind]; s*=1.12 if s>.03 else 1.3; iw,id_=w-.035,d-.035; nx,ny=max(2,int(iw/(2.02*s))),max(2,int(id_/(2.02*s))); top=h+.095; lay=0; zz=h*.55; col=lambda:hsv(hh+float(g.normal(0,.012)),min(1,ss*float(g.uniform(.85,1.08))),vv*float(g.uniform(.80,1.12)))
    f=V3(0,0,zz-.018); t.dome('P_Fruit',(0,0,.012),min(iw,id_)*.52,h+.055,12,4); q=t.d['P_Fruit'][-1]; k=max(iw,id_)/min(iw,id_); P=q[0].copy(); P[:,0 if iw>id_ else 1]*=k*.96; t.d['P_Fruit'][-1]=(P,*q[1:4],np.tile([v*.35 for v in hsv(hh,ss,vv)[:3]]+[1.],(len(P),1)),q[5])
    while zz<top and nx>1 and ny>1:
        for i in range(nx):
            for j in range(ny):
                edge=i in(0,nx-1) or j in(0,ny-1)
                if not edge and zz+1.6*s<top and nx>2 and ny>2: continue                    # hidden by the next layer
                u=(i-(nx-1)/2)*2.02*s*(1+.02*lay)+float(g.normal(0,.0035)); v=(j-(ny-1)/2)*2.02*s+float(g.normal(0,.0035)); fruit(t,sh,V3(u,v,zz+float(g.normal(0,.004))),s*float(g.uniform(.90,1.06)),rot3(g),col())
        nx-=1; ny-=1; zz+=1.42*s; lay+=1
    m.turned(t,R=R,o=o)
def bananas(m,p,g,n=16,s=.034,green=False):
    """a hand of bananas hanging from p"""
    p=np.asarray(p,float); m.tube('P_Wood',[p+[0,0,.05],p,p-[.006,0,.10],p-[0,.004,.19]],[.008,.011,.013,.008],7)
    for i in range(n):
        lv=i//8; a=i*2*PI/8+lv*.4+float(g.uniform(-.1,.1)); d=V3(math.cos(a),math.sin(a),0); R=np.stack([np.cross(d,[0,0,1.]),V3(0,0,1)*.80-d*.60,np.cross(np.cross(d,[0,0,1.]),V3(0,0,1)*.80-d*.60)],1); c=hsv(.13 if not green else .22,.85,.86*float(g.uniform(.8,1.08))); fruit(m,'banana',p+d*.062-[0,0,.075+lv*.085],s,R,c)
def skirt(m,x0,x1,y,z0,z1,col,g,ax=0):
    """cloth hanging from a table edge: folds get deeper to the hem, hem uneven"""
    n=max(9,int((x1-x0)/.075)); X=np.linspace(x0,x1,n); ph=float(g.uniform(0,6)); f=np.array([0,.08,.35,.65,.93,1.]); w=np.sin(X*17+ph)*.6+np.sin(X*29+ph*2)*.4; G=[]
    for v in f: off=.006+.030*v**.8*(.5+.5*w)+(.004 if v==0 else 0); zz=z1-(z1-z0)*v+(.012*np.sin(X*7+ph)*v); G.append(np.stack([X,np.full(n,y)-off,zz],1) if ax==0 else np.stack([np.full(n,y)-off,X,zz],1))
    G=np.array(G); grid(m,'P_Cloth',G if ax==0 else G[:, ::-1],col)
def wheel(m,x,y,r=.33):
    """spoked wheel with tyre, turns round the x axis"""
    m.ring('P_Plastic',(x,y,r),r-.018,.018,(1,0,0),30,6,[.02,.02,.02,1]); m.ring('P_Galv',(x,y,r),r-.040,.009,(1,0,0),30,4); m.cyl('P_Galv',(x-.05,y,r),(x+.05,y,r),.018,12); [m.cyl('P_Galv',(x+sg*.022,y,r),(x+sg*.022,y,r+.0),.03,12) for sg in()]
    A=[(i*2*PI/20,(i%2)*2-1) for i in range(20)]; m.rods('P_Galv',[(x+s*.028,y+.018*math.cos(a+.5),r+.018*math.sin(a+.5)) for a,s in A],[(x,y+(r-.045)*math.cos(a),r+(r-.045)*math.sin(a)) for a,s in A],.0017,3)
def crate_box(m,x,y,z,w,d,h,col,ang=0.):
    """plastic crate with slats"""
    t=MB(1); B=[]; q=.022
    for sx in(-1,1):
        for sy in(-1,1): B.append((min(sx*w/2,sx*(w/2-q)),max(sx*w/2,sx*(w/2-q)),min(sy*d/2,sy*(d/2-q)),max(sy*d/2,sy*(d/2-q)),0,h))
        for a,b in((0,.05),(h*.38,h*.38+.045),(h-.05,h)): B+=[(min(sx*w/2,sx*(w/2-.012)),max(sx*w/2,sx*(w/2-.012)),-d/2+q,d/2-q,a,b),(-w/2+q,w/2-q,min(sx*d/2,sx*(d/2-.012)),max(sx*d/2,sx*(d/2-.012)),a,b)]
    B+=[(v-.022,v+.022,-d/2+.012,d/2-.012,.004,.014) for v in np.linspace(-w/2+.05,w/2-.05,5)]; t.boxes('P_Plastic',B,col=col,r=.003); t.boxes('P_Plastic',[(-w/2-.006,w/2+.006,-d/2-.006,-d/2+.006,h-.018,h),(-w/2-.006,w/2+.006,d/2-.006,d/2+.006,h-.018,h),(-w/2-.006,-w/2+.006,-d/2,d/2,h-.018,h),(w/2-.006,w/2+.006,-d/2,d/2,h-.018,h)],col=col,r=.003); m.turned(t,R=rotz(ang),o=(x,y,z))
UMB=[1.468,1.268,1.372,1.386,1.3825,1.582]; _c=lambda *v:[q/255. for q in v]+[1.]; UMC=[[_c(5,15,156)],[_c(5,156,21),_c(156,5,19)],[_c(5,28,156),_c(202,202,202)],[_c(156,5,108),_c(156,143,5)],[_c(7,156,5),_c(202,202,202)],[_c(65,156,5),_c(156,5,91)]]; SKC=[_c(83,19,11),_c(11,83,75),_c(72,11,83),_c(83,40,11),_c(11,24,83),_c(76,11,83)]      # umbrellas and cloths of the six stalls
def stall(seed):
    """fruit stall; the first two dice are its width and depth (a42 counts on them), the umbrella stands at (0,.1), the box for the scale beside it has its top at .42"""
    m=MB(seed); r=m.r; w,d=float(r.uniform(1.6,2.4)),float(r.uniform(.9,1.2)); g=np.random.default_rng(seed+7); h=.78; kind=(seed-200)%6; W=lambda:[float(g.uniform(.2,.8)),0,0,1]; cart=kind in(2,5)
    n=max(5,int(d/.17)); ys=np.linspace(-d/2,d/2,n+1)
    for a,b in zip(ys,ys[1:]):                                                         # table of boards with gaps
        if abs((a+b)/2-.1)<.045: b2=(a+b)/2; [board(m,x0,x1,a+.003,b-.003,h-.032,h,g,W()) for x0,x1 in((-w/2,-.032),(.032,w/2))]
        else: board(m,-w/2,w/2,a+.003,b-.003,h-.032,h,g,W())
    if cart:                                                                          # push cart: frame, two axles, four spoked wheels, handle
        for y in(-d/2+.09,d/2-.09): m.boxes('P_Wood',[(-w/2-.02,w/2+.02,y-.03,y+.03,h-.105,h-.033)],col=W())
        for x in(-w/2+.08,-w/2+.34,0.,w/2-.34,w/2-.08): m.boxes('P_Wood',[(x-.028,x+.028,-d/2+.02,d/2-.02,h-.150,h-.106)],col=W()) if x else m.boxes('P_Wood',[(-.13,-.075,-d/2+.02,d/2-.02,h-.150,h-.106)],col=W())
        for x in(-w/2+.34,w/2-.34):
            for sy in(-1,1): t=MB(1); wheel(t,0,0,.30); m.turned(t,R=rotz(PI/2),o=(x,sy*(d/2-.05),0)); m.boxes('P_Wood',[(x-.035,x+.035,sy*(d/2-.16)-.03,sy*(d/2-.16)+.03,.26,h-.149)],col=W())
            m.cyl('P_Galv',(x,-d/2-.0,.30),(x,d/2+.0,.30),.014,10); m.boxes('P_Wood',[(x-.03,x+.03,-d/2+.13,d/2-.13,.27,.33)],col=W())
        m.boxes('P_Wood',[(-w/2,w/2,-d/2-.022,-d/2,h-.10,h+.06),(-w/2,w/2,d/2,d/2+.022,h-.10,h+.06),(-w/2-.022,-w/2,-d/2-.022,d/2+.022,h-.10,h+.06),(w/2,w/2+.022,-d/2-.022,d/2+.022,h-.10,h+.06)],col=W()); [m.tube('P_Wood',[(-w/2+.05,sy*(d/2-.10),h-.07),(-w/2-.14,sy*(d/2-.10),h-.03)],.017,10,W()) for sy in(-1,1)]; m.tube('P_Wood',[(-w/2-.13,-d/2+.06,h-.03),(-w/2-.13,d/2-.06,h-.03)],.019,12,W())
    else:                                                                             # four rough legs, rails, crossed braces
        for sx in(-1,1):
            for sy in(-1,1): x,y=sx*(w/2-.07),sy*(d/2-.07); m.hexa('P_Wood',[[[(x+u*.032+(0 if k else sx*.02),y+v*.030+(0 if k else sy*.015),0 if k==0 else h-.033) for k in(0,1)] for v in(-1,1)] for u in(-1,1)],.005,col=W())
            m.boxes('P_Wood',[(sx*(w/2-.07)-.015,sx*(w/2-.07)+.015,-d/2+.04,d/2-.04,h-.115,h-.034),(sx*(w/2-.07)+sx*.033-.010,sx*(w/2-.07)+sx*.033+.010,-d/2+.05,d/2-.05,.20,.255)],col=W())
        for sy in(-1,1): m.boxes('P_Wood',[(-w/2+.03,w/2-.03,sy*(d/2-.07)-.013,sy*(d/2-.07)+.013,h-.115,h-.034)],col=W())
        a,b=-w/2+.09,w/2-.09; y=d/2-.036; [m.hexa('P_Wood',[[[(x0+(x1-x0)*f,y+v+q*.020,z0+(z1-z0)*f+k*.05) for k in(0,1)] for v in(0,.016)] for f in(0,1)],.003,col=W()) for q,(x0,x1,z0,z1) in enumerate(((a,b,.10,h-.17),(a,b,h-.17,.10)))]
        m.boxes('P_Wood',[(-w/2+.10,w/2-.10,-d/2+.08+i*(d-.16)/3+.006,-d/2+.08+(i+1)*(d-.16)/3-.006,.255,.275) for i in range(3)],col=W()); [crate_box(m,x,.02,.276,.42,.30,.26,hsv(float(g.random()),.65,.5),float(g.uniform(-.1,.1))) for x in(-w*.24,)]
    c0=SKC[(seed-200)%6]
    if not cart or kind==5: skirt(m,-w/2-.034,w/2+.034,-d/2-.004-(.022 if cart else 0),h-.46-(.0 if not cart else -.12),h-.005,c0,g); [skirt(m,-d/2,d/2,-w/2-.004-(.022 if cart else 0),h-.40+(.12 if cart else 0),h-.005,c0,g,1)]
    # the goods: trays in two rows, the back row higher and tilted
    names=list(KINDS); nx=int(w/.42); cw=w/nx; dr=(d-.10)/2; step=kind in(1,3)
    if step: m.boxes('P_Wood',[(-w/2+.03,w/2-.03,.14 if False else .15,d/2-.02,h,h+.10)],col=W(),flat='b')
    for i in range(nx):
        for j in range(2):
            cx=-w/2+(i+.5)*cw; y=-d/2+.045+dr*.5+j*(dr+.02); k=names[int(g.integers(len(names)))]; dd=dr-.02 if j==0 else dr-.05
            if j==1 and abs(cx)<.10+cw*.0: cx+=.0
            if j==0 or not step: y-=.0
            clash=abs(cx)<cw*.5-.012+.03 and abs(y-.1)<dd/2+.03                                # room for the pole of the umbrella
            if clash:
                ww=(cw*.5-.012)+0*cw; s_=1 if cx>=0 else -1
                if nx%2: [tray(m,cx+q*(cw*.25+.008),y+.0,h+(.10 if step and j else 0),cw*.5-.045,dd,k,g,kind%2==0,.07,.0) for q in(-1,1)]
                else: tray(m,cx+s_*.020,y,h+(.10 if step and j else 0),cw-.055,dd,k,g,kind%2==0,.07,.0)
            else: tray(m,cx,y,h+(.10 if step and j else 0),cw-.018,dd,k,g,kind%2==0,.07,.0)
    R_=UMB[(seed-200)%6]; umbrella(m,0,.1,2.05,R_,UMC[(seed-200)%6],g)
    for a in((.55,2.6) if kind%2 else (.9,)): p=V3(math.cos(a)*R_*.50,.1+math.sin(a)*R_*.50,2.05+.62*.42); m.tube('P_Galv',[p+[0,0,.0],p-[0,0,.30],p-[.0,0,.33]],.0018,4,cap=False); bananas(m,p-[0,0,.35],g,16,green=a>2)
    col=hsv(float(r.random()),.7,.5); crate_box(m,w/2+.3,0,.0,.40,.40,.408,col); m.boxes('P_Plastic',[(w/2+.095,w/2+.505,-.205,.205,.408,.42)],col=[v*.9 for v in col[:3]]+[1],r=.003)
    if kind in(0,3,4): p=V3(w/2-.16,-d/2-.012,h-.16); m.cyl('P_Galv',p+[0,.01,.05],p+[0,-.012,.05],.003,6); [grid(m,'P_Plastic',[[(p[0]+u*.11+.006*math.sin(v*9+i),p[1]-.010-.008*i-.018*math.sin((u+1)*1.57)*v,p[2]+.05-v*.24) for u in np.linspace(-1,1,6)] for v in np.linspace(0,1,6)],[.75,.75,.72,1],back=.0008) for i in range(3)]
    return m
def busstop():
    """shelter: concrete floor with a yellow edge, steel tubes on foot plates, purlins, ribbed roof with gutter and front board, bench of tubes, framed back wall, light"""
    m=MB(1); G,P,C='P_Galv','P_Paint','P_Concrete'; bl=[.03,.12,.32,1]; rd=[.62,.10,.04,1]; gy=[.55,.56,.55,1]; ys=(-.75,.75); xs=(-2.4,0.,2.4)
    m.boxes(C,[(-2.6,2.6,-.9,.9,-.3,.14)],r=.02); m.boxes(P,[(-2.585+i*.47,-2.585+i*.47+.46,-.885,-.785,.14,.1425) for i in range(11)],col=[.60,.42,.03,1],skip='b',flat='frlkt')
    for x in xs:
        for y in ys: m.cyl(G,(x,y,.15),(x,y,2.44),.045,18,False); m.boxes(G,[(x-.10,x+.10,y-.10,y+.10,.14,.152)],r=.002); m.lathe(G,(x,y,.152),[(.052,0),(.050,.006),(.045,.010)],18); [m.bolt((x+sx*.075,y+sy*.075,.152),(0,0,1),.008) for sx in(-1,1) for sy in(-1,1)]; [m.hexa(G,[[[(x+cx*(.044+f*.045)-cy*q,y+cy*(.044+f*.045)+cx*q,.152+k*(.07 if f==0 else .012)) for k in(0,1)] for q in(-.003,.003)] for f in(0,1)],.001) for cx,cy in((1,0),(-1,0),(0,1),(0,-1))]
        m.beam(G,(x,-1.08,2.46),(x,.98,2.46),.035,-.03,.03); [m.boxes(G,[(x-.05,x+.05,y-.05,y+.05,2.424,2.432)],r=.001) for y in ys]; m.beam(G,(x,-.75,2.20),(x,-1.02,2.44),.010,-.012,.012)
    for y in(-1.02,-.52,0.,.5,.95): m.boxes(G,[(-2.70,2.70,y-.025,y+.025,2.49,2.54)],r=.004)
    X=np.linspace(-2.75,2.75,4*28+1); prof=np.array([0,0,.022,.022])[np.arange(len(X))%4]; Z=2.545+prof; grid(m,P,[[(x,y,z) for x,z in zip(X,Z)] for y in(-1.14,-.4,.4,1.05)],bl,back=.0012); m.boxes(P,[(-2.75,2.75,1.03,1.05,2.52,2.66),(-2.75,-2.73,-1.14,1.03,2.50,2.66),(2.73,2.75,-1.14,1.03,2.50,2.66)],col=bl,r=.004)
    m.boxes(P,[(-2.75,2.75,-1.175,-1.14,2.45,2.85)],col=rd,r=.006); m.boxes(P,[(-2.75,2.75,-1.19,-1.175,z,z+.022) for z in(2.45,2.828)]+[(sx*2.739-.011,sx*2.739+.011,-1.19,-1.175,2.472,2.828) for sx in(-1,1)],col=[.75,.74,.70,1],r=.003); [m.lathe(P,(x,-1.176,z),[(.011,0),(.009,.004),(0,.0055)],10,[.6,.6,.58,1],(0,-1,0)) for x in np.linspace(-2.65,2.65,7) for z in(2.51,2.79)]
    m.boxes(P,[(x0,x1,-1.1785,-1.175,2.56,2.74) for x0,x1 in((-1.9,-.55),(-.35,1.9))],col=[.78,.76,.70,1],r=.001)
    m.tube(P,[(2.62,1.09,2.60),(2.62,1.09,2.42),(2.62,.90,2.30),(2.52,.80,2.22),(2.52,.80,.17)],.030,12,gy,bend=.09); [m.ring(P,(2.52,.80,z),.032,.004,(0,0,1),16,5,gy) for z in(.6,1.7)]
    # bench: five tubes on three bent feet
    for i,(y,z) in enumerate(((.32,.545),(.40,.552),(.48,.552),(.56,.552),(.64,.560))): m.cyl(G,(-2.1,y,z),(2.1,y,z),.0185,14)
    for x in(-1.95,0,1.95): m.tube(G,[(x,.50,.15),(x,.50,.50)],.030,14); m.boxes(G,[(x-.02,x+.02,.30,.66,.505,.530),(x-.07,x+.07,.43,.57,.14,.148)],r=.002); [m.bolt((x+sx*.05,.50+sy*.05,.148),(0,0,1),.006) for sx in(-1,1) for sy in(-1,1)]
    # back wall: two framed sheets, one with a poster frame and timetable
    for a,b in((-2.33,-.055),(.055,2.33)): m.boxes(P,[(a+.03,b-.03,.735,.745,.93,2.27)],col=gy,r=.001); m.boxes(G,[(a,b,.72,.76,.90,.93),(a,b,.72,.76,2.27,2.30),(a,a+.03,.72,.76,.93,2.27),(b-.03,b,.72,.76,.93,2.27)],r=.004); [m.boxes(G,[(x-.02,x+.02,.72,.80,z,z+.03)],r=.002) for x in(a-.02 if a>-2 else a-.02,b+.02) for z in(1.1,2.1)]
    m.boxes(P,[(-1.75,-.60,.722,.735,1.10,2.10)],col=[.10,.10,.11,1],r=.003); m.boxes(P,[(-1.70,-.65,.719,.722,1.15,2.05)],col=[.70,.69,.64,1],r=.001); m.boxes(P,[(.55,1.05,.725,.735,1.25,1.95)],col=[.72,.70,.62,1],r=.002); m.boxes(P,[(.59,1.01,.7235,.725,1.32+i*.055,1.338+i*.055) for i in range(9)],col=[.06,.08,.18,1],flat='frlktb',skip='k'); m.boxes(P,[(.59,1.01,.7235,.725,1.84,1.90)],col=bl,skip='k')
    m.boxes(P,[(-1.24,1.24,-.055,.055,2.525,2.56)],col=[.7,.7,.68,1],r=.004); m.cyl('P_Light',(-1.2,0,2.512),(1.2,0,2.512),.013,12,col=[.9,.95,1,1]); m.boxes(P,[(s*1.215-.012,s*1.215+.012,-.018,.018,2.494,2.527) for s in(-1,1)],col=[.7,.7,.68,1]); return m
def heap(seed):
    """rubbish: tied bags, crushed boxes, coconut shells, bottles, cups, crumpled paper and dry leaves on a thin layer of dirt"""
    m=MB(seed); g=m.r; P='P_Plastic'; low=lambda x,y:max(0.,.17*(1-(x*x+y*y)/.62)); D=.62
    n,k=40,7; t=np.linspace(0,2*PI,n+1); nz=g.standard_normal((k,n)); nz=(nz+np.roll(nz,1,1)+np.roll(nz,-1,1))/1.7; pa,pb=g.uniform(0,6,2); G=[]
    for i in range(k): f=i/(k-1); G.append([(f*.92*(1+.13*math.sin(3*a+pa)+.07*math.sin(7*a+pb)+.05*nz[i,j%n]*f)*math.cos(a),f*.74*(1+.12*math.sin(2*a+pb)+.06*math.sin(9*a+pa)+.05*nz[i,j%n]*f)*math.sin(a),.12*(1-f)**1.35+.016*nz[i,j%n]*(0<f<1)*(1-f*.6)-.03*f**6) for j,a in enumerate(t)])
    grid(m,P,np.array(G)[::-1],[.065,.045,.030,1])
    def at(sp=.42,mx=.8): x,y=g.normal(0,sp,2); return float(np.clip(x,-mx,mx)),float(np.clip(y,-mx*.85,mx*.85))
    for i in range(7):                                                                 # bags, tied at the top, soft and dented
        x,y=at(.30); s=float(g.uniform(.13,.24)); hh=s*float(g.uniform(.75,1.05)); c=[hsv(0,0,.12),hsv(0,0,.10),hsv(.60,.55,.45),hsv(0,0,.85),hsv(.33,.4,.5)][int(g.integers(5))]; R=rotz(float(g.uniform(0,6)))@rotx(float(g.uniform(-.5,.5))); q=MB(1); ph=g.uniform(0,6,6); prof=[(0,0),(.55,.02),(.92,.18),(1.,.42),(.86,.68),(.55,.88),(.24,1.),(.10,1.06),(.16,1.13),(.24,1.22),(.20,1.24)]; nn=22; T=np.linspace(0,2*PI,nn+1); Q=[]
        for j,(rr,zz) in enumerate(prof): w=1+.10*np.sin(3*T+ph[0]+zz*2)*(zz<1)+.07*np.sin(5*T+ph[1]-zz*4)*(zz<1)+(.22*np.sin(8*T+ph[2]) if zz>.85 else .05*np.sin(9*T+ph[3]+zz*6)); Q.append(np.stack([rr*s*w*np.cos(T),rr*s*w*np.sin(T),np.full(nn+1,zz*hh)+.03*s*np.sin(4*T+ph[4])*(zz>.1)*(zz<1)],1))
        grid(q,P,np.array(Q),c); m.turned(q,R=R,o=(x,y,low(x,y)*.6))
    for i in range(4):                                                                 # card boxes, squashed, lids open
        x,y=at(.40); a,b,h_=float(g.uniform(.12,.22)),float(g.uniform(.10,.17)),float(g.uniform(.08,.17)); c=hsv(.08,float(g.uniform(.35,.5)),float(g.uniform(.45,.62))); q=MB(1); j=lambda:float(g.uniform(-.02,.02)); C=[[[(sx*a/2+j(),sy*b/2+j(),k_*h_+j()*.6) for k_ in(0,1)] for sy in(-1,1)] for sx in(-1,1)]; q.hexa(P,C,.003,skip='t',col=c); C2=[[[tuple(np.array(C[u][v][k_])*[.96,.96,1.]) for k_ in(0,1)] for v in(0,1)] for u in(0,1)]; t2=MB(1); t2.hexa(P,C2,.0,skip='t',sharp=True,col=[v*.55 for v in c[:3]]+[1])
        for P_,F_,uv,u1,cl,N_ in t2.d[P]: q.add(P,P_,F_[:,::-1],uv,u1,cl,-N_)
        for u,v0,v1 in((0,0,1),(1,0,1)): p0,p1=np.array(C[u][0][1]),np.array(C[u][1][1]); d=V3(-1 if u==0 else 1,0,0)*a*.45+V3(0,0,float(g.uniform(-.05,.05))); grid(q,P,[[p0,p1],[p0+d*.5+[0,0,.01],p1+d*.5+[0,0,.012]],[p0+d,p1+d]],c,back=.003)
        m.turned(q,R=rotz(float(g.uniform(0,6)))@rotx(float(g.uniform(-.35,.35)))@roty(float(g.uniform(-.3,.3))),o=(x,y,low(x,y)+.01))
    for i in range(6):                                                                 # halves of tender coconuts
        x,y=at(.45); s=float(g.uniform(.06,.085)); c=hsv(float(g.uniform(.10,.24)),.5,float(g.uniform(.25,.45))); q=MB(1); q.lathe(P,(0,0,0),[(0,-1.*s),(.55*s,-.85*s),(.92*s,-.42*s),(1.*s,.05*s),(.93*s,.10*s),(.72*s,.07*s),(.55*s,-.25*s),(0,-.45*s)],14,None,noise=.03,seed=i); f=q.d[P][-1]; z=f[0]; ins=(np.hypot(z[:,0],z[:,1])<.74*s)&(z[:,2]>-.5*s); cc=np.tile(c,(len(z),1)); cc[ins]=hsv(.11,.12,.80); q.d[P][-1]=(*f[:4],cc,f[5]); m.turned(q,R=rot3(g)@rotx(float(g.uniform(-1.6,1.6))),o=(x,y,low(x,y)+s*.75))
    for i in range(7):                                                                 # bottles and cups
        x,y=at(.62,1.35); s=float(g.uniform(.030,.036)); c=[hsv(.55,.12,.75),hsv(.33,.5,.45),hsv(.05,.7,.5)][int(g.integers(3))]; q=MB(1)
        if i<3: q.lathe(P,(0,0,0),[(0,0),(s*.8,0),(s,s*.25),(s,s*1.6),(s*.92,s*1.8),(s,s*2.),(s,s*4.),(s*.55,s*5.),(s*.40,s*5.2),(s*.40,s*5.7),(0,s*5.7)],12,c); q.cyl(P,(0,0,s*5.65),(0,0,s*6.2),s*.46,10,col=hsv(.6,.7,.5))
        else: q.lathe(P,(0,0,0),[(0,0),(s*.8,0),(s*1.2,s*2.6),(s*1.28,s*2.62),(s*1.28,s*2.7),(s*1.12,s*2.6),(s*.75,s*.15),(0,s*.12)],14,hsv(.07,.15,.8))
        m.turned(q,R=rotz(float(g.uniform(0,6)))@rotx(PI/2+float(g.uniform(-.25,.25))),o=(x,y,low(x,y)+s))
    for i in range(14):                                                                # paper, foil bags, leaves
        x,y=at(.70,1.55); s=float(g.uniform(.06,.12)); c=hsv(0,0,float(g.uniform(.6,.85))) if i<5 else hsv(float(g.random()),.6,.6) if i<9 else hsv(.08,.6,.3); nn=6; H=g.normal(0,s*.16,(nn,nn)); a=float(g.uniform(0,6)); Q=np.array([[(u*s,v*s*.75,H[iu,iv]+s*.25*(u*u+v*v)*(i%2)) for iv,v in enumerate(np.linspace(-1,1,nn))] for iu,u in enumerate(np.linspace(-1,1,nn))]); grid(m,P,(Q@rotz(a).T+V3(x,y,low(x,y)+s*.22+.02))[:, ::-1],c,back=.001)
    return m

# ================================================================ fuel station: 25 x 20 m, front (road) at y=0. Signs, lights and big shapes stand exactly where they stood
s2l=lambda h:[((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(1,3,5)]+[1.]
BRD=dict(ioc=('#F05A14','#1E2B78',0),hp=('#0A3C94','#D81E2C',1),bp=('#FFD200','#0060AE',2),shell=('#FBCE07','#DD1D21',3),mrpl=('#F2F2EE','#0B7A3B',4),jio=('#0A7F3C','#F2C718',5)); FW,FD=25.,20.
def nozzle(m,p,R,col):
    """filling nozzle in its holder: spout down, lever with guard, swivel"""
    t=MB(1); C='P_Plastic'; dk=[.02,.02,.022,1]; t.tube(C,[(0,-.0,.10),(0,.0,.02),(0,-.03,-.07),(0,-.075,-.16)],[.024,.024,.020,.016],12,col); t.tube('P_Galv',[(0,-.072,-.155),(0,-.115,-.235)],.0115,10); t.tube(C,[(0,.0,.10),(0,.012,.17),(0,.035,.21)],[.024,.027,.022],12,col); t.tube(C,[(0,.03,.14),(0,.075,.10),(0,.075,-.01),(0,.02,-.05)],.0075,8,dk,bend=.03); t.tube(C,[(0,.02,.10),(0,.045,.06),(0,.045,.01)],.006,8,dk); t.boxes(C,[(-.035,.035,-.045,.03,-.10,-.02)],col=dk,r=.008); m.turned(t,R=R,o=p)
def dispenser(m,ix,iy,C1,C2):
    P,K,G='P_Paint','P_Plastic','P_Galv'; WH=[.62,.62,.60,1]; DK=[.012,.012,.014,1]; gr=[.3,.3,.3,1]
    m.boxes(K,[(ix-.27,ix+.27,iy-.47,iy+.47,.17,.225)],col=DK,flat='b'); m.boxes(P,[(ix-.30,ix+.30,iy-.5,iy+.5,.225,1.55)],col=WH,r=.028); m.boxes(P,[(ix-.3035,ix+.3035,iy-.5035,iy+.5035,.235,.42)],col=C1,r=.024); m.boxes(P,[(ix-.3035,ix+.3035,iy-.5035,iy+.5035,.426,.50)],col=C2,r=.012)
    for sg in(-1,1):
        X=lambda a,b:tuple(sorted((ix+sg*a,ix+sg*b))); m.boxes(P,[(*X(.298,.3065),iy-.40,iy+.40,.54,.99)],col=[.58,.58,.56,1],r=.004); m.boxes(P,[(*X(.3065,.3095),iy-.34+i*.03,iy-.325+i*.03,.58,.68) for i in range(8)],col=gr,r=.001); m.cyl(G,(ix+sg*.306,iy+.35,.78),(ix+sg*.313,iy+.35,.78),.013,12); m.boxes(P,[(*X(.3065,.309),iy-.20,iy+.20,.74,.92)],col=C1,r=.001)
        m.boxes(K,[(*X(.290,.317),iy-.34,iy+.34,1.03,1.44)],col=DK,r=.010); m.boxes('P_Light',[(*X(.314,.322),iy-.26,iy-.02,1.24,1.36),(*X(.314,.322),iy-.26,iy-.02,1.10,1.20)],col=[.05,.09,.03,1],r=.001)
        for z0,z1,k in((1.262,1.338,5),(1.118,1.182,6)):
            for i in range(k):
                y=iy-.24+i*.20/k; m.boxes('P_Light',[(*X(.322,.3228),y+.003,y+.007,z0,z1),(*X(.322,.3228),y+.003+.018,y+.007+.018,z0,z1),(*X(.322,.3228),y+.007,y+.021,z1-.006,z1),(*X(.322,.3228),y+.007,y+.021,z0,z0+.006)]+([(*X(.322,.3228),y+.007,y+.021,(z0+z1)/2-.003,(z0+z1)/2+.003)] if i%3 else []),col=[.30,.55,.18,1],flat='frlktb')
        m.boxes(K,[(*X(.315,.323),iy+.045+a*.045,iy+.080+a*.045,1.12+b*.052,1.155+b*.052) for a in range(3) for b in range(4)],col=[.42,.42,.40,1],r=.003); m.boxes(K,[(*X(.315,.320),iy+.20,iy+.315,1.12,1.33)],col=[.5,.5,.48,1],r=.004); m.boxes(K,[(*X(.3185,.3215),iy+.215,iy+.30,1.145,1.152)],col=DK)
    m.boxes(G,[(ix+sx*.265-.02,ix+sx*.265+.02,iy+sy*.46-.02,iy+sy*.46+.02,1.545,1.73) for sx in(-1,1) for sy in(-1,1)],flat='tb',r=.004); m.boxes(P,[(ix-.26,ix+.26,iy-.46,iy+.46,1.72,2.08)],col=WH,r=.030); m.boxes(P,[(ix-.2635,ix+.2635,iy-.4635,iy+.4635,1.80,2.00)],col=C1,r=.012); m.boxes(P,[(ix-.2655,ix+.2655,iy-.4655,iy+.4655,1.772,1.794)],col=C2,r=.004)
    for sg,hc in((-1,[.02,.20,.05,1]),(1,[.02,.08,.35,1])):
        for dx in(-.10,.10):
            yy=iy+sg*.54; m.boxes(K,[(ix+dx-.055,ix+dx+.055,*sorted((iy+sg*.497,iy+sg*.535)),.96,1.36)],col=DK,r=.010); m.boxes(K,[(ix+dx-.040,ix+dx+.040,*sorted((iy+sg*.53,iy+sg*.590)),.985,1.045)],col=DK,r=.008); nozzle(m,(ix+dx,yy+sg*.030,1.16),rotz(0 if sg<0 else PI)@rotx(-.10),hc)
            t=np.linspace(0,1,25); q=dx/.10; pts=np.stack([ix+dx*.8+q*.05*np.sin(t*PI),iy+sg*.46+sg*(.10*np.minimum(1,t*6)+.20*np.sin(np.pi*t)**1.3+.005),1.90-1.42*np.sin(np.pi*np.minimum(t*1.03,1.))**.9-.52*t**2.2],1); pts[-1]=[ix+dx,yy+sg*.030-sg*(-.034),1.365]; m.tube('P_Cable',pts,.0155,10,cap=False); m.tube(G,[(ix+dx*.8,iy+sg*.455,1.90),(ix+dx*.8,iy+sg*.50,1.90)],.022,12)
def station(br):
    c1,c2,row=BRD[br]; C1,C2=s2l(c1),s2l(c2); WH=[.78,.78,.76,1]; P,G,K='P_Paint','P_Galv','P_Plastic'; m=MB(row+5); w,d=FW,FD; m.boxes('Road_Pavers',[(-w/2,w/2,.1,d,-.5,.0)]); m.d['Road_Pavers']=[(p,f,uv,np.tile([2.6,9.],(len(p),1)),np.tile([.35,0,1,.25],(len(p),1)),n) for p,f,uv,u1,cl,n in m.d['Road_Pavers']]
    x0,x1,y0,y1,z0=-7.6,7.6,4.6,14.2,5.05; nb=32; bx=np.linspace(x0+.08,x1-.08,nb+1); m.boxes(P,[(a+.002,b-.002,y0+.08,y1-.08,z0,z0+.04) for a,b in zip(bx,bx[1:])],col=WH,r=.006,flat='tfk'); m.boxes(P,[(x0+.05,x1-.05,y0+.05,y1-.05,z0+.04,z0+.08)],col=[.3,.3,.3,1],flat='frlktb')
    def ring_(a,b,za,zb,e,c,r,n1,n2):                                                   # fascia in panels with narrow joints
        for i in range(n1): u0,u1=x0-e+(x1-x0+2*e)*i/n1,x0-e+(x1-x0+2*e)*(i+1)/n1; m.boxes(P,[(u0+.002,u1-.002,y0-a,y0+b,za,zb),(u0+.002,u1-.002,y1-b,y1+a,za,zb)],col=c,r=r)
        for i in range(n2): v0,v1=y0+b+(y1-y0-2*b)*i/n2,y0+b+(y1-y0-2*b)*(i+1)/n2; m.boxes(P,[(x0-a,x0+b,v0+.002,v1-.002,za,zb),(x1-b,x1+a,v0+.002,v1-.002,za,zb)],col=c,r=r)
    ring_(0.,.08,z0-.02,z0+.70,0.,C1,.010,8,5); ring_(.02,.10,z0+.72,z0+.90,.02,C2,.030,4,3); m.boxes(P,[(x0+.1,x1-.1,y0+.1,y1-.1,z0+.6,z0+.64)],col=[.3,.3,.3,1],flat='frlktb'); m.boxes(P,[(x0+.008,x1-.008,y,y+.05,z0+.70,z0+.72) for y in(y0+.01,y1-.06)]+[(x,x+.05,y0+.06,y1-.06,z0+.70,z0+.72) for x in(x0+.01,x1-.06)],col=[.05,.05,.05,1],flat='frlktb')
    for lx in np.linspace(x0+1.6,x1-1.6,5):
        for ly in np.linspace(y0+1.4,y1-1.4,3): q=.21; m.boxes(P,[(lx-q,lx+q,ly-q,ly-q+.035,z0-.028,z0+.002),(lx-q,lx+q,ly+q-.035,ly+q,z0-.028,z0+.002),(lx-q,lx-q+.035,ly-q+.035,ly+q-.035,z0-.028,z0+.002),(lx+q-.035,lx+q,ly-q+.035,ly+q-.035,z0-.028,z0+.002)],col=[.70,.70,.68,1],r=.004,flat='t'); m.boxes('P_Light',[(lx-q+.035,lx+q-.035,ly-q+.035,ly+q-.035,z0-.022,z0-.004)],col=[1.,1.,.96,1],r=.003)
    v0,v1=(row*128+4)/2048,(row*128+124)/2048
    for (a,b_) in(((x0+.8,y0-.012),(x0+9.8,y0-.012)),((x1-.8,y1+.012),(x1-9.8,y1+.012))): m.quad('Sign_Fuel',(*a,z0+.05),(*b_,z0+.05),(*b_,z0+.62),(*a,z0+.62),[(0,v1),(1,v1),(1,v0),(0,v0)],col=[.55,0,0,1])
    for (a,b_) in(((x0-.012,y1-1.),(x0-.012,y1-8.6)),((x1+.012,y0+1.),(x1+.012,y0+8.6))): m.quad('Sign_Fuel',(*a,z0+.09),(*b_,z0+.09),(*b_,z0+.58),(*a,z0+.58),[(0,v1),(1,v1),(1,v0),(0,v0)],col=[.55,0,0,1])
    for ix in(-4.2,4.2):                                                               # islands with column, two pumps and hoops at the ends
        n=14; ys=np.linspace(6.3,12.5,n+1); cl=lambda i:[.62,.40,.02,1] if i%2 else [.03,.03,.03,1]; m.boxes(P,[(ix-.62,ix+.62,ys[i],ys[i+1],-.02,.17) for i in range(1,n-1)],col=[cl(i) for i in range(1,n-1)],r=.022,flat='fkb'); m.boxes(P,[(ix-.62,ix+.62,ys[0],ys[1],-.02,.17)],col=cl(0),r=.022,flat='kb'); m.boxes(P,[(ix-.62,ix+.62,ys[-2],ys[-1],-.02,.17)],col=cl(n-1),r=.022,flat='fb')
        m.boxes('P_White',[(ix-.24,ix+.24,9.16,9.64,.17,z0)],r=.020,flat='tb'); m.boxes(P,[(ix-.26,ix+.26,9.14,9.66,.905,2.595)],col=C1,r=.022); m.boxes(P,[(ix-.27,ix+.27,9.13,9.67,2.6,2.75),(ix-.27,ix+.27,9.13,9.67,.75,.9)],col=C2,r=.024); m.boxes(P,[(ix-.29,ix+.29,9.11,9.69,.165,.24)],col=[.25,.25,.25,1],r=.012,flat='b'); m.boxes(P,[(ix-.262,ix-.2595,9.25,9.55,1.4,1.85),(ix+.2595,ix+.262,9.25,9.55,1.4,1.85)],col=[.72,.72,.68,1],r=.001)
        for ye,s_ in((6.52,1),(12.28,-1)):
            m.tube(P,[(ix-.46,ye,.15),(ix-.46,ye,.98),(ix+.46,ye,.98),(ix+.46,ye,.15)],.038,16,[.62,.40,.02,1],bend=.16,k=6); m.tube(P,[(ix-.44,ye,.55),(ix+.44,ye,.55)],.022,12,[.62,.40,.02,1]); [m.lathe(P,(ix+sx*.46,ye,.17),[(.085,0),(.085,.010),(.044,.014)],18,[.3,.3,.3,1]) for sx in(-1,1)]; [m.lathe(P,(ix+sx*.46,ye,z),[(.0385,0),(.0395,.002),(.0395,.12),(.0385,.122)],16,[.03,.03,.03,1]) for sx in(-1,1) for z in(.32,.72)]
        for iy in(7.4,11.3): dispenser(m,ix,iy,C1,C2)
        t=MB(1); t.lathe(P,(0,0,0),[(0,0),(.072,0),(.078,.01),(.078,.44),(.070,.49),(.03,.52),(.022,.53),(.022,.56),(0,.56)],18,[.42,.014,.012,1]); t.tube(P,[(-.02,0,.56),(.06,0,.575)],.006,8,[.02,.02,.02,1]); t.tube('P_Cable',[(0,-.02,.54),(-.09,-.03,.50),(-.095,-.03,.22),(-.06,-.05,.12)],.009,8,bend=.05); m.turned(t,o=(ix+.40,9.40,.17))
    # price tower beside the road
    tx,ty=-w/2+1.4,1.3; m.boxes('Kerb_Yellow',[(tx-1.1,tx+1.1,ty-.6,ty+.6,-.3,.22)],r=.022,flat='b'); m.boxes('P_White',[(tx-.8,tx+.8,ty-.2,ty+.2,.2,6.6)],r=.030,flat='b'); m.boxes('P_White',[(tx-.86,tx+.86,ty-.26,ty+.26,.22,.30)],r=.012,flat='b'); u0,u1=(row*256+3)/2048,(row*256+253)/2048
    for a,b_ in(((tx-.78,ty-.206),(tx+.78,ty-.206)),((tx+.78,ty+.206),(tx-.78,ty+.206))): m.quad('Sign_Fuel',(*a,.35),(*b_,.35),(*b_,6.55),(*a,6.55),[(u0,.998),(u1,.998),(u1,.502),(u0,.502)],col=[.5,0,0,1])
    # office with glass front
    o=[(-6.5,16.),(5.5,16.),(5.5,19.7),(-6.5,19.7)]; M=[frame(o[i],o[(i+1)%4],0.) for i in range(4)]; wall(m,M[0],12.,0,3.3,[(1.,5.2,.1,2.5,'g'),(6.4,7.4,.1,2.3,'d'),(8.4,11.3,.9,2.4,'g')],cs=(CR,CR)); m.boxes('H_Glass',[(1.,5.2,.08,.09,.1,2.5),(8.4,11.3,.08,.09,.9,2.4)],M=M[0],col=[.04,0,0,1],skip='krltb'); W='H_White'; m.boxes(W,[(1.+i*1.05-.025*(i>0)+(0 if i else 0),1.+i*1.05+.025*(i<4)+(.0 if i<4 else 0),.03,.10,.1,2.5) for i in range(5)],M=M[0],skip='ktb'); m.boxes(W,[(1.,5.2,.036,.10,z,z+.05) for z in(.1,2.45)],M=M[0],skip='krl'); m.boxes(W,[(8.4+i*.9667-.02*(i>0),8.4+i*.9667+.02*(i<3),.03,.10,.9,2.4) for i in range(4)],M=M[0],skip='ktb'); m.boxes(W,[(8.4,11.3,.036,.10,z,z+.045) for z in(.9,2.355)],M=M[0],skip='krl'); m.boxes('H_Trim',[(8.34,11.36,-.05,.02,.83,.90)],M=M[0],flat='k'); door(m,M[0],6.4,7.4,.1,2.3)
    m.boxes('H_Trim',[(6.25,7.55,-.42,0,-.05,.09)],M=M[0],flat='kb'); [wall(m,M[i],math.dist(o[i],o[(i+1)%4]),0,3.3,[],cs=(CR,CR)) for i in(1,2,3)]; m.boxes('H_Trim',[(-6.9,5.9,15.4,20.,3.3,3.45)]); fb=np.linspace(-6.9,5.9,9); m.boxes(P,[(a+.002,b-.002,15.35,15.45,2.75,3.4) for a,b in zip(fb,fb[1:])],col=C1,r=.010); m.boxes(P,[(-6.9,5.9,15.338,15.35,2.75,2.79)],col=C2,r=.003,skip='k'); m.quad('Sign_Fuel',(-6.,15.34,2.8),(2.,15.34,2.8),(2.,15.34,3.32),(-6.,15.34,3.32),[(0,v1),(1,v1),(1,v0),(0,v0)],col=[.5,0,0,1])
    q=[.72,.70,.64,.5]; m.boxes('W_Plaster',[(-w/2,w/2,d-.18,d,-.4,1.5),(-w/2,-w/2+.18,8.,d-.18,-.4,1.2),(w/2-.18,w/2,8.,d-.18,-.4,1.2)],col=q,flat='tb'); m.boxes('W_Plaster',[(-w/2,w/2,d-.23,d,1.5,1.56),(-w/2,-w/2+.23,7.97,d-.23,1.2,1.26),(w/2-.23,w/2,7.97,d-.23,1.2,1.26)],col=q)
    # air machine with hose, stand with sand buckets, breather pipes of the tanks, water drum, filling covers
    rd=[.55,.03,.02,1]; m.boxes(P,[(8.2,8.7,15.9,16.3,.05,1.35)],col=rd,r=.03); m.boxes(P,[(8.24,8.66,15.94,16.26,0,.06)],col=[.03,.03,.03,1],flat='b'); m.boxes(P,[(8.24,8.66,15.893,15.90,.78,1.28)],col=[.70,.70,.66,1],r=.003,skip='k'); m.lathe(P,(8.45,15.892,1.10),[(.075,0),(.075,.010),(.065,.012),(.062,.004),(0,.004)],24,[.05,.05,.05,1],(0,-1,0)); m.lathe(P,(8.45,15.887,1.10),[(.060,0),(.060,.002),(0,.002)],20,[.8,.8,.76,1],(0,-1,0)); [m.boxes(P,[(8.33+i*.08,8.37+i*.08,15.886,15.893,.84,.88)],col=[.1,.3,.1,1] if i else rd,r=.003) for i in range(3)]; [m.ring('P_Plastic',(8.72+.02*i,16.1,.85-.01*i),.17,.0105,(1,.04*i,0),26,6,[.015,.015,.015,1]) for i in range(4)]; m.cyl(G,(8.70,16.1,1.0),(8.80,16.1,1.0),.014,10); m.boxes(P,[(8.45-.20,8.45+.20,15.85,15.89,.20,.60)],col=[.72,.72,.68,1],r=.002) if False else None
    m.boxes('P_Rust',[(9.2,9.24,16.63,16.67,0,1.42),(11.36,11.4,16.63,16.67,0,1.42),(9.2,11.4,16.63,16.67,1.42,1.46)],r=.005,flat='b'); m.boxes('P_Rust',[(9.12,9.32,16.35,16.95,0,.03),(11.28,11.48,16.35,16.95,0,.03)],r=.004,flat='b')
    for i in range(4): x=9.5+i*.55; t=MB(1); t.lathe(P,(0,0,0),[(0,.0),(.105,0),(.112,.012),(.140,.29),(.146,.292),(.146,.302),(.136,.302),(.108,.02),(0,.018)],20,[.5,.02,.02,1]); t.lathe('P_Rust',(0,0,.255),[(.130,0),(.06,.018),(0,.022)],16); t.tube(G,[(.142,0,.28),(.13,0,.38),(0,0,.44),(-.13,0,.38),(-.142,0,.28)],.0045,6,bend=.08); m.turned(t,o=(x,16.65,.97)); m.tube('P_Rust',[(x,16.65,1.43),(x,16.65,1.405),(x+.012,16.65,1.40)],.006,6)
    for i in range(3): x=-9.5-i*.35; m.cyl(G,(x,18.8,0),(x,18.8,4.05),.04,16,False); m.lathe(G,(x,18.8,4.02),[(.046,0),(.046,.05),(.040,.06),(.040,.09),(.075,.10),(.085,.12),(.060,.16),(.02,.18),(0,.18)],18); m.lathe(G,(x,18.8,0),[(.075,0),(.075,.012),(.042,.016)],18); m.lathe(G,(x,18.8,1.95),[(.041,0),(.052,.006),(.052,.08),(.041,.086)],18)
    m.boxes(G,[(-10.32,-9.38,18.845,18.865,z,z+.04) for z in(1.2,3.2)],r=.003); m.boxes(G,[(x-.02,x+.02,18.86,19.82,1.2,1.24) for x in(-10.3,-9.4)],r=.003) if False else None
    bl=[.02,.10,.30,1]; m.lathe(K,(-10.45,16.5,0),[(0,0),(.27,0),(.285,.02),(.29,.05),(.29,.30),(.305,.32),(.305,.35),(.29,.37),(.29,.68),(.305,.70),(.305,.73),(.29,.75),(.29,.98),(.285,1.01),(.30,1.02),(.30,1.05),(.28,1.07),(.10,1.085),(0,1.085)],28,bl); m.tube(K,[(-10.45,16.21,.12),(-10.45,16.14,.12),(-10.45,16.13,.08)],.012,10,[.5,.5,.48,1])
    for i,c in enumerate(([.40,.02,.02,1],[.02,.12,.35,1],[.02,.25,.08,1])): x=-9.+i*.9; m.lathe(P,(x,14.9,0),[(.30,0),(.30,.012),(.285,.018),(.25,.018),(.245,.012),(.235,.012),(.23,.018),(0,.020)],28,c)
    return m
def pumps_glb(fn):
    G=GLB(); T={}
    for b in BRD: m=station(b); G.add(f'SM_Pump_{b}',m.merged()); T[b]=m.tris()
    G.save(fn); return T

# ================================================================ boards beside the roads. Local: x along the board, y towards the reader, z up from the ground
def road_board(street):
    m=MB(9); G='P_Galv'
    if not street:                                                                     # big green board: sheet with folded edge, rails behind, two box posts
        a,z0,h=1.4,2.3,1.4; m.boxes(G,[(-a,a,.014,.026,z0,z0+h)],r=.0026); m.boxes(G,[(-a,a,-.012,.014,z0,z0+.003),(-a,a,-.012,.014,z0+h-.003,z0+h),(-a,-a+.003,-.012,.014,z0+.003,z0+h-.003),(a-.003,a,-.012,.014,z0+.003,z0+h-.003)],flat='frlktb')
        m.boxes(G,[(-a+.06,a-.06,.0,.014,z-.03,z+.03) for z in(z0+.22,z0+h/2,z0+h-.22)],r=.003,flat='k')
        for x in(-1.1,1.1):
            m.boxes(G,[(x-.035,x+.035,-.070,.0,-.4,z0+h-.03)],r=.007,flat='b'); m.boxes(G,[(x-.040,x+.040,-.075,.004,z0+h-.03,z0+h-.022)],r=.002)
            for z in(z0+.22,z0+h/2,z0+h-.22): m.tube(G,[(x-.050,.010,z),(x-.050,-.078,z),(x+.050,-.078,z),(x+.050,.010,z)],.005,5,bend=.015,k=2,cap=False); [m.lathe(G,(x+sx*.050,.0265,z),[(.0105,0),(.009,.004),(0,.005)],8,ax=(0,1,0)) for sx in(-1,1)]
            m.boxes(G,[(x-.10,x+.10,-.135,.065,-.01,.012)],r=.003,flat='b'); [m.lathe(G,(x+sx*.072,-.035+sy*.072,.012),[(.0135,0),(.0135,.012),(.007,.013),(.007,.024),(0,.025)],6,soft=1) for sx in(-1,1) for sy in(-1,1)]
    else:                                                                             # street name on both sides, on two pipes
        a,z0,h=.675,1.95,.34; m.boxes(G,[(-a,a,-.026,.026,z0,z0+h)],r=.005); m.boxes(G,[(-a+.02,a-.02,-.031,.031,z0-.030,z0+.006)],r=.003)
        for x in(-.55,.55): m.cyl(G,(x,0,-.4),(x,0,z0-.028),.028,14,False); m.lathe(G,(x,0,z0-.085),[(.029,0),(.034,.004),(.034,.056)],14); m.lathe(G,(x,0,-.02),[(.060,0),(.060,.030),(.045,.040),(.029,.046)],14); m.lathe(G,(x,-.030,z0-.045),[(.010,0),(.008,.006),(0,.007)],8,ax=(0,-1,0))
    return m
def road_boards_glb(fn,D,S):
    """D, S: lists of (x, y, z, yaw of the reader side, (u0,v0,u1,v1))"""
    G=GLB(); T={}
    for name,mat,L,w,h,cl,street in(('SM_Dir_Boards','Sign_Dir',D,2.8,1.4,2.3,False),('SM_Street_Boards','Sign_Street',S,1.35,.34,1.95,True)):
        t=road_board(street); P,F,uv,u1,c,N=[np.concatenate([q[i] for q in t.d['P_Galv']]) if i!=1 else None for i in range(6)]; o=np.cumsum([0]+[len(q[0]) for q in t.d['P_Galv']]); F=np.concatenate([q[1]+o[i] for i,q in enumerate(t.d['P_Galv'])]); PP=[];NN=[];FF=[];Q=[];QU=[]; a=w/2
        for i,(x,y,z,yw,uvb) in enumerate(L):
            co,si=math.cos(yw),math.sin(yw); R=np.array([[-si,co,0],[co,si,0],[0,0,1.]]); PP.append(P@R.T+[x,y,z]); NN.append(N@R.T); FF.append(F[:,::-1]+i*len(P)); f=lambda u,v,k:R@np.array([u,v,k])+[x,y,z]
            for sg in((1,-1) if street else (1,)): Q+=[f(-a*sg,.03*sg,cl),f(a*sg,.03*sg,cl),f(a*sg,.03*sg,cl+h),f(-a*sg,.03*sg,cl+h)]; QU+=[(uvb[0],uvb[3]),(uvb[2],uvb[3]),(uvb[2],uvb[1]),(uvb[0],uvb[1])]
        n=len(L); Q=np.array(Q); F1=(np.arange(len(Q)//4)[:,None]*4+np.array([0,1,2,0,2,3])).reshape(-1,3); PP=np.concatenate(PP); G.add(name,[dict(mat=mat,P=Q,F=F1,UV=[np.array(QU)],C=np.tile([.25,0,0,1.],(len(Q),1))),dict(mat='P_Galv',P=PP,F=np.concatenate(FF),N=np.concatenate(NN),UV=[np.tile(uv,(n,1))],C=np.tile([.5,0,0,1.],(len(PP),1)))]); T[name]=len(F1)+len(F)*n
    G.save(fn); return T

# ================================================================ everything of life.glb
def flat(mat,w,l): m=MB(2); n=5; xs=np.linspace(-w/2,w/2,n); ys=np.linspace(-l/2,l/2,n); gx,gy=np.meshgrid(xs,ys); P_=np.stack([gx.ravel(),gy.ravel(),0*gx.ravel()],1); i=(np.arange(n-1)+np.arange(n-1)[:,None]*n).ravel(); m.add(mat,P_,np.concatenate([np.stack([i,i+1,i+n+1],1),np.stack([i,i+n+1,i+n],1)]),np.stack([(gx.ravel()/w+.5),(.5-gy.ravel()/l)],1),None,None,np.tile([0,0,1.],(n*n,1))); return m
def pothole(v,BL_):
    """broken edge and hole, the outline is the one that was cut in the road; and its water"""
    blob=lambda th:(lambda a:np.clip(1+(a[:,1]*np.cos(a[:,0]*th[...,None]+a[:,2])).sum(-1),.45,1.7))(BL_[v]); m=MB(400+v); r=m.r; nt=72; t=np.linspace(0,2*np.pi,nt+1); b=blob(t); b[-1]=b[0]; rings=[(1.045,-.006),(1.0,-.012),(.93,-.05),(.82,-.085),(.6,-.115),(.35,-.125),(.0,-.13)]; P_=[];C_=[]
    for k,(f,z) in enumerate(rings): jt=r.normal(0,.018,nt+1)*(k>1); jt[-1]=jt[0]; zz=z+r.normal(0,.010,nt+1)*(k>1); zz[-1]=zz[0]; P_.append(np.stack([b*(f+jt)*np.cos(t),b*(f+jt)*np.sin(t),zz],1)); C_.append(np.tile([min(1,k/4.),0,0,1],(nt+1,1)))
    P_=np.concatenate(P_); i=(np.arange(nt)+np.arange(len(rings)-1)[:,None]*(nt+1)).ravel(); F=np.concatenate([np.stack([i,i+nt+1,i+nt+2],1),np.stack([i,i+nt+2,i+1],1)]); a_,b_,c_=P_[F[0]]; F=F if np.cross(b_-a_,c_-a_)[2]>0 else F[:,::-1]; m.add('Pothole',P_,F,P_[:,:2],None,np.concatenate(C_))
    for _ in range(14): a=r.uniform(0,6.28); f=r.uniform(.75,1.25); s=r.uniform(.012,.034); rr=float(blob(np.array([a]))[0])*f; m.dome('Pothole',(rr*math.cos(a),rr*math.sin(a),-.004 if f>1 else -.06),s,s*.8,8,3)
    w=MB(1); f=.90; P_=np.concatenate([[[0,0,-.034]],np.stack([b[:-1]*f*np.cos(t[:-1]),b[:-1]*f*np.sin(t[:-1]),np.full(nt,-.034)],1)]); w.add('Puddle_Water',P_,[(0,1+i,1+(i+1)%nt) for i in range(nt)],P_[:,:2],None,None,np.tile([0,0,1.],(nt+1,1))); return m,w
def life_glb(fn,shapes):
    G=GLB(); [G.add(f'SM_Stall_{i}',stall(200+i).merged()) for i in range(6)]; G.add('SM_Bus_Stop',busstop().merged()); [G.add(f'SM_Heap_{i}',heap(300+i).merged()) for i in range(3)]
    for n,mt,w in(('SM_Leaves_Edge','D_Leaves3',2.2),('SM_Leaves_All','D_Leaves1',2.),('SM_Manhole_0','D_Manhole5',.78),('SM_Manhole_1','D_Manhole8',1.),('SM_Manhole_2','D_Manhole9',.78),('SM_Tar_Patch','D_TarPatch',2.4)): G.add(n,flat(mt,w,w).merged())
    BL_=np.array(json.load(open(shapes)))
    for v in range(len(BL_)): m,w=pothole(v,BL_); G.add(f'SM_Pothole_{v:02d}',m.merged()); G.add(f'SM_Pothole_Water_{v:02d}',w.merged())
    G.save(fn); return BL_
# ================================================================ railway pieces: 5 m of track, pier, deck, mast for the wire
def extrude(m,mat,prof,y0,y1,col=None,soft=50.):
    """closed outline (x,z), counter-clockwise seen from the front (-y), drawn along y; ends open; corners flatter than 'soft' shade smooth"""
    p=np.array(prof,float); n=len(p); d=np.roll(p,-1,0)-p; l=np.linalg.norm(d,axis=1); d/=l[:,None]; nn=np.stack([d[:,1],-d[:,0]],1); cs=math.cos(math.radians(soft)); P=[];N=[];F=[];U=[]; a=0.
    for i in range(n):
        j=(i+1)%n; n0=nn[i-1]*l[i-1]+nn[i]*l[i] if nn[i-1]@nn[i]>cs else nn[i]; n1=nn[i]*l[i]+nn[j]*l[j] if nn[j]@nn[i]>cs else nn[i]; o=len(P); P+=[(p[i,0],y0,p[i,1]),(p[j,0],y0,p[j,1]),(p[j,0],y1,p[j,1]),(p[i,0],y1,p[i,1])]; N+=[(n0[0],0,n0[1]),(n1[0],0,n1[1]),(n1[0],0,n1[1]),(n0[0],0,n0[1])]; U+=[(a,y0),(a+l[i],y0),(a+l[i],y1),(a,y1)]; F+=[(o,o+1,o+2),(o,o+2,o+3)]; a+=l[i]
    m.put(mat,P,F,N,col,U)
def track(L):
    m=MB(7); y=L/2+.06; pf=[(-2.35,-.55),(-1.55,.0),(1.55,.0),(2.35,-.55)]
    for (x0,z0),(x1,z1) in zip(pf,pf[1:]):
        n=8; X=np.linspace(x0,x1,n+1); Zz=np.linspace(z0,z1,n+1); Y=np.linspace(-y,y,18); gx,gy=np.meshgrid(X,Y); gz=np.tile(Zz,(18,1))+m.r.normal(0,.022,gx.shape)*(abs(gy)<y-.01); V=np.stack([gx,gy,gz],-1).reshape(-1,3); i=(np.arange(n)+np.arange(17)[:,None]*(n+1)).ravel(); m.add('Rail_Ballast',V,np.concatenate([np.stack([i,i+1,i+n+2],1),np.stack([i,i+n+2,i+n+1],1)]),V[:,:2])
    k=round(L/.62); ys=(np.arange(k)+.5)/k*L-L/2; s=.838; R='P_Rust'
    for v in ys:                                                                      # sleepers: wider at the foot, lower in the middle
        for x0,x1,za,zb in((-1.28,-.42,.07,.055),(-.42,.42,.055,.055),(.42,1.28,.055,.07)): m.hexa('P_Concrete',[[[(x,v+q*(.12 if k_==0 else .098),-.12 if k_==0 else zz) for k_ in(0,1)] for q in(-1,1)] for x,zz in((x0,za),(x1,zb))],.013,skip='b'+('r' if x0<-1 else 'l' if x1>1 else 'rl'),col=[.35,0,0,1])
    for sx in(-1,1):                                                                  # rail with foot, web and round head; pads, clips and their bolts
        e=lambda L_:[(sx*s+a,b) for a,b in L_]; extrude(m,R,e([(-.068,.078),(.068,.078),(.068,.087),(.030,.096),(.014,.108),(.0085,.130),(.0085,.185),(.016,.203),(.030,.208),(-.030,.208),(-.016,.203),(-.0085,.185),(-.0085,.130),(-.014,.108),(-.030,.096),(-.068,.087)]),-y,y); extrude(m,'Rail_Steel',e([(-.034,.206),(.034,.206),(.034,.224),(.031,.232),(.022,.2365),(.0,.238),(-.022,.2365),(-.031,.232),(-.034,.224)]),-y,y)
        for v in ys:
            m.boxes(R,[(sx*s-.115,sx*s+.115,v-.075,v+.075,.066,.079)],r=.002)
            for q in(-1,1): x=sx*s+q*.082; m.boxes(R,[(x-.022,x+.022,v-.030,v+.030,.079,.092)],r=.003,flat='b'); m.tube(R,[(x+q*.012,v-.026,.094),(x-q*.024,v-.030,.098),(x-q*.030,v,.100),(x-q*.024,v+.030,.098),(x+q*.012,v+.026,.094),(x+q*.016,v,.106)],.0068,6,bend=.02,k=2)
    return m
def rails_glb(fn):
    G=GLB(); T={}; t=track(5.); G.add('SM_Track',t.merged()); T['track']=t.tris(); B='Bridge_Concrete'
    m=MB(8); m.cyl(B,(0,0,-14),(0,0,-1.9),.75,18,False); m.lathe(B,(0,0,-2.30),[(.75,0),(.765,.10),(.795,.21)],36); m.boxes(B,[(-1.9,1.9,-.8,.8,-2.1,-1.1)],r=.03); G.add('SM_Pier',m.merged()); T['pier']=m.tris()
    m=MB(9); m.boxes(B,[(-2.6,2.6,-2.54,2.54,-1.25,-.35)],skip='fk',r=.02); m.boxes(B,[(-2.75,-2.55,-2.54,2.54,-.5,.55),(2.55,2.75,-2.54,2.54,-.5,.55)],skip='fk',r=.022); G.add('SM_Rail_Deck',m.merged()); T['deck']=m.tris()
    m=MB(10); W='P_Galv'; x0,x1=-2.75,-2.6; m.boxes(W,[(x0,x1,-.09,-.080,-.6,6.6),(x0,x1,.080,.09,-.6,6.6)],r=.002,flat='b'); m.boxes(W,[(-2.679,-2.671,-.080,.080,-.6,6.598)],flat='frlktb'); m.boxes(W,[(x0-.09,x1+.09,-.17,.17,-.02,.0)],r=.004); [m.bolt((x,y,0.),(0,0,1),.013) for x in(x0-.05,x1+.05) for y in(-.13,.13)]          # H girder on a foot plate
    m.tube(W,[(-2.60,0,6.14),(.45,0,6.14)],.032,14); m.tube(W,[(-2.62,0,5.2),(.1,0,6.1)],.026,14); m.tube(W,[(-2.60,0,6.45),(-1.2,0,6.17)],.010,8); [m.boxes(W,[(x1-.012,x1+.012,-.10,.10,z-.05,z+.05)],r=.003) for z in(5.2,6.14,6.45)]; [m.bolt((x1+.012,y,z),(1,0,0),.008) for z in(5.2,6.14) for y in(-.075,.075)]; m.lathe(W,(.10,0,6.12),[(.045,-.05),(.045,.05)],12,ax=(1,0,0)); m.boxes(W,[(.38,.42,-.03,.03,5.98,6.11)],r=.004); m.tube(W,[(.40,0,5.98),(.40,0,5.86)],.012,8)
    d=np.array([.5,0,.15]); d/=np.linalg.norm(d); P=[(.03,0)]                          # row of discs in the slanting stay
    for i in range(6): a=.02+i*.080; P+=[(.032,a),(.070,a+.018),(.071,a+.026),(.034,a+.044)]
    m.lathe('P_Insulator',(-2.4,0,5.35-.075),P+[(.03,.52),(0,.52)],16,ax=d); m.lathe('P_Insulator',(-2.30,0,6.14),[(.034,0),(.060,.02),(.061,.03),(.036,.05),(.060,.07),(.061,.08),(.036,.10),(.060,.12),(.061,.13),(.034,.15)],16,ax=(1,0,0)); G.add('SM_Mast',m.merged()); T['mast']=m.tris(); G.save(fn); return T
