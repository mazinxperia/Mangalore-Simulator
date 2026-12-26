"""Close-up objects of the NorthernSky compound with real thickness, hinges, bolts, seams and handles.
-> glb/home_objects.glb + home_objects.json  (places [x,y,z,yaw CCW from east] and the old meshes each new one replaces)
Run: python a41_home_objects.py "<L>" """
import sys,re; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from kit import sidesof
V=lambda *a:np.array(a,float); PI=math.pi; rg=np.random.default_rng(41)
def unit(v): v=np.asarray(v,float); return v/max(np.linalg.norm(v),1e-12)
def Rx(a): c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); return np.array([[1,0,0],[0,c,-s],[0,s,c]],float)
def Ry(a): c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); return np.array([[c,0,s],[0,1,0],[-s,0,c]],float)
def Rz(a): c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); return np.array([[c,-s,0],[s,c,0],[0,0,1]],float)
# colours are linear
WHITE=(.62,.62,.60); BLACK=(.018,.018,.02); DARK=(.045,.047,.05); GREY=(.20,.21,.21); LGREY=(.42,.43,.43); ORANGE=(.72,.17,.012); RED=(.42,.014,.012); BLUE=(.012,.07,.30); CHROME=(.55,.56,.58); RUBBER=(.014,.014,.014); PAPER=(.74,.73,.68); AMBER=(1.,.42,.02); LAMP=(.85,.92,1.)
class O:
    """one object: local metres, origin at the foot middle"""
    def __init__(s): s.d={}; s.R=np.eye(3); s.t=np.zeros(3)
    def at(s,t=(0,0,0),R=None):
        o=O(); o.d=s.d; o.R=s.R if R is None else s.R@R; o.t=s.t+s.R@np.asarray(t,float); return o
    def put(s,mat,P,N,F,col=GREY,UV=None,shade=True):
        P=np.asarray(P,float)@s.R.T+s.t; N=np.asarray(N,float)@s.R.T; F=np.asarray(F,np.int64).reshape(-1,3)
        N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
        a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; g=np.cross(b-a,c-a); flip=(g*(N[F[:,0]]+N[F[:,1]]+N[F[:,2]])).sum(1)<0; F=F.copy(); F[flip]=F[flip][:,::-1]
        if UV is None:
            k=np.abs(N).argmax(1); UV=np.where(k[:,None]==0,P[:,[1,2]],np.where(k[:,None]==1,P[:,[0,2]],P[:,[0,1]]))
        C=np.ones((len(P),4)); C[:,:3]=col
        if shade and mat in('P_Paint','P_Plastic','W_Metal'):                       # small wear: parts differ a little, dirt near the floor
            C[:,:3]*=rg.uniform(.93,1.05); C[:,:3]*=(1-.22*np.exp(-np.clip(P[:,2],0,None)/.10))[:,None]
        s.d.setdefault(mat,[]).append((P,F,N,np.asarray(UV,float),C))
    # ---------------- shapes
    def box(s,mat,x0,x1,y0,y1,z0,z1,col=GREY,b=.004):
        """box with chamfered edges, normals make them look round"""
        lo,hi=V(x0,y0,z0),V(x1,y1,z1); lo,hi=np.minimum(lo,hi),np.maximum(lo,hi); c=(lo+hi)/2; h=(hi-lo)/2; b=min(b,.45*h.min()*2/1.0,.9*h.min())
        P=[];N=[];idx={}
        S=[(i,j,k) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
        for q in S:
            for ax in range(3):
                p=c+np.array(q)*(h-b); p[ax]=c[ax]+q[ax]*h[ax]; n=np.zeros(3); n[ax]=q[ax]; idx[q,ax]=len(P); P.append(p); N.append(n)
        F=[]
        def quad(a,b_,c_,d): F.extend([(a,b_,c_),(a,c_,d)])
        for ax in range(3):
            u,v=[i for i in range(3) if i!=ax]
            for sg in(-1,1):
                def K(su,sv): q=[0,0,0]; q[ax]=sg; q[u]=su; q[v]=sv; return idx[tuple(q),ax]
                quad(K(-1,-1),K(1,-1),K(1,1),K(-1,1))
        for ax in range(3):                                                       # edges running along ax
            u,v=[i for i in range(3) if i!=ax]
            for su in(-1,1):
                for sv in(-1,1):
                    def K(sa,w): q=[0,0,0]; q[ax]=sa; q[u]=su; q[v]=sv; return idx[tuple(q),w]
                    quad(K(-1,u),K(1,u),K(1,v),K(-1,v))
        for q in S: F.append((idx[q,0],idx[q,1],idx[q,2]))
        P=np.array(P); F=np.array(F); a,b_,d=P[F[:,0]],P[F[:,1]],P[F[:,2]]; fl=(np.cross(b_-a,d-a)*((a+b_+d)/3-c)).sum(1)<0; F[fl]=F[fl][:,::-1]; N=np.array(N)
        s.put(mat,P,N,F,col)
    def prism(s,mat,pts,z0,z1,col=GREY,b=.005):
        """convex outline (ccw) from z0 to z1 with chamfered top and bottom"""
        p=np.asarray(pts,float); n=len(p); e=np.roll(p,-1,0)-p; e/=np.maximum(np.linalg.norm(e,axis=1),1e-9)[:,None]; en=np.stack([e[:,1],-e[:,0]],1); vn=en+np.roll(en,1,0); vn/=np.maximum(np.linalg.norm(vn,axis=1),1e-9)[:,None]
        b=min(b,(z1-z0)*.45); ins=p-vn*b; up=lambda q,z:np.c_[q,np.full(n,z)]; side=np.c_[vn,np.zeros(n)]; dn=np.tile([0,0,-1.],(n,1)); to=np.tile([0,0,1.],(n,1))
        P=np.concatenate([up(ins,z0),up(p,z0+b),up(p,z1-b),up(ins,z1),up(ins,z0),up(ins,z1)]); N=np.concatenate([dn,side,side,to,dn,to]); F=[]
        for r in range(3):
            for i in range(n): a,c=r*n+i,r*n+(i+1)%n; F+=[(a,c,c+n),(a,c+n,a+n)]
        for i in range(1,n-1): F+=[(4*n,4*n+i+1,4*n+i),(5*n,5*n+i,5*n+i+1)]
        s.put(mat,P,N,F,col)
    def rprism(s,mat,x0,x1,y0,y1,z0,z1,r,col=GREY,b=.005,k=5):
        """box with round upright corners"""
        r=min(r,(x1-x0)/2-1e-3,(y1-y0)/2-1e-3); L=[]
        for cx,cy,a0 in((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)):
            for t in np.linspace(a0,a0+90,k+1): L.append((cx+r*math.cos(math.radians(t)),cy+r*math.sin(math.radians(t))))
        s.prism(mat,L,z0,z1,col,b)
    def tube(s,mat,pts,r,col=GREY,n=10,cap=True,bend=0.,k=5,closed=False):
        pts=[np.asarray(p,float) for p in pts]
        if bend and len(pts)>2:
            Q=[pts[0]]
            for i in range(1,len(pts)-1):
                a,c,d=pts[i-1],pts[i],pts[i+1]; u,v=unit(a-c),unit(d-c); R=min(bend,np.linalg.norm(a-c)*.48,np.linalg.norm(d-c)*.48); p0,p1=c+u*R,c+v*R
                Q+=[(1-t)**2*p0+2*t*(1-t)*c+t*t*p1 for t in np.linspace(0,1,k+1)]
            pts=Q+[pts[-1]]
        if closed: pts=pts+[pts[0]]
        n=max(n,sidesof(r)) if n>6 else n; P0=np.array(pts); m=len(P0); d=np.diff(P0,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1),1e-9)[:,None]
        T=np.concatenate([d[:1],d[:-1]+d[1:],d[-1:]]); T/=np.maximum(np.linalg.norm(T,axis=1),1e-9)[:,None]
        if closed: T[0]=T[-1]=unit(d[0]+d[-1])
        u=unit(np.cross(T[0],[0,0,1.] if abs(T[0][2])<.9 else [1.,0,0])); P=[];N=[];UV=[]; L=0; th=np.linspace(0,2*PI,n+1)
        for i in range(m):
            u=unit(u-T[i]*(u@T[i])); v=np.cross(T[i],u); c=np.cos(th)[:,None]*u+np.sin(th)[:,None]*v
            L+=0 if i==0 else np.linalg.norm(P0[i]-P0[i-1]); P.append(P0[i]+c*r); N.append(c); UV.append(np.c_[th*r,np.full(n+1,L)])
        F=[]
        for i in range(m-1):
            for j in range(n): a=i*(n+1)+j; F+=[(a,a+1,a+n+2),(a,a+n+2,a+n+1)]
        s.put(mat,np.concatenate(P),np.concatenate(N),F,col,np.concatenate(UV))
        if cap and not closed:
            for i,nn in((0,-T[0]),(m-1,T[-1])):
                Q=np.concatenate([[P0[i]],P[i][:-1]]); s.put(mat,Q,np.tile(nn,(n+1,1)),[(0,1+j,1+(j+1)%n) for j in range(n)],col)
    def lathe(s,mat,prof,c=(0,0,0),ax=(0,0,1),col=GREY,n=16,smooth=False):
        """prof: [(radius, height along ax)] from bottom to top"""
        n=max(n,sidesof(max(p[0] for p in prof))) if n>6 else n; c=np.asarray(c,float); ax=unit(ax); u=unit(np.cross(ax,[0,0,1.] if abs(ax[2])<.9 else [1.,0,0])); v=np.cross(ax,u); th=np.linspace(0,2*PI,n+1); cs=np.cos(th)[:,None]*u+np.sin(th)[:,None]*v
        S=[]
        for (r0,h0),(r1,h1) in zip(prof,prof[1:]):
            dr,dh=r1-r0,h1-h0; l=math.hypot(dr,dh)
            if l>1e-6: S.append((r0,h0,r1,h1,dh/l,-dr/l,l))
        lim=-2. if smooth else math.cos(math.radians(46 if n>6 else 2))
        for i,(r0,h0,r1,h1,nr,nh,l) in enumerate(S):
            a=(nr,nh); b=(nr,nh)
            if i and nr*S[i-1][4]+nh*S[i-1][5]>lim: a=unit([nr*l+S[i-1][4]*S[i-1][6],nh*l+S[i-1][5]*S[i-1][6]])
            if i<len(S)-1 and nr*S[i+1][4]+nh*S[i+1][5]>lim: b=unit([nr*l+S[i+1][4]*S[i+1][6],nh*l+S[i+1][5]*S[i+1][6]])
            P=np.concatenate([c+ax*h0+cs*r0,c+ax*h1+cs*r1]); N=np.concatenate([cs*a[0]+ax*a[1],cs*b[0]+ax*b[1]])
            F=[]
            for j in range(n):
                if r0>1e-5: F.append((j,j+1,j+n+2))
                if r1>1e-5: F.append((j,j+n+2,j+n+1))
            s.put(mat,P,N,F,col)
    def cyl(s,mat,p,q,r,col=GREY,n=14,b=None):
        p,q=np.asarray(p,float),np.asarray(q,float); L=np.linalg.norm(q-p); b=min(r*.18,L*.3,.004) if b is None else b
        s.lathe(mat,[(0,0),(r-b,0),(r,b),(r,L-b),(r-b,L),(0,L)],p,(q-p)/L,col,n)
    def sphere(s,mat,c,r,col=GREY,n=14,m=9): s.lathe(mat,[(r*math.sin(t),-r*math.cos(t)) for t in np.linspace(0,PI,m+1)],c,(0,0,1),col,n,True)
    def ring(s,mat,c,R,r,ax=(0,0,1),col=GREY,n=24,m=6):
        ax=unit(ax); u=unit(np.cross(ax,[0,0,1.] if abs(ax[2])<.9 else [1.,0,0])); v=np.cross(ax,u); c=np.asarray(c,float)
        s.tube(mat,[c+R*(math.cos(t)*u+math.sin(t)*v) for t in np.linspace(0,2*PI,n,endpoint=False)],r,col,m,False,closed=True)
    def bolt(s,p,ax,r=.010,col=LGREY):
        ax=unit(ax); s.lathe('W_Metal',[(0,0),(r*1.5,0),(r*1.5,r*.22),(0,r*.22)],p,ax,col,12); s.lathe('W_Metal',[(r,r*.22),(r,r*.8),(r*.82,r*.95),(0,r*.95)],p,ax,col,6)
    def hinge(s,p,axis=(0,0,1),L=.09,r=.009,col=DARK):
        p=np.asarray(p,float); a=unit(axis)
        for i in range(3): s.cyl('W_Metal',p+a*(L*(i/3-.5)+.001),p+a*(L*((i+1)/3-.5)-.001),r,col,10)
        s.cyl('W_Metal',p-a*(L/2+.006),p+a*(L/2+.006),r*.45,LGREY,8)
    def quad(s,mat,pts,col=GREY,uv=None):
        P=np.asarray(pts,float); n=unit(np.cross(P[1]-P[0],P[3]-P[0])); s.put(mat,P,np.tile(n,(4,1)),[(0,1,2),(0,2,3)],col,uv)
    def honeycomb(s,mat,x0,x1,z0,z1,y,holes,dx,dz,r,col,rim='W_Metal',rcol=GREY):
        """two skins at -y and +y; holes = [(x,z)] in columns dx apart, cells dz high; every hole is a hexagon with radius r and a wall between the skins"""
        xs=sorted({round(h[0],5) for h in holes}); E=sorted({x0,x1,*[x-dx/2 for x in xs],*[x+dx/2 for x in xs]}); E=[e for i,e in enumerate(E) if i==0 or e-E[i-1]>1e-4]; A=np.arange(6)*PI/3; H=np.stack([np.cos(A),np.sin(A)],1)*r
        def flat(P,F):
            P=np.array(P,float); F=np.array(F)
            for sg in(-1,1): s.put(mat,np.c_[P[:,0],np.full(len(P),sg*y),P[:,1]],np.tile([0,sg,0],(len(P),1)),F,col)
        for a,b in zip(E,E[1:]):
            m=(a+b)/2; Z=sorted(h[1] for h in holes if abs(h[0]-m)<1e-3); lo=z0
            for z in Z:
                if z-dz/2-lo>1e-4: flat([(a,lo),(b,lo),(b,z-dz/2),(a,z-dz/2)],[(0,1,2),(0,2,3)])
                c=[(b,z+dz/2),(a,z+dz/2),(a,z-dz/2),(b,z-dz/2)]; P=[(m+q[0],z+q[1]) for q in H]+c; flat(P,[(0,1,6),(1,2,6),(2,7,6),(2,3,7),(3,8,7),(3,4,8),(4,5,8),(5,9,8),(5,0,9),(0,6,9)]); lo=z+dz/2
                for i in range(6): p,q=H[i],H[(i+1)%6]; n=-(p+q)/np.linalg.norm(p+q); s.put(mat,[(m+p[0],-y,z+p[1]),(m+q[0],-y,z+q[1]),(m+q[0],y,z+q[1]),(m+p[0],y,z+p[1])],np.tile([n[0],0,n[1]],(4,1)),[(0,1,2),(0,2,3)],col)
                for sg in(-1,1):                                                      # rolled edge round the hole
                    R0,R1=[np.c_[m+H[:,0]*k,np.full(6,sg*yy),z+H[:,1]*k] for k,yy in((1.075,y),(1.0,y+.0022))]; R2_=np.c_[m+H[:,0]*.97,np.full(6,sg*y),z+H[:,1]*.97]; out=np.c_[H[:,0],0*A,H[:,1]]/r
                    for Q0,Q1,n0,n1 in((R0,R1,out*.8+[0,sg*.6,0],np.tile([0,sg,0],(6,1))),(R1,R2_,np.tile([0,sg,0],(6,1)),-out*.8+[0,sg*.6,0])): s.put(mat,np.concatenate([Q0,Q1]),np.concatenate([n0,n1]),[(i,(i+1)%6,6+(i+1)%6) for i in range(6)]+[(i,6+(i+1)%6,6+i) for i in range(6)],col)
            if z1-lo>1e-4: flat([(a,lo),(b,lo),(b,z1),(a,z1)],[(0,1,2),(0,2,3)])
    def weld(s,mat,p,q,r=.0035,col=GREY):
        p,q=np.asarray(p,float),np.asarray(q,float); n=max(3,int(np.linalg.norm(q-p)/.008)); s.tube(mat,[p+(q-p)*i/n for i in range(n+1)],r,col,5,False)
    def merged(s):
        out=[]
        for m,L in s.d.items():
            o=np.cumsum([0]+[len(q[0]) for q in L]); P=np.concatenate([q[0] for q in L])
            out.append(dict(mat=m,P=P,F=np.concatenate([q[1]+o[i] for i,q in enumerate(L)]),N=np.concatenate([q[2] for q in L]),UV=[np.concatenate([q[3] for q in L]),np.c_[P[:,2],np.full(len(P),9.)]],C=np.concatenate([q[4] for q in L])))
        return out
