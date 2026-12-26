"""Small building kit in plain numbers: walls with real openings, windows with bars, doors, railings, stairs, tile roofs, sheets, tanks, pipes. Metres, z up, front looks to -y.
Every edge between two faces gets a small one-step rounding: the strip carries the normals of its two flat faces, so it shines like a round edge (23 Dec 2026). Flat faces keep their place."""
from mlib import *
# ---------------------------------------------------------------- how round: metres, by surface; never more than 22 % of the thinnest side, none on parts under 6 mm
STONE={'H_Wall','H_Wall2','H_Trim','H_Plinth','H_Stone','H_Laterite','H_Block','H_Floor','H_Terrace','P_Concrete','Bridge_Concrete','W_Plaster','W_Laterite','W_Block','Kerb','Kerb_Yellow','Footpath','Road_Pavers'}
ROUND=dict(H_Wood=.007,P_Wood=.008,H_White=.006,P_White=.006,H_Cloth=.002,P_Cloth=.002,P_Paint=.005,H_Grill=.003,H_Sheet_Wall=.004)
def rnd(mat): return .015 if mat in STONE else ROUND.get(mat,.004)
R2=2**.5-1
_AX={'f':(1,0),'k':(1,1),'r':(0,1),'l':(0,0),'t':(2,1),'b':(2,0)}; _RK={1:0,0:1,2:2}
_T={}
def tmpl(skip='',flat=''):
    """corners, strips and faces of a rounded box for one kind of missing (skip) and sharp (flat) faces. A corner of the result = corner of the box (S: 0/1 per axis) + K steps of the rounding inwards;
    N its face normal, A the two axes of its texture place, X how much further out the texture runs (strips continue the texture of the face that owns them)"""
    key=(''.join(sorted(skip)),''.join(sorted(flat)))
    if key in _T: return _T[key]
    has={v:k not in skip for k,v in _AX.items()}; soft={v:has[v] and k not in flat for k,v in _AX.items()}; S=[];K=[];N=[];A=[];X=[];Q=[];at={};bt={}
    def vert(sel,k,a,s,ax,x=(0.,0.)): S.append(sel);K.append(k);N.append([0 if i!=a else 2*s-1 for i in range(3)]);A.append(ax);X.append(x); return len(S)-1
    for (a,s),h in has.items():
        if not h: continue
        u,v=[i for i in range(3) if i!=a]; ring=[]
        for n,(su,sv) in enumerate(((0,0),(1,0),(1,1),(0,1))):
            sel=[0,0,0]; sel[a]=s; sel[u]=su; sel[v]=sv; ku,kv=1-2*su,1-2*sv
            if soft[a,s]: k=[0,0,0]; k[u]=ku*soft[u,su]; k[v]=kv*soft[v,sv]; i=vert(sel,k,a,s,(u,v)); at[a,s,su,sv]=i; ring.append(i)
            elif soft[u,su] and soft[v,sv]:                                      # sharp face: its corner is cut by the rounding of its two neighbours
                k1,k2=[0,0,0],[0,0,0]; k1[u]=ku; k2[v]=kv; two=[vert(sel,k1,a,s,(u,v)),vert(sel,k2,a,s,(u,v))]; ring+=two[::-1] if n in(0,2) else two
            else: ring.append(vert(sel,[0,0,0],a,s,(u,v)))
        Q.append(ring)
    F_=[v for v in has if soft[v]]
    for i,f1 in enumerate(F_):
        for f2 in F_[i+1:]:
            if f1[0]==f2[0]: continue
            fa,fb=sorted((f1,f2),key=lambda f:_RK[f[0]]); a,sa=fa; b,sb=fb; c=3-a-b; u,v=[i_ for i_ in range(3) if i_!=a]; e=[]
            for q in(0,1):
                sel=[0,0,0]; sel[a]=sa; sel[b]=sb; sel[c]=q; k=[0,0,0]; k[a]=1-2*sa; k[c]=(1-2*q)*soft[c,q]; x=[0.,0.]; x[(u,v).index(b)]=(2*sb-1)*R2; bt[fa,fb,q]=vert(sel,k,b,sb,(u,v),x); e.append(at[a,sa,sel[u],sel[v]])
            Q.append([e[0],e[1],bt[fa,fb,1],bt[fa,fb,0]])
    for sx in(0,1):
        for sy in(0,1):
            for sz in(0,1):
                if soft[0,sx] and soft[1,sy] and soft[2,sz]: Q.append([at[1,sy,sx,sz],bt[(1,sy),(0,sx),sz],bt[(1,sy),(2,sz),sx]])
    S=np.array(S,bool);K=np.array(K,float);N=np.array(N,float); P=S+K*.1; F=[]
    for q in Q:
        n=np.cross(P[q[1]]-P[q[0]],P[q[2]]-P[q[0]]); q=q if n@N[q].sum(0)>0 else q[::-1]; F+=[(q[0],q[i],q[i+1]) for i in range(1,len(q)-1)]
    _T[key]=(S,K,N,np.array(A),np.array(X),np.array(F)); return _T[key]
