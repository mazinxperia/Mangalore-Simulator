"""Trees grown by script, every leaf is a shape (no see-through pictures): coconut, areca, mango, jackfruit, rain tree, neem, teak. -> glb/trees.glb, tree_sizes.json"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from kit import MB; from scipy.spatial import cKDTree
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def tube(m,mat,P,R,n,u=1.,col=None):
    """smooth tube through points P with radii R"""
    P=np.asarray(P,float); R=np.asarray(R,float); T=nz(np.gradient(P,axis=0)); a=np.array([1.,0,0]) if abs(T[0][0])<.8 else np.array([0,1.,0]); U=[]; 
    for t in T: a=nz(a-t*(a@t)); U.append(a)
    U=np.array(U); V=np.cross(T,U); th=np.linspace(0,2*np.pi,n+1); c=(np.cos(th)[None,:,None]*U[:,None]+np.sin(th)[None,:,None]*V[:,None]); X=(P[:,None]+c*R[:,None,None]).reshape(-1,3); d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); k=len(P); i=(np.arange(n)+np.arange(k-1)[:,None]*(n+1)).ravel(); F=np.concatenate([np.stack([i,i+1,i+n+2],1),np.stack([i,i+n+2,i+n+1],1)]); uv=np.stack([np.tile(th/6.283,k)*u,np.repeat(d,n+1)],1); m.add(mat,X,F,uv,np.stack([X[:,2],np.repeat(R,n+1)],1),col,c.reshape(-1,3))
def leaves(m,mat,base,tip,side,width,rnd,cen,fold=.25,belly=.45,soft=.55):
    """leaf = two triangles folded on the middle rib. arrays (n,3)"""
    ax=tip-base; L=np.linalg.norm(ax,axis=1); s=nz(side-ax*((side*ax).sum(1)/np.maximum(L**2,1e-9))[:,None]); up=nz(np.cross(ax,s)); mid=base+ax*belly; l=mid+s*(width/2)[:,None]+up*(width*fold)[:,None]; r=mid-s*(width/2)[:,None]+up*(width*fold)[:,None]; n=len(base); P=np.stack([base,l,tip,r],1).reshape(-1,3); F=(np.arange(n)[:,None]*4+np.array([0,2,1,0,3,2])).reshape(-1,3); flat=np.where(up[:,2:]<0,-up,up); out=nz(base+ax*.5-cen); N0=nz(flat*(1-soft)+out*soft); Nl=nz(N0+s*.35); Nr=nz(N0-s*.35); N=np.stack([N0,Nl,N0,Nr],1).reshape(-1,3); hgt=np.repeat(np.clip(L/.3,0,1),4); uv=np.tile([(.5,0.),(0.,.45),(.5,1.),(1.,.45)],(n,1)); C=np.stack([np.repeat(rnd,4),np.tile([0,.6,1,.6],n),np.zeros(4*n),np.ones(4*n)],1); m.add(mat,P,F,uv,np.stack([P[:,2],hgt],1),C,N)
def frond(m,o,az,el,L,bend,r,npair,lmax,wd,mat='Leaf_Palm',dead=False,droop=.45,twist=0.):
    n=11; t=np.linspace(0,1,n); an=el-bend*t**1.35; ds=L/(n-1); d=np.stack([np.cos(an),0*an,np.sin(an)],1); P2=np.concatenate([[[0,0,0]],np.cumsum((d[1:]+d[:-1])/2*ds,0)]); ca,sa=math.cos(az),math.sin(az); R_=np.array([[ca,-sa,0],[sa,ca,0],[0,0,1.]]); P=P2@R_.T+o; tube(m,'Leaf_Stem' if not dead else 'Leaf_Dead',P,np.interp(t,[0,.12,1],[r*1.7,r,r*.18]),4,.1); T=nz(np.gradient(P,axis=0)); lat=np.array([-sa,ca,0]); u=np.concatenate([np.linspace(.13,.985,npair)]*2); sg=np.repeat([1.,-1.],npair); rj=m.r.normal(0,1,(2*npair,3)); B=np.stack([np.interp(u,t,P[:,k]) for k in range(3)],1); D=nz(np.stack([np.interp(u,t,T[:,k]) for k in range(3)],1)); ln=lmax*(.30+.70*np.sin(np.pi*np.clip(.12+u*.86,0,1))**.7)*(1+rj[:,0]*.05); sw=.45+.75*u; dr=nz(lat[None]*sg[:,None]*np.cos(sw)[:,None]+D*np.sin(sw)[:,None]+np.array([0,0,.10])); dr=nz(dr+rj*.045); g=np.array([0,0,-1.]); tp=B+dr*ln[:,None]*(1-droop*.35)+g*(ln*droop*(.55+.5*abs(rj[:,1])*.5))[:,None]; md=B+dr*(ln*.52)[:,None]+g*(ln*droop*.12)[:,None]; w=wd*(1+rj[:,2]*.1)*np.clip(1.15-u*.35,.5,1.1); s=nz(np.cross(dr,g+lat*.001)); s=nz(np.cross(dr,np.cross(s,dr)*.9+s*.45)); k=len(B); a0,a1=B-s*(w*.32)[:,None],B+s*(w*.32)[:,None]; b0,b1=md-s*(w*.5)[:,None],md+s*(w*.5)[:,None]; Pp=np.stack([a0,a1,b1,b0,tp],1).reshape(-1,3); F=(np.arange(k)[:,None]*5+np.array([0,1,2,0,2,3,3,2,4])).reshape(-1,3); up=nz(np.cross(s,dr)); up=np.where(up[:,2:]<0,-up,up); N=np.repeat(nz(up+np.array([0,0,.35])),5,0); rn=np.repeat(m.r.random(k)*.5+m.r.random()*.5,5); C=np.stack([rn,np.tile([0,0,.5,.5,1.],k),np.repeat(u,5),np.ones(5*k)],1); m.add('Leaf_Dead' if dead else mat,Pp,F,np.tile([(0,0),(1,0),(1,.5),(0,.5),(.5,1.)],(k,1)),np.stack([Pp[:,2],np.repeat(np.ones(k),5)],1),C,N)
def coconut(H,seed):
    m=MB(seed); r=m.r; t=np.linspace(0,1,15); le=r.uniform(.05,.16)*H; a=r.uniform(0,6.28); off=le*(t**1.7-.25*np.sin(np.pi*t)); P=np.stack([np.cos(a)*off,np.sin(a)*off,-.35+t*(H+.35)],1); tube(m,'Bark_Palm',P,np.interp(t,[0,.04,.12,.6,1],[.30,.24,.165,.135,.115]),12,3.); o=P[-1]; n=int(r.integers(30,36)); 
    for i in range(n): q=(i+.5)/n; frond(m,o+np.array([0,0,.05+.25*(1-q)]),i*2.39996+r.normal(0,.12),math.radians(np.interp(q,[0,.25,.6,1],[80,52,16,-34])+r.normal(0,5)),r.uniform(4.3,5.3)*np.interp(q,[0,.2,1],[.72,1,.94]),math.radians(np.interp(q,[0,.3,1],[38,72,58])+r.normal(0,7)),.034,56,r.uniform(.88,1.02),.046,droop=np.interp(q,[0,.4,1],[.25,.62,.95]))
    for i in range(int(r.integers(2,5))): frond(m,o-np.array([0,0,.25]),r.uniform(0,6.28),math.radians(-62),r.uniform(3.2,4.2),math.radians(24),.03,30,.75,.034,dead=True,droop=1.1)
    for b in range(int(r.integers(2,5))):
        a=r.uniform(0,6.28); c=o+np.array([math.cos(a)*.38,math.sin(a)*.38,-.35]); tube(m,'Leaf_Stem',[o,c+[0,0,.25],c],[.03,.02,.015],4); g=r.random()<.65
        for _ in range(int(r.integers(5,10))): s=r.uniform(.10,.135); q=c+r.normal(0,.13,3)*[1,1,1.1]; m.dome('Coconut',q,s,s*1.2,10,4); m.dome('Coconut',q,s,-s*1.0,10,3)
    return m,H+2.4,9.6
def areca(H,seed):
    m=MB(seed); r=m.r; t=np.linspace(0,1,8); a=r.uniform(0,6.28); off=.03*H*t**2; P=np.stack([np.cos(a)*off,np.sin(a)*off,-.3+t*(H+.3)],1); tube(m,'Bark_Palm',P,np.interp(t,[0,1],[.085,.06]),9,2.); o=P[-1]; tube(m,'Leaf_Stem',[o,o+[0,0,.45],o+[0,0,.9]],[.085,.075,.04],9); o=o+[0,0,.85]
    for i in range(9): q=(i+.5)/9; frond(m,o,i*2.39996,math.radians(np.interp(q,[0,1],[78,2])),r.uniform(1.8,2.3),math.radians(np.interp(q,[0,1],[45,75])),.018,24,.62,.055,droop=.35)
    return m,H+2.6,4.2
FINE=1.38
def broad(seed,H,W,cb,kind,npts,leaf,ln,lw,nl,mat,step=.42,flat=.5,bark='Bark_Tree',trunk=None,kill=1.05,soft=.62,hang=.15):
    """branches grow towards points in the crown room; twigs carry leaves"""
    leaf=int(leaf*FINE); ln*=.86; lw*=.84; m=MB(seed); r=m.r; hh=(H-cb)/2; c=np.array([0,0,cb+hh]); q=r.normal(0,1,(npts*3,3)); q=nz(q)*(r.random((npts*3,1))**(1/2.6)); 
    if kind=='umbrella': q[:,2]=np.where(q[:,2]<-.25,-.25+r.random(len(q))*.35,q[:,2]*(1-.35*np.hypot(q[:,0],q[:,1])))
    if kind=='oval': q[:,:2]*=(1-.22*np.clip(q[:,2:],0,1))
    A=q[:npts]*[W/2,W/2,hh]*(1+.16*np.sin(np.arctan2(q[:npts,1],q[:npts,0])*3+seed)[:,None]*[1,1,.4])+c; nodes=[np.array([0,0,z]) for z in np.arange(-.4,cb*.92,step)]; par=[-1]+list(range(len(nodes)-1)); lean=r.normal(0,.05,2); nodes=[p+np.array([lean[0]*p[2],lean[1]*p[2],0]) for p in nodes]; X=np.array(nodes); par=np.array(par); di=max(W*.42,3.2)
    for it in range(90):
        T=cKDTree(X); d,j=T.query(A,distance_upper_bound=di if it<12 else 2.6); k=np.isfinite(d); 
        if not k.any(): break
        G=np.zeros_like(X); np.add.at(G,j[k],nz(A[k]-X[j[k]])); w=np.flatnonzero(np.abs(G).sum(1)>1e-9); D=nz(nz(G[w])+r.normal(0,.13,(len(w),3))+np.array([0,0,.06])); Y=X[w]+D*step; dd,_=T.query(Y); ok=dd>step*.45; 
        if not ok.any(): break
        X=np.concatenate([X,Y[ok]]); par=np.concatenate([par,w[ok]]); d2,_=cKDTree(X).query(A); A=A[d2>kill]
        if len(A)<8 or len(X)>5200: break
    n=len(X); R=np.zeros(n); ch=np.bincount(par[1:],minlength=n); e=2.25; rr=np.where(ch==0,.0075**e,0.)
    for i in range(n-1,0,-1): rr[par[i]]+=rr[i]
    R=rr**(1/e); sc=(trunk or W*.022)/max(R[0],1e-6); R=np.maximum(R*np.where(R>.05,sc,1+(sc-1)*np.clip(R/.05,0,1)),.006); R[0]*=1.45
    # chains of branches as tubes
    kids=[[] for _ in range(n)]
    for i in range(1,n): kids[par[i]].append(i)
    st=[(0,None)]
    while st:
        a,p=st.pop(); ch_=[p,a] if p is not None else [a]
        while kids[a]: 
            K=sorted(kids[a],key=lambda q_:-R[q_]); st+=[(b,a) for b in K[1:]]; a=K[0]; ch_.append(a)
        if len(ch_)>1 and R[ch_[-1 if len(ch_)<3 else 1]]>.0085: rad=R[ch_].copy(); rad[0]=min(rad[0],rad[1]*1.25) if p is not None else rad[0]; tube(m,bark,X[ch_],rad,12 if rad[0]>.12 else 7 if rad[0]>.045 else 4,max(1,rad[0]*6))
    tw=np.flatnonzero(R<.0135); tw=tw[tw>5]; di_=nz(X[tw]-X[par[tw]]); B=[];TT=[];SS=[];WW=[]; reps=max(1,round(leaf/max(len(tw)*nl,1)))
    for _ in range(reps):
        ax=nz(di_+r.normal(0,.62,di_.shape)+[0,0,.12]); L=step*r.uniform(.9,1.7,len(tw)); b=X[tw]-di_*step*r.random((len(tw),1))
        for q_ in range(nl):
            f=(q_+.6)/nl; ph=q_*2.4+r.uniform(0,6.28,len(tw)); u=nz(np.cross(ax,[0.03,.02,1.])); v=np.cross(ax,u); sd=u*np.cos(ph)[:,None]+v*np.sin(ph)[:,None]; bb=b+ax*(L*f)[:,None]; dr=nz(sd*.85+ax*.65+r.normal(0,.22,ax.shape)+[0,0,-hang]); l=ln*r.uniform(.7,1.2,len(tw)); B.append(bb); TT.append(bb+dr*l[:,None]); SS.append(np.cross(dr,nz(r.normal(0,1,ax.shape)*.5+[0,0,1.]))); WW.append(lw*l/ln)
    B,TT,SS,WW=[np.concatenate(v) for v in(B,TT,SS,WW)]; leaves(m,mat,B,TT,SS,WW,np.clip(r.random(len(B))*.75+.25*r.random(len(B)),0,1),c-[0,0,hh*.5],soft=soft); return m,H,W
T=dict(coco=[coconut(h,s) for h,s in((9.,1),(12.,2),(15.,3),(18.,4))],areca=[areca(h,s) for h,s in((7.,5),(10.,6))],mango=[broad(11,9.5,9.5,2.1,'dome',2600,42000,.21,.062,9,'Leaf_Mango'),broad(12,12.5,12.,2.8,'dome',3400,56000,.22,.066,9,'Leaf_Mango')],jack=[broad(13,12.,7.6,2.6,'oval',2600,40000,.17,.085,8,'Leaf_Jack'),broad(14,15.,9.,3.2,'oval',3200,50000,.18,.09,8,'Leaf_Jack')],rain=[broad(15,13.,18.,4.6,'umbrella',4300,76000,.15,.075,12,'Leaf_Neem',step=.55,trunk=.42,soft=.5)],neem=[broad(16,10.,8.,2.7,'dome',2600,46000,.15,.042,12,'Leaf_Neem',hang=.3),broad(17,7.,5.6,1.9,'dome',1700,26000,.14,.045,11,'Leaf_Neem',hang=.25,step=.34,kill=.8)],teak=[broad(18,15.,6.2,5.,'oval',1900,15000,.34,.20,5,'Leaf_Teak',hang=.35),broad(19,11.,5.2,3.6,'oval',1500,11000,.32,.19,5,'Leaf_Teak',hang=.35)])
G=GLB(); I={}
for k,L in T.items():
    for i,(m,h,w) in enumerate(L): G.add(f'SM_T_{k}_{i}',m.merged()); I[f'{k}_{i}']=dict(h=round(h,2),w=round(w,2),tris=m.tris())
b=G.save(OUT+'glb/trees.glb'); json.dump(I,open(OUT+'tree_sizes.json','w')); say(I); say('MB',round(b/1e6))