G=GLB(); J={}; INFO={}
def emit(name,o,places,replaces,group):
    M=o.merged(); G.add(name,M); P=np.concatenate([p['P'] for p in M]); t=int(sum(len(p['F']) for p in M)); sz=np.round(P.max(0)-P.min(0),2).tolist()
    J[name]=dict(places=[[round(float(v),3) for v in p] for p in places],replaces=replaces,group=group,size=sz,tris=t,mats=sorted(p['mat'] for p in M)); say(name,sz,t)
# ------------------------------------------------------------------ frames of the old model
a40=math.radians(-40); PL=Rz(-40)
def gate_pt(x,y,z=0.): return PL@(V(-127.6,36.7,0)+V(.832,-.555,0)*x+V(.555,.832,0)*y)+V(0,0,-6.45+z)
GYAW=math.degrees(math.atan2(-.555,.832))-40
FRO=(PL,PL@V(-76.6,30.,0)); ue=unit(V(28.,-17.2,0)); BYAW=math.degrees(math.atan2(ue[1],ue[0]))-40; BO=PL@V(-72.,50.2,0); BR=Rz(BYAW)
F1=-2.95; GZF=F1+.02; CEIL=.5-.62
def bak(x,y,z=GZF): return BO+BR@V(x,y,0)+V(0,0,z)
# ================================================================== 1 boom barriers
def barrier(L):
    o=O(); o.box('W_Metal',-.25,.25,-.22,.22,0,.012,DARK,.003)
    for x in(-.215,.215):
        for y in(-.19,.19): o.bolt((x,y,.012),(0,0,1),.014)
    o.rprism('P_Paint',-.19,.19,-.165,.165,.012,1.0,.028,ORANGE,.006)
    o.rprism('P_Plastic',-.186,.186,-.161,.161,.998,1.012,.026,RUBBER,.002)
    o.rprism('P_Paint',-.20,.20,-.175,.175,1.01,1.055,.045,ORANGE,.014)
    for x in(-.175,.175):
        for y in(-.152,.152): o.cyl('P_Plastic',(x*1.085,y*1.06,.02),(x*1.085,y*1.06,.96),.006,RUBBER,8) if False else None
    # service door on the face towards the drive-way: dark gap, raised leaf, two hinges, lock
    o.box('P_Plastic',.189,.1915,-.128,.128,.095,.885,BLACK,.001); o.box('P_Paint',.190,.197,-.122,.122,.101,.879,ORANGE,.003)
    for z in(.22,.76): o.hinge((.198,.127,z))
    o.cyl('W_Metal',(.195,-.085,.56),(.204,-.085,.56),.017,CHROME); o.box('P_Plastic',.2035,.2048,-.0875,-.0825,.55,.57,BLACK,.0005)
    def louvre(x,sg,y0,y1,z,c):
        """pressed slot: a small roof over a dark gap"""
        o.box('P_Plastic',min(x,x+sg*.0012),max(x,x+sg*.0012),y0,y1,z,z+.010,BLACK,.0003); P=[(x+sg*.0005,y0,z+.018),(x+sg*.0005,y1,z+.018),(x+sg*.007,y1-.004,z+.009),(x+sg*.007,y0+.004,z+.009)]; o.put('P_Paint',P,[(sg*.3,0,.95),(sg*.3,0,.95),(sg*.9,0,.45),(sg*.9,0,.45)],[(0,1,2),(0,2,3)],c)
        for q,yy,ny in((0,y0,-1),(1,y1,1)): a=P[0] if q==0 else P[1]; b=P[3] if q==0 else P[2]; o.put('P_Paint',[a,b,(x+sg*.0005,yy,z+.006)],np.tile([sg*.3,ny,0],(3,1)),[(0,1,2)],c)
    for i in range(7): louvre(.197,1,-.075,.075,.14+i*.024,ORANGE)
    for i in range(7): louvre(-.190,-1,-.075,.075,.72+i*.024,ORANGE)
    o.box('P_Plastic',.197,.1985,-.05,.05,.68,.74,PAPER,.0005); o.box('P_Plastic',.1984,.199,-.04,.04,.700,.706,BLACK,.0001); o.box('P_Plastic',.1984,.199,-.04,.025,.716,.721,BLACK,.0001); o.prism('P_Plastic',[(-.024,0),(.024,0),(0,.042)],0,.0012,AMBER,.0002) if False else None
    o.lathe('W_Metal',[(.021,0),(.021,.004),(.013,.007),(.013,.020),(0,.021)],(.197,-.085,.50),(1,0,0),CHROME,16); o.box('W_Metal',.214,.224,-.115,-.055,.494,.506,CHROME,.004)                    # turning handle under the lock
    for y in(-.150,.150):
        for x in(-.12,.12): o.bolt((x,math.copysign(.1752,y),1.030),(0,math.copysign(1,y),0),.0045,CHROME)
    for x,sg in((.2002,1),(-.2002,-1)): [o.bolt((x,y,1.030),(sg,0,0),.0045,CHROME) for y in(-.10,.10)]
    for x in(.176,-.176):                                                     # rubber buffer strips on the front corners
        o.box('P_Plastic',x-.012,x+.012,-.1705,-.150,.06,.93,RUBBER,.004); [o.bolt((x,-.1705,z),(0,-1,0),.0035,CHROME) for z in(.12,.50,.87)]
    o.tube('P_Plastic',[(-.10,.165,.12),(-.10,.215,.10),(-.10,.225,-.02)],.016,DARK,12,bend=.05); [o.ring('P_Plastic',(-.10,.165+.05*min(1,k/3.),.12-.0*k-.035*max(0,k-3)),.0165,.0018,(0,1,0) if k<3 else (0,.3,1),DARK,14,5) for k in range(6)]; o.lathe('W_Metal',[(.024,0),(.024,.008),(.018,.012)],(-.10,.165,.12),(0,1,0),CHROME,16)
    for zz in(.013,): o.weld('W_Metal',(-.19,-.168,zz),(.19,-.168,zz),.004,DARK); o.weld('W_Metal',(.193,-.165,zz),(.193,.165,zz),.004,DARK); o.weld('W_Metal',(-.193,-.165,zz),(-.193,.165,zz),.004,DARK)
    # shaft, flange, arm clamp
    py=-.245; Zp=.965; o.lathe('W_Metal',[(0,0),(.075,0),(.075,.018),(.06,.03),(.032,.032),(.032,.075),(0,.075)],(0,-.163,Zp),(0,-1,0),GREY,20)
    for a in range(4): o.bolt((.055*math.cos(a*PI/2+.78),-.181,Zp+.055*math.sin(a*PI/2+.78)),(0,-1,0),.008)
    A=80; arm=o.at((0,py,Zp),Ry(-A))                                          # +x of the arm frame points up by 80 degrees
    arm.box('W_Metal',-.09,.20,-.033,.033,-.065,.065,DARK,.008)
    for x in(-.04,.04,.14):
        for z in(-.04,.04): arm.bolt((x,-.033,z),(0,-1,0),.009)
    arm.rprism('P_Paint',.12,L,-.028,.028,-.045,.045,.024,WHITE,.010)
    for i in range(int((L-.1)/.9)):
        x=.5+i*.9
        if x+.45<L-.05: arm.rprism('P_Paint',x,x+.45,-.0295,.0295,-.0462,.0462,.026,RED,.010)
    arm.rprism('P_Plastic',.20,L-.02,-.012,.012,-.058,-.044,.008,RUBBER,.003); [arm.lathe('P_Plastic',[(.022,0),(.022,.004),(.018,.0065),(0,.0075)],(x,sg*.0290,.0),(0,sg,0),(.50,.02,.012) if k%2 else (.62,.60,.52),20) for k,x in enumerate(np.arange(1.18,L-.2,.9)) for sg in(-1,1)]
    arm.rprism('P_Plastic',L-.015,L+.045,-.032,.032,-.050,.050,.028,RUBBER,.014)
    arm.box('W_Metal',-.30,-.07,-.012,.012,-.025,.025,DARK,.004)             # counterweight
    [arm.rprism('W_Metal',-.40+k*.041,-.361+k*.041,-.035,.035,-.065,.065,.010,GREY,.004) for k in range(4)]; [arm.bolt((x,-.0135,z),(0,-1,0),.010) for x in(-.10,-.17) for z in(.0,)]; [arm.cyl('W_Metal',(-.415,y,z),(-.225,y,z),.007,CHROME,10) for y,z in((-.018,-.035),(.018,.035))]; [arm.lathe('W_Metal',[(.013,0),(.013,.009),(0,.010)],(x,y,z),(sg,0,0),CHROME,6) for x,sg in((-.40,-1),(-.238,1)) for y,z in((-.018,-.035),(.018,.035))]
    # warning lamp on the cabinet
    o.cyl('P_Plastic',(0,0,1.055),(0,0,1.085),.055,BLACK,20); o.lathe('P_Light',[(.045,0),(.045,.04),(.036,.062),(.018,.074),(0,.077)],(0,0,1.085),(0,0,1),AMBER,16,True)
    for a in range(4): t=a*PI/2; o.tube('W_Metal',[(.052*math.cos(t),.052*math.sin(t),1.08),(.052*math.cos(t),.052*math.sin(t),1.14),(0,0,1.172)],.0025,CHROME,6,bend=.03)
    return o