def sidesof(r): return 6 if r<.004 else 8 if r<.012 else 10 if r<.0175 else 12 if r<=.02 else 16 if r<.12 else 20 if r<.3 else 28
class MB:
    def __init__(s,seed=0): s.d={}; s.r=np.random.default_rng(seed); s.meta=dict(boards=[],lamps=[],door=None)
    def add(s,mat,P,F,uv,uv1=None,col=None,N=None):
        P=np.asarray(P,float).reshape(-1,3); n=len(P); uv=np.asarray(uv,float).reshape(-1,2); uv1=np.stack([P[:,2],np.full(n,9.)],1) if uv1 is None else np.asarray(uv1,float).reshape(-1,2); col=np.tile([.5,0,0,1.],(n,1)) if col is None else np.broadcast_to(np.asarray(col,float),(n,4)); F=np.asarray(F).reshape(-1,3)
        if N is None: a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; k=np.cross(b-a,c-a); N=np.zeros((n,3)); [np.add.at(N,F[:,i],k) for i in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
        s.d.setdefault(mat,[]).append((P,F,uv,uv1,col,N))
    # ------------------------------------------------ boxes
    def boxes(s,mat,B,col=None,top=None,skip='',M=None,uvs=1.,flat='',r=None):
        """B: (n,6) x0 x1 y0 y1 z0 z1. M: 3x4 frame (columns e, n?, z, origin) -> placed. skip: faces left out (f k r l t b). flat: faces that lie against something else, their edges stay sharp. r: other rounding"""
        B=np.asarray(B,float).reshape(-1,6); lo,hi=B[:,::2],B[:,1::2]; d=hi-lo; th=d.min(1); c=np.where(th<.0059,0.,np.minimum(rnd(mat) if r is None else r,.22*np.abs(th))); tz=hi[:,2] if top is None else np.full(len(B),float(top)); o=np.sort(d,1); thin=(o[:,1]<=.031)&(o[:,2]>8*o[:,1]); lg=d.argmax(1); key=np.where(c<=1e-5,0,np.where(thin,2+lg,1)); C=None if col is None else np.asarray(col,float)
        for k in np.unique(key):
            j=np.flatnonzero(key==k); S,K,N,A,X,F=tmpl(skip,'frlktb' if k==0 else flat if k==1 else flat+('rl','fk','tb')[k-2]); n=len(S); p=lo[j,None]+S*d[j,None]+K*c[j,None,None]; ix=np.arange(n); uv=(np.stack([p[:,ix,A[:,0]],p[:,ix,A[:,1]]],-1)+X*c[j,None,None])*uvs; dt=(tz[j,None]-p[:,:,2]).ravel(); p=p.reshape(-1,3); Nn=np.tile(N,(len(j),1))
            if M is not None: p=p@M[:,:3].T+M[:,3]; Nn=Nn@M[:,:3].T
            s.add(mat,p,(np.arange(len(j))[:,None,None]*n+F).reshape(-1,3),uv.reshape(-1,2),np.stack([p[:,2],dt],1),None if C is None else np.repeat(C[j],n,0) if C.ndim==2 else C,Nn)
    def hexa(s,mat,C,c=None,skip='',flat='',M=None,top=None,col=None,uvs=1.,sharp=False):
        """block with eight free corners (n,2,2,2,3) or (2,2,2,3), first index x, then y, then z; edges rounded like boxes. Texture places from the local x y z"""
        C=np.asarray(C,float).reshape(-1,2,2,2,3); m=len(C); c=np.broadcast_to(np.asarray(rnd(mat) if c is None else c,float),(m,)); ed=np.stack([np.linalg.norm(C[:,1]-C[:,0],axis=-1).reshape(m,-1).min(1),np.linalg.norm(C[:,:,1]-C[:,:,0],axis=-1).reshape(m,-1).min(1),np.linalg.norm(C[:,:,:,1]-C[:,:,:,0],axis=-1).reshape(m,-1).min(1)],1); th=ed.min(1); c=np.where((th<.0059)|sharp,0,np.minimum(c,.22*th))
        for soft in(True,False):
            j=np.flatnonzero(c>1e-5) if soft else np.flatnonzero(c<=1e-5)
            if not len(j): continue
            S,K,N,A,X,F=tmpl(skip,flat if soft else 'frlktb'); n=len(S); I=S.astype(int); G=C[j]; p=G[:,I[:,0],I[:,1],I[:,2]].copy(); E=[]
            for a in range(3): J=I.copy(); J[:,a]=1-J[:,a]; e=G[:,J[:,0],J[:,1],J[:,2]]-G[:,I[:,0],I[:,1],I[:,2]]; E.append(e/np.maximum(np.linalg.norm(e,axis=-1,keepdims=True),1e-9))
            for a in range(3):
                k=np.flatnonzero(K[:,a]!=0)
                if not len(k): continue
                fa=np.abs(N[k]).argmax(1); w=3-a-fa; ew=np.stack([E[w_][:,i] for i,w_ in zip(k,w)],1); ea=E[a][:,k]; sn=np.linalg.norm(np.cross(ea,ew),axis=-1); p[:,k]+=ea*(c[j][:,None]/np.maximum(sn,.2))[...,None]
            FN={}
            for (a,sg) in _AX.values(): u,v=[i for i in range(3) if i!=a]; q=[[0,0,0],[0,0,0],[0,0,0],[0,0,0]]; [q[i].__setitem__(a,sg) for i in range(4)]; q[1][u]=1; q[2][u]=q[2][v]=1; q[3][v]=1; g=[G[:,i[0],i[1],i[2]] for i in q]; nn=np.cross(g[2]-g[0],g[3]-g[1]); out=G[:,sg][:,:,:].mean((1,2))-G[:,1-sg].mean((1,2)) if a==0 else G[:,:,sg].mean((1,2))-G[:,:,1-sg].mean((1,2)) if a==1 else G[:,:,:,sg].mean((1,2))-G[:,:,:,1-sg].mean((1,2)); nn*=np.sign((nn*out).sum(1))[:,None]; FN[a,sg]=nn/np.maximum(np.linalg.norm(nn,axis=1),1e-12)[:,None]
            Nn=np.stack([FN[int(np.abs(v).argmax()),int(v.sum()>0)] for v in N],1); ix=np.arange(n); uv=(np.stack([p[:,ix,A[:,0]],p[:,ix,A[:,1]]],-1)+X*c[j,None,None])*uvs; P=p.reshape(-1,3); Nn=Nn.reshape(-1,3); FF=(np.arange(len(j))[:,None,None]*n+F).reshape(-1,3); q0=P[FF[:,1]]-P[FF[:,0]]; ok=np.linalg.norm(np.cross(q0,P[FF[:,2]]-P[FF[:,0]]),axis=1)>1e-12; FF=FF[ok]
            fl=(np.cross(P[FF[:,1]]-P[FF[:,0]],P[FF[:,2]]-P[FF[:,0]])*Nn[FF].sum(1)).sum(1)<0; FF[fl]=FF[fl][:,::-1]; dt=np.full(len(P),9.) if top is None else top-P[:,2]
            if M is not None: P=P@M[:,:3].T+M[:,3]; Nn=Nn@M[:,:3].T
            cc=None if col is None else np.repeat(np.asarray(col,float)[j],n,0) if np.ndim(col)==2 else col; s.add(mat,P,FF,uv.reshape(-1,2),np.stack([P[:,2],dt],1),cc,Nn)
    def beam(s,mat,a,b,w,h0,h1,c=None,skip='',flat='',col=None,top=None,side=None):
        """bar from a to b (its reference line), w = half width to both sides or (left, right), from h0 to h1 over the line; ends cut upright (rafters, hand rails, girders)"""
        a,b=np.array(a,float),np.array(b,float); d=b-a; e=np.array([d[0],d[1],0]); l=np.linalg.norm(e); e=e/l if l>1e-9 else np.array([1.,0,0]); n=np.array([-e[1],e[0],0]) if side is None else np.asarray(side,float); w0,w1=(-w,w) if np.ndim(w)==0 else w; up=np.array([0,0,1.]); M=np.stack([e,n,up,a],1); L=(b-a)@e; dz=b[2]-a[2]; C=[[[(x,y,z+h) for h in(h0,h1)] for y in(w0,w1)] for x,z in((0,0),(L,dz))]; s.hexa(mat,C,c,skip,flat,M,None if top is None else top-a[2],col)
    def quad(s,mat,a,b,c,d,uv=None,col=None,top=None):
        P=np.array([a,b,c,d],float); w=np.linalg.norm(P[1]-P[0]); h=np.linalg.norm(P[3]-P[0]); uv=[(0,0),(w,0),(w,h),(0,h)] if uv is None else uv; s.add(mat,P,[(0,1,2),(0,2,3)],uv,None if top is None else np.stack([P[:,2],top-P[:,2]],1),col)
    # ------------------------------------------------ round things
    def cyl(s,mat,p,q,r,n=8,cap=True,r2=None,col=None,rim=None):
        """tube or rod; from 4 cm thickness at least 16 sides; the rims of closed ends are rounded"""
        p,q=np.array(p,float),np.array(q,float); r2=r if r2 is None else r2; ax=q-p; L=np.linalg.norm(ax); ax/=L; n=max(n,sidesof(max(r,r2))); u=np.cross(ax,[0,0,1.] if abs(ax[2])<.9 else [1.,0,0]); u/=np.linalg.norm(u); v=np.cross(ax,u); t=np.linspace(0,2*np.pi,n+1); c=np.cos(t)[:,None]*u+np.sin(t)[:,None]*v
        sm=min([2*x for x in(r,r2) if x>1e-4]+[L]); k=0. if not cap or sm<.0059 else min(rnd(mat) if rim is None else rim,.22*sm); k0=k if r>1e-4 else 0.; k1=k if r2>1e-4 else 0.; ra,rb=r+(r2-r)*k0/L,r2+(r-r2)*k1/L; P=[p+ax*k0+c*ra,q-ax*k1+c*rb]; N=[c,c]; U=[np.stack([t*r,np.full(n+1,k0)],1),np.stack([t*r,np.full(n+1,L-k1)],1)]; Q=[(0,1)]
        if k0>0: P.append(p+c*(ra-k0)); N.append(np.tile(-ax,(n+1,1))); U.append(np.stack([t*r,np.full(n+1,-k0*R2)],1)); Q.append((len(P)-1,0))
        if k1>0: P.append(q+c*(rb-k1)); N.append(np.tile(ax,(n+1,1))); U.append(np.stack([t*r,np.full(n+1,L+k1*R2)],1)); Q.append((1,len(P)-1))
        i=np.arange(n); F=np.concatenate([np.concatenate([np.stack([a*(n+1)+i,b*(n+1)+i,b*(n+1)+i+1],1),np.stack([a*(n+1)+i,b*(n+1)+i+1,a*(n+1)+i+1],1)]) for a,b in Q]); P=np.concatenate(P); N=np.concatenate(N); fl=(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])*N[F].sum(1)).sum(1)<0; F[fl]=F[fl][:,::-1]; s.add(mat,P,F,np.concatenate(U),None,col,N)
        if cap:
            for o,rr,nn in((p,ra-k0 if k0 else r,-ax),(q,rb-k1 if k1 else r2,ax)):
                if rr<1e-4: continue
                P=o+c[:-1]*rr; F=np.stack([np.zeros(n-2,int),np.arange(1,n-1),np.arange(2,n)],1)
                if np.cross(P[1]-P[0],P[2]-P[0])@nn<0: F=F[:,::-1]
                s.add(mat,P,F,P[:,:2],None,col,np.tile(nn,(n,1)))
    def rods(s,mat,P,Q,r,n=8,M=None,col=None):
        """many straight round bars at once, ends open"""
        P=np.asarray(P,float).reshape(-1,3); Q=np.asarray(Q,float).reshape(-1,3); m=len(P)
        if not m: return
        if M is not None: P=P@M[:,:3].T+M[:,3]; Q=Q@M[:,:3].T+M[:,3]
        ax=Q-P; L=np.linalg.norm(ax,axis=1); ax/=L[:,None]; h=np.where(np.abs(ax[:,2:])<.9,[[0,0,1.]],[[1.,0,0]]); u=np.cross(ax,h); u/=np.linalg.norm(u,axis=1)[:,None]; v=np.cross(ax,u); t=np.linspace(0,2*np.pi,n+1); c=u[:,None]*np.cos(t)[None,:,None]+v[:,None]*np.sin(t)[None,:,None]; V=np.stack([P[:,None]+c*r,Q[:,None]+c*r],1).reshape(-1,3); N=np.stack([c,c],1).reshape(-1,3); i=np.arange(n); f=np.concatenate([np.stack([i,i+1,i+n+2],1),np.stack([i,i+n+2,i+n+1],1)]); F=(np.arange(m)[:,None,None]*(2*n+2)+f).reshape(-1,3); a,b,d=V[F[0]]
        if np.cross(b-a,d-a)@N[F[0][0]]<0: F=F[:,::-1]
        uv=np.stack([np.tile(t*r,2*m),np.stack([np.zeros((m,n+1)),np.repeat(L[:,None],n+1,1)],1).ravel()],1); s.add(mat,V,F,uv,None,col,N)
    def dome(s,mat,c,r,h,n=20,m=8,prof=None):
        t=np.linspace(0,2*np.pi,n+1); f=np.linspace(0,np.pi/2,m+1); rr=r*np.cos(f) if prof is None else r*np.interp(np.linspace(0,1,m+1),np.linspace(0,1,len(prof)),prof); z=h*(np.sin(f) if prof is None else np.linspace(0,1,m+1)); P=np.stack([c[0]+np.outer(rr,np.cos(t)),c[1]+np.outer(rr,np.sin(t)),c[2]+np.repeat(z[:,None],n+1,1)],-1).reshape(-1,3); F=[]
        for j in range(m):
            for i in range(n): a=j*(n+1)+i; F+=[(a,a+1,a+n+2),(a,a+n+2,a+n+1)]
        dr,dz=np.gradient(rr),np.gradient(z); l=np.maximum(np.hypot(dr,dz),1e-9); N=np.stack([np.outer(dz/l,np.cos(t)),np.outer(dz/l,np.sin(t)),np.repeat((-dr/l)[:,None],n+1,1)],-1).reshape(-1,3); s.add(mat,P,F,np.stack([np.tile(t*r,m+1),np.repeat(z,n+1)],1),None,None,N)
    def put(s,mat,P,F,N,col=None,uv=None,uv1=None):
        """free shape with its own normals: winding follows them, texture places in metres"""
        P=np.asarray(P,float); F=np.asarray(F,int).reshape(-1,3); N=np.broadcast_to(np.asarray(N,float),P.shape).copy(); N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]; k=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); ok=np.linalg.norm(k,axis=1)>1e-11; F=F[ok]; fl=(k[ok]*N[F].sum(1)).sum(1)<0; F[fl]=F[fl][:,::-1]
        if uv is None: ax=np.abs(N).argmax(1); uv=np.where((ax==0)[:,None],P[:,[1,2]],np.where((ax==1)[:,None],P[:,[0,2]],P[:,[0,1]]))
        s.add(mat,P,F,uv,uv1,col,N)
    def lathe(s,mat,c,prof,n=None,col=None,ax=(0,0,1),R=None,sq=(1.,1.),soft=42.,noise=0.,seed=0):
        """turned shape: prof = [(radius, height), ...] with the outside to the right when going up; corners flatter than 'soft' degrees shade smooth, sharper ones get a small rounding from the profile itself"""
        pr=np.array(prof,float); n=n or sidesof(pr[:,0].max()); t=np.linspace(0,2*np.pi,n+1); ct,st=np.cos(t),np.sin(t); d=np.diff(pr,axis=0); l=np.hypot(*d.T); k=l>1e-7; I=np.flatnonzero(k); nn=np.stack([d[:,1],-d[:,0]],1)/np.maximum(l,1e-9)[:,None]; arc=np.concatenate([[0],np.cumsum(l)]); cs=math.cos(math.radians(soft)); P=[];N=[];U=[];F=[]; g=np.random.default_rng(seed); jit=1+noise*g.standard_normal((len(pr),n+1)); jit[:,-1]=jit[:,0]; rm=pr[:,0].max()
        if R is None and tuple(ax)!=(0,0,1): a=np.asarray(ax,float); a/=np.linalg.norm(a); u=np.cross(a,[0,0,1.] if abs(a[2])<.9 else [1.,0,0]); u/=np.linalg.norm(u); R=np.stack([u,np.cross(a,u),a],1)
        for w,i in enumerate(I):
            n0=n1=nn[i]
            if w and nn[I[w-1]]@nn[i]>cs: n0=nn[I[w-1]]*l[I[w-1]]+nn[i]*l[i]
            if w<len(I)-1 and nn[I[w+1]]@nn[i]>cs: n1=nn[I[w+1]]*l[I[w+1]]+nn[i]*l[i]
            o=len(P)*(n+1)
            for j,m_ in((i,n0),(i+1,n1)): m_=m_/max(np.linalg.norm(m_),1e-9); r_,z=pr[j]; P.append(np.stack([r_*ct*sq[0]*jit[j],r_*st*sq[1]*jit[j],np.full(n+1,z)],1)); N.append(np.stack([m_[0]*ct/sq[0],m_[0]*st/sq[1],np.full(n+1,m_[1])],1)); U.append(np.stack([t*rm,np.full(n+1,arc[j])],1))
            q=np.arange(n); F+=[np.stack([o+q,o+q+1,o+q+n+2],1),np.stack([o+q,o+q+n+2,o+q+n+1],1)]
        P,N=np.concatenate(P),np.concatenate(N)
        if R is not None: P=P@R.T; N=N@R.T
        s.put(mat,P+np.asarray(c,float),np.concatenate(F),N,col,np.concatenate(U))
    def tube(s,mat,pts,r,n=None,col=None,cap=True,bend=0.,k=4,closed=False):
        """round bar along a path; r one number or one per point; bend = radius of the bends between straight pieces"""
        pts=[np.asarray(p,float) for p in pts]; unit=lambda v:v/max(np.linalg.norm(v),1e-12)
        if bend and len(pts)>2:
            Q=[pts[0]]
            for i in range(1,len(pts)-1):
                a,c,d=pts[i-1:i+2]; u,v=unit(a-c),unit(d-c); b=min(bend,np.linalg.norm(a-c)*.48,np.linalg.norm(d-c)*.48); Q+=[(1-t)**2*(c+u*b)+2*t*(1-t)*c+t*t*(c+v*b) for t in np.linspace(0,1,k+1)]
            pts=Q+[pts[-1]]
        if closed: pts=pts+[pts[0]]
        P0=np.array(pts); m=len(P0); r=np.broadcast_to(np.asarray(r,float),(m,)); n=n or sidesof(r.max()); d=np.diff(P0,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1),1e-9)[:,None]; T=np.concatenate([d[:1],d[:-1]+d[1:],d[-1:]]); T/=np.maximum(np.linalg.norm(T,axis=1),1e-9)[:,None]
        if closed: T[0]=T[-1]=unit(d[0]+d[-1])
        u=unit(np.cross(T[0],[0,0,1.] if abs(T[0][2])<.9 else [1.,0,0])); th=np.linspace(0,2*np.pi,n+1); P=[];N=[];U=[];F=[];l=0.
        for i in range(m):
            u=unit(u-T[i]*(u@T[i])); v=np.cross(T[i],u); c=np.cos(th)[:,None]*u+np.sin(th)[:,None]*v; l+=0 if i==0 else np.linalg.norm(P0[i]-P0[i-1]); P.append(P0[i]+c*r[i]); N.append(c); U.append(np.stack([th*r.max(),np.full(n+1,l)],1))
        q=np.arange(n)
        for i in range(m-1): o=i*(n+1); F+=[np.stack([o+q,o+q+1,o+q+n+2],1),np.stack([o+q,o+q+n+2,o+q+n+1],1)]
        s.put(mat,np.concatenate(P),np.concatenate(F),np.concatenate(N),col,np.concatenate(U))
        if cap and not closed:
            for i,sg in((0,-1),(m-1,1)):
                if r[i]<1e-4: continue
                e=min(.22*r[i]*2,rnd(mat)) if r[i]>.003 else 0.; a=T[i]*sg; q=P[i]; c=N[i]
                if e: s.put(mat,np.concatenate([q,P0[i]+c*(r[i]-e)+a*e*.6]),np.concatenate([np.stack([np.arange(n),np.arange(1,n+1),np.arange(1,n+1)+n+1],1),np.stack([np.arange(n),np.arange(1,n+1)+n+1,np.arange(n)+n+1],1)]),np.concatenate([c,np.tile(a,(n+1,1))]),col); q=P0[i]+c*(r[i]-e)+a*e*.6
                s.put(mat,q[:-1],np.stack([np.zeros(n-2,int),np.arange(1,n-1),np.arange(2,n)],1),a,col)
    def plate(s,mat,pts,z0,z1,col=None,M=None,c=None,soft=False):
        """flat piece with a free (convex, counter-clockwise) outline from z0 to z1, rims rounded; soft: the outline is a curve, its side shades smooth"""
        p=np.asarray(pts,float); n=len(p); e=np.roll(p,-1,0)-p; l=np.maximum(np.linalg.norm(e,axis=1),1e-9); e/=l[:,None]; en=np.stack([e[:,1],-e[:,0]],1); vn=en+np.roll(en,1,0); vn/=np.maximum(np.linalg.norm(vn,axis=1),1e-9)[:,None]; mi=vn/np.maximum((vn*en).sum(1),.35)[:,None]; c=min(rnd(mat) if c is None else c,.22*abs(z1-z0),.2*np.ptp(p,axis=0).min()); c=0. if z1-z0<.0059 else c; ins=p-mi*c; P=[];N=[];F=[]; j=np.roll(np.arange(n),-1); up=lambda q,z:np.c_[q,np.full(len(q),z)]; arc=np.concatenate([[0],np.cumsum(l)]); U=[]
        lv=[(ins,z0,-1),(p,z0+c,0),(p,z1-c,0),(ins,z1,1)] if c else [(p,z0,0),(p,z1,0)]
        for (q0,za,sa),(q1,zb,sb) in zip(lv,lv[1:]):
            o=sum(len(x) for x in P); i=np.arange(n); sd=lambda v,sg:np.c_[v*(sg==0),np.full(len(v),float(sg))]
            if soft: n0=np.concatenate([vn,vn]); a,b,k0,k1=q0,q1,i,j; P+=[up(q0,za),up(q1,zb)]; N+=[sd(vn,sa),sd(vn,sb)]; F+=[np.stack([o+i,o+j,o+j+n],1),np.stack([o+i,o+j+n,o+i+n],1)]; U+=[np.c_[arc[:-1],np.full(n,za)],np.c_[arc[:-1],np.full(n,zb)]]
            else: P+=[up(q0,za),up(q0[j],za),up(q1[j],zb),up(q1,zb)]; N+=[sd(en,sa),sd(en,sa),sd(en,sb),sd(en,sb)]; F+=[np.stack([o+i,o+i+n,o+i+2*n],1),np.stack([o+i,o+i+2*n,o+i+3*n],1)]; U+=[np.c_[arc[:-1],np.full(n,za)],np.c_[arc[1:],np.full(n,za)],np.c_[arc[1:],np.full(n,zb)],np.c_[arc[:-1],np.full(n,zb)]]
        f=np.stack([np.zeros(n-2,int),np.arange(1,n-1),np.arange(2,n)],1)
        for q,z,sg in((lv[0][0],z0,-1.),(lv[-1][0],z1,1.)): o=sum(len(x) for x in P); P.append(up(q,z)); N.append(np.tile([0,0,sg],(n,1))); F.append(f+o); U.append(q)
        P,N=np.concatenate(P),np.concatenate(N)
        if M is not None: P=P@M[:,:3].T+M[:,3]; N=N@M[:,:3].T
        s.put(mat,P,np.concatenate(F),N,col,np.concatenate(U))
    def sphere(s,mat,c,r,n=12,m=8,col=None,sq=(1.,1.)): s.lathe(mat,c,[(r*math.sin(t),-r*math.cos(t)) for t in np.linspace(0,math.pi,m+1)],n,col,sq=sq,soft=180.)
    def ring(s,mat,c,R,r,ax=(0,0,1),n=24,k=8,col=None):
        a=np.asarray(ax,float); a/=np.linalg.norm(a); u=np.cross(a,[0,0,1.] if abs(a[2])<.9 else [1.,0,0]); u/=np.linalg.norm(u); v=np.cross(a,u); s.tube(mat,[np.asarray(c,float)+R*(math.cos(t)*u+math.sin(t)*v) for t in np.linspace(0,2*np.pi,n,endpoint=False)],r,k,col,False,closed=True)
    def bolt(s,p,ax,r=.008,mat='P_Galv',col=None):
        """hexagon head on a washer"""
        s.lathe(mat,p,[(r*1.75,0),(r*1.75,r*.25),(r*1.6,r*.32),(0,r*.32)],10,col,ax); s.lathe(mat,p,[(r*1.1,r*.3),(r*1.1,r*.9),(r*.9,r*1.05),(0,r*1.05)],6,col,ax,soft=1.)
    def turned(s,t,M=None,R=None,o=None):
        """take over everything of another MB, turned (R) and moved (o) or by a frame M"""
        if M is not None: R,o=M[:,:3],M[:,3]
        R=np.eye(3) if R is None else np.asarray(R,float); o=np.zeros(3) if o is None else np.asarray(o,float); fl=np.linalg.det(R)<0
        for q,L in t.d.items():
            for P,F,uv,u1,c,N in L: P2=P@R.T+o; u=u1.copy(); u[:,0]=P2[:,2]; s.add(q,P2,F[:,::-1] if fl else F,uv,u,c,N@R.T)
    def merged(s,dx=0,dy=0,dz=0,order=None):
        O=[]
        for m,L in sorted(s.d.items(),key=lambda q:order.index(q[0]) if q[0] in order else 99) if order else s.d.items():
            o=np.concatenate([[0],np.cumsum([len(q[0]) for q in L])]); O.append(dict(mat=m,P=np.concatenate([q[0] for q in L])+[dx,dy,dz],F=np.concatenate([q[1]+o[i] for i,q in enumerate(L)]),N=np.concatenate([q[5] for q in L]),UV=[np.concatenate([q[2] for q in L]),np.concatenate([q[3] for q in L])],C=np.concatenate([q[4] for q in L])))
        return O
    def tris(s): return sum(len(q[1]) for L in s.d.values() for q in L)
