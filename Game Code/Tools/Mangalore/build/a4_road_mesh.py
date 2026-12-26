"""Road surface of the whole box as clean meshes, 400 m tiles: real junctions, kerbs, footpaths, medians, bridge walls, holes for potholes.
 -> glb/roads_XX.glb, road_things.npz (samples beside the road, potholes)"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from roadfield import Roads,undul; from scipy.spatial import cKDTree; import os,zlib
os.makedirs(OUT+'glb',exist_ok=True); LAY=next((a[6:] for a in sys.argv[2:] if a.startswith('layer=')),''); ONLY=[a for a in sys.argv[2:] if '=' not in a]      # layer=ground: the roads below the flyovers; layer=fly: the flyovers alone, with parapets, ramp walls, deck (one height per place cannot hold both)
rg=np.random.default_rng(11); RD=Roads(); C=RD.c; seg=RD.seg; n=len(RD.x); cl=RD.CL; say('samples',n)
h01=lambda s:(zlib.crc32(s.encode())%10007)/10007.
# ---------------------------------------------------------------- what every road is made of
nseg=len(RD.C); sx=np.bincount(seg,RD.x,nseg)/np.maximum(np.bincount(seg,minlength=nseg),1); sy=np.bincount(seg,RD.y,nseg)/np.maximum(np.bincount(seg,minlength=nseg),1); nn=(undul(sx,sy,230.)*.9+undul(sx+900,sy,90.)*.45); nn=1/(1+np.exp(-1.7*nn/1.0)); own=np.array([h01(str(a)) if a else -1. for a in RD.nm]); r1=rg.random(nseg)
SURF=np.zeros(nseg,int)                                                          # 0 tar, 1 concrete, 2 pavers, 3 mud
for i in range(nseg):
    c=cl[RD.C[i]]; q=own[i] if own[i]>=0 else nn[i]
    if c=='trunk': SURF[i]=0
    elif c in('primary','secondary'): SURF[i]=1 if q<.70 else 0
    elif c=='tertiary': SURF[i]=1 if q<.55 else 0
    elif c in('residential','unclassified','living_street'): SURF[i]=1 if q<.47 else 0 if q<.90 else 2
    elif c in('service','unknown'): SURF[i]=1 if q<.40 else 0 if q<.66 else 2 if q<.76 else 3
    elif c in('track','path'): SURF[i]=3
    else: SURF[i]=2 if q<.5 else 1
    if RD.su[i] in('gravel','unpaved','dirt'): SURF[i]=3
    if RD.su[i]=='paving_stones': SURF[i]=2
    if c=='steps': SURF[i]=1
WEAR=np.clip(np.where(np.isin(RD.C,[0]),.18,np.where(np.isin(RD.C,[1,2]),.4,.62))+(r1-.5)*.5,0,1)
# ---------------------------------------------------------------- footpaths, bridge walls
base=np.zeros(nseg); q=np.where(own>=0,own,r1); base[np.isin(RD.C,[1,2])]=1.8; m=RD.C==3; base[m]=np.where(q[m]<.6,1.4,0); m=RD.C==0; base[m]=np.where(q[m]<.45,1.5,0)
fL=np.minimum(RD.gL-RD.hw-.35,base[seg]); fR=np.minimum(RD.gR-RD.hw-.35,base[seg])
two=RD.ow[seg]&np.isin(C,[0,1,2,3])                                               # one-way halves: is the other half right beside?
ii,ok,t,l,de=RD.near(RD.x-RD.nx*(RD.hw+2.6),RD.y-RD.ny*(RD.hw+2.6),12,14.); opp=(ok&((RD.tx[ii]*RD.tx[:,None]+RD.ty[ii]*RD.ty[:,None])<-.8)&(de<2.9)&(t<0)).any(1)&two; fR=np.where(opp,0,fR)
def keep(v,k):
    o=v.copy()
    for d in range(1,k+1):
        o[d:]=np.where(seg[d:]==seg[:-d],np.minimum(o[d:],v[:-d]),o[d:]); o[:-d]=np.where(seg[d:]==seg[:-d],np.minimum(o[:-d],v[d:]),o[:-d])
    return o
fL=keep(fL,3); fR=keep(fR,3); fL=np.where(fL<.85,0,fL); fR=np.where(fR<.85,0,fR); KIND=np.where(RD.br,2,1); fL=np.where(RD.br,.25,fL); fR=np.where(RD.br&~opp,.25,fR); say('footpath km %.0f, opposite halves km %.0f, bridges km %.1f'%(((fL>0)|(fR>0)).sum()/1000,opp.sum()/1000,RD.br.sum()/1000))
# ---------------------------------------------------------------- potholes
NV=12; va=np.random.default_rng(4); BLOB=[[(k,float(va.normal(0,.20/k**.6)),float(va.uniform(0,6.283))) for k in(1,2,3,4,5,7,9)] for _ in range(NV)]; json.dump(BLOB,open(OUT+'potholes_shape.json','w'))
def blob(v,th): o=np.ones_like(th); L=np.array(BLOB); a=L[v]; return np.clip(1+(a[...,1]*np.cos(a[...,0]*th[...,None]+a[...,2])).sum(-1),.45,1.7)
sf=SURF[seg]; rate=np.where(sf==0,np.select([C==0,np.isin(C,[1,2]),C==3],[.0004,.004,.012],.020),np.where(sf==1,np.select([C==0,np.isin(C,[1,2]),C==3],[0,.0012,.003],.0045),0.))*(np.hypot(RD.x,RD.y)<5000)*(~RD.br)*(.35+1.3*WEAR[seg]); c0=np.flatnonzero(rg.random(n)<rate*.42); PH=[]
for c in c0:
    for _ in range(rg.integers(1,5)):
        j=int(np.clip(c+rg.normal(0,4.5),0,n-1))
        if seg[j]!=seg[c]: continue
        R_=float(np.clip(rg.lognormal(-1.05,.38),.20,.85)); room=RD.hw[j]-R_*1.35-.12
        if room<.1: continue
        tt=float(np.clip(rg.normal(0,.55)*RD.hw[j]+rg.choice([-1,1])*.35*RD.hw[j],-room,room)); PH.append((RD.x[j]+RD.nx[j]*tt,RD.y[j]+RD.ny[j]*tt,R_,rg.uniform(0,6.283),rg.integers(NV),j))
PH=np.array(PH); T_=cKDTree(PH[:,:2]); bad=set()
for a,b in T_.query_pairs(2.6): 
    if math.dist(PH[a,:2],PH[b,:2])<1.35*(PH[a,2]+PH[b,2])+.12: bad.add(b if a not in bad else a)
PH=PH[[i for i in range(len(PH)) if i not in bad]]; ii,ok,t,l,de=RD.near(PH[:,0],PH[:,1],16); PH=PH[(de.min(1)<-PH[:,2]*1.3-.05)]; ii,ok,t,l,de=RD.near(PH[:,0],PH[:,1],16); pz=RD.height(ii,t,l,de,ok,.018,PH[:,0],PH[:,1]); e_=.35
def zat(x,y): a=RD.near(x,y,16); return RD.height(a[0],a[2],a[3],a[4],a[1],.018,x,y)
gx=(zat(PH[:,0]+e_,PH[:,1])-zat(PH[:,0]-e_,PH[:,1]))/(2*e_); gy=(zat(PH[:,0],PH[:,1]+e_)-zat(PH[:,0],PH[:,1]-e_))/(2*e_); PT=cKDTree(PH[:,:2]); say('potholes',len(PH))
np.savez_compressed(OUT+'potholes.npz',p=PH,z=pz,gx=gx,gy=gy)
np.savez_compressed(OUT+'road_samples.npz',x=RD.x,y=RD.y,z=RD.z,nx=RD.nx,ny=RD.ny,hw=RD.hw,fL=fL,fR=fR,c=C,seg=seg,s=RD.s,br=RD.br,surf=sf,gL=RD.gL,gR=RD.gR,opp=opp,slope=RD.slope,ow=RD.ow[seg],wear=WEAR[seg],SURF=SURF,CL=np.array(cl))
# ---------------------------------------------------------------- both halves of one road have one surface; which road goes through where two meet
_pi=np.where((ok_:=(RD.near(RD.x-RD.nx*(RD.hw+2.6),RD.y-RD.ny*(RD.hw+2.6),12,14.)))[1],ok_[0],0); _m=ok_[1]&((RD.tx[_pi]*RD.tx[:,None]+RD.ty[_pi]*RD.ty[:,None])<-.8)&(ok_[4]<2.9)&(ok_[2]<0)&two[:,None]&(C[_pi]==C[:,None]); _h=np.flatnonzero(_m.any(1)); _p=_pi[_h,_m[_h].argmax(1)]; _q,_n=np.unique(np.stack([np.minimum(seg[_h],seg[_p]),np.maximum(seg[_h],seg[_p])],1),axis=0,return_counts=True); _par=np.arange(nseg)
def _root(i):
    while _par[i]!=i: _par[i]=_par[_par[i]]; i=_par[i]
    return i
for (u_,v_),k_ in zip(_q,_n):
    if k_>=5 and u_!=v_: _par[_root(u_)]=_root(v_)
_rt=np.array([_root(i) for i in range(nseg)]); _len=np.bincount(seg,minlength=nseg)*1.; _w=np.zeros((nseg,4)); np.add.at(_w,(_rt,SURF),_len); _big=np.bincount(_rt,minlength=nseg)[_rt]>1; _new=np.where(_big,_w[_rt].argmax(1),SURF); say('halves with one surface now',int((_new!=SURF).sum()),'roads'); SURF=_new
RANK={'trunk':0,'primary':1,'secondary':1,'tertiary':2,'residential':3,'unclassified':3,'living_street':3}; GRP=np.array([RANK.get(cl[RD.C[i]],4)*4+SURF[i] for i in range(nseg)])      # group = importance and surface
# ---------------------------------------------------------------- cutting triangles along a line
def cut(V,j,c):
    s=V[:,:,j]>c; k=s.sum(1); lo=[V[k==0]]; hi=[V[k==3]]
    for lone_hi in(True,False):
        m=np.flatnonzero(k==(1 if lone_hi else 2))
        if not len(m): continue
        W=V[m]; q=(s[m] if lone_hi else ~s[m]).argmax(1); r=np.arange(len(m)); A,B,D=W[r,q],W[r,(q+1)%3],W[r,(q+2)%3]
        def mix(P,Q): t=((c-P[:,j])/(Q[:,j]-P[:,j]))[:,None]; o=P+(Q-P)*t; o[:,j]=c; return o
        P,Q=mix(A,B),mix(A,D); one=np.stack([A,P,Q],1); two_=np.concatenate([np.stack([P,B,D],1),np.stack([P,D,Q],1)]); (hi if lone_hi else lo).append(one); (lo if lone_hi else hi).append(two_)
    f=lambda L:(lambda a:a[np.abs((a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]))>2e-6])(np.concatenate(L)) if L else np.zeros((0,3,V.shape[2])); return f(lo),f(hi)
def finer(V,k):
    o=[]; P=lambda a,b:V[:,0]*(1-(a+b)/k)+V[:,1]*(a/k)+V[:,2]*(b/k)
    for a in range(k):
        for b in range(k-a):
            o.append(np.stack([P(a,b),P(a+1,b),P(a,b+1)],1))
            if a+b<k-1: o.append(np.stack([P(a+1,b),P(a+1,b+1),P(a,b+1)],1))
    return np.concatenate(o)
def weld(X,UV,Cc,nrm=None):
    """soup (m,3,3) -> indexed with smooth normals"""
    P=X.reshape(-1,3); key=np.round(P*2000).astype(np.int64); u,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); a=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); Nn=np.zeros((len(u),3)); 
    for k in range(3): 
        for d in range(3): Nn[:,d]+=np.bincount(inv.reshape(-1,3)[:,k],a[:,d],len(u))
    Nn/=np.maximum(np.linalg.norm(Nn,axis=1),1e-12)[:,None]; N3=Nn[inv] if nrm is None else np.repeat(nrm,3,0)
    full=np.concatenate([key,np.round(np.concatenate([w.reshape(-1,2) for w in UV],1)*500).astype(np.int64),np.round(Cc.reshape(-1,4)*255).astype(np.int64)]+([np.round(N3*50).astype(np.int64)] if nrm is not None else []),1); _,f,iv=np.unique(full,axis=0,return_index=True,return_inverse=True); return dict(P=P[f],F=iv.ravel().reshape(-1,3),N=N3[f],UV=[w.reshape(-1,2)[f] for w in UV],C=Cc.reshape(-1,4)[f])
CMK=np.load(OUT+'compound.npy'); g_=1.6; TL=400.; M=int(TL/g_); mats=('Road_Tar','Road_Concrete','Road_Pavers','Road_Mud'); tot=0; PAINT={}
for i in range(nseg): c=cl[RD.C[i]]; PAINT[i]=2 if (RD.ow[i] and c in('trunk','primary','secondary')) else 1 if c in('trunk','primary','secondary') else 3 if c=='tertiary' else 0
PAINT=np.array([PAINT[i] for i in range(nseg)]); tone=rg.random(nseg)
def frame(ct,j,V):
    """side offset from the middle line and distance along it for the 3 corners of every triangle. Every corner is measured against the real bent line of the road of sample j (not against one straight direction per triangle: then neighbours disagree in bends and the painted lines jump)"""
    m=len(j); v=V[:,:,:2].reshape(-1,2); J=np.repeat(np.asarray(j),3); O=np.arange(-7,8); best=J.copy(); bd=np.full(len(J),np.inf); C=len(RD.x)-1
    for o in O:
        q=np.clip(J+o,0,C); d=(v[:,0]-RD.x[q])**2+(v[:,1]-RD.y[q])**2; d[seg[q]!=seg[J]]=np.inf; w=d<bd; bd[w]=d[w]; best[w]=q[w]
    A=np.clip(best-1,0,C); B=np.clip(best+1,0,C); hA=(A!=best)&(seg[A]==seg[best]); hB=(B!=best)&(seg[B]==seg[best]); px,py=v[:,0]-RD.x[best],v[:,1]-RD.y[best]
    def part(q,has,sg_):      # the straight piece between this sample and its neighbour; outside a free end the line goes on straight
        dx=np.where(has,(RD.x[q]-RD.x[best])*sg_,RD.tx[best]); dy=np.where(has,(RD.y[q]-RD.y[best])*sg_,RD.ty[best]); L=np.maximum(np.hypot(dx,dy),1e-6); bad=has&(L<.02); dx=np.where(bad,RD.tx[best],dx/L); dy=np.where(bad,RD.ty[best],dy/L); a=px*dx+py*dy; other=hB if sg_<0 else hA; a_=np.where(sg_>0,np.where(other,np.maximum(a,0),a),np.where(other,np.minimum(a,0),a)); rx,ry=px-a_*dx,py-a_*dy; return np.hypot(rx,ry),a_,-px*dy+py*dx,dx,dy
    d1,a1,c1,x1,y1=part(A,hA,-1.); d2,a2,c2,x2,y2=part(B,hB,1.); first=d1<d2; corner=(np.abs(a1)<1e-9)&(np.abs(a2)<1e-9); side=np.where(corner,np.sign(-px*(y1+y2)+py*(x1+x2)),np.sign(np.where(first,c1,c2))); t=np.where(first,d1,d2)*side; s=RD.s[best]+np.where(first,a1,a2)
    t=t.reshape(m,3); s=s.reshape(m,3)-(np.floor(RD.s[np.asarray(j)]/90.)*90.)[:,None]; return t,s
FLY=[7283,2712,2715,11302,4829,4831]; _Z=np.load(OUT+'ground.npy'); HH=RD.z-_Z[((E-RD.y)/ST).round().astype(int).clip(0,N-1),((RD.x+E)/ST).round().astype(int).clip(0,N-1)]; LIFT=np.zeros(n,bool); DECK=np.zeros(n,bool)      # DECK: free bridge, before and after it the ramp stands on walls
for _s in FLY:
    _a=np.flatnonzero(seg==_s); _u=_a[HH[_a]>.6]
    if len(_u): LIFT[_u.min():_u.max()+1]=True
    _u=_a[HH[_a]>4.2]
    if len(_u): DECK[_u.min():_u.max()+1]=True
_kp=np.ones(n,bool)
if ONLY and os.path.exists(OUT+'drop_segs.json'): _kp&=~np.isin(seg,json.load(open(OUT+'drop_segs.json')))
if LAY=='ground': _kp&=~LIFT
if LAY=='fly':
    _w=LIFT.copy()
    for _d in range(1,4): _w[_d:]|=LIFT[:-_d]&(seg[_d:]==seg[:-_d]); _w[:-_d]|=LIFT[_d:]&(seg[_d:]==seg[:-_d])
    _kp&=_w; RD.br=RD.br|LIFT; RD.z=RD.z+.015; KIND=np.where(_w,2,KIND); fL=np.where(_w,.25,fL); fR=np.where(_w&~opp,.25,fR); say('flyover metres',int(LIFT.sum()),'highest',round(float(HH[LIFT].max()),1))
if LAY: PH=PH[_kp[PH[:,5].astype(int)]]; PH=PH if len(PH) else np.array([[9e5,9e5,.1,0,0,0.]]); PT=cKDTree(PH[:,:2])
if ONLY and not _kp.all():      # a small repair: single rows again, without the roads in this list
    for k_,v_ in list(vars(RD).items()):
        if isinstance(v_,np.ndarray) and v_.ndim>=1 and len(v_)==n: setattr(RD,k_,v_[_kp])
    for k_,v_ in list(globals().items()):
        if k_!='_kp' and isinstance(v_,np.ndarray) and v_.ndim>=1 and len(v_)==n: globals()[k_]=v_[_kp]
    from scipy.spatial import cKDTree as _T; RD.T=_T(np.stack([RD.x,RD.y],1)); say('left out',int((~_kp).sum()),'samples')
# the bigger roads go through where the entrance road of the compound ends (a26_entrance.py cuts that one exactly at their edge)
_r,_c=np.nonzero(CMK); _b=np.isin(RD.c,[cl.index(q_) for q_ in('trunk','primary','secondary','tertiary')]); from scipy.spatial import cKDTree as _T2; _d,_i=_T2(np.stack([RD.x[_b],RD.y[_b]],1)).query(np.stack([_c*ST-E,E-_r*ST],1)); _o=_d-RD.hw[np.flatnonzero(_b)[_i]]<4.4; CMK=CMK.copy(); CMK[_r[_o],_c[_o]]=False; say('cells opened for bigger roads',int(_o.sum()))
def fields(x,y):
    """distances at points: to the road edge, into the footpath, into the middle strip, bridge or not, to the one and to the other lane"""
    ii,ok,t,l,de=RD.near(x,y,18); F1=de.min(1); fw=np.where(t>0,fL[ii],fR[ii]); q=np.where(ok&(fw>0),fw-de,-9.); r=np.arange(len(x)); kd=KIND[ii[r,q.argmax(1)]]; a=np.where(ok&two[ii]&(t<0),de,99.); i0=a.argmin(1); j0=ii[r,i0]; op=(RD.tx[ii]*RD.tx[j0][:,None]+RD.ty[ii]*RD.ty[j0][:,None])<-.75; b=np.where(op,a,99.).min(1); F1=np.where((a[r,i0]<8)&(b<8)&(F1>-.05),np.minimum(F1,a[r,i0]+b-.7),F1); lab=(RD.tx[j0]*.83+RD.ty[j0]*.56)>0
    return np.stack([F1,q.max(1),np.where((a[r,i0]<8)&(b<8),5.4-(a[r,i0]+b),-9.),(kd==2)*1.,np.where(lab,a[r,i0],b),np.where(lab,b,a[r,i0])],1)
for ty in range(26):
    if ONLY and str(ty) not in ONLY: continue
    G_=GLB(); cnt=0
    for tx in range(26):
        x0,y0=-5200+tx*TL,-5200+ty*TL; k=(RD.x>x0-14)&(RD.x<x0+TL+14)&(RD.y>y0-14)&(RD.y<y0+TL+14)
        if k.sum()<4: continue
        ax=np.arange(M+1)*g_; X,Y=np.meshgrid(x0+ax,y0+ax); X,Y=X.ravel(),Y.ravel(); d1,i1=RD.T.query(np.stack([X,Y],1),workers=-1,distance_upper_bound=16.); nd=np.where(np.isfinite(d1),d1-RD.hw[np.where(np.isfinite(d1),i1,0)],99.); nr=(nd<5.2).reshape(M+1,M+1); ce=nr[:-1,:-1]|nr[1:,:-1]|nr[:-1,1:]|nr[1:,1:]; cy,cx=np.nonzero(ce)
        if not len(cy): continue
        idx=lambda a,b:a*(M+1)+b; use=np.unique(np.concatenate([idx(cy,cx),idx(cy,cx+1),idx(cy+1,cx),idx(cy+1,cx+1)])); mp=np.full((M+1)**2,-1); mp[use]=np.arange(len(use)); x,y=X[use],Y[use]; ii,ok,t,l,de=RD.near(x,y,18); z=RD.height(ii,t,l,de,ok,.018,x,y); F1=de.min(1); fw=np.where(t>0,fL[ii],fR[ii]); q=np.where(ok&(fw>0),fw-de,-9.); F2=q.max(1); kd=KIND[ii[np.arange(len(x)),q.argmax(1)]]
        a=np.where(ok&two[ii]&(t<0),de,99.); i0=a.argmin(1); r=np.arange(len(x)); j0=ii[r,i0]; op=(RD.tx[ii]*RD.tx[j0][:,None]+RD.ty[ii]*RD.ty[j0][:,None])<-.75; b=np.where(op,a,99.).min(1); F1=np.where((a[r,i0]<8)&(b<8)&(F1>-.05),np.minimum(F1,a[r,i0]+b-.7),F1); lab=(RD.tx[j0]*.83+RD.ty[j0]*.56)>0; FA=np.where(lab,a[r,i0],b); FB=np.where(lab,b,a[r,i0]); F3=np.where((a[r,i0]<8)&(b<8),5.4-(a[r,i0]+b),-9.)
        # FA, FB: distance to the one and to the other lane; the middle strip is often narrower than two grid cells, its kerbs need both
        V=np.stack([x,y,z,F1,F2,F3,(kd==2)*1.,FA,FB],1); A_,B_,C_,D_=mp[idx(cy,cx)],mp[idx(cy,cx+1)],mp[idx(cy+1,cx+1)],mp[idx(cy+1,cx)]; al=((cx+cy)%2==0); tri=np.concatenate([np.stack([A_,B_,C_],1)[al],np.stack([A_,C_,D_],1)[al],np.stack([A_,B_,D_],1)[~al],np.stack([B_,C_,D_],1)[~al]]); S=V[tri]; _c=S[:,:,:2].mean(1); S=S[~CMK[((E-_c[:,1])/ST).round().astype(int).clip(0,N-1),((_c[:,0]+E)/ST).round().astype(int).clip(0,N-1)]]
        if not len(S): continue
        # along the middle strips the grid is three times finer (the height stays on the big triangles, so nothing opens up)
        fi=S[:,:,5].max(1)>-1.2
        if fi.any(): h=finer(S[fi],3); u_,iv_=np.unique(np.round(h[:,:,:2].reshape(-1,2),4),axis=0,return_inverse=True); h[:,:,3:9]=fields(u_[:,0],u_[:,1])[iv_.ravel()].reshape(-1,3,6); S=np.concatenate([S[~fi],h])
        road,rest=cut(S,3,0.); road=road[:,:,:7]; walk,rest=cut(rest,4,0.)[::-1]; med=cut(rest,5,0.)[1]; med=med[(med[:,:,3].min(1)<3.2)] if len(med) else med
        prims=[]
        if len(road):
            u_,iv_=np.unique(np.round(road[:,:,:2].reshape(-1,2),4),axis=0,return_inverse=True); i_,o_,_,_,d_=RD.near(u_[:,0],u_[:,1],24); g_n=np.where(o_,GRP[seg[i_]],-1); gs=[g for g in np.unique(g_n) if g>=0]; EG=np.stack([np.where(g_n==g,d_,9.).min(1) for g in gs],1)[iv_.ravel()].reshape(len(road),3,len(gs)); left=road; out=[]; own_=[]; base_=road.shape[2]
            for qi,g in enumerate(gs):      # gs is sorted: important roads first
                if not len(left): break
                same=[k for k,h in enumerate(gs) if h//4==g//4 and k!=qi]; f=EG[:,:,qi]; f=np.maximum(f,f-EG[:,:,same].min(2)) if same else f; lo,hi=cut(np.concatenate([left,EG,f[:,:,None]],2),base_+len(gs),0.); out.append(lo[:,:,:base_]); own_.append(np.full(len(lo),g)); left,EG=hi[:,:,:base_],hi[:,:,base_:base_+len(gs)]
            if len(left): out.append(left); own_.append(np.array(gs)[EG.mean(1).argmin(1)])
            road=np.concatenate(out); own_=np.concatenate(own_)
            c=road[:,:,:2].mean(1); ii,ok,t,l,de=RD.near(c[:,0],c[:,1],24); mine=ok&(GRP[seg[ii]]==own_[:,None]); de_=np.where(mine,de,50.); b=np.where(mine.any(1),de_.argmin(1),de.argmin(1)); r=np.arange(len(c)); j=ii[r,b]; cosv=np.abs(RD.tx[ii]*RD.tx[j][:,None]+RD.ty[ii]*RD.ty[j][:,None]); jn=((cosv<.94)&(de<.5)).any(1)
            pd,pi=PT.query(c,workers=-1); hit=pd<PH[pi,2]*1.6+.95
            keepv=np.ones(len(road),bool)
            if hit.any():
                h=finer(road[hit],5); jj=np.tile(j[hit],25); jnn=np.tile(jn[hit],25); cc=h.reshape(-1,h.shape[2])[:,:2]; dd,pp=PT.query(cc,k=3,workers=-1); F=np.full(len(cc),9.)
                for q in range(3): p=PH[pp[:,q]]; th=np.arctan2(cc[:,1]-p[:,1],cc[:,0]-p[:,0])-p[:,3]; F=np.minimum(F,dd[:,q]-p[:,2]*blob(p[:,4].astype(int),th))
                h=np.concatenate([h,F.reshape(-1,3,1),np.repeat(jj[:,None],3,1)[...,None],np.repeat(jnn[:,None],3,1)[...,None]],2); _,h=cut(h,7,0.); road=np.concatenate([road[~hit],h[:,:,:7]]); j=np.concatenate([j[~hit],h[:,0,8].round().astype(int)]); jn=np.concatenate([jn[~hit],h[:,0,9]>.5])
            t,s=frame(None,j,road); sg=seg[j]; col=np.stack([tone[sg],PAINT[sg]/8.,jn*1.,WEAR[sg]],1)[:,None].repeat(3,1); uv=[np.stack([t,s],-1),np.stack([-road[:,:,3],RD.hw[j][:,None].repeat(3,1)],-1)]
            for q in range(4):
                m=SURF[sg]==q
                if m.any(): prims.append(dict(mat=mats[q],**weld(road[m][:,:,:3],[u[m] for u in uv],col[m])))
            # edge skirts and bridge undersides
            E0=[];JJ=[]
            for a,b in((0,1),(1,2),(2,0)): m=(np.abs(road[:,a,3])<1e-7)&(np.abs(road[:,b,3])<1e-7); E0.append(np.stack([road[m,a,:3],road[m,b,:3]],1)); JJ.append(j[m])
            E0=np.concatenate(E0); JJ=np.concatenate(JJ); br=RD.br[j]
            def wall(E,up,dn,js,mat,u0=0.):
                if not len(E): return
                dn=np.full(len(E),float(dn)); dn=np.where(~DECK[js],np.maximum(HH[js],0)+.8,dn) if LAY=='fly' and mat=='Bridge_Concrete' and dn.max()>.5 else dn      # ramps: the wall goes down to the ground
                a,b=E[:,0],E[:,1]; U=np.array([0,0,1.]); D_=dn[:,None]; q=np.stack([np.stack([a-U*D_,b-U*D_,b+U*up],1),np.stack([a-U*D_,b+U*up,a+U*up],1)],1).reshape(-1,3,3); J2=np.repeat(js,2); t,s=frame(None,J2,q); h=q[:,:,2]-np.repeat(np.stack([a[:,2],b[:,2],b[:,2]],1),2,0)*0-np.repeat(a[:,2]-dn,2)[:,None]; nn_=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); nn_/=np.maximum(np.linalg.norm(nn_,axis=1),1e-9)[:,None]; prims.append(dict(mat=mat,**weld(q,[np.stack([s,h],-1),np.full(h.shape+(2,),u0)],np.stack([tone[seg[J2]],J2*0.,J2*0.,WEAR[seg[J2]]],1)[:,None].repeat(3,1),nn_)))
            def shoulder(E,js,dz):      # the road ends in a soft bank of earth that runs out under the ground, not in a step with a black side
                if not len(E): return
                d=E[:,1,:2]-E[:,0,:2]; ln=np.linalg.norm(d,axis=1); k_=ln>1e-4; E,js,d,ln=E[k_],js[k_],d[k_],ln[k_]; n=np.stack([d[:,1],-d[:,0]],1)/ln[:,None]; mm=len(E); P=np.concatenate([E[:,0,:2],E[:,1,:2]]); z_=np.concatenate([E[:,0,2],E[:,1,2]])+dz; n2=np.concatenate([n,n]); l2=np.concatenate([ln,ln])
                _,iv=np.unique(np.round(P*200).astype(np.int64),axis=0,return_inverse=True); iv=iv.ravel(); vn=np.stack([np.bincount(iv,n2[:,q]*l2) for q in(0,1)],1); vn/=np.maximum(np.linalg.norm(vn,axis=1),1e-9)[:,None]; vn=vn[iv]; md=(np.bincount(iv,np.clip((vn*n2).sum(1),.6,1.))/np.bincount(iv))[iv]; w=(.76+.24*np.clip(undul(P[:,0],P[:,1],2.3),-1,1))/md; h_=.75+.35*np.clip(undul(P[:,0]+77,P[:,1],1.7),-1,1)
                R=[np.c_[P+vn*(w*f_)[:,None],z_-g__*(h_ if q in(1,2) else 1.)] for q,(f_,g__) in enumerate(((0.,0.),(.35,.035),(.72,.13),(1.,.34),(1.02,1.)))]; O_=[w*f_+(.25 if dz else 0.) for f_ in(0.,.35,.72,1.,1.02)]; T_=[]; X_=[]
                for q in range(4): A0,B0,A1,B1=R[q][:mm],R[q][mm:],R[q+1][:mm],R[q+1][mm:]; a0,b0,a1,b1=O_[q][:mm],O_[q][mm:],O_[q+1][:mm],O_[q+1][mm:]; T_+=[np.stack([A0,A1,B1],1),np.stack([A0,B1,B0],1)]; X_+=[np.stack([a0,a1,b1],1),np.stack([a0,b1,b0],1)]
                T_=np.concatenate(T_); X_=np.concatenate(X_); J8=np.tile(js,8); sg_=seg[J8]; t_,s_=frame(None,J8,T_); C_=np.stack([tone[sg_],sg_*0.,sg_*0.,WEAR[sg_]],1)[:,None].repeat(3,1); U1=np.stack([-X_,RD.hw[J8][:,None].repeat(3,1)],-1); U0=np.stack([t_,s_],-1)
                for q in range(4):
                    m=SURF[sg_]==q
                    if m.any(): prims.append(dict(mat=mats[q],**weld(T_[m],[U0[m],U1[m]],C_[m])))
            nb=~RD.br[JJ]
            if LAY=='fly': wall(E0[nb],0.,.30,JJ[nb],'Road_Edge')
            elif nb.any(): E_,J_=E0[nb],JJ[nb]; tm=((E_[:,:,0].mean(1)-RD.x[J_])*RD.nx[J_]+(E_[:,:,1].mean(1)-RD.y[J_])*RD.ny[J_]); k_=np.where(tm>0,fL[J_],fR[J_])<.3; shoulder(E_[k_],J_[k_],0.); wall(E_[~k_],0.,.30,J_[~k_],'Road_Edge')
            if br.any(): u=road[br][:,::-1,:3].copy(); u[:,:,2]-=1.15; prims.append(dict(mat='Bridge_Concrete',**weld(u,[u[:,:,:2]*1.,u[:,:,:2]*0.],np.full((len(u),3,4),.5))))
        for V_,kindm in((walk,0),(med,1)):
            if not len(V_): continue
            isb=(V_[:,:,6].mean(1)>.5) if kindm==0 else np.zeros(len(V_),bool)
            for bb in(False,True):
                W=V_[isb==bb]
                if not len(W): continue
                up=.95 if bb else (.16 if kindm==0 else .24); kb,inn=(W,W[:0]) if bb else cut(W,3,.16)
                if kindm==1: k1_,r_=cut(W,7,.16); k2_,inn=cut(r_,8,.16); kb=np.concatenate([k1_,k2_])
                for Q,mat in((kb,'Bridge_Concrete' if bb else 'Kerb' if kindm==0 else 'Kerb_Yellow'),(inn,'Footpath' if kindm==0 else 'Median_Soil')):
                    if not len(Q): continue
                    c=Q[:,:,:2].mean(1); ii,ok,t,l,de=RD.near(c[:,0],c[:,1],10); j=ii[np.arange(len(c)),de.argmin(1)]; t,s=frame(None,j,Q); P=Q[:,:,:3].copy(); P[:,:,2]+=up; prims.append(dict(mat=mat,**weld(P,[np.stack([s,(Q[:,:,3] if kindm==0 else np.minimum(Q[:,:,7],Q[:,:,8]))+.3],-1),np.stack([Q[:,:,3],t],-1)],np.stack([tone[seg[j]],j*0.,j*0.,WEAR[seg[j]]],1)[:,None].repeat(3,1))))
                if bb: u=W[:,::-1,:3].copy(); u[:,:,2]-=1.15; prims.append(dict(mat='Bridge_Concrete',**weld(u,[u[:,:,:2]*1.,u[:,:,:2]*0.],np.full((len(u),3,4),.5))))      # bottom of the parapet strip, else the sky shines through
                E1=[];E2=[];
                for a,b in((0,1),(1,2),(2,0)):
                    m=(np.abs(W[:,a,3])<1e-7)&(np.abs(W[:,b,3])<1e-7); E1.append(np.stack([W[m,a,:3],W[m,b,:3]],1)); w=4 if kindm==0 else 5; m=(np.abs(W[:,a,w])<1e-7)&(np.abs(W[:,b,w])<1e-7); E2.append(np.stack([W[m,a,:3],W[m,b,:3]],1))
                for EE,dn,mm in((np.concatenate(E1),0.,'Bridge_Concrete' if bb else 'Kerb' if kindm==0 else 'Kerb_Yellow'),(np.concatenate(E2),1.15 if bb else .45,'Bridge_Concrete' if bb else 'Road_Edge')):
                    if len(EE):
                        c=EE[:,:,:2].mean(1); ii,ok,t,l,de=RD.near(c[:,0],c[:,1],8); jw=ii[np.arange(len(c)),de.argmin(1)]; so=mm=='Road_Edge' and kindm==0 and LAY!='fly'; wall(EE,up,.05 if so else dn,jw,mm)
                        if so: shoulder(EE,jw,-.03)
        if LAY=='fly':
            for _s in FLY:
                a=np.flatnonzero((seg==_s)); hi=DECK[a]; w_=a[np.flatnonzero(hi[1:]!=hi[:-1])]
                for j_ in w_:
                    if not(x0<=RD.x[j_]<x0+TL and y0<=RD.y[j_]<y0+TL): continue
                    c_=np.array([RD.x[j_],RD.y[j_],RD.z[j_]]); n_=np.array([RD.nx[j_],RD.ny[j_],0.])*(RD.hw[j_]+.24); A,B=c_-n_,c_+n_; dn_=np.array([0,0,HH[j_]+.8]); up_=np.array([0,0,-.12]); Q=np.array([[A-dn_,B-dn_,B+up_],[A-dn_,B+up_,A+up_]]); Q=np.concatenate([Q,Q[:,::-1]]); prims.append(dict(mat='Bridge_Concrete',**weld(Q,[Q[:,:,[0,2]],Q[:,:,:2]*0.],np.full((4,3,4),.5),np.array([[RD.tx[j_],RD.ty[j_],0.]]*2+[[-RD.tx[j_],-RD.ty[j_],0.]]*2))))
        # join pieces with the same look
        J={}
        for p in prims:
            if len(p['F']): J.setdefault(p['mat'],[]).append(p)
        O=[]
        for m,L in J.items():
            o=np.concatenate([[0],np.cumsum([len(p['P']) for p in L])]); O.append(dict(mat=m,P=np.concatenate([p['P'] for p in L]),F=np.concatenate([p['F']+o[q] for q,p in enumerate(L)]),N=np.concatenate([p['N'] for p in L]),UV=[np.concatenate([p['UV'][w] for p in L]) for w in(0,1)],C=np.concatenate([p['C'] for p in L])))
        if O: G_.add(f"SM_{'Fly' if LAY=='fly' else 'Road'}_{tx:02d}_{ty:02d}",O); cnt+=1; tot+=sum(len(p['F']) for p in O)
    if cnt: b=G_.save(OUT+f"glb/{'fly' if LAY=='fly' else 'roads'}_{ty:02d}.glb"); say('row',ty,'tiles',cnt,'MB %.0f'%(b/1e6),'triangles so far',tot)
say('ALLDONE triangles',tot)