# ================================================================== 2 guard booth and gate leaves
def booth():
    o=O(); SG='MI_Sage_Canopy'; W='W_Metal'; AL=(.46,.47,.47)
    o.box('P_Concrete',-.87,.87,-1.27,1.27,0,.10,(.35,.34,.32),.012); o.box('P_Plastic',-.72,.72,-1.12,1.12,.099,.106,(.14,.135,.125),.001)
    Z0,Z1=.10,2.62; T=.08
    # front (y=-1.2) with window, back (y=+1.2) with door, right (x=+.8) with window, left solid
    def wx(y0,y1,holes):
        xs=sorted({-.8,.8,*[v for h in holes for v in h[:2]]})
        for a,b in zip(xs,xs[1:]):
            z=Z0
            for h in holes:
                if h[0]<(a+b)/2<h[1]:
                    if h[2]-z>.01: o.box(SG,a,b,y0,y1,z,h[2],b=.003)
                    z=h[3]
            if Z1-z>.01: o.box(SG,a,b,y0,y1,z,Z1,b=.003)
    wx(-1.2,-1.2+T,[(-.66,.66,1.08,2.10)]); wx(1.2-T,1.2,[(-.45,.45,Z0,2.16)])
    o.box(SG,-.8,-.8+T,-1.12,1.12,Z0,Z1,b=.003)
    for a,b,c,d in((-1.12,-.86,Z0,Z1),(-.86,.90,Z0,1.08),(-.86,.90,2.10,Z1),(.90,1.12,Z0,Z1)): o.box(SG,.8-T,.8,a,b,c,d,b=.003)
    o.box('MI_Sage_Canopy',-.90,.90,-1.34,1.30,2.62,2.70,b=.012); o.box('P_Plastic',-.905,.905,-1.345,1.305,2.675,2.705,DARK,.004); o.box('MI_Soffit',-.72,.72,-1.12,1.12,2.605,2.62,b=.001)
    AN=AL; e=.0022                                                                # corner angles and cover strips with rivets, base channel
    for sx in(-1,1):
        for sy in(-1,1):
            x,yy=sx*.8,sy*1.2; o.box(W,min(x,x+sx*e),max(x,x+sx*e),min(yy+sy*e,yy-sy*.038),max(yy+sy*e,yy-sy*.038),Z0,Z1-.004,AN,.0006); o.box(W,min(x+sx*e,x-sx*.038),max(x+sx*e,x-sx*.038),min(yy,yy+sy*e),max(yy,yy+sy*e),Z0,Z1-.004,AN,.0006)
            for z in np.arange(Z0+.12,Z1-.1,.30): o.lathe(W,[(.0042,0),(.0036,.0014),(0,.002)],(x+sx*e,yy-sy*.020,z),(sx,0,0),CHROME,8); o.lathe(W,[(.0042,0),(.0036,.0014),(0,.002)],(x-sx*.020,yy+sy*e,z),(0,sy,0),CHROME,8)
    for x0,x1,y0,y1 in((-.815,.815,-1.215,-1.2),(-.815,-.45,1.2,1.215),(.45,.815,1.2,1.215),(-.815,-.8,-1.2,1.2),(.8,.815,-1.2,1.2)): o.box(W,x0,x1,y0,y1,.10,.165,AN,.003)
    for yy in(-.42,.40): o.box(SG,-.8045,-.8,yy-.03,yy+.03,.17,Z1-.006,b=.0015); [o.lathe(W,[(.0042,0),(.0036,.0014),(0,.002)],(-.8045,yy+q,z),(-1,0,0),CHROME,8) for q in(-.018,.018) for z in np.arange(.30,2.5,.36)]
    for i in range(9): o.box(SG,-.813,-.798,-1.02,-.66,2.18+i*.030,2.186+i*.030,b=.0012); o.quad(SG,[(-.8005,-1.02,2.206+i*.030),(-.8005,-.66,2.206+i*.030),(-.812,-.66,2.184+i*.030),(-.812,-1.02,2.184+i*.030)])   # vent high up in the closed wall
    for y0,y1,z0,z1 in((-1.04,-.64,2.155,2.175),(-1.04,-.64,2.455,2.475),(-1.04,-1.02,2.175,2.455),(-.66,-.64,2.175,2.455)): o.box(W,-.816,-.8,y0,y1,z0,z1,AN,.003)
    def hood(q,w):
        """bent sheet over a window, with cheeks and two stays. q: like slider, origin at the sill middle"""
        z=1.075; P=[(0,z+.10),(-.34,z+.02),(-.345,z-.015)]
        for (y0,z0),(y1,z1_) in zip(P,P[1:]):
            d=np.array([y1-y0,z1_-z0]); d/=np.linalg.norm(d); nn=np.array([d[1],-d[0]]); nn=nn if nn[1]>0 or d[1]<-.9 and nn[0]<0 else -nn
            for sg,off in((1,0.),(-1,.0022)): q.put(SG,[(-w/2-.09,y0-nn[0]*off,z0-nn[1]*off),(w/2+.09,y0-nn[0]*off,z0-nn[1]*off),(w/2+.09,y1-nn[0]*off,z1_-nn[1]*off),(-w/2-.09,y1-nn[0]*off,z1_-nn[1]*off)],np.tile([0,nn[0]*sg,nn[1]*sg],(4,1)),[(0,1,2),(0,2,3)])
        q.box(W,-w/2-.09,w/2+.09,-.004,.0,z+.09,z+.125,AN,.0012)
        for sx in(-1,1): x=sx*(w/2+.09); [q.put(SG,[(x+sg*.0012,0,z+.10),(x+sg*.0012,-.34,z+.02),(x+sg*.0012,-.345,z-.015),(x+sg*.0012,0,z+.0)],np.tile([sg,0,0],(4,1)),[(0,1,2),(0,2,3)]) for sg in(-1,1)]; q.tube(W,[(x-sx*.03,-.005,z-.09),(x-sx*.03,-.27,z+.028)],.0055,DARK,8)
    def slider(q,w,open_):
        """q: frame with x along the window, -y outside, origin at the sill middle. 1.02 high"""
        h=1.02
        for a,b,c,d in((-w/2,w/2,0,.04),(-w/2,w/2,h-.04,h),(-w/2,-w/2+.035,.04,h-.04),(w/2-.035,w/2,.04,h-.04)): q.box(W,a,b,-.012,.085,c,d,AL,.004)
        for y in(.018,.048): q.box(W,-w/2+.035,w/2-.035,y-.0025,y+.0025,.04,.052,CHROME,.001)
        for x0,x1,y in((-w/2+.035,.02,.018),(-.02-open_,w/2-.035-open_,.048)):
            for a,b,c,d in((x0,x1,.052,.085),(x0,x1,h-.075,h-.042),(x0,x0+.03,.085,h-.075),(x1-.03,x1,.085,h-.075)): q.box(W,a,b,y-.011,y+.011,c,d,AL,.003)
            q.box('MI_Club_Glass',x0+.028,x1-.028,y-.002,y+.002,.083,h-.073,b=.0005)
        q.box('P_Plastic',-.035-open_*0,-.02,.060,.072,.42,.54,BLACK,.003)
        q.box('MI_Sage_Canopy',-w/2-.05,w/2+.05,-.05,.012,-.035,0,b=.006)
    slider(o.at((0,-1.2,1.08)),1.32,.22); slider(o.at((.8,.02,1.08),Rz(90)),1.76,.30); hood(o.at((0,-1.2,1.08)),1.32); hood(o.at((.8,.02,1.08),Rz(90)),1.76)
    # door: frame, leaf with vision glass, hinges, handles, lock, kick plate
    d=o.at((0,1.2,Z0))
    for a,b,c,e in((-.45,-.40,0,2.06),(.40,.45,0,2.06),(-.40,.40,2.01,2.06)): d.box(W,a,b,-.085,.008,c,e,AL,.005)
    DC=(.13,.20,.25)
    for a,b,c,e in((-.397,.397,.012,1.25),(-.397,-.17,1.25,1.80),(.17,.397,1.25,1.80),(-.397,.397,1.80,2.006)): d.box('P_Paint',a,b,-.050,-.010,c,e,DC,.003)
    d.box('MI_Club_Glass',-.17,.17,-.032,-.028,1.25,1.80,b=.0005)
    for y in(-.008,-.052):
        for a,b,c,e in((-.185,.185,1.232,1.25),(-.185,.185,1.80,1.818),(-.185,-.17,1.25,1.80),(.17,.185,1.25,1.80)): d.box(W,a,b,y-.004,y+.004,c,e,AL,.002)
    d.box(W,-.37,.37,-.011,-.006,.04,.24,CHROME,.002); [d.bolt((x,-.006,z),(0,1,0),.005) for x in(-.35,.35) for z in(.06,.22)]
    for z in(.22,1.03,1.84): d.hinge((-.398,.000,z),L=.11)
    for y,sg in((-.010,1),(-.050,-1)):
        d.box(W,.31,.355,y,y+sg*.008,.90,1.09,CHROME,.003); d.tube(W,[(.333,y,1.04),(.333,y+sg*.05,1.04),(.22,y+sg*.05,1.04)],.010,CHROME,10,bend=.018); d.cyl(W,(.333,y,.945),(.333,y+sg*.014,.945),.012,CHROME)
    o.box('P_Concrete',-.55,.55,1.27,1.56,-.02,.055,(.35,.34,.32),.012)                 # step, gutter along the back with a pipe, lamp and bell beside the door
    for q0,q1,z0,z1 in((1.300,1.304,2.60,2.685),(1.384,1.388,2.60,2.675),(1.300,1.388,2.596,2.600)): o.box(W,-.90,.90,q0,q1,z0,z1,AL,.0012)
    [o.box(W,min(x,x+.004),max(x,x+.004),1.300,1.388,2.60,2.675,AL,.001) for x in(-.90,.896)]; o.tube('P_Plastic',[(-.76,1.344,2.60),(-.76,1.344,2.50),(-.76,1.252,2.38),(-.76,1.252,.20),(-.76,1.31,.115)],.026,WHITE,14,bend=.06); [o.box(W,-.80,-.72,1.20,1.282,z,z+.018,CHROME,.002) for z in(.55,1.5,2.2)]
    o.box('P_Paint',-.09,.09,1.2,1.225,2.27,2.33,WHITE,.006); o.lathe('P_Light',[(.050,0),(.050,.018),(.044,.036),(.026,.048),(0,.052)],(0,1.225,2.30),(0,1,0),LAMP,20,True); o.lathe('P_Plastic',[(.056,0),(.056,.010),(.050,.014)],(0,1.223,2.30),(0,1,0),BLACK,20)
    o.box('P_Plastic',.505,.555,1.2,1.216,1.18,1.27,WHITE,.004); o.lathe('P_Plastic',[(.013,0),(.013,.004),(0,.005)],(.53,1.216,1.235),(0,1,0),RED,14)
    # counter under the front window
    o.box('MI_Bench_Timber',-.72,.72,-1.12,-.70,.92,.955,b=.008); o.box('MI_Mahogany',-.72,.72,-.715,-.70,.86,.92,b=.004)
    for x in(-.66,0,.66): o.tube(W,[(x,-1.11,.62),(x,-1.11,.915),(x,-.76,.915)],.012,DARK,8); o.tube(W,[(x,-1.11,.68),(x,-.82,.91)],.009,DARK,8)
    r=o.at((-.14,-.90,.955),Rz(8))                                             # register book, open, with ruled lines
    r.box('P_Paint',-.215,.215,-.15,.15,0,.006,(.05,.012,.012),.002)
    for sg in(-1,1):
        r.box('P_Plastic',sg*.004,sg*.203,-.14,.14,.006,.020,PAPER,.004)
        for i in range(11): r.box('P_Plastic',sg*.015,sg*.190,-.12+i*.022,-.1192+i*.022,.0199,.0203,(.16,.22,.35),.0001)
    r.box('P_Plastic',-.002,.002,-.14,.14,.010,.021,(.3,.29,.26),.001)
    r.cyl('P_Plastic',(.04,-.10,.026),(.17,.03,.026),.0055,(.02,.04,.25),8); r.cyl(W,(.17,.03,.026),(.187,.047,.026),.0032,CHROME,8)
    o.lathe('P_Plastic',[(0,0),(.031,0),(.034,.012),(.034,.055),(.031,.062),(.034,.07),(.034,.155),(.030,.175),(.014,.198),(.013,.21),(0,.21)],(-.55,-.88,.955),col=(.30,.48,.62),n=18); o.cyl('P_Plastic',(-.55,-.88,1.165),(-.55,-.88,1.187),.015,BLUE,14); o.lathe('P_Plastic',[(.0346,0),(.0346,.06)],(-.55,-.88,1.035),col=(.05,.2,.5),n=18)
    t=o.at((.42,-.90,.955),Rz(-14))                                            # desk phone
    t.box('P_Plastic',-.095,.095,-.085,.085,0,.032,DARK,.008); b=t.at((0,0,.030),Rx(10)); b.box('P_Plastic',-.09,.09,-.08,.08,0,.018,DARK,.006)
    for i in range(3):
        for j in range(4): b.box('P_Plastic',-.012+i*.028,.006+i*.028,-.055+j*.026,-.037+j*.026,.017,.022,LGREY,.003)
    b.box('P_Plastic',-.015,.07,.050,.070,.017,.020,(.12,.28,.16),.001)
    b.tube('P_Plastic',[(-.055,.062,.048),(-.055,.03,.036),(-.055,-.04,.036),(-.055,-.068,.048)],.014,BLACK,10,bend=.02)
    for y in(.062,-.068): b.sphere('P_Plastic',(-.055,y,.040),.023,BLACK)
    t.tube('P_Cable',[(-.09,.06,.015),(-.14,.09,.005),(-.15,.0,.004),(-.19,-.05,.004),(-.20,-.19,.004)],.0028,BLACK,6,bend=.03)
    f=o.at((-.72,.25,1.95))                                                    # wall fan on the left wall
    f.rprism('P_Plastic',0,.035,-.06,.06,-.10,.06,.015,WHITE,.006); f.tube('P_Plastic',[(.03,0,-.03),(.09,0,-.03),(.11,0,.0)],.018,WHITE,10,bend=.03)
    f.lathe('P_Plastic',[(0,0),(.045,.01),(.058,.05),(.058,.10),(.045,.115),(0,.118)],(.08,0,.01),(1,0,0),WHITE,20,True); f.cyl('P_Plastic',(.195,0,.01),(.235,0,.01),.022,GREY)
    for k in range(3):
        q=f.at((.215,0,.01),Rx(k*120)); L=[(.02*math.cos(a)+.0,.085+.065*math.sin(a)) for a in np.linspace(0,2*PI,18,endpoint=False)]
        u=q.at((0,0,0),Ry(90)@Rz(0)); u.prism('P_Plastic',[(.055*math.cos(a)*.9,.090+.070*math.sin(a)) for a in np.linspace(0,2*PI,18,endpoint=False)],-.002,.002,(.10,.22,.35),.001)
    for x,R in((.175,.19),(.255,.19),(.165,.11),(.265,.11),(.268,.055),(.215,.20)): f.ring(W,(x,0,.01),R,.0028,(1,0,0),CHROME,32,5)
    for a in np.linspace(0,2*PI,24,endpoint=False):
        c,sn=math.cos(a),math.sin(a)
        for x0,x1,x2 in((.268,.255,.215),(.165,.175,.215)): f.tube(W,[(x0,.05*c,.01+.05*sn),(x1,.19*c,.01+.19*sn),(x2,.20*c,.01+.20*sn)],.0017,CHROME,4,False)
    f.cyl('P_Plastic',(.262,0,.01),(.276,0,.01),.038,WHITE,18); f.tube('P_Cable',[(.04,.02,-.09),(.015,.03,-.30),(.012,.06,-.55)],.003,BLACK,6,bend=.1)
    s=o.at((.12,-.42,.106))                                                    # stool
    s.lathe('MI_Pad_Black',[(0,.45),(.155,.45),(.17,.462),(.17,.485),(.158,.50),(.10,.508),(0,.51)],n=24,smooth=True); s.cyl(W,(0,0,.43),(0,0,.452),.15,DARK,24)
    for a in range(4):
        c,sn=math.cos(a*PI/2+PI/4),math.sin(a*PI/2+PI/4); s.tube(W,[(.11*c,.11*sn,.44),(.17*c,.17*sn,.012)],.014,DARK,10); s.cyl('P_Plastic',(.17*c,.17*sn,0),(.17*c,.17*sn,.022),.018,BLACK)
    s.ring(W,(0,0,.17),.148,.008,col=DARK)
    h=o.at((-.72,.0,2.38))                                                     # tube light
    h.box(W,0,.04,-.62,.62,-.03,.03,WHITE,.006); h.cyl('P_Light',(.055,-.58,0),(.055,.58,0),.016,LAMP,12)
    for y in(-.60,.60): h.box('P_Plastic',.035,.075,y-.022,y+.022,-.022,.022,WHITE,.005)
    nb=o.at((-.72,-.55,1.55))                                                  # notice board with blank papers
    nb.box('P_Paint',0,.012,-.36,.36,-.25,.25,(.30,.17,.07),.002)
    for a,b,c,d in((-.38,.38,-.27,-.245),(-.38,.38,.245,.27),(-.38,-.355,-.245,.245),(.355,.38,-.245,.245)): nb.box(W,0,.022,a,b,c,d,AL,.004)
    for i,(y,z,w,hh,a) in enumerate(((-.23,.07,.15,.21,2),(-.02,.04,.17,.23,-3),(.21,.09,.14,.19,4),(-.17,-.14,.19,.13,-2),(.14,-.12,.21,.15,1))):
        p=nb.at((.0135+i*.0004,y,z),Rx(a)); p.box('P_Plastic',0,.0008,-w/2,w/2,-hh/2,hh/2,PAPER if i%3 else (.72,.66,.35),.0002); p.sphere('P_Plastic',(.003,0,hh/2-.015),.006,RED if i%2 else BLUE,8,6)
    # conduits, junction box, switch plate, meter box
    for x,z1 in((.62,2.55),(.56,2.30)):
        o.tube('P_Plastic',[(x,1.212,.10),(x,1.212,z1),(x,1.10,z1)],.013,LGREY,10,bend=.05)
        for z in np.arange(.35,z1-.1,.55): o.box(W,x-.026,x+.026,1.20,1.229,z-.008,z+.008,CHROME,.003); o.bolt((x-.021,1.229,z),(0,1,0),.0035)
    o.rprism('P_Plastic',.50,.70,1.195,1.265,1.35,1.60,.012,LGREY,.006); [o.bolt((x,1.265,z),(0,1,0),.005) for x in(.525,.675) for z in(1.375,1.575)]
    o.tube('P_Plastic',[(-.72,.80,2.38),(-.705,.80,2.38),(-.705,.80,1.35)],.011,WHITE,8,bend=.008)
    o.box('P_Plastic',-.72,-.702,.73,.87,1.23,1.35,WHITE,.004)
    for i in range(3): o.box('P_Plastic',-.703,-.696,.745+i*.040,.775+i*.040,1.265,1.315,LGREY,.003)
    return o