def frame(p,q,z=0.):
    """frame of a wall from p to q (inside on the left): x along, y inwards, z up"""
    p,q=np.array(p,float),np.array(q,float); e=(q-p)/np.linalg.norm(q-p); return np.array([[e[0],-e[1],0,p[0]],[e[1],e[0],0,p[1]],[0,0,1,z]])
def quads(m,mat,M,L,top=9.,col=None):
    """four-corner pieces in a wall frame: list of (corners, normals, texture places)"""
    if not L: return
    P=np.array([q[0] for q in L],float).reshape(-1,3); N=np.array([np.broadcast_to(np.asarray(q[1],float),(4,3)) for q in L]).reshape(-1,3); U=np.array([q[2] for q in L],float).reshape(-1,2); N=N/np.linalg.norm(N,axis=1)[:,None]; F=(np.arange(len(L))[:,None]*4+np.array([0,1,2,0,2,3])).reshape(-1,3); k=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); ok=np.linalg.norm(k,axis=1)>1e-12; F=F[ok]; fl=(k[ok]*N[F].sum(1)).sum(1)<0; F[fl]=F[fl][:,::-1]; dt=top-P[:,2]
    if M is not None: P=P@M[:,:3].T+M[:,3]; N=N@M[:,:3].T
    m.add(mat,P,F,U,np.stack([P[:,2],dt],1),col,N)