def leaf(w,hs):
    """gate leaf: hs = +1 hinge at the left end (-x), -1 at the right end"""
    o=O(); W='W_Metal'; FR='MI_Pergola_Steel'; BL='MI_Gate_Blue'; zb,zt=.16,1.95; s=.052; a,b=-w/2,w/2                # frame and sheets have one colour, three fields with dark joints, holes in the lowest one (photo of 2017)
    for x0,x1 in((a,a+s),(b-s,b)): o.box(BL,x0,x1,-.029,.029,zb-.028,zt+.028,b=.006)
    for z0,z1 in((zb-.028,zb+.024),(zt-.024,zt+.028)): o.box(BL,a+s,b-s,-.029,.029,z0,z1,b=.006)
    for x,sg in((a+s,1),(b-s,-1)):
        for z in(zb+.024,zt-.024): o.weld(BL,(x+sg*.001,-.028,z),(x+sg*.001,.028,z),.004)
        for z0,z1 in((zb-.026,zb+.022),(zt-.022,zt+.026)): [o.weld(BL,(x,sy*.0292,z0),(x,sy*.0292,z1),.003) for sy in(-1,1)]
    xa,xb=a+s,b-s; za,zz=zb+.024,zt-.024; J=(.655,1.300); g=.0055; y=.0175
    for z in J: o.box(FR,xa,xb,-.0135,.0135,z-.028,z+.028,b=.003)                # rail behind each joint
    for x in np.linspace(xa,xb,max(2,round(w/1.0))+1)[1:-1]: [o.box(FR,x-.018,x+.018,-.0125,.0125,q0,q1,b=.003) for q0,q1 in((J[0]+.028,J[1]-.028),(J[1]+.028,zz))]
    for z0,z1 in((J[0]+g,J[1]-g),(J[1]+g,zz-.002)):                               # plain sheets, their edges bent back, rivets along the joints
        for sy in(-1,1): o.box(BL,xa+.0015,xb-.0015,min(sy*.0135,sy*y),max(sy*.0135,sy*y),z0,z1,b=.0014)
        n=int((xb-xa)/.21); [o.lathe(BL,[(.0052,0),(.0045,.0018),(0,.0027)],(xa+.05+(xb-xa-.10)*i/n,sy*y,z0+.020),(0,sy,0),GREY,8) for i in range(n+1) for sy in(-1,1)]; [o.lathe(BL,[(.0052,0),(.0045,.0018),(0,.0027)],(xa+.05+(xb-xa-.10)*i/n,sy*y,z1-.020),(0,sy,0),GREY,8) for i in range(n+1) for sy in(-1,1)]
    dx,dz,r=.118,.1363,.0545; nc=int((xb-xa-.12)/dx); x0=(xa+xb)/2-(nc-1)*dx/2; H=[]
    for i in range(nc):
        if abs(i-(nc-1)*.60)<1.6: continue                                        # the closed part in front of the slanting stay
        for k in range(2): H.append((x0+i*dx,.352+k*dz+(i%2)*dz/2))
    z0,z1=za+.002,J[0]-g; o.honeycomb(BL,xa+.0015,xb-.0015,z0,z1,y,H,dx,dz,r,GREY)
    for sy in(-1,1): o.quad(BL,[(xa+.0015,sy*y,z1),(xb-.0015,sy*y,z1),(xb-.0015,sy*.0135,z1),(xa+.0015,sy*.0135,z1)][::-sy])
    n=int((xb-xa)/.21); [o.lathe(BL,[(.0052,0),(.0045,.0018),(0,.0027)],(xa+.05+(xb-xa-.10)*i/n,sy*y,z),(0,sy,0),GREY,8) for i in range(n+1) for sy in(-1,1) for z in(z0+.018,z1-.018)]
    xc=x0+(nc-1)*.60*dx; o.box(FR,xc-.02,xc+.02,-.012,.012,za,J[0]-.028,b=.003)
    hx=-hs*(w/2+.028); o.box('P_Plastic',hx-.022,hx+.022,-.031,.031,2.02,2.026,BLACK,.002); [o.weld(FR,(hx+sx*.024,sy*.037,.0155),(hx-sx*.024,sy*.037,.0155),.004) for sx in(1,) for sy in(-1,1)]          # hinge post, knuckles, strap plates
    o.box(FR,hx-.025,hx+.025,-.035,.035,0,2.02,b=.008); o.box(FR,hx-.055,hx+.055,-.065,.065,0,.014,b=.003)
    for x in(-.04,.04):
        for y in(-.048,.048): o.bolt((hx+x,y,.014),(0,0,1),.008)
    for z in(.34,1.72):
        o.hinge((hx+hs*.024,-.042,z),L=.16,r=.018); o.box(W,hx+hs*.028,hx+hs*.20,-.038,-.030,z-.035,z+.035,DARK,.003); [o.bolt((hx+hs*x,-.038,z),(0,-1,0),.008) for x in(.09,.17)]
    wx=hs*(w/2-.12)                                                             # wheel in a fork at the free end
    o.cyl('P_Plastic',(wx,-.022,.082),(wx,.022,.082),.068,RUBBER,24,.006); o.cyl(W,(wx,-.028,.082),(wx,.028,.082),.022,LGREY,14); o.cyl(W,(wx,-.042,.082),(wx,.042,.082),.008,CHROME,8)
    for y in(-.034,.034): o.box(W,wx-.035,wx+.035,y-.004,y+.004,.06,zb-.02,DARK,.002); o.bolt((wx,y*1.12,.082),(0,y,0),.008)
    o.box(W,wx-.05,wx+.05,-.038,.038,zb-.03,zb-.026,DARK,.001)
    fx=hs*(w/2)                                                                  # latch and handle at the free end
    for y,sg in((.030,1),(-.030,-1)):
        o.tube(W,[(fx-hs*.16,y,1.06),(fx-hs*.16,y+sg*.05,1.06),(fx-hs*.16,y+sg*.05,1.30),(fx-hs*.16,y,1.30)],.010,CHROME,8,bend=.02)
    o.box(W,fx-hs*.34,fx-hs*.04,.030,.036,.86,.94,DARK,.002)
    for x in(.28,.10): o.box(W,fx-hs*(x+.02),fx-hs*(x-.02),.036,.062,.875,.925,GREY,.004)
    o.cyl(W,(fx-hs*.33,.049,.90),(fx+hs*.03,.049,.90),.011,CHROME); o.cyl(W,(fx-hs*.20,.049,.90),(fx-hs*.20,.095,.90),.008,CHROME); o.sphere('P_Plastic',(fx-hs*.20,.10,.90),.016,BLACK)
    return o