CR=.015; H2=2**.5; NF,NK,NU,ND=(0,-1,0),(0,1,0),(0,0,1),(0,0,-1)
def convex(out,i):
    """is corner i of the outline (counter-clockwise) an outer corner?"""
    a,b,c=out[i-1],out[i],out[(i+1)%len(out)]; return (b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])>0
def ends(out,i): return CR if convex(out,i) else 0., CR if convex(out,(i+1)%len(out)) else 0.
# In a wall frame: x along the wall, y = 0 the outer face, y > 0 inwards, y < 0 outside, z up
def wall(m,M,L,z0,z1,ops,mat='H_Wall',rev=.16,top=None,col=None,cs=(0.,0.),e=.012):
    """wall face with openings; the edges of the openings and (cs) the two house corners are rounded, half a corner belongs to each wall"""
    tp=z1 if top is None else top; X=[]; z0=z0-.003; c0,c1=[0. if any(o[0]<.04 or o[1]>L-.04 for o in ops) else c for c in cs]
    for i,(a,b,c,d,*_) in enumerate(ops): ok=a-e>c0+.001 and b+e<L-c1-.001 and not any(j!=i and o[0]<b+2*e and o[1]>a-2*e and o[2]<d+2*e and o[3]>c-2*e for j,o in enumerate(ops)); X.append((e if ok else 0.,e if ok and c-e>z0+.001 else 0.,e if ok and d+e<z1-.001 else 0.))
    W=[(o[0]-x[0],o[1]+x[0],o[2]-x[1],o[3]+x[2]) for o,x in zip(ops,X)]; U=sorted({c0,L-c1,*[v for o in W for v in o[:2]]}); V=sorted({z0,z1,*[v for o in W for v in o[2:]]}); Q=[]
    def face(a,b,c,d): Q.append((((a,0,c),(b,0,c),(b,0,d),(a,0,d)),NF,((a,c),(b,c),(b,d),(a,d))))
    for a,b in zip(U,U[1:]):
        run_=None
        for c,d in zip(V,V[1:]):
            x,y=(a+b)/2,(c+d)/2
            if any(o[0]<x<o[1] and o[2]<y<o[3] for o in W):
                if run_: face(a,b,*run_); run_=None
            else: run_=(run_[0],d) if run_ else (c,d)
        if run_: face(a,b,*run_)
    if c0: Q.append((((c0,0,z0),(c0,0,z1),(c0/2,c0/2,z1),(c0/2,c0/2,z0)),(NF,NF,(-1,-1,0),(-1,-1,0)),((c0,z0),(c0,z1),(c0*(1-.5*H2),z1),(c0*(1-.5*H2),z0))))
    if c1: a=L-c1; Q.append((((a,0,z0),(a,0,z1),(L-c1/2,c1/2,z1),(L-c1/2,c1/2,z0)),(NF,NF,(1,-1,0),(1,-1,0)),((a,z0),(a,z1),(a+c1*.5*H2,z1),(a+c1*.5*H2,z0))))
    for (a,b,c,d,*_),(x,yb,yt) in zip(ops,X):                                        # round edge of the opening
        if not x: continue
        A,B,C,D=a-x,b+x,c-yb,d+yt; g=x*H2
        for s,n in((a,(1,0,0)),(b,(-1,0,0))): s0=A if s==a else B; u=s0+(g if s==a else -g); Q.append((((s0,0,C),(s0,0,D),(s,x,d),(s,x,c)),(NF,NF,n,n),((s0,C),(s0,D),(u,d),(u,c))))
        if yb: Q.append((((A,0,C),(B,0,C),(b,x,c),(a,x,c)),(NF,NF,NU,NU),((A,C),(B,C),(b,C+g),(a,C+g))))
        if yt: Q.append((((A,0,D),(B,0,D),(b,x,d),(a,x,d)),(NF,NF,ND,ND),((A,D),(B,D),(b,D-g),(a,D-g))))
    quads(m,mat,M,Q,tp,col)
    for (a,b,c,d,*_),(x,yb,yt) in zip(ops,X): f=lambda s,n:(((s,x,c),(s,rev,c),(s,rev,d),(s,x,d)),n,((x,c),(rev,c),(rev,d),(x,d))); h=lambda z,y,n:(((a,y,z),(b,y,z),(b,rev,z),(a,rev,z)),n,((a,y),(b,y),(b,rev),(a,rev))); quads(m,mat,M,[f(a,(1,0,0)),f(b,(-1,0,0)),h(c+(0. if yb else .002),yb,NU),h(d,yt,ND)],d+.3,col)      # a floor opening lies 2 mm over what is below it (nothing flickers)
def run(m,mat,out,y0,y1,z0,z1,skip='',flat='',top=None,r=None,sides=None,gaps={}):
    """strip round an outline (plinth, band, parapet, coping) with real mitred corners: y0 its front, y1 its back (minus = outside the outline). skip/flat like boxes (f k t b). gaps: {side: [(x0,x1),..]} left free"""
    n=len(out); S=set(range(n) if sides is None else sides); tp=z1 if top is None else top; c=min(rnd(mat) if r is None else r,.22*min(y1-y0,z1-z0)); has=lambda f:f not in skip; ed=lambda a,b:c if has(a) and has(b) and a not in flat and b not in flat else 0.; ft,fb,kt,kb=ed('f','t'),ed('f','b'),ed('k','t'),ed('k','b'); cv=c if has('f') and 'f' not in flat else 0.; g=c*H2; za,zb=z0+fb,z1-ft
    for i in S:
        p,q=out[i],out[(i+1)%n]; L=math.dist(p,q); M=frame(p,q); k0,k1=[1. if convex(out,j%n) else -1. for j in(i,i+1)]; e0,e1=(i-1)%n in S,(i+1)%n in S; Q=[]; cut=[0.]+[v for w in sorted(gaps.get(i,[])) for v in w]+[L]
        for s,(xa,xb) in enumerate(zip(cut[::2],cut[1::2])):
            m0=e0 and s==0; m1=e1 and s==len(cut)//2-1; lo=xa if s else y0; hi=xb if s<len(cut)//2-1 else L-y0; X0=(lambda y:k0*y) if m0 else (lambda y:lo); X1=(lambda y:L-k1*y) if m1 else (lambda y:hi); r0=cv if m0 and k0>0 else 0.; r1=cv if m1 and k1>0 else 0.; xs,xe=X0(y0)+r0,X1(y0)-r1
            if has('f'): Q.append((((xs,y0,za),(xe,y0,za),(xe,y0,zb),(xs,y0,zb)),NF,((xs,za),(xe,za),(xe,zb),(xs,zb))))
            for z,zf,e_,nn,d in((z1,zb,ft,NU,g),(z0,za,fb,ND,-g)):
                if e_: a,b=X0(y0+c),X1(y0+c); Q.append((((xs,y0,zf),(xe,y0,zf),(b,y0+c,z),(a,y0+c,z)),(NF,NF,nn,nn),((xs,zf),(xe,zf),(b,zf+d),(a,zf+d))))
            for z,e0_,e1_,nn,k in((z1,ft,kt,NU,'t'),(z0,fb,kb,ND,'b')):
                if not has(k): continue
                a,b=y0+e0_,y1-e1_; Q.append((((X0(a) if e0_ else xs,a,z),(X1(a) if e0_ else xe,a,z),(X1(b),b,z),(X0(b),b,z)),nn,((X0(a),a),(X1(a),a),(X1(b),b),(X0(b),b))))
                if not e0_:                                                              # sharp top over round corners: the two small corner pieces
                    if r0: Q.append((((xs,a,z),(xs-c/2,a+c/2,z),(X0(b),b,z),(X0(b),b,z)),nn,((xs,a),(xs-c/2,a+c/2),(X0(b),b),(X0(b),b))))
                    if r1: Q.append((((xe,a,z),(xe+c/2,a+c/2,z),(X1(b),b,z),(X1(b),b,z)),nn,((xe,a),(xe+c/2,a+c/2),(X1(b),b),(X1(b),b))))
            if has('k'):
                a,b=X0(y1),X1(y1); w0,w1=z0+kb,z1-kt; Q.append((((a,y1,w0),(b,y1,w0),(b,y1,w1),(a,y1,w1)),NK,((a,w0),(b,w0),(b,w1),(a,w1))))
                for z,zf,e_,nn,d in((z1,w1,kt,NU,g),(z0,w0,kb,ND,-g)):
                    if e_: Q.append((((a,y1,zf),(b,y1,zf),(X1(y1-c),y1-c,z),(X0(y1-c),y1-c,z)),(NK,NK,nn,nn),((a,zf),(b,zf),(X1(y1-c),zf+d),(X0(y1-c),zf+d))))
            for r_,x,sg in((r0,xs,-1),(r1,xe,1)):                                         # half of the round corner, the other wall has the other half
                if not r_: continue
                mx,my,na,u=x+sg*c/2,y0+c/2,(sg,-1,0),x+sg*c*.5*H2; Q.append((((x,y0,za),(x,y0,zb),(mx,my,zb),(mx,my,za)),(NF,NF,na,na),((x,za),(x,zb),(u,zb),(u,za))))
                for z,zf,e_,nn,d in((z1,zb,ft,NU,g),(z0,za,fb,ND,-g)):
                    if e_: Q.append((((x,y0,zf),(mx,my,zf),(x,y0+c,z),(x,y0+c,z)),(NF,na,nn,nn),((x,zf),(u,zf),(x,zf+d),(x,zf+d))))
            for fr,x,sg in((not m0,lo,-1),(not m1,hi,1)):                                  # straight closed end
                if fr: pr=[(y0,za),(y0+fb,z0),(y1-kb,z0),(y1,z0+kb),(y1,z1-kt),(y1-kt,z1),(y0+ft,z1),(y0,zb)]; Q+=[(((x,*pr[0]),(x,*pr[j]),(x,*pr[j+1]),(x,*pr[j+1])),(sg,0,0),(pr[0],pr[j],pr[j+1],pr[j+1])) for j in range(1,7)]
        quads(m,mat,M,Q,tp)