def rail_line(w):
    o=O(); o.box('W_Metal',-w/2,w/2,-.035,.035,0,.006,GREY,.002); o.box('W_Metal',-w/2,w/2,-.008,.008,.006,.014,CHROME,.003)
    for x in np.linspace(-w/2+.1,w/2-.1,int(w/.5)+1):
        for y in(-.024,.024): o.bolt((x,y,.006),(0,0,1),.005)
    return o
def rail_arc(R,sg):
    """arc about the origin (hinge), from 0 degrees (towards +x*sg) to 82 degrees"""
    o=O(); pt=lambda a,r,z:V(sg*r*math.cos(a),r*math.sin(a),z); A=np.radians(np.linspace(-2,84,33))
    for dr,r,z,c in((-.022,.008,.004,GREY),(0,.009,.007,CHROME),(.022,.008,.004,GREY)): o.tube('W_Metal',[pt(a,R+dr,z) for a in A],r,c,8)
    for a in A[2::6]: o.bolt(pt(a,R+.022,.011),(0,0,1),.005)
    return o
# ================================================================== 3 foosball
def foosball():
    o=O(); W='W_Metal'; CAB=(.012,.055,.22); K='MI_Track_Black'
    for sx in(-1,1):
        for sy in(-1,1):
            x,y=sx*.64,sy*.31; o.rprism('P_Paint',x-.05,x+.05,y-.05,y+.05,.055,.50,.018,BLACK,.008)
            o.cyl(W,(x,y,.012),(x,y,.058),.009,CHROME,10); o.cyl(W,(x,y,.035),(x,y,.048),.017,GREY,6); o.lathe('P_Plastic',[(0,0),(.042,0),(.045,.006),(.036,.018),(.012,.022),(0,.022)],(x,y,0),col=RUBBER,n=20)
            for z in(.43,.48): o.bolt((x+sx*.05,y,z),(sx,0,0),.009,CHROME)
    for sy in(-1,1): o.box('P_Paint',-.59,.59,sy*.31-.022,sy*.31+.022,.14,.22,BLACK,.008)
    for sx in(-1,1): o.box('P_Paint',sx*.64-.022,sx*.64+.022,-.26,.26,.14,.22,BLACK,.008)
    o.box('P_Paint',-.68,.68,-.35,.35,.47,.53,BLACK,.008)                         # floor of the cabinet
    for sy in(-1,1): o.box('P_Paint',-.66,.66,sy*.343-.027,sy*.343+.027,.52,.93,CAB,.006)
    for sx in(-1,1):                                                              # end walls with the goal mouth
        o.box('P_Paint',sx*.64,sx*.70,-.32,.32,.52,.84,CAB,.006)
        for sy in(-1,1): o.box('P_Paint',sx*.64,sx*.70,sy*.10,sy*.32,.84,.93,CAB,.004)
        o.box('P_Plastic',sx*.645,sx*.695,-.10,.10,.845,.855,BLACK,.002); o.box('P_Plastic',sx*.690,sx*.698,-.10,.10,.855,.93,BLACK,.002)
        for i in range(9): o.box('P_Plastic',sx*.686,sx*.690,-.095+i*.0235,-.093+i*.0235,.856,.928,LGREY,.0005)
        for z in(.875,.897,.919): o.box('P_Plastic',sx*.685,sx*.690,-.10,.10,z,z+.002,LGREY,.0005)
    for sx in(-1,1):
        for sy in(-1,1): o.rprism('P_Paint',sx*.70-.035,sx*.70+.035,sy*.37-.035,sy*.37+.035,.47,.958,.030,BLACK,.010)
    for sy in(-1,1): o.rprism('P_Paint',-.67,.67,sy*.352-.038,sy*.352+.038,.928,.958,.010,BLACK,.009)
    for sx in(-1,1): o.rprism('P_Paint',sx*.672-.036,sx*.672+.036,-.32,.32,.928,.958,.010,BLACK,.009)
    for sy in(-1,1):                                                              # printed side panels
        u=-sy; o.quad('MI_Sign_Soccer',[(-.66*u,sy*.3712,.55),(.66*u,sy*.3712,.55),(.66*u,sy*.3712,.90),(-.66*u,sy*.3712,.90)],uv=[(0,0),(1,0),(1,1),(0,1)])
    for sx in(-1,1): o.quad('MI_Sign_Soccer',[(sx*.7012,-.32*sx,.56),(sx*.7012,.32*sx,.56),(sx*.7012,.32*sx,.82),(sx*.7012,-.32*sx,.82)],uv=[(0,0),(1,0),(1,1),(0,1)])
    o.box('MI_Foos_Green',-.64,.64,-.316,.316,.870,.885,b=.001)
    L=lambda x0,x1,y0,y1:o.box('P_Plastic',x0,x1,y0,y1,.8849,.8856,WHITE,.0001)
    L(-.625,.625,-.303,-.297); L(-.625,.625,.297,.303); L(-.003,.003,-.297,.297)
    for sx in(-1,1):
        L(sx*.622,sx*.628,-.297,.297); L(sx*.46,sx*.466,-.17,.17); L(sx*.463,sx*.625,-.17,-.164); L(sx*.463,sx*.625,.164,.17); L(sx*.56,sx*.566,-.09,.09)
    o.ring('P_Plastic',(0,0,.8850),.095,.0028,col=WHITE,n=40,m=4); o.cyl('P_Plastic',(0,0,.884),(0,0,.8862),.010,WHITE)
    sp=[(0,),(-.13,.13),(-.19,0,.19),(-.22,-.11,0,.11,.22),(-.22,-.11,0,.11,.22),(-.19,0,.19),(-.13,.13),(0,)]
    ZR=.925
    for i in range(8):
        x=-.56+i*.16; red=i in(0,1,3,5); hs=-1 if red else 1; col=RED if red else (.70,.70,.66); slide=float(rg.uniform(-.025,.025))
        o.cyl('MI_Steel',(x,-.50-.05*(hs<0)-.03,ZR),(x,.50+.05*(hs>0)+.03,ZR),.008,n=12) if False else None
        o.cyl('MI_Steel',(x,-.47+hs*.09,ZR),(x,.47+hs*.09,ZR),.0079,n=12)
        for sy in(-1,1):                                                          # bearings on both walls
            o.lathe('P_Plastic',[(.010,0),(.028,0),(.028,.008),(.019,.016),(.011,.018),(.010,.010)],(x,sy*.390,ZR),(0,sy,0),BLACK,18)
            for a in(-1,1): o.bolt((x+a*.021,sy*.398,ZR),(0,sy,0),.003)
        ye=hs*(.47+.09)                                                            # handle
        o.lathe('P_Plastic',[(0,0),(.014,0),(.017,.008),(.0155,.02),(.0165,.05),(.0175,.09),(.0165,.12),(.013,.128),(0,.13)],(x,ye-hs*.004,ZR),(0,hs,0),BLACK,16,True)
        for k in range(5): o.ring('P_Plastic',(x,ye+hs*(.045+k*.014),ZR),.0172,.0016,(0,1,0),DARK,16,4)
        o.cyl('P_Plastic',(x,-hs*(.47-.09),ZR),(x,-hs*(.47-.09+.022),ZR),.012,BLACK,12)
        for sy in(-1,1): o.cyl('P_Plastic',(x,sy*.300-.006+0,ZR),(x,sy*.300+.006,ZR),.014,RUBBER,12) if len(sp[i])<5 else None
        for y in sp[i]:
            y+=slide if len(sp[i])<5 else slide*.4; q=o.at((x,y,ZR),Ry(float(rg.uniform(-12,12))))
            q.rprism('P_Plastic',-.011,.011,-.016,.016,-.014,.022,.007,col,.004)    # hips and grip on the rod
            q.prism('P_Plastic',[(-.009,-.015),(.009,-.015),(.009,.015),(-.009,.015)],.020,.040,col,.004)
            q.rprism('P_Plastic',-.011,.011,-.022,.022,.036,.052,.009,col,.006)     # shoulders
            for sy in(-1,1): q.tube('P_Plastic',[(0,sy*.020,.046),(0,sy*.023,.012)],.0048,col,6)
            q.cyl('P_Plastic',(0,0,.050),(0,0,.058),.0055,(.55,.28,.16),8); q.sphere('P_Plastic',(0,0,.069),.0125,(.55,.28,.16),10,6); q.lathe('P_Plastic',[(.0128,0),(.011,.007),(.006,.011),(0,.012)],(0,0,.071),col=BLACK,n=10,smooth=True)
            for sy in(-1,1): q.rprism('P_Plastic',-.006,.006,sy*.007-.0055,sy*.007+.0055,-.034,-.012,.003,col,.002)
            q.rprism('P_Plastic',-.010,.013,-.014,.014,-.0385,-.030,.004,BLACK,.002)
    o.sphere('P_Plastic',(.07,.05,.9015),.0165,(.80,.78,.70),16,10)
    for sx in(-1,1):                                                               # score beads on a wire above each end wall
        for y in(-.17,.17): o.tube(W,[(sx*.69,y,.955),(sx*.69,y,.995)],.0045,CHROME,8)
        o.cyl(W,(sx*.69,-.175,.99),(sx*.69,.175,.99),.0028,CHROME,8)
        for k in range(10): y=-.155+k*.0205+(.10 if k>5 else 0); o.sphere('P_Plastic',(sx*.69,y,.99),.0105,WHITE if k%5<4 else RED,10,6)
    # ball return: framed opening with tray on the long side, under the picture
    o.box('P_Plastic',-.10,.10,-.372,-.368,.56,.66,(.004,.004,.004),.001)
    for a,b,c,d in((-.115,.115,.66,.675),(-.115,.115,.545,.56),(-.115,-.10,.56,.66),(.10,.115,.56,.66)): o.box(W,a,b,-.380,-.368,c,d,CHROME,.004)
    o.box(W,-.10,.10,-.415,-.37,.548,.556,DARK,.002); o.box(W,-.10,.10,-.418,-.412,.548,.575,DARK,.002); o.sphere('P_Plastic',(.02,-.392,.572),.0165,(.80,.78,.70),16,10)
    return o
# ================================================================== 4 gym
def pad(o,x0,x1,y0,y1,z0,z1,col=BLACK):
    o.box('MI_Pad_Black',x0,x1,y0,y1,z0,z1,b=.018)
    r=min(.012,(x1-x0)/8); o.tube('P_Plastic',[(x0+r*1.6,y0+r*1.6,z1-.0015),(x1-r*1.6,y0+r*1.6,z1-.0015),(x1-r*1.6,y1-r*1.6,z1-.0015),(x0+r*1.6,y1-r*1.6,z1-.0015)],.0028,(.07,.07,.075),6,closed=True)