def flight(m,mat,M,w,run_,z0,z1,n,zb=None,waist=.30,c=None,top=9.):
    """stair of one piece in a frame: x across 0..w, goes up along +y, first riser at y=0, n steps from z0 to z1. zb: solid down to this height; else a sloping underside, 'waist' under the tread edges"""
    h,t=(z1-z0)/n,run_/n; c=min(rnd(mat) if c is None else c,.22*t,.22*h); g=c*H2; Q=[]; lev=lambda i:z0+(i+1)*h; low=(lambda y:zb) if zb is not None else (lambda y:z0+y/t*h+h-waist)
    for i in range(n):
        a,b=i*t,(i+1)*t; za=(low(0) if zb is None else zb) if i==0 else lev(i-1); zt=lev(i); k=c if i<n-1 else 0.
        Q.append((((c,a,za),(w-c,a,za),(w-c,a,zt-c),(c,a,zt-c)),NF,((c,za),(w-c,za),(w-c,zt-c),(c,zt-c)))); Q.append((((c,a,zt-c),(w-c,a,zt-c),(w-c,a+c,zt),(c,a+c,zt)),(NF,NF,NU,NU),((c,zt-c),(w-c,zt-c),(w-c,zt-c+g),(c,zt-c+g)))); Q.append((((c,a+c,zt),(w-c,a+c,zt),(w-c,b,zt),(c,b,zt)),NU,((c,a+c),(w-c,a+c),(w-c,b),(c,b))))
        for x,xi,s in((0.,c,-1),(w,w-c,1)):
            ns=(s,0,0); Q.append((((x,a+c,low(a+c)),(x,b+k,low(b+k)),(x,b+k,zt-c),(x,a+c,zt-c)),ns,((a+c,low(a+c)),(b+k,low(b+k)),(b+k,zt-c),(a+c,zt-c)))); Q.append((((x,a+c,zt-c),(x,b+k,zt-c),(xi,b,zt),(xi,a+c,zt)),(ns,ns,NU,NU),((a+c,zt-c),(b+k,zt-c),(b,zt-c+g),(a+c,zt-c+g)))); zz=za-c if i else za; Q.append((((x,a+c,zz),(x,a+c,zt-c),(xi,a,zt-c),(xi,a,za)),(ns,ns,NF,NF),((a+c,zz),(a+c,zt-c),(a+c-g,zt-c),(a+c-g,za)))); Q.append((((x,a+c,zt-c),(xi,a,zt-c),(xi,a+c,zt),(xi,a+c,zt)),(ns,NF,NU,NU),((a+c,zt-c),(a+c-g,zt-c),(a+c,zt-c+g),(a+c,zt-c+g))))
    if zb is not None: Q.append((((0,c,zb),(w,c,zb),(w,run_,zb),(0,run_,zb)),ND,((0,0),(w,0),(w,run_),(0,run_))))
    if zb is None: s=math.hypot(h,t); nn=(0,h/s,-t/s); Q.append((((0,0,low(0)),(w,0,low(0)),(w,run_,low(run_)),(0,run_,low(run_))),nn,((0,0),(w,0),(w,n*s),(0,n*s)))); Q.append((((0,run_,low(run_)),(w,run_,low(run_)),(w,run_,z1),(0,run_,z1)),NK,((0,low(run_)),(w,low(run_)),(w,z1),(0,z1))))
    quads(m,mat,M,Q,top)
def window(m,M,a,b,c,d,kind='wood',shade=True,lit=None,ac=False,L=None):
    """kind wood: brown frame, three shutters, iron bars; alu: white or brown sliding with grill; vent: small with louvres. Sides nobody can see (against the wall, the glass, the next bar) are left out"""
    y=.09; w=b-a; h=d-c; lit=float(m.r.random()) if lit is None else lit; g=[lit,0,0,1]; B=lambda mat,L,skip,**k:m.boxes(mat,L,M=M,skip=skip,**k) if len(L) else None
    B('H_Glass',[(a,b,y+.035,y+.036,c,d)],'krltb',col=g)
    fr='H_Wood' if kind=='wood' else 'H_White'; t=.055 if kind=='wood' else .038; n=max(1,round(w/(.52 if kind=='wood' else .75))); X=np.linspace(a,b,n+1); y0,y1=y-.03,y+.04
    B(fr,[(a,b,y0,y1,c,c+t)],'krlb'); B(fr,[(a,b,y0,y1,d-t,d)],'krlt'); B(fr,[(a,a+t,y0,y1,c+t,d-t)],'ktbl'); B(fr,[(b-t,b,y0,y1,c+t,d-t)],'ktbr'); B(fr,[(x-t/2,x+t/2,y0,y1,c+t,d-t) for x in X[1:-1]],'ktb')
    e=[X[0]+t]+[v for x in X[1:-1] for v in(x-t/2,x+t/2)]+[X[-1]-t]; pn=list(zip(e[::2],e[1::2]))
    if kind=='wood' and h>.9:                                                         # shutters: a small frame of their own with a bar, a fixed light above
        zt=d-.38; B(fr,[(p,q,y-.02,y+.035,zt,zt+.045) for p,q in pn],'krl'); s=.034; z0,z1=c+t+.002,zt-.002; B(fr,[(v,v+s,y+.004,y+.034,z0,z1) for p,q in pn for v in(p+.002,q-.002-s)],'ktb',r=.005); B(fr,[(p+s,q-s,y+.004,y+.034,z,z+s) for p,q in pn for z in(z0,z0+(z1-z0)*.5,z1-s)],'krl',r=.005)
    elif kind=='alu' and h>.7:                                                        # sliding leaves, one before the other
        s=.030; f=lambda i:.012*(i%2); B(fr,[(v,v+s,y+.002+f(i),y+.034,c+t,d-t) for i,(p,q) in enumerate(pn) for v in(p,q-s)],'ktb',r=.003); B(fr,[(p+s,q-s,y+.002+f(i),y+.034,z,z+s) for i,(p,q) in enumerate(pn) for z in(c+t,d-t-s)],'krl',r=.003)
    if kind=='vent': B('H_White',[(a+t,b-t,y-.02,y+.02,c+t+i*.09,c+t+i*.09+.012) for i in range(int((h-2*t)/.09))],'krl'); return
    k=int(w/.105); xs=np.linspace(a,b,k+1)[1:-1]; B('H_Grill',[(x-.0065,x+.0065,y-.062,y-.049,c,d) for x in xs],'ktb'); B('H_Grill',[(a,b,y-.066,y-.046,c+(h)*q-.008,c+h*q+.008) for q in(.02,.33,.66,.98)],'krl')
    B('H_Trim',[(a-.06,b+.06,-.055,.02,c-.07,c)],'k')
    if shade: s=.42+.12*(w>1.2); B('H_Trim',[(a-.18,b+.18,-s,0,d+.10,d+.175)],'k',top=d+.2)
    if ac: acunit(m,M,b+.35,c-.1) if L is None or b+1.17<L else acunit(m,M,(a+b)/2-.41,c-.73,True)          # no room beside the window (it would hang past the corner of the house): under it
_AC={}
def acunit(m,M,x,z,low=False):
    """outdoor unit on two brackets; low: under the window, its pipes go straight into the wall"""
    if low not in _AC:                                                                       # built once, then only copied
        t=MB(1); _AC[low]=t; W,G='H_White','H_Grill'; t.boxes(W,[(0,.82,-.36,-.06,0,.56)],r=.016); t.boxes(W,[(.60,.815,-.3635,-.355,.02,.54)],r=.003,skip='k')
        cx,cz,y=.30,.28,-.3605; t.lathe(G,(cx,y,cz),[(.232,.004),(0,.004)],20,ax=(0,-1,0)); t.lathe(W,(cx,y,cz),[(.252,0),(.250,.010),(.238,.0115),(.232,.004)],20,ax=(0,-1,0)); t.lathe(W,(cx,y,cz),[(.052,.004),(.045,.0115),(0,.0115)],10,ax=(0,-1,0))
        for r in(.10,.145,.19): t.ring(W,(cx,-.368,cz),r,.0032,(0,1,0),20,3)
        for q in range(6): c,s=math.cos(q*math.pi/3),math.sin(q*math.pi/3); t.rods(W,[(cx+.05*c,-.369,cz+.05*s)],[(cx+.24*c,-.369,cz+.24*s)],.003,3)
        t.boxes(G,[(.63,.785,-.3645,-.3625,.06+i*.05,.075+i*.05) for i in range(9)],flat='frlktb',skip='k'); t.boxes(G,[(u,u+.03,-.36,0,-.05,-.046) for u in(.1,.7)]+[(u,u+.004,-.36,0,-.046,0) for u in(.1,.7)]+[(u,u+.03,-.004,0,-.28,-.05) for u in(.1,.7)],flat='k'); t.beam(G,(.106,-.004,-.24),(.106,-.29,-.05),.006,-.006,.006,skip='rl'); t.beam(G,(.706,-.004,-.24),(.706,-.29,-.05),.006,-.006,.006,skip='rl')
        t.tube(W,[(.80,-.14,.12),(.835,-.13,.12),(.84,-.05,.16),(.80,-.036,.24),(.775,-.035,.34),(.775,-.035,1.3)] if not low else [(.80,-.14,.12),(.835,-.13,.13),(.842,-.06,.16),(.835,-.02,.20),(.83,.012,.22)],.0148,10); t.tube(G,[(.80,-.2,.07),(.83,-.19,.05),(.82,-.03,.0),(.80,-.02,-.3)],.007,6)
    T=M.copy(); T[:,3]=M[:,:3]@np.array([x,0,z])+M[:,3]; m.turned(_AC[low],M=T)
_HW={}
def _hardware(kind):
    """door handle with sliding bolt and padlock, or a hinge; built once. Origin on the leaf, -y out"""
    if kind not in _HW:
        t=MB(1); _HW[kind]=t; R='H_Rail'
        if kind=='hinge': t.lathe(R,(0,-.006,-.05),[(0,0),(.0045,.002),(.0065,.004),(.0065,.035),(.0055,.036),(.0065,.037),(.0065,.063),(.0055,.064),(.0065,.065),(.0065,.096),(.0045,.098),(0,.10)],8); t.boxes(R,[(-.03,.03,-.0025,0,-.045,.045)],skip='k')
        else:
            t.tube(R,[(0,0,.97),(0,-.046,.97),(0,-.046,1.13),(0,0,1.13)],.008,10,bend=.018); [t.lathe(R,(0,0,z),[(.02,0),(.018,.004),(.009,.006)],14,ax=(0,-1,0)) for z in(.97,1.13)]
            t.cyl(R,(-.17,-.022,1.24),(.115,-.022,1.24),.008,10); t.boxes(R,[(x-.012,x+.012,-.034,0,1.222,1.258) for x in(-.13,-.02,.09)]+[(-.15,.0,-.0035,0,1.215,1.265)],skip='k'); t.tube(R,[(-.075,-.022,1.24),(-.075,-.05,1.235),(-.075,-.055,1.17)],.006,8); t.boxes(R,[(-.098,-.054,-.064,-.046,1.085,1.135)],r=.004); t.tube(R,[(-.088,-.055,1.13),(-.088,-.055,1.165),(-.064,-.055,1.165),(-.064,-.055,1.13)],.004,6,bend=.012,cap=False)
    return _HW[kind]
def door(m,M,a,b,c,d,kind='wood'):
    y=.10; w=b-a; t=.07; m.boxes('H_Wood',[(a,a+t,y-.05,y+.05,c,d),(b-t,b,y-.05,y+.05,c,d)],M=M,flat='tb'); m.boxes('H_Wood',[(a+t,b-t,y-.05,y+.05,d-t,d)],M=M,flat='rl'); n=2 if w>1.15 else 1; at=lambda x,yy,z:M[:,:3]@np.array([x,yy,z])+M[:,3]; T=lambda x,yy,z:np.c_[M[:,:3],at(x,yy,z)]
    for i in range(n):
        x0=a+t+(w-2*t)/n*i; x1=a+t+(w-2*t)/n*(i+1); m.boxes('H_Wood',[(x0+.004,x1-.004,y+.0,y+.035,c,d-t)],M=M,col=[.35,0,0,1]); pw=(x1-x0)
        for p0,p1 in((.08,.30),(.36,.58),(.64,.90)):                                    # raised panels with sloping sides in a moulding
            u0,u1,v0,v1=x0+pw*.16,x1-pw*.16,c+(d-c)*p0,c+(d-c)*p1; m.boxes('H_Wood',[(u0,u1,y-.010,y,v0,v0+.022),(u0,u1,y-.010,y,v1-.022,v1)],M=M,col=[.45,0,0,1],skip='k',flat='rl'); m.boxes('H_Wood',[(u0,u0+.022,y-.010,y,v0+.022,v1-.022),(u1-.022,u1,y-.010,y,v0+.022,v1-.022)],M=M,col=[.45,0,0,1],skip='k',flat='tb')
            g=.034; C=[[[(u0+g+.045*(1-yy) if s==0 else u1-g-.045*(1-yy),y-.016*(1-yy),v0+g+.045*(1-yy) if k==0 else v1-g-.045*(1-yy)) for k in(0,1)] for yy in(0,1)] for s in(0,1)]; m.hexa('H_Wood',C,.004,skip='k',M=M,col=[.7,0,0,1])
        for z in(c+.22,(c+d-t)/2,d-t-.22): m.turned(_hardware('hinge'),M=T(x0+.004 if (i==0) else x1-.004,y,z))
    m.turned(_hardware('handle'),M=T(a+w/2-.04 if n==2 else b-.19,y,c))