def foot(o,x,y): o.cyl('P_Plastic',(x,y,0),(x,y,.018),.036,RUBBER,16); o.cyl('W_Metal',(x,y,.018),(x,y,.03),.012,CHROME,8)
def grip(o,p,q,r=.019): o.cyl('P_Plastic',p,q,r,RUBBER,12); o.cyl('W_Metal',q,np.asarray(q,float)+unit(np.asarray(q,float)-p)*.006,r*1.08,CHROME,12)
def plate_w(o,c,ax,r,th,col=BLACK):
    """barbell plate"""
    o.lathe('P_Paint',[(.026,0),(.05,0),(.055,.004),(r*.82,.004),(r*.86,0),(r-.004,0),(r,.006),(r,th-.006),(r-.004,th),(r*.86,th),(r*.82,th-.004),(.055,th-.004),(.05,th),(.026,th)],np.asarray(c,float),ax,col,32)
def cable_station():
    o=O(); W='W_Metal'; FR=(.16,.165,.17); SH=(.022,.023,.026)
    for sx in(-1,1):                                                             # side shrouds and frame tubes
        o.rprism('P_Paint',sx*.255-.065,sx*.255+.065,-.27,.27,.06,2.04,.055,SH,.014)
        o.tube(W,[(sx*.29,.30,.03),(sx*.29,.30,2.05),(sx*.20,.02,2.11),(sx*.06,-.05,2.12)],.032,FR,12,bend=.14)
        o.box(W,sx*.33-.045,sx*.33+.045,-.34,.34,0,.045,FR,.010)
        for y in(-.29,.29): o.bolt((sx*.33,y,.045),(0,0,1),.012); foot(o,sx*.33,y)
        o.box('P_Plastic',sx*.320,sx*.322,-.18,.18,.35,1.75,(.06,.062,.068),.0005)
        for z in(.14,.80,1.95): o.bolt((sx*.32,-.20,z),(sx,0,0),.008); o.bolt((sx*.32,.20,z),(sx,0,0),.008)
    o.box('P_Paint',-.19,.19,.21,.265,.06,2.02,SH,.008); o.rprism('P_Paint',-.33,.33,-.28,.28,2.02,2.09,.07,SH,.02)
    o.box(W,-.19,.19,-.21,.21,.05,.11,FR,.008)
    for sx in(-1,1):
        o.cyl('MI_Steel',(sx*.085,-.05,.10),(sx*.085,-.05,2.02),.0125); o.cyl(W,(sx*.085,-.05,.11),(sx*.085,-.05,.14),.024,DARK)
    for i in range(16):
        z=.16+i*.031; o.rprism('P_Paint',-.155,.155,-.115,.015,z,z+.028,.012,(.035,.036,.038),.004)
        o.cyl('P_Plastic',(0,-.1155,z+.014),(0,-.117,z+.014),.008,BLACK,10); o.box('P_Plastic',.105,.135,-.1162,-.115,z+.008,z+.021,(.65,.62,.5),.0005)
    o.box(W,-.14,.14,-.10,.0,.66,.70,DARK,.006); o.cyl(W,(0,-.05,.70),(0,-.05,.78),.016,CHROME)
    o.cyl('MI_Steel',(0,-.117,.359),(0,-.175,.359),.006); o.sphere('P_Plastic',(0,-.188,.359),.022,RED); o.tube('P_Cable',[(0,-.17,.359),(.06,-.19,.30),(.10,-.12,.28),(.16,-.11,.34)],.0025,BLACK,6,bend=.05)
    def pulley(x,y,z,R=.055,ax=(1,0,0)):
        a=unit(ax); o.lathe('P_Plastic',[(.012,-.013),(R,-.013),(R,-.008),(R-.012,0),(R,.008),(R,.013),(.012,.013)],(x,y,z),a,BLACK,24)
        o.cyl(W,np.array((x,y,z))-a*.028,np.array((x,y,z))+a*.028,.009,CHROME,10)
        for s_ in(-1,1): o.box(W,x+s_*.021-.004,x+s_*.021+.004,y-.022,y+.022,z-.008,z+R+.02,FR,.002); o.bolt(np.array((x,y,z))+a*s_*.026,a*s_,.008)
    pulley(0,-.05,1.93); pulley(0,-.34,2.04); pulley(0,-1.02,2.05)
    o.tube(W,[(0,-.20,2.10),(0,-1.08,2.14)],.036,FR,12); o.tube(W,[(0,-.24,1.72),(0,-.62,2.11)],.022,FR,10)
    o.tube('P_Cable',[(0,-.05,.78),(0,-.05,1.93),(0,-.06,1.985),(0,-.34,2.096),(0,-1.02,2.107),(0,-1.07,2.06),(0,-1.074,1.90)],.0045,BLACK,8,bend=.03)
    o.sphere(W,(0,-1.074,1.92),.014,CHROME); o.ring(W,(0,-1.074,1.875),.022,.005,(0,1,0),CHROME,14,6)
    o.tube('MI_Steel',[(-.72,-1.074,1.74),(-.55,-1.074,1.85),(.55,-1.074,1.85),(.72,-1.074,1.74)],.0155,n=12,bend=.08)
    for s_ in(-1,1): grip(o,(s_*.58,-1.074,1.831),(s_*.715,-1.074,1.743))
    o.box(W,-.035,.035,-1.09,-1.058,1.835,1.868,CHROME,.008)
    # seat, back pad, thigh rollers, low pulley
    o.tube(W,[(0,-.20,.09),(0,-1.30,.09)],.038,FR,14); o.box(W,-.36,.36,-1.54,-1.46,.012,.075,FR,.016)
    for s_ in(-1,1): foot(o,s_*.31,-1.50); o.bolt((s_*.20,-1.50,.075),(0,0,1),.01)
    o.tube(W,[(0,-1.30,.09),(0,-1.50,.075)],.038,FR,12)
    o.tube(W,[(0,-.80,.09),(0,-.80,.46)],.040,FR,14); o.box(W,-.055,.055,-.86,-.74,.09,.105,DARK,.004); [o.bolt((x,y,.105),(0,0,1),.009) for x in(-.04,.04) for y in(-.845,-.755)]
    o.box(W,-.10,.10,-.92,-.68,.46,.50,FR,.006); pad(o,-.19,.19,-1.01,-.58,.50,.575)
    o.cyl('P_Plastic',(.045,-.80,.30),(.09,-.80,.30),.022,(.7,.45,.02),12); o.cyl(W,(.035,-.80,.30),(.046,-.80,.30),.008,CHROME,8)
    o.tube(W,[(0,-.28,.12),(0,-.44,.70),(0,-.50,1.30)],.032,FR,12,bend=.1); pad(o.at((0,-.54,1.02),Rx(90)),-.16,.16,-.34,.40,-.045,.045)
    o.tube(W,[(0,-.80,.56),(0,-1.08,.66),(0,-1.08,.72)],.024,FR,10,bend=.05); o.cyl(W,(-.25,-1.08,.73),(.25,-1.08,.73),.014,CHROME)
    for s_ in(-1,1): o.cyl('MI_Pad_Black',(s_*.06,-1.08,.73),(s_*.24,-1.08,.73),.052,n=20,b=.014)
    pulley(0,-.34,.19,.05); o.tube('P_Cable',[(0,-.20,.14),(0,-.34,.246),(0,-.46,.235)],.0045,BLACK,8); o.ring(W,(0,-.49,.225),.02,.005,(1,0,0),CHROME,12,6)
    g=o.at((0,-.29,1.66)); g.rprism('P_Plastic',-.11,.11,-.012,0,0,.22,.01,LGREY,.003)
    for i in range(3):
        g.box('P_Plastic',-.095+i*.068,-.040+i*.068,-.0135,-.012,.10,.20,PAPER,.0005); g.sphere('P_Plastic',(-.068+i*.068,-.014,.165),.008,DARK,8,6); g.tube('P_Plastic',[(-.068+i*.068,-.014,.158),(-.068+i*.068,-.014,.125),(-.052+i*.068,-.014,.115)],.0025,DARK,5)
    for i in range(4): g.box('P_Plastic',-.095,.07-(i%2)*.04,-.0135,-.012,.02+i*.017,.026+i*.017,DARK,.0004)
    return o
def treadmill():
    o=O(); W='W_Metal'; SH=(.020,.021,.024); SIL=(.30,.31,.32)
    for sx in(-1,1):
        o.rprism('P_Paint',sx*.34-.06,sx*.34+.06,-.93,.56,.05,.185,.02,SH,.010)
        o.box(W,sx*.335-.05,sx*.335+.05,-.90,.55,.185,.212,SIL,.008)
        for i in range(16): o.box('P_Plastic',sx*.335-.038,sx*.335+.038,-.62+i*.055,-.60+i*.055,.2115,.2150,BLACK,.0012)
        for y in(-.86,.50): o.bolt((sx*.335,y,.212),(0,0,1),.008); o.bolt((sx*.40,y,.11),(sx,0,0),.009)
        o.rprism('P_Plastic',sx*.34-.068,sx*.34+.068,-.975,-.86,.04,.20,.03,BLACK,.016)
        foot(o,sx*.34,-.90); foot(o,sx*.34,.70); o.cyl('P_Plastic',(sx*.37,.92,.05),(sx*.41,.92,.05),.045,BLACK,18)
    o.box('P_Paint',-.30,.30,-.88,.55,.06,.16,SH,.006)
    o.box('P_Plastic',-.268,.268,-.895,.58,.178,.196,(.012,.012,.013),.006); o.box('P_Plastic',-.268,.268,-.30,-.285,.1955,.1968,(.05,.05,.055),.0005)
    o.cyl(W,(-.275,-.90,.165),(.275,-.90,.165),.030,GREY,20)
    for s_ in(-1,1): o.cyl(W,(s_*.29,-.975,.14),(s_*.29,-.99,.14),.012,CHROME,6)
    o.rprism('P_Paint',-.42,.42,.50,.99,.055,.235,.10,SH,.018); o.rprism('P_Plastic',-.36,.36,.55,.95,.233,.30,.14,SIL,.030)
    for i in range(8): o.box('P_Plastic',-.16,.16,.66+i*.030,.672+i*.030,.2995,.3025,BLACK,.0008)
    for s_ in(-1,1):
        o.tube(W,[(s_*.38,.70,.19),(s_*.38,.84,.55),(s_*.38,.99,1.30)],.036,SIL,14,bend=.12); o.rprism('P_Plastic',s_*.38-.055,s_*.38+.055,.64,.78,.19,.30,.03,BLACK,.014); o.bolt((s_*.418,.75,.40),(s_,0,0),.01); o.bolt((s_*.418,.79,.47),(s_,0,0),.01)
        o.tube(W,[(s_*.38,.945,1.09),(s_*.38,.70,1.07),(s_*.36,.42,1.02),(s_*.30,.40,1.015)],.022,GREY,12,bend=.10)
        grip(o,(s_*.38,.68,1.066),(s_*.375,.50,1.033),.027)
    o.tube(W,[(-.38,.975,1.22),(.38,.975,1.22)],.028,SIL,12)
    c=o.at((0,.99,1.36),Rx(24))
    c.rprism('P_Paint',-.40,.40,-.035,.035,-.14,.29,.03,SH,.012)
    c.box('P_Plastic',-.255,.255,-.040,-.035,-.005,.245,(.10,.10,.11),.002); c.box('MI_Window_Glass',-.235,.235,-.0425,-.040,.015,.225,b=.0008)
    seg=[(0,0,1,1),(1,1,1,0),(1,0,1,0)]
    for k,x in enumerate((-.19,-.155,-.105,.07,.105,.155)):
        c.box('P_Light',x,x+.022,-.0432,-.0427,.165,.170,(.10,.85,.45),.0001); c.box('P_Light',x,x+.022,-.0432,-.0427,.135,.140,(.10,.85,.45),.0001); c.box('P_Light',x+.019,x+.023,-.0432,-.0427,.137,.168,(.10,.85,.45),.0001)
    for i in range(14): h=.006+.04*abs(math.sin(i*.7)); c.box('P_Light',-.14+i*.02,-.126+i*.02,-.0432,-.0427,.045,.045+h,(.9,.5,.05),.0001)
    for i in range(6): c.cyl('P_Plastic',(-.20+i*.08,-.035,-.055),(-.20+i*.08,-.046,-.055),.022,LGREY if i!=5 else (.05,.45,.08),18)
    c.cyl('P_Plastic',(0,-.035,-.112),(0,-.050,-.112),.028,RED,18)
    for s_ in(-1,1):
        c.lathe('P_Plastic',[(.036,0),(.048,0),(.048,.012),(.040,.012),(.036,.002)],(s_*.33,-.042,.05),(0,-.5,.87),BLACK,20); c.lathe('P_Plastic',[(0,0),(.036,0),(.036,.002)],(s_*.33,-.042,.05),(0,-.5,.87),DARK,20)
        for i in range(5): c.box('P_Plastic',s_*.34-.035,s_*.34+.035,-.038,-.035,.16+i*.016,.166+i*.016,BLACK,.001)
    o.tube('P_Cable',[(0,.94,1.245),(.05,.82,1.12),(.02,.76,1.00),(-.05,.78,1.10)],.0028,RED,6,bend=.06)
    return o
def bike():
    o=O(); W='W_Metal'; SH=(.022,.023,.027); FR=(.17,.175,.18)
    for y in(-.52,.50):
        o.tube(W,[(-.25,y,.055),(.25,y,.055)],.036,FR,14)
        for s_ in(-1,1): o.cyl('P_Plastic',(s_*.245,y,.055),(s_*.29,y,.055),.042,BLACK,18); foot(o,s_*.20,y)
    o.tube(W,[(0,-.52,.07),(0,-.22,.16),(0,.20,.16),(0,.50,.07)],.034,FR,14,bend=.1)
    s=o.at((0,.14,.36),Ry(90))                                                     # flywheel shroud: side profile in y-z
    s.prism('P_Paint',[(.245*math.cos(a)*(1.0),.29*math.sin(a)) for a in np.linspace(0,2*PI,36,endpoint=False)],-.075,.075,SH,.025)
    for sx in(-1,1):
        o.lathe('P_Plastic',[(0,0),(.165,0),(.175,.006),(.165,.012),(.06,.012),(.05,.02),(0,.022)],(sx*.072,.14,.36),(sx,0,0),(.16,.165,.175),36,True)
        o.ring(W,(sx*.084,.14,.36),.12,.006,(1,0,0),CHROME,32,6)
        for a in range(5): t=a*2*PI/5+.3; o.bolt((sx*.084,.14+.085*math.cos(t),.36+.085*math.sin(t)),(sx,0,0),.008)
        a=math.radians(35 if sx>0 else 215); c=V(sx*.105,-.02,.30); e=c+V(sx*.03,.15*math.cos(a),.15*math.sin(a))
        o.cyl(W,(sx*.07,c[1],c[2]),(sx*.125,c[1],c[2]),.022,CHROME); o.tube(W,[c+V(sx*.012,0,0),V(c[0]+sx*.012,e[1],e[2])],.016,GREY,10); o.cyl(W,(c[0]+sx*.012,e[1],e[2]),(e[0]+sx*.02,e[1],e[2]),.009,CHROME,10)
        px=e[0]+sx*.045; o.box('P_Plastic',px-.055,px+.055,e[1]-.045,e[1]+.045,e[2]-.014,e[2]+.014,BLACK,.008)
        for k in(-1,0,1): o.box(W,px-.05,px+.05,e[1]+k*.028-.004,e[1]+k*.028+.004,e[2]+.013,e[2]+.019,GREY,.002)
        o.tube('P_Plastic',[(px-.045,e[1],e[2]+.015),(px-.03,e[1],e[2]+.075),(px+.03,e[1],e[2]+.075),(px+.045,e[1],e[2]+.015)],.006,RUBBER,8,bend=.04)
    o.tube(W,[(0,-.20,.17),(0,-.30,.60)],.038,FR,14); o.tube('MI_Steel',[(0,-.29,.56),(0,-.355,.84)],.027,n=14)
    for i in range(4): o.cyl('P_Plastic',(0,-.310-i*.011-.027,.645+i*.046),(0,-.310-i*.011-.030,.645+i*.046),.006,BLACK,8)
    o.cyl(W,(.03,-.285,.57),(.075,-.285,.57),.009,CHROME,10); o.sphere('P_Plastic',(.088,-.285,.57),.024,RED)
    q=o.at((0,-.37,.855),Rx(-3))
    q.prism('MI_Pad_Black',[(-.115,-.12),(-.085,-.145),(.085,-.145),(.115,-.12),(.11,-.03),(.045,.135),(.02,.155),(-.02,.155),(-.045,.135),(-.11,-.03)],0,.065,b=.022)
    q.tube('P_Plastic',[(-.10,-.115,.064),(.10,-.115,.064),(.095,-.035,.064),(.035,.12,.064),(-.035,.12,.064),(-.095,-.035,.064)],.0028,(.07,.07,.075),6,closed=True)
    q.box(W,-.035,.035,-.06,.05,-.02,.004,DARK,.004)
    o.tube(W,[(0,.30,.20),(0,.40,.66),(0,.35,1.08)],.036,FR,14,bend=.14)
    for s_ in(-1,1):
        o.tube(W,[(0,.35,1.07),(s_*.20,.35,1.08),(s_*.23,.22,1.09),(s_*.23,.12,1.10),(s_*.20,.10,1.20)],.017,GREY,12,bend=.07); grip(o,(s_*.23,.23,1.089),(s_*.23,.13,1.099),.022)
        o.box(W,s_*.23-.012,s_*.23+.012,.14,.21,1.108,1.113,CHROME,.002)
    c=o.at((0,.37,1.16),Rx(-28)); c.rprism('P_Paint',-.13,.13,-.03,.03,-.03,.15,.025,SH,.012); c.box('P_Plastic',-.095,.095,-.034,-.030,.035,.13,(.09,.09,.10),.0015); c.box('MI_Window_Glass',-.083,.083,-.0355,-.034,.045,.12,b=.0005)
    for i in range(4): c.box('P_Light',-.07+i*.038,-.048+i*.038,-.0362,-.0357,.085,.10,(.10,.85,.45),.0001)
    for i in range(3): c.cyl('P_Plastic',(-.05+i*.05,-.03,.0),(-.05+i*.05,-.039,.0),.013,LGREY,14)
    o.cyl('P_Plastic',(0,.40,.66),(0,.455,.66),.028,BLACK,18); o.cyl('P_Plastic',(0,.455,.66),(0,.47,.66),.020,RED,18)
    return o
def gym_bench():
    o=O(); W='W_Metal'; FR=(.20,.205,.21)
    for s_ in(-1,1):
        x=s_*.42; o.box(W,x-.035,x+.035,.22,1.02,.012,.07,FR,.012); foot(o,x,.25); foot(o,x,.99)
        o.box(W,x-.028,x+.028,.59,.645,.07,1.42,FR,.008); o.tube(W,[(x,.96,.07),(x,.66,.62)],.022,FR,10)
        o.box('P_Plastic',x-.032,x+.032,.586,.649,1.42,1.435,BLACK,.004)
        for i in range(9): z=.55+i*.09; o.cyl('P_Plastic',(x,.5885,z),(x,.59,z),.011,BLACK,10)
        for z in(1.10,.72):
            o.box(W,x-.036,x+.036,.55,.65,z-.07,z+.01,DARK,.005); o.tube(W,[(x,.55,z-.04),(x,.49,z-.04),(x,.49,z+.02)],.011,CHROME,8,bend=.012); o.bolt((x+s_*.036,.617,z-.02),(s_,0,0),.01)
        o.bolt((x+s_*.028,.617,.10),(s_,0,0),.012); o.bolt((x+s_*.028,.617,.32),(s_,0,0),.012)
    o.tube(W,[(-.42,.617,.32),(.42,.617,.32)],.028,FR,12)
    o.tube(W,[(0,.617,.32),(0,-.95,.30)],.034,FR,12); o.tube(W,[(0,-.93,.30),(0,-.95,.05)],.032,FR,12); o.box(W,-.30,.30,-.99,-.91,.012,.065,FR,.012)
    for s_ in(-1,1): foot(o,s_*.26,-.95)
    o.tube(W,[(0,-.30,.31),(0,-.30,.385)],.028,FR,10); o.tube(W,[(0,.02,.32),(0,.02,.385)],.028,FR,10)
    for y in(-.30,.02): o.box(W,-.09,.09,y-.05,y+.05,.375,.39,DARK,.003); [o.bolt((x,y,.375),(0,0,-1),.008) for x in(-.07,.07)]
    pad(o,-.14,.14,-.62,.16,.39,.465); pad(o,-.14,.14,.17,.42,.39,.465)
    # barbell on the hooks
    y,z=.515,1.115; o.cyl('MI_Steel',(-.68,y,z),(.68,y,z),.0145,n=14);
    for s_ in(-1,1):
        o.cyl('MI_Steel',(s_*.68,y,z),(s_*.88,y,z),.024,n=16); o.cyl(W,(s_*.66,y,z),(s_*.685,y,z),.038,GREY,18)
        plate_w(o,(s_*.690 if s_>0 else -.690,y,z),(s_,0,0),.17,.042); plate_w(o,(s_*.737,y,z),(s_,0,0),.125,.032,(.02,.03,.09)); o.cyl(W,(s_*.775,y,z),(s_*.80,y,z),.031,CHROME,14)
        for k in range(6): o.ring(W,(s_*(.18+k*.012),y,z),.0146,.0008,(1,0,0),GREY,12,4)
    return o
def dumbbell(o,c,R,col,ax=(0,1,0),L=.30):
    c=np.asarray(c,float); a=unit(ax); hl=L*.24
    o.cyl('MI_Steel',c-a*(L/2-hl+.004),c+a*(L/2-hl+.004),.0135,n=12)
    for k in range(-4,5): o.ring('W_Metal',c+a*k*.008,.0136,.0009,a,GREY,12,4)
    for s_ in(-1,1):
        p=c+a*s_*(L/2-hl); o.lathe('P_Plastic',[(0,0),(R*.45,0),(R*.45,.008),(R*.86,.008),(R,.018),(R,hl-.010),(R*.86,hl),(R*.3,hl),(0,hl)],p,a*s_,col,6)
        o.cyl('W_Metal',p+a*s_*hl,p+a*s_*(hl+.006),R*.3,CHROME,14)
def rack():
    o=O(); W='W_Metal'; FR=(.19,.195,.2)
    for s_ in(-1,1):
        x=s_*.55; o.box(W,x-.032,x+.032,-.28,.28,.012,.065,FR,.012); foot(o,x,-.25); foot(o,x,.25)
        o.tube(W,[(x,.22,.06),(x,-.02,1.02)],.030,FR,12); o.tube(W,[(x,-.20,.06),(x,.00,.80)],.022,FR,10); o.sphere('P_Plastic',(x,-.02,1.02),.033,BLACK)
    for k in range(3):
        z=.30+k*.30; y=.14-k*.06
        o.box(W,-.55,.55,y-.165,y-.11,z-.035,z,FR,.008); o.box(W,-.55,.55,y+.065,y+.12,z+.005,z+.045,FR,.008)
        for s_ in(-1,1): o.tube(W,[(s_*.55,y-.14,z-.02),(s_*.55,y+.10,z+.02)],.018,FR,8); o.bolt((s_*.582,y+.02,z),(s_,0,0),.01)
        for i in range(5):
            x=-.41+i*.205; R=(.072,.064,.054)[k]+.002*i
            o.box('P_Plastic',x-.03,x+.03,y-.16,y-.115,z,z+.006,BLACK,.002); o.box('P_Plastic',x-.03,x+.03,y+.07,y+.115,z+.045,z+.051,BLACK,.002)
            c=V(x,y-.02,z+.026+R*.9); dumbbell(o,c,R,BLACK if (i+k)%3 else DARK,(0,.985,.17),.31)
    for x in(-.30,.30): dumbbell(o,(x+.0,.51,.052),.060,RED,(1,0,0),.30)
    return o