def rail(m,M,a,b,z,kind,h=1.0,y=0.):
    """railing along x from a to b standing on z"""
    L=b-a
    if L<.3: return
    P=lambda x,yy,zz:M[:,:3]@np.array([x,yy,zz])+M[:,3]
    if kind in('glass','steel'):                                                        # round steel tubes on small foot plates
        k=max(1,round(L/(1.2 if kind=='glass' else 1.3))); xs=np.linspace(a,b,k+1); m.rods('H_Rail',[(x,y,z) for x in xs],[(x,y,z+h-.02) for x in xs],.02,12,M); m.boxes('H_Rail',[(x-.034,x+.034,y-.034,y+.034,z,z+.006) for x in xs],M=M,skip='b'); m.cyl('H_Rail',P(a,y,z+h-.0235),P(b,y,z+h-.0235),.0235,12)
        if kind=='glass': m.boxes('H_RailGlass',[(x0+.03,x1-.03,y-.005,y+.005,z+.08,z+h-.06) for x0,x1 in zip(xs,xs[1:])],M=M,flat='frlktb'); m.boxes('H_Rail',[(x+s*.026-.008,x+s*.026+.008,y-.011,y+.011,zz-.02,zz+.02) for i,x in enumerate(xs) for s in(-1,1) if 0<=i+(s-1)//2<k for zz in(z+.22,z+h-.2)],M=M)
        else: m.rods('H_Rail',[(a,y,z+h*q) for q in(.22,.42,.62,.80)],[(b,y,z+h*q) for q in(.22,.42,.62,.80)],.011,8,M)
    elif kind=='bars': k=max(2,int(L/.125)); xs=np.linspace(a,b,k+1); m.boxes('H_Grill',[(x-.007,x+.007,y-.007,y+.007,z+.06,z+h-.03) for x in xs]+[(a,b,y-.015,y+.015,z+.05,z+.08)],M=M); m.boxes('H_Grill',[(a,b,y-.02,y+.02,z+h-.04,z+h)],M=M,r=.006); m.boxes('H_Grill',[(x-.012,x+.012,y-.012,y+.012,z,z+.05) for x in xs[::max(1,k//3)]],M=M,flat='tb')
    elif kind=='baluster':
        k=max(2,int(L/.2)); xs=np.linspace(a+.1,b-.1,k); m.boxes('H_Trim',[(a,b,y-.07,y+.07,z,z+.10),(a,b,y-.08,y+.08,z+h-.12,z+h)],M=M); hh=h-.22; t=MB(1); t.lathe('H_Trim',(0,0,.10),[(.046,0),(.046,.045),(.030,.06),(.046,.11),(.054,.18),(.050,.27),(.030,.42),(.026,.50),(.034,.53),(.028,.565),(.044,hh-.045),(.044,hh)],12); [m.turned(t,M=np.c_[M[:,:3],P(x,y,z)]) for x in xs]
    else: m.boxes('H_Wall',[(a,b,y-.06,y+.06,z,z+h-.06)],M=M,flat='tb'); m.boxes('H_Trim',[(a-.02,b+.02,y-.09,y+.09,z+h-.06,z+h)],M=M)
def tank(m,x,y,z,r=.55,h=1.25,mat='H_Tank'):
    p=[(0,0),(r*.95,0),(r*.965,.012)]                                                    # ribbed plastic tank with a screw lid
    for q in range(4): a,b=z*0+h*q/4,h/4; p+=[(r*.965,a+b*.04),(r*.995,a+b*.10),(r,a+b*.18),(r,a+b*.70),(r*.995,a+b*.78),(r*.965,a+b*.85)]
    p+=[(r*.965,h-.01),(r*.93,h+.012),(r*.80,h+.05),(r*.55,h+.105),(r*.37,h+.13),(r*.37,h+.14)]; m.lathe(mat,(x,y,z),p,28,soft=50); m.lathe(mat,(x,y,z+h+.12),[(r*.33,0),(r*.40,.012),(r*.40,.055),(r*.38,.068),(r*.30,.075),(r*.26,.080),(0,.080)],24,soft=35); m.cyl(mat,(x+r*.6,y,z+h+.06),(x+r*.6,y,z+h+.125),.03,12); m.tube(mat,[(x+r*.9,y,z+.10),(x+r*1.0,y,z+.10)],.03,12)
def stairs(m,x0,y0,z0,z1,w,run,dirx=1,mat='H_Trim',kind='steel'):
    """straight flight going up along +-x"""
    n=max(2,round((z1-z0)/.172)); t=run/n; h=(z1-z0)/n; M=np.array([[0,dirx,0,x0],[-dirx,0,0,y0+(w if dirx>0 else 0)],[0,0,1,0.]]); flight(m,mat,M,w,run,z0,z1,n); xs=[x0+dirx*(i+.5)*t for i in range(0,n,3)]; zs=[z0+(i+1)*h for i in range(0,n,3)]; m.boxes('H_Rail',[(x-.015,x+.015,y0+.03,y0+.06,z,z+.9) for x,z in zip(xs,zs)])
    a,b=np.array([x0+dirx*.5*t,y0+.045,z0+h+.9]),np.array([x0+dirx*(n-.5)*t,y0+.045,z1+.9]); m.cyl('H_Rail',a,b,.022,6); m.cyl('H_Rail',a-[0,0,.42],b-[0,0,.42],.014,5)
# ---------------------------------------------------------------- roofs
TW,TLN=.235,.33
def tiles(m,O,eu,ev,L0,R0,L1,R1,H,mat='H_Tiles',thick=.03):
    """roof plane: origin O (eave), eu along the eave, ev up the slope; row edges go from L0..R0 at the eave to L1..R1 at height H (length along the slope)"""
    O,eu,ev=np.array(O,float),np.array(eu,float),np.array(ev,float); nrm_=np.cross(eu,ev); nr=max(1,round(H/TLN)); dv=H/nr; pf=np.array([0,.016,.004,.020,.0]); 
    for r in range(nr):
        v0,v1=r*dv,(r+1)*dv; l0,r0=L0+(L1-L0)*v0/H,R0+(R1-R0)*v0/H; l1,r1=L0+(L1-L0)*v1/H,R0+(R1-R0)*v1/H; a,b=min(l0,l1),max(r0,r1)
        if r0-l0<.05: continue
        c0=math.floor(a/TW); c1=math.ceil(b/TW); u=(np.arange(c0*4,c1*4+1)/4.*TW); w=pf[np.arange(len(u))%4]; tid=np.arange(len(u))//4; ub=np.clip(u,l0,r0); ut=np.clip(u,min(l1,r1),max(l1,r1)); n=len(u); rnd=m.r.random(tid.max()+2); P0=O+np.outer(ub,eu)+ev*(v0-.012)+np.outer(w+thick,nrm_); P1=O+np.outer(ut,eu)+ev*(v1+.02)+np.outer(w+.002,nrm_); Pb=O+np.outer(ub,eu)+ev*(v0-.012)+np.outer(w-.004,nrm_)
        i=np.arange(n-1); k=(ub[1:]-ub[:-1]>1e-5)|(ut[1:]-ut[:-1]>1e-5); i=i[k]
        if not len(i): continue
        sl=np.repeat(np.array([.5]),n); col=np.stack([rnd[tid],np.full(n,r/max(nr,1)),np.full(n,.0),np.ones(n)],1); jit=(m.r.random(tid.max()+2)-.5)[tid]*.012; P0=P0+np.outer(jit,nrm_); uv0=np.stack([ub,np.full(n,v0)],1); uv1=np.stack([ut,np.full(n,v1)],1)
        P=np.concatenate([P0,P1]); F=np.concatenate([np.stack([i,i+1,i+1+n],1),np.stack([i,i+1+n,i+n],1)]); d=np.full(n,1.); h2=lambda p,v:np.stack([p[:,2],np.full(n,v)],1); m.add(mat,P,F,np.concatenate([uv0,uv1]),np.concatenate([h2(P0,H-v0),h2(P1,H-v1)]),np.concatenate([col,col]))
        P=np.concatenate([Pb,P0]); m.add(mat,P,F,np.concatenate([uv0,uv0+[0,.03]]),np.concatenate([h2(Pb,H-v0),h2(P0,H-v0)]),np.concatenate([col*[.6,1,1,1]]*2))
def ridge(m,a,b,mat='H_Tiles',r=.11):
    """row of half round ridge tiles, each with a thick front rim over the thin end of the one before; first and last closed with mortar"""
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); n=max(1,round(L/.36)); ax=(b-a)/L; sd=np.cross(ax,[0,0,1.]); sd/=np.linalg.norm(sd); up=np.cross(sd,ax); k=10; t=np.linspace(-1.95,1.95,k+1); c=np.sin(t)[:,None]*sd+np.cos(t)[:,None]*up; i_=np.arange(k); w=np.full((k+1,1),1.)
    for i in range(n):
        p,q=a+(b-a)*i/n,a+(b-a)*(i+1)/n; q=q+(q-p)*.12; l=np.linalg.norm(q-p); r2=r*.86; R=[(p+ax*.005+c*r,c),(q+c*r2,c),(p+c*(r-.005),-ax*w),(p+c*(r-.021),-ax*w)]; J=[(0,1),(0,2),(2,3)]; U=[(t*r,.005),(t*r,l),(t*r,-.002),(t*r,-.018)]
        if i==n-1: R+=[(q+c*(r2-.02),ax*w),(q+c*r2,ax*w)]; J.append((4,5)); U+=[(t*r,l+.02),(t*r,l)]
        P=np.concatenate([x[0] for x in R]); N=np.concatenate([np.broadcast_to(x[1],(k+1,3)) for x in R]); F=np.concatenate([np.concatenate([np.stack([x*(k+1)+i_,x*(k+1)+i_+1,y*(k+1)+i_+1],1),np.stack([x*(k+1)+i_,y*(k+1)+i_+1,y*(k+1)+i_],1)]) for x,y in J]); uv=np.concatenate([np.stack([u,np.full(k+1,v)],1) for u,v in U]); cl=[float(m.r.random()),.5,0,1]; m.put(mat,P,F,N,cl,uv)
        if i in(0,n-1): m.put(mat,[p+ax*.006+c[0]*r,p+ax*.006+c[-1]*r,q+c[-1]*r2,q+c[0]*r2],[(0,1,2),(0,2,3)],-up,cl)
        for e,o,rr,nn in((i==0,p+ax*.006,r-.02,-ax),(i==n-1,q-ax*.006,r2-.018,ax)):
            if e: m.put(mat,np.concatenate([[o],o+c*rr]),[(0,1+j,2+j) for j in range(k)],nn,cl)
def gable(m,x0,x1,y0,y1,z,pitch=30,over=.6,axis='x',mat='H_Tiles',wallmat='H_Wall',gend=.45,under=True):
    """two slopes, ridge along axis. z = height of the wall top"""
    if axis=='y': 
        t=MB(int(m.r.integers(1e9))); gable(t,y0,y1,-x1,-x0,z,pitch,over,'x',mat,wallmat,gend,under)
        for q,L in t.d.items():
            for P,F,uv,u1,c,N in L: R_=lambda A:np.stack([-A[:,1],A[:,0],A[:,2]],1); m.add(q,R_(P),F,uv,u1,c,R_(N))
        return
    p=math.radians(pitch); hw=(y1-y0)/2; ym=(y0+y1)/2; rise=hw*math.tan(p); X0,X1=x0-gend,x1+gend; H=(hw+over)/math.cos(p); ze=z-over*math.tan(p)+.10; L=X1-X0
    for sg in(-1,1):
        o=(X0 if sg<0 else X1,ym+sg*(hw+over),ze); eu=(1,0,0) if sg<0 else (-1,0,0); ev=(0,-sg*math.cos(p),math.sin(p))
        if mat=='H_Tiles': tiles(m,o,eu,ev,0,L,0,L,H)
        else: sheet(m,o,eu,ev,L,H,mat)
        if under: a=np.array(o)-np.array([0,0,.05]); e1=np.array(eu)*L; e2=np.array(ev)*H; m.quad('H_Wood',a+e2,a+e1+e2,a+e1,a)
        n=max(2,int(L/.9)); q=np.linspace(.05,L-.05,n)
        for u in q: a=np.array(o)+np.array(eu)*u; b=a+np.array(ev)*(over+.3)/math.cos(p); m.beam('H_Wood',a,b,.025,-.15,-.055,skip='tr')           # rafter ends under the eaves
    zr=ze+H*math.sin(p); ridge(m,(X0,ym,zr+.02),(X1,ym,zr+.02),mat if mat=='H_Tiles' else mat)
    for x,sg in((x0,-1),(x1,1)):                                                    # gable ends: wall triangle and boards
        A,B_,C=(x,y1 if sg<0 else y0,z),(x,y0 if sg<0 else y1,z),(x,ym,z+rise); P=np.array([A,B_,C]); m.add(wallmat,P,[(0,1,2)],P[:,1:],np.stack([P[:,2],z+rise-P[:,2]],1)); (None if under else m.add(wallmat,P-[sg*.003,0,0],[(0,2,1)],P[:,1:],np.stack([P[:,2],z+rise-P[:,2]],1))); Xo=X0 if sg<0 else X1
        for s2 in(-1,1): m.beam('H_Wood',(Xo,ym+s2*(hw+over),ze),(Xo,ym,zr),.015,-.17,.05,skip='r')
def hip(m,x0,x1,y0,y1,z,pitch=30,over=.6,mat='H_Tiles'):
    a,b=x1-x0,y1-y0
    if b>a:
        t=MB(int(m.r.integers(1e9))); hip(t,y0,y1,-x1,-x0,z,pitch,over,mat)
        for q,L in t.d.items():
            for P,F,uv,u1,c,N in L: R_=lambda A:np.stack([-A[:,1],A[:,0],A[:,2]],1); m.add(q,R_(P),F,uv,u1,c,R_(N))
        return
    p=math.radians(pitch); hw=b/2+over; ze=z-over*math.tan(p)+.10; X0,X1,Y0,Y1=x0-over,x1+over,y0-over,y1+over; H=hw/math.cos(p); ym=(y0+y1)/2; L=X1-X0; zr=ze+hw*math.tan(p); c,s_=math.cos(p),math.sin(p)
    tiles(m,(X0,Y0,ze),(1,0,0),(0,c,s_),0,L,hw,L-hw,H); tiles(m,(X1,Y1,ze),(-1,0,0),(0,-c,s_),0,L,hw,L-hw,H); W=Y1-Y0; tiles(m,(X1,Y0,ze),(0,1,0),(-c,0,s_),0,W,W/2,W/2,H); tiles(m,(X0,Y1,ze),(0,-1,0),(c,0,s_),0,W,W/2,W/2,H)
    if L-2*hw>.2: ridge(m,(X0+hw,ym,zr+.02),(X1-hw,ym,zr+.02))
    for q,r in(((X0,Y0),(X0+hw,ym)),((X0,Y1),(X0+hw,ym)),((X1,Y0),(X1-hw,ym)),((X1,Y1),(X1-hw,ym))): ridge(m,(*q,ze+.03),(*r,zr+.02))
    m.quad('H_Wood',(X0,Y1,ze-.02),(X1,Y1,ze-.02),(X1,Y0,ze-.02),(X0,Y0,ze-.02)); run(m,'H_Wood',[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)],-.01,.02,ze-.13,ze+.03)
def sheet(m,O,eu,ev,L,H,mat='H_Sheet',wave=.19,amp=.028):
    O,eu,ev=np.array(O,float),np.array(eu,float),np.array(ev,float); nn=np.cross(eu,ev); k=max(1,round(L/wave)); w=L/k; u=(np.arange(k)[:,None]*w+np.array([0,.34,.44,.90])*w).ravel(); h=np.tile([0,0,amp,amp],k); u=np.append(u,L); h=np.append(h,0); n=len(u); nr=max(1,round(H/2.4)); 
    for r in range(nr):
        v0,v1=H*r/nr,H*(r+1)/nr+.04*(r<nr-1); P=np.concatenate([O+np.outer(u,eu)+ev*v0+np.outer(h+.006*(r%2==0),nn),O+np.outer(u,eu)+ev*v1+np.outer(h+.006*(r%2==0),nn)]); i=np.arange(n-1); F=np.concatenate([np.stack([i,i+1,i+1+n],1),np.stack([i,i+1+n,i+n],1)]); uv=np.concatenate([np.stack([u,np.full(n,v0)],1),np.stack([u,np.full(n,v1)],1)]); c=[float(m.r.random()),0,0,1]; u1=np.stack([P[:,2],np.repeat([H-v0,H-v1],n)],1); m.add(mat,P,F,uv,u1,c); m.add(mat,P-nn*.003,F[:,::-1],uv,u1,c)
def shed_roof(m,x0,x1,y0,y1,zlo,zhi,mat='H_Sheet',over=.35):
    """one slope, low side at the front (y0)"""
    d=y1-y0+2*over; p=math.atan2(zhi-zlo,y1-y0); sheet(m,(x0-over,y0-over,zlo-over*math.tan(p)),(1,0,0),(0,math.cos(p),math.sin(p)),x1-x0+2*over,d/math.cos(p),mat)
def goods(m,M,a,b,c,d,depth=2.6,lit=None):
    """open shop: lit room with shelves, a counter with panels and things on it"""
    q=[float(m.r.random()),1,0,1]; m.boxes('H_Goods',[(a,b,depth,depth+.001,c,d)],skip='krltb',M=M,col=q); m.boxes('H_Goods',[(a,a+.001,.1,depth,c,d)],skip='fkltb',M=M,col=q); m.boxes('H_Goods',[(b-.001,b,.1,depth,c,d)],skip='fkrtb',M=M,col=q); m.boxes('H_Floor',[(a,b,.0,depth,c-.001,c)],skip='fkrlb',M=M); m.boxes('H_White',[(a,b,.0,depth,d,d+.001)],skip='fkrlt',M=M)
    at=lambda x,y,z:M[:,:3]@np.array([x,y,z])+M[:,3]; xm,yl=(a+b)/2,depth*.4+.025; m.boxes('H_White',[(xm-.6,xm+.6,yl-.02,yl+.02,d-.045,d)],M=M,flat='t'); m.cyl('H_Lamp',at(xm-.55,yl,d-.068),at(xm+.55,yl,d-.068),.0165,12); m.boxes('H_White',[(xm+s*.565-.015,xm+s*.565+.015,yl-.018,yl+.018,d-.09,d-.045) for s in(-1,1)],M=M,flat='t')
    w=b-a; x0,x1=a+w*.08,b-w*.42; W='H_Wood'; m.boxes(W,[(x0+.02,x1-.02,.30,.75,c,c+.92)],M=M,col=[.2,0,0,1],flat='tb'); m.boxes(W,[(x0,x1,.25,.75,c+.915,c+.95)],M=M,col=[.45,0,0,1]); m.boxes(W,[(x0+.02,x1-.02,.275,.30,z0,z1) for z0,z1 in((c,c+.10),(c+.84,c+.915))],M=M,col=[.3,0,0,1],skip='k',flat='rl'); k=max(2,round((x1-x0)/.55))+1; m.boxes(W,[(x-.035,x+.035,.275,.30,c+.10,c+.84) for x in np.linspace(x0+.055,x1-.055,k)],M=M,col=[.3,0,0,1],skip='k',flat='tb')
    g=np.random.default_rng(int(q[0]*1e9)); x=a+w*.10; xe=b-w*.44; cl=[q[0],1,1,1]; z=c+.95                                   # packets and jars on the counter (own dice, the houses keep theirs)
    while x<xe-.09:
        u=float(g.uniform(.09,.20)); u=min(u,xe-x); hh=float(g.uniform(.11,.25)); y=float(g.uniform(.33,.42)); dd=float(g.uniform(.12,.27)); cc=[(q[0]+float(g.random())*.6)%1,1,1,1]
        if g.random()<.35: r=min(u,.15)/2; t=MB(1); t.lathe('H_Goods',(x+u/2,y+r,z),[(0,0),(r*.92,0),(r,.008),(r,hh*.72),(r*.93,hh*.79),(r*.72,hh*.82),(r*.72,hh*.84),(r*.80,hh*.845),(r*.80,hh*.98),(r*.76,hh),(0,hh)],14,cc); m.turned(t,M=M)
        else: m.boxes('H_Goods',[(x,x+u-.006,y,min(y+dd,.70),z,z+hh)],M=M,col=cc,flat='b',r=.003)
        x+=u+float(g.uniform(.0,.05))
def shutter(m,M,a,b,c,d):
    """rolling shutter: bent slats that hang in one another, side rails, bottom rail with handles and a lock"""
    n=int((d-c)/.075); z=np.linspace(c,d,n+1); x0,x1=a+.03,b-.03; pr=[(0.,.1345,.18,(-.94,-.34)),(.10,.121,.42,(-.90,-.42)),(.30,.1125,.5,(-.97,-.22)),(.55,.1105,.5,(-1.,.0)),(.80,.1155,.5,(-.96,.28)),(.94,.124,.42,(-.88,.47)),(1.,.1345,.18,(-.94,.34))]; P=[];N=[];U=[];C=[];F=[]; K=len(pr); T=M[:,:3]
    for i in range(n):
        o=i*2*K
        for x in(x0,x1):
            for f,y,v,(ny,nz) in pr: zz=z[i]+(z[i+1]-z[i])*f; P.append((x,y,zz)); N.append((0,ny,nz)); U.append((x,zz)); C.append((v,0,0,1))
        for k in range(K-1): F+=[(o+k,o+K+k,o+K+k+1),(o+k,o+K+k+1,o+k+1)]
    P=np.array(P); dt=d-P[:,2]; P2=P@T.T+M[:,3]; m.put('H_Shutter',P2,F,np.array(N)@T.T,np.array(C),U,np.stack([P2[:,2],dt],1))
    m.boxes('H_Rail',[(a,a+.012,.08,.15,c,d),(b-.012,b,.08,.15,c,d)],M=M,flat='tb'); m.boxes('H_Rail',[(a+.012,a+.05,yy,yy+.006,c,d) for yy in(.08,.144)]+[(b-.05,b-.012,yy,yy+.006,c,d) for yy in(.08,.144)],M=M,flat='tb',r=.0013); m.boxes('H_Rail',[(a+.02,b-.02,.10,.15,c,c+.05),(a+.02,b-.02,.092,.10,c,c+.012)],M=M,flat='rl')
    at=lambda x,y,zz:T@np.array([x,y,zz])+M[:,3]; w=b-a
    for x in(a+w*.22,b-w*.22): m.tube('H_Rail',[at(x-.06,.10,c+.032),at(x-.06,.068,c+.036),at(x+.06,.068,c+.036),at(x+.06,.10,c+.032)],.006,8,bend=.015)
    xm=(a+b)/2; m.boxes('H_Rail',[(xm-.05,xm+.05,.094,.10,c+.004,c+.046),(xm-.022,xm+.022,.066,.082,c+.0,c+.034)],M=M,r=.003); m.tube('H_Rail',[at(xm-.013,.074,c+.03),at(xm-.013,.074,c+.058),at(xm+.013,.074,c+.058),at(xm+.013,.074,c+.03)],.0038,6,bend=.012,cap=False)
def pipe(m,x,y,z0,z1):
    m.cyl('H_White',(x,y,z0),(x,y,z1),.045,16,False); k=max(1,round((z1-z0)/2.9))                              # rain pipe with couplings and clamps
    for i in range(k): z=z0+(z1-z0)*(i+.62)/k; m.cyl('H_White',(x,y,z),(x,y,z+.10),.0465,16,rim=.0014); m.cyl('H_White',(x,y,z-.55),(x,y,z-.53),.0465,16,rim=.0014)
def parapet(m,out,z,h,band=True):
    run(m,'H_Wall',out,0,.12,z,z+h,skip='tb',top=z+h); run(m,'H_Trim',out,-.05,.17,z+h,z+h+.07)
    if band: run(m,'H_Trim',out,-.04,.02,z-.16,z+.02,skip='k')
def rects(out):
    """rectangle pieces of a rectangle or L outline"""
    xs=sorted({p[0] for p in out}); ys=sorted({p[1] for p in out}); R=[]
    def ins(x,y):
        c=False; n=len(out)
        for i in range(n):
            (x1,y1),(x2,y2)=out[i],out[(i+1)%n]
            if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
        return c
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(ys,ys[1:]):
            if ins((a+b)/2,(c+d)/2): R.append((a,b,c,d))
    return R