# ================================================================== 5 small things (origin on the wall / floor, front -y)
def extinguisher():
    o=O(); W='W_Metal'; y=-.085
    o.box(W,-.05,.05,-.008,0,.02,.40,DARK,.002); o.box(W,-.02,.02,-.03,-.006,.385,.41,DARK,.003); [o.bolt((0,-.008,z),(0,-1,0),.006) for z in(.05,.34)]
    o.lathe('P_Paint',[(0,0),(.058,0),(.064,.008),(.064,.34),(.058,.37),(.035,.39),(.022,.395),(.022,.41)],(0,y,0),col=RED,n=28,smooth=True)
    o.cyl('P_Plastic',(0,y,-.004),(0,y,.012),.066,BLACK,28); o.ring(W,(0,y,.29),.066,.0035,col=DARK); o.cyl(W,(0,y,.405),(0,y,.445),.019,CHROME)
    o.tube(W,[(-.02,y,.44),(.075,y,.455)],.007,BLACK,8); o.tube(W,[(-.015,y,.462),(.02,y,.485),(.08,y,.482)],.007,BLACK,8,bend=.02); o.ring('P_Plastic',(-.028,y,.452),.012,.0022,(0,1,0),(.8,.6,.02),14,5)
    o.cyl(W,(0,y-.018,.425),(0,y-.032,.425),.016,CHROME,18); o.cyl('P_Plastic',(0,y-.032,.425),(0,y-.0335,.425),.012,WHITE,18); o.box('P_Plastic',-.0012,.0012,y-.0342,y-.0335,.424,.436,(.02,.35,.05),.0002)
    o.tube('P_Cable',[(-.02,y,.425),(-.08,y-.01,.40),(-.085,y-.03,.22),(-.045,y-.062,.17)],.009,BLACK,10,bend=.07); o.cyl('P_Plastic',(-.045,y-.062,.17),(-.02,y-.066,.13),.013,BLACK,10); o.ring(W,(0,y,.16),.066,.002,col=BLACK)
    for i,(z0,z1,w) in enumerate(((.14,.27,.034),(.235,.250,.026),(.20,.206,.026),(.175,.181,.020))): o.box('P_Plastic',-w,w,y-.0652-i*.0003,y-.063,z0,z1,PAPER if i==0 else BLACK,.0004)
    return o
def switch_plate():
    o=O(); o.rprism('P_Plastic',-.075,.075,-.012,0,0,.09,.004,WHITE,.003)
    for i in range(4): x=-.062+i*.031; o.box('P_Plastic',x,x+.027,-.0165,-.011,.022,.070,(.68,.68,.66),.003); o.box('P_Light',x+.011,x+.016,-.0170,-.0164,.059,.063,(.9,.1,.05),.0001)
    for x in(-.069,.069): o.bolt((x,-.012,.045),(0,-1,0),.0028)
    return o
def dustbin():
    o=O(); o.lathe('MI_Steel',[(0,.02),(.135,.02),(.142,.035),(.148,.42),(.151,.43)],n=32); o.lathe('P_Plastic',[(0,0),(.142,0),(.146,.006),(.143,.035),(.136,.035)],col=BLACK,n=32)
    o.lathe('P_Plastic',[(.152,.425),(.155,.44),(.149,.452)],col=BLACK,n=32); o.lathe('MI_Steel',[(.149,.450),(.12,.478),(.06,.492),(0,.495)],n=32,smooth=True)
    o.box('P_Plastic',-.045,.045,-.20,-.135,.006,.028,BLACK,.006); [o.box('W_Metal',-.035,.035,-.19+i*.014,-.186+i*.014,.027,.031,GREY,.001) for i in range(3)]; o.hinge((0,.150,.44),(1,0,0),.10)
    return o
def notice_frame():
    o=O(); o.box('P_Paint',-.24,.24,-.008,0,.012,.622,(.55,.54,.5),.001)
    for a,b,c,d in((-.26,.26,0,.025),(-.26,.26,.61,.635),(-.26,-.235,.025,.61),(.235,.26,.025,.61)): o.box('W_Metal',a,b,-.022,0,c,d,CHROME,.004)
    for i,(x,z,w,h) in enumerate(((-.11,.32,.19,.26),(.11,.34,.18,.24),(.0,.08,.30,.19))): o.box('P_Plastic',x-w/2,x+w/2,-.010-.0003*i,-.008,z,z+h,PAPER,.0002); o.sphere('P_Plastic',(x,-.013,z+h-.018),.007,BLUE,8,6)
    for x in(-.247,.247):
        for z in(.012,.622): o.bolt((x,-.022,z),(0,-1,0),.005)
    return o
def ceiling_fan():
    """origin at the ceiling, hangs down"""
    o=O(); o.lathe('P_Paint',[(0,-.06),(.035,-.06),(.07,-.012),(.072,0),(0,0)],col=WHITE,n=28); o.cyl('P_Paint',(0,0,-.26),(0,0,-.05),.013,WHITE)
    o.lathe('P_Paint',[(0,-.37),(.06,-.368),(.10,-.355),(.112,-.33),(.112,-.30),(.095,-.275),(.04,-.262),(.02,-.245),(0,-.245)],col=WHITE,n=36,smooth=True)
    o.ring('W_Metal',(0,0,-.315),.113,.004,col=(.55,.40,.12),n=36); o.cyl('MI_Steel',(0,0,-.385),(0,0,-.368),.045,n=20)
    for k in range(3):
        q=o.at((0,0,-.335),Rz(k*120+17)); q.box('W_Metal',.09,.21,-.028,.028,-.006,.002,LGREY,.002); [q.bolt((x,y,-.006),(0,0,-1),.006) for x in(.16,.19) for y in(-.015,.015)]
        q.at((0,0,0),Rx(10)).prism('P_Paint',[(.15,-.055),(.58,-.072),(.615,-.06),(.63,-.03),(.63,.03),(.615,.06),(.58,.072),(.15,.055)],-.0035,.0035,WHITE,.002)
    return o
# ------------------------------------------------------------------ emit
say('building')
OLD_GATE=['SM_Main_Gate_S%d'%i for i in range(2,6)]+['SM_Main_Gate_G0','SM_Gate_S3_Open','SM_Gate_S5_Open']
for nm,L,x in(('SM_Boom_Barrier_A',4.6,6.1),('SM_Boom_Barrier_B',5.2,12.4)): emit(nm,barrier(L),[[*gate_pt(x,3.775),GYAW]],OLD_GATE,'barrier')
emit('SM_Guard_Booth',booth(),[[*gate_pt(4.4,1.0),GYAW]],OLD_GATE,'booth')
# leaves: (x0,x1,hinge sign, opening angle)
for nm,x0,x1,hs,ang in(('SM_Gate_Leaf_A',5.6,8.3,1,0),('SM_Gate_Leaf_B',8.4,11.2,1,82),('SM_Gate_Leaf_C',12.2,15.4,-1,-82),('SM_Gate_Leaf_D',15.6,19.0,-1,0)):
    w=x1-x0; hx=x0 if hs>0 else x1; a=math.radians(ang); cx,cy=hx+hs*w/2*math.cos(a),.9+hs*w/2*math.sin(a)
    emit(nm,leaf(w,hs),[[*gate_pt(cx,cy),GYAW+ang]],OLD_GATE,'gate')
    if ang: emit(nm.replace('Leaf','Rail'),rail_arc(w-.12,hs),[[*gate_pt(hx,.9,.004),GYAW]],[],'gate')
    else: emit(nm.replace('Leaf','Rail'),rail_line(w),[[*gate_pt((x0+x1)/2,.9,.004),GYAW]],[],'gate')
TY=-26.; TP=PL@(V(-76.6,30.,0)+V(14.6,5.9,0))+V(0,0,F1+.0165)
emit('SM_Foosball_Table',foosball(),[[*TP,TY]],['SM_Foosball_Hall_S4','SM_Foosball_Hall_S5'],'foosball')
def pl(x,y,a,z=GZF): return [*bak(x,y,z),BYAW+a]
GYM=['SM_Gym_001_S%d'%i for i in range(4,11)]
MACH=dict(cable=[(1.5,4.6,-62),(9.6,5.4,95)],bike=[(4.0,3.3,-20),(7.7,4.2,160)],bench=[(3.5,1.35,96),(6.9,1.55,70),(9.3,7.4,20)],rack=[(5.3,.62,0)],tread=[(1.5+i*1.15,7.35,0) for i in range(4)])
for nm,fn,k in(('SM_Cable_Station',cable_station,'cable'),('SM_Exercise_Bike',bike,'bike'),('SM_Gym_Bench',gym_bench,'bench'),('SM_Dumbbell_Rack',rack,'rack'),('SM_Treadmill',treadmill,'tread')): emit(nm,fn(),[pl(p[0]+(.32 if p==(1.5,4.6,-62) else 0),p[1],p[2]) for p in MACH[k]],GYM,'gym')
ex=V(-20.096,77.518,0); e=BR.T@(ex-BO); VA=e[0]+.8
emit('SM_Fire_Extinguisher',extinguisher(),[pl(e[0],.275,180,GZF+1.08)],GYM,'small')
emit('SM_Switch_Plate',switch_plate(),[pl(VA+.06,2.55,90,GZF+1.20)],[],'small')
emit('SM_Dustbin',dustbin(),[pl(VA+.45,3.15,90)],[],'small')
emit('SM_Notice_Frame',notice_frame(),[pl(VA+1.1,2.826,180,GZF+1.15)],[],'small')
emit('SM_Ceiling_Fan',ceiling_fan(),[pl(2.0,2.0,0,CEIL),pl(9.6,3.9,0,CEIL)],[],'small')
# ------------------------------------------------------------------ what stays of the old meshes (the old objects are cut out)
src=open(__file__.replace('a41_home_objects.py','a25_old_highway.py')).read(); exec(src[src.index('def load(fn):'):src.index("NEW={")],globals())
def inbox(P,o,yaw,lo,hi):
    q=(P-o)@Rz(yaw); return ((q>=lo)&(q<=hi)).all(1)
def cut(D,names,boxes):
    for n in names:
        keep=[]; gone=0
        for m,P,N,U,F in D[n]:
            dead=np.zeros(len(F),bool)
            for o,yaw,lo,hi,mats in boxes:
                if mats is None or m[3:] in mats: dead|=inbox(P,o,yaw,V(*lo),V(*hi))[F].all(1)
            F2=F[~dead]; gone+=int(dead.sum())
            if len(F2):
                u,inv=np.unique(F2,return_inverse=True); keep.append(dict(mat=m,P=P[u],F=inv.reshape(-1,3),N=N[u],UV=[U[u]]))
        if not gone: continue
        new=n+'_Rest'
        if keep:
            G.add(new,keep); J[new]=dict(places=[[0,0,0,0]],replaces=[n]+([n.replace('Main_Gate','Gate')+'_Open'] if n in('SM_Main_Gate_S3','SM_Main_Gate_S5') else []),group='rest',tris=int(sum(len(p['F']) for p in keep)),removed_tris=gone)
        else: J.setdefault('_remove_only',[]).append(n)
        say(n,'removed',gone,'kept',sum(len(p['F']) for p in keep))
g0=gate_pt(0,0)
def gb(x0,x1,y0,y1,z0,z1,mats): return (g0,GYAW,(x0,y0,z0),(x1,y1,z1),mats)
GB=[gb(3.55,5.32,-.30,2.30,-.1,2.76,{'Sage_Canopy','Frame_White','Window_Glass'}),gb(5.45,19.15,-2.5,4.6,-.1,2.05,{'Gate_Blue','Pergola_Steel'}),
    gb(5.8,6.4,3.5,4.05,-.1,1.1,{'Boom_Orange'}),gb(12.1,12.7,3.5,4.05,-.1,1.1,{'Boom_Orange'}),gb(5.9,18.0,3.66,3.90,.82,1.08,{'Goal_White','Pipe_Red'})]
cut(load(MOD+'Gate.glb'),[n for n in OLD_GATE if not n.endswith('_Open')],GB)
C=load(MOD+'ClubRooms.glb')
FM={'Track_Black','Sign_Soccer','Foos_Green','Goal_White','Steel','Dumbbell_Red'}
cut(C,['SM_Foosball_Hall_S4','SM_Foosball_Hall_S5'],[(TP,TY,(-.78,-.70,-.05),(.78,.70,1.12),FM)])
GM={'Machine_Black','Machine_Grey','Pad_Black','Steel','Window_Glass','Goal_White','Dumbbell_Red','Track_Black'}
FOOT=dict(cable=((-.78,-1.66,-.05),(.78,.36,2.30)),bike=((-.50,-1.60,-.05),(.50,.40,1.95)),bench=((-.52,-1.20,-.05),(.52,1.10,1.55)),rack=((-.65,-.45,-.05),(.65,.75,1.10)),tread=((-.50,-1.05,-.05),(.50,1.25,1.80)))
boxes=[(bak(x,y),BYAW+a,*FOOT[k],GM) for k,L in MACH.items() for x,y,a in L]
boxes.append((bak(e[0],.275,GZF+1.08),BYAW,(-.20,-.05,-.15),(.20,.25,.60),{'Extinguisher_Red','Track_Black'}))
cut(C,GYM,boxes)
G.save(OUT+'glb/home_objects.glb'); json.dump(J,open(OUT+'home_objects.json','w'),indent=1); say('ALLDONE',len(J))
