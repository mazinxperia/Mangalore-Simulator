"""Every real building gets a type, floors, a front to the road, a colour and the best fitting model. -> plan.npz, archetypes.json"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from roadfield import Roads; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates; from PIL import Image; import collections
H=np.load(OUT+'houses.npz',allow_pickle=True); A=H['a'].astype(float); txt=H['txt']; h95=H['h95'].astype(float); PO=np.load(OUT+'houses_poly.npz'); rg=np.random.default_rng(17); n=len(A); x,y,an,L,W,ar,fill,hh,fl0=A[:,:9].T; x,y,L,W=x.copy(),y.copy(),L.copy(),W.copy(); keep=np.ones(n,bool)
CM=np.load(OUT+'compound.npy'); WM=np.unpackbits(np.load(OUT+'water.npz')['mask'],count=N*N).reshape(N,N).astype(bool); Z=np.load(OUT+'ground.npy',mmap_mode='r'); ix=lambda x,y:(((E-y)/ST).round().astype(int).clip(0,N-1),((x+E)/ST).round().astype(int).clip(0,N-1)); zat=lambda x,y:map_coordinates(Z,[(E-y)/ST,(x+E)/ST],order=1,mode='nearest')
from scipy.ndimage import binary_dilation; CD=CM.copy(); q=slice(N//2-420,N//2+420); CD[q,q]=binary_dilation(CM[q,q],iterations=5); keep&=~CD[ix(x,y)]; keep&=~WM[ix(x,y)]
# handmade shops near the gate and the highway stay: nothing new on top of them
OB=[]
for nm,pr in glb_load(MOD+'City_Shops.glb').items():
    P=np.concatenate([p[1] for p in pr]); OB.append((nm,P))
J=json.load(open(PRJ+'SourceFiles/Layout/placements.json')); occ=[]
for nm,Ls in J['place']['City_Shops'].items():
    for part in J['parts'].get(nm,[]):
        for q_,P in OB:
            if q_==part:
                for v in Ls: qv=np.array(v[3:7]); U=np.stack([P[:,0],P[:,2],P[:,1]],1)*100*np.array(v[7:10]); R_=U+2*np.cross(qv[:3],np.cross(qv[:3],U)+qv[3]*U)+np.array(v[:3]); occ.append(np.stack([R_[:,0]/100,-R_[:,1]/100],1))
occ=np.concatenate(occ); occ=occ[np.hypot(*occ.T)<1500]; OT=cKDTree(occ[::3]); d,_=OT.query(np.stack([x,y],1)); keep&=d>np.minimum(L,W)*.35+1.; say('removed near own places',(~keep).sum())
from a2_roads import HT; d,_=HT.query(np.stack([x,y],1)); keep&=d>W*.5+1.5
# ---------------------------------------------------------------- clear of the roads
RD=Roads(); RL=Roads(rails=True); q=np.load(OUT+'road_samples.npz',allow_pickle=True); fL,fR=q['fL'],q['fR']; ca,sa=np.cos(an),np.sin(an); U=np.array([(u,v) for u in(-1,-.5,0,.5,1) for v in(-1,-.5,0,.5,1) if max(abs(u),abs(v))==1])
def worst(idx):
    px=x[idx,None]+(U[:,0]*L[idx,None]*ca[idx,None]-U[:,1]*W[idx,None]*sa[idx,None])/2; py=y[idx,None]+(U[:,0]*L[idx,None]*sa[idx,None]+U[:,1]*W[idx,None]*ca[idx,None])/2; o=np.full(len(idx),9.); vx=np.zeros(len(idx)); vy=np.zeros(len(idx))
    for S_,rl in((RD,False),(RL,True)):
        ii,ok,t,l,de=S_.near(px.ravel(),py.ravel(),4,14.); w=0. if rl else np.where(t>0,fL[ii],fR[ii]); de=de-w-(.45 if not rl else .8); b=de.argmin(1); r=np.arange(len(b)); dm=de[r,b].reshape(px.shape); s=np.sign(t[r,b]); nx,ny=S_.nx[ii[r,b]]*s,S_.ny[ii[r,b]]*s; k=dm.argmin(1); rr=np.arange(len(idx)); m=dm[rr,k]; e=m<o; o=np.where(e,m,o); vx=np.where(e,nx.reshape(px.shape)[rr,k],vx); vy=np.where(e,ny.reshape(px.shape)[rr,k],vy)
    return o,vx,vy
idx=np.flatnonzero(keep); moved=np.zeros(n)
for it in range(6):
    o,vx,vy=worst(idx); m=o<0; 
    if it==0: say('touching a road at first',m.sum())
    if not m.any(): break
    j=idx[m]; s=np.minimum(-o[m]+.05,1.6); x[j]+=vx[m]*s; y[j]+=vy[m]*s; moved[j]+=s
    if it>=2: L[j]*=.93; W[j]*=.90
    idx=j
o,_,_=worst(np.flatnonzero(keep)); k=np.flatnonzero(keep); bad=k[o<-.6]; keep[bad]=False; say('moved',(moved>0).sum(),'still on a road, dropped',len(bad)); keep&=(np.minimum(L,W)>1.9)
# doubles: a smaller outline lying on a bigger one
lab=np.zeros((10160*2,10160*2),bool); dbl=0
for i in np.argsort(-(L*W)):
    if not keep[i]: continue
    R_=.5*math.hypot(L[i],W[i])+.6; r0,r1=int((y[i]-R_+E)*2),int((y[i]+R_+E)*2)+1; c0,c1=int((x[i]-R_+E)*2),int((x[i]+R_+E)*2)+1
    if r0<0 or c0<0 or r1>20320 or c1>20320: keep[i]=False; continue
    yy=(np.arange(r0,r1)+.5)/2-E-y[i]; xx=(np.arange(c0,c1)+.5)/2-E-x[i]; u=xx[None]*ca[i]+yy[:,None]*sa[i]; v=-xx[None]*sa[i]+yy[:,None]*ca[i]; m=(abs(u)<L[i]/2-.1)&(abs(v)<W[i]/2-.1); s=lab[r0:r1,c0:c1]; f=(s&m).sum()/max(m.sum(),1)
    if f>.30: keep[i]=False; dbl+=1
    else: s|=m
say('doubles dropped',dbl,'left',keep.sum()); np.save(OUT+'bld_final.npy',np.packbits(lab,axis=1))
# ---------------------------------------------------------------- front to the road
d1,i1=RD.T.query(np.stack([x,y],1),workers=-1); dirx,diry=RD.x[i1]-x,RD.y[i1]-y; l=np.maximum(np.hypot(dirx,diry),1e-6); dirx/=l; diry/=l; S4=np.stack([(dirx*sa*1.-diry*ca),(dirx*ca+diry*sa),(-dirx*sa+diry*ca),(-dirx*ca-diry*sa)],1)       # front looks to local -y: side normals of the box, in order -v,+u,+v,-u
S4+=np.array([.12,0,.12,0]); k=S4.argmax(1); yaw=an+np.array([0,math.pi/2,math.pi,-math.pi/2])[k]; a=np.where(k%2==0,L,W); b=np.where(k%2==0,W,L); front=l-np.where(k%2==0,W,L)/2-RD.hw[i1]
mr=np.isin(RD.c,[0,1,2,3]); MT=cKDTree(np.stack([RD.x[mr],RD.y[mr]],1)); dm,im=MT.query(np.stack([x,y],1),workers=-1); hwm=RD.hw[mr][im]; fm=dm-np.minimum(L,W)/2-hwm; samefront=(np.abs(d1-dm)<3.); onmain=(fm<9)&samefront; cmain=RD.c[mr][im]
dens=cKDTree(np.stack([x[keep],y[keep]],1)); cnt=np.array([len(q) for q in dens.query_ball_point(np.stack([x,y],1),60.,workers=-1)]); core=np.hypot(x+2600,y-450)<1500                # old town and market side
# ---------------------------------------------------------------- floors
u=rg.random(n); f=np.ones(n,int); h=h95; f=np.where((h>=3.2)&(h<4.6)&(ar>70)&(u<.38),2,f); f=np.where((h>=4.6)&(h<6.6),np.where(u<.72,2,1),f); f=np.where((h>=6.6)&(h<8.6),np.where((u<.45)&(ar>90),3,2),f); f=np.where((h>=8.6)&(h<11),np.where(u<.5,4,3),f); f=np.where(h>=11,np.round(h/3.02),f); f=np.where((h<1)&(ar>95)&(u<.35),2,f); f=np.where(ar<34,1,np.where((ar<60)&(f>2),2,f)); f=np.where(fl0>0,fl0,f).astype(int); f=np.where((ar<150)&(f>6),6,f).clip(1,34)
# ---------------------------------------------------------------- type
kind=np.full(n,'flat',object); sat=np.asarray(Image.open(MD+'real/land_col.png').convert('RGB')).astype(float); s_=sat.shape[0]; ii=((6800-y)/13600*s_).astype(int).clip(0,s_-1); jj=((x+6800)/13600*s_).astype(int).clip(0,s_-1); c=sat[ii,jj]; red=c[:,0]/(c[:,1]+c[:,2]+1)*2; red-=np.median(red[keep]); red/=red[keep].std(); say('red roofs signal',np.percentile(red[keep],[5,50,95]).round(2))
u2=rg.random(n); ptile=np.clip(np.where(f==1,.50,.13)+.13*np.clip(red,-1.6,2.)-.10*(cnt>75),.03,.9); kind=np.where(u2<ptile,'tile',np.where((f>=2)&(ar>95)&(rg.random(n)<.30),'villa','flat')).astype(object); kind[f>=4]='flats'; m=ar<27; kind[m]='shed'; m=(ar>=27)&(ar<52)&(f==1)&(u<.35); kind[m]='shed'
m=(ar>430)&(f<=3); kind[m]=np.where(rg.random(m.sum())<.55,'inst','flats'); f=np.where(kind=='flats',np.maximum(f,3),f); m=(ar>650)&(h<8.5)&~onmain&(rg.random(n)<.45); kind[m]='factory'; f[m]=1
m=onmain&(ar>=20)&(cmain!=0); w=rg.random(n); kind[m&(f<=3)&(w<.80)]='shop'; kind[m&(f>=4)&(w<.62)]='office'; m=onmain&(cmain==0)&(ar>=30); kind[m&(f<=3)&(w<.42)]='shop'; kind[m&(f>=4)&(w<.4)]='office'; m=core&(front<6)&(ar>=20)&(ar<420); kind[m&(f<=3)&(w<.5)]='shop'
cl=txt[:,2]; sb=txt[:,1]
for q_,kk in(('school','inst'),('college','inst'),('university','inst'),('hospital','inst'),('church','church'),('cathedral','church'),('chapel','church'),('temple','temple'),('mosque','mosque'),('apartments','flats'),('train_station','inst'),('commercial','office'),('industrial','factory'),('office','office')): m=cl==q_; kind[m]=np.where((kk=='office')&(f[m]<3),'shop',kk)
m=(kind=='flats')&(f<3); f[m]=3
P=pq('place','select names.primary,basic_category,(bbox.xmin+bbox.xmax)/2,(bbox.ymin+bbox.ymax)/2,confidence from $T where confidence>.45'); PX=ll2xy(np.array([(r[2],r[3]) for r in P])); kT=np.flatnonzero(keep&(ar>45)); BT=cKDTree(np.stack([x[kT],y[kT]],1)); used={}
for r,(px,py) in zip(P,PX):
    c_=r[1] or ''; t={'christian_place_of_worship':'church','hindu_place_of_worship':'temple','muslim_place_of_worship':'mosque'}.get(c_) or ('inst' if c_ in('hospital','college_university','high_school','elementary_school','middle_school','place_of_learning','government_office','police_station','preschool') else None)
    if not t: continue
    j=[kT[q_] for q_ in BT.query_ball_point((px,py),34. if t!='inst' else 26.)]; j=[q_ for q_ in j if q_ not in used and (ar[q_]>70 if t!='inst' else ar[q_]>120) and (t!='temple' or ar[q_]<500)]
    if not j: continue
    w_=[ar[q_]**.5-.55*math.hypot(x[q_]-px,y[q_]-py) for q_ in j]; b_=j[int(np.argmax(w_))]; used[b_]=t; kind[b_]=t; f[b_]=1 if t in('church','temple') else min(max(f[b_],1 if t=='mosque' else 2),3 if t=='mosque' else 6)
f=np.where(kind=='tile',np.minimum(f,2),f); f=np.where(np.isin(kind,['flat','villa']),np.minimum(f,3),f); f=np.where(np.isin(kind,['shed','factory','church','temple']),1,f); f=np.where(kind=='shop',np.minimum(f,3),f); f=np.where(kind=='office',np.clip(f,3,9),f); f=np.where(kind=='inst',np.clip(f,1,6),f); f=np.where(kind=='villa',np.maximum(f,2),f)
nfl=f.copy(); fb=np.array([3,4,5,6,8,10,13,17,22,28]); m=(kind=='flats')|(kind=='office'); f[m]=fb[np.abs(np.log(np.maximum(f[m],3))[:,None]-np.log(fb)).argmin(1)]
# churches and temples look along their long side
m=np.isin(kind,['church']); sw=m&(a>b); yaw[sw]+=math.pi/2; a[sw],b[sw]=b[sw].copy(),a[sw].copy()
# ---------------------------------------------------------------- L shapes: is a front corner missing?
ell=np.zeros(n,int); ef=np.zeros((n,2)); oi=PO['off']; pp=PO['p'].astype(float)
def inside(P_,X_,Y_):
    c=np.zeros(X_.shape,bool); q=np.roll(P_,-1,0)
    for (x1,y1),(x2,y2) in zip(P_,q):
        if y1!=y2: t=((y1>Y_)!=(y2>Y_)); c^=t&(X_<(x2-x1)*(Y_-y1)/(y2-y1)+x1)
    return c
g=(np.arange(10)+.5)/10-.5; GU,GV=np.meshgrid(g,g)
for i in np.flatnonzero(keep&(fill<.88)&(fill>.45)&(ar>60)&np.isin(kind,['flat','villa','tile','flats','inst','shop','office'])):
    c_,s_=math.cos(yaw[i]),math.sin(yaw[i]); U_,V_=GU*a[i],GV*b[i]; m=inside(pp[oi[i]:oi[i+1]],A[i,0]+U_*c_-V_*s_,A[i,1]+U_*s_+V_*c_); best=(0,None)
    for sx in(1,-1):
        M=m if sx>0 else m[:,::-1]
        for fu in(3,4,5,6):
            for fv in(2,3,4,5,6): e_=(~M[:fv,10-fu:]).sum()-1.6*M[:fv,10-fu:].sum(); best=max(best,(e_,(sx,fu/10,fv/10)),key=lambda q_:q_[0])
    if best[0]>=8: ell[i]=best[1][0]; ef[i]=best[1][1:]
say('L shapes',(ell!=0).sum())
# ---------------------------------------------------------------- models: groups of like sizes
ar_=[]; inst=np.full(n,-1); a=np.clip(a,2.,90.); b=np.clip(b,2.,90.); la,lb=np.log(a),np.log(b); kk=np.flatnonzero(keep); groups=collections.defaultdict(list)
for i in kk: groups[(kind[i],int(f[i]),int(ell[i]!=0))].append(i)
tot=0
for (kd,nf,el),I in sorted(groups.items(),key=lambda q_:-len(q_[1])):
    I=np.array(I); F_=np.stack([la[I],lb[I]],1); K=int(np.clip(round(len(I)**.5/(3.5 if not el else 5)),1,36)); K=min(K,len(I)); C_=F_[rg.choice(len(I),K,replace=False)]
    if el: F_=np.concatenate([F_,ef[I]*.6],1); C_=np.concatenate([C_,ef[rg.choice(I,K)]*.6],1)
    for _ in range(25): t=((F_[:,None]-C_[None])**2).sum(2).argmin(1); C_=np.array([F_[t==q_].mean(0) if (t==q_).any() else C_[q_] for q_ in range(K)])
    for q_ in range(K):
        J_=I[t==q_]
        if not len(J_): continue
        v=1+(len(J_)>350)+(len(J_)>1100); r=rg.integers(v,size=len(J_))
        for w_ in range(v): inst[J_[r==w_]]=len(ar_); ar_.append(dict(kind=kd,a=round(float(np.exp(C_[q_,0])),2),b=round(float(np.exp(C_[q_,1])),2),nf=nf,seed=1000+len(ar_),ell=[round(float(max(.25,min(.65,C_[q_,2]/.6))),2),round(float(max(.2,min(.62,C_[q_,3]/.6))),2)] if el else None,n=int((r==w_).sum())))
say('models',len(ar_),'instances',(inst>=0).sum()); sx=a/np.array([q_['a'] for q_ in ar_])[inst]; sy=b/np.array([q_['b'] for q_ in ar_])[inst]; k=inst>=0; print('stretch p5 p50 p95',np.percentile(sx[k],[1,5,50,95,99]).round(2),np.percentile(sy[k],[1,5,50,95,99]).round(2)); sz=np.clip(1+rg.normal(0,.025,n),.94,1.07); m=np.isin(kind,['flats','office'])&k; sz[m]=np.clip(nfl[m]/f[m],.86,1.16)
sx*=np.where(ell<0,-1,1)
# height of the yard
c_,s_=np.cos(yaw),np.sin(yaw); Q=[]
for u_,v_ in((1,1),(1,-1),(-1,1),(-1,-1),(1,0),(-1,0),(0,1),(0,-1),(0,-1.2)): p_,r_=u_*(a/2+.4),v_*(b/2+.4); Q.append(zat(x+p_*c_-r_*s_,y+p_*s_+r_*c_))
Q=np.array(Q); z0=np.minimum(np.maximum(np.median(Q,0),np.percentile(Q,85,0)-.22),np.median(Q,0)+1.3); z0=np.minimum(z0,Q.min(0)+3.); print('yard over lowest ground p50 p95 p99 max',np.percentile((z0-Q.min(0))[k],[50,95,99,100]).round(2),'under highest',np.percentile((Q.max(0)-z0)[k],[50,95,99]).round(2))
# colours (linear): wall and trim
s2l=lambda *c:[((v/255+.055)/1.055)**2.4 for v in c]; WC=np.array([s2l(*c) for c in((232,222,196),(240,236,224),(226,205,150),(214,176,120),(222,190,168),(206,214,198),(196,212,218),(222,214,206),(204,160,140),(188,196,190),(236,214,120),(214,200,224),(176,98,72),(150,170,186),(230,226,218),(198,186,160))]); WP=np.array([18,17,12,7,9,6,5,9,5,4,3,2,1.6,2.4,9,6]); TC=np.array([s2l(*c) for c in((236,234,226),(140,62,46),(110,58,40),(96,98,102),(216,196,150),(60,82,110),(168,108,60),(70,96,72))]); TP=np.array([40,15,9,10,12,5,6,3]); wi=rg.choice(len(WC),n,p=WP/WP.sum()); ti=rg.choice(len(TC),n,p=TP/TP.sum()); w_=WC[wi]*rg.uniform(.86,1.08,(n,1))*rg.uniform(.97,1.03,(n,3)); t_=TC[ti]*rg.uniform(.85,1.08,(n,1)); m=np.isin(kind,['church','mosque']); w_[m]=WC[1]; age=np.clip(rg.beta(2.2,2.2,n)+np.where(kind=='tile',.18,0)-np.where(kind=='villa',.28,0),.05,1.)
np.savez_compressed(OUT+'plan.npz',x=x,y=y,z=z0,yaw=yaw,a=a,b=b,sx=sx,sy=sy,sz=sz,arch=inst,kind=kind.astype('U8'),nf=f,cd=np.concatenate([w_,t_,age[:,None],rg.random((n,1))],1).astype(np.float32),front=front,road=i1,onmain=onmain,lo=Q.min(0),hi=Q.max(0),cnt=cnt,fm=fm); json.dump(ar_,open(OUT+'archetypes.json','w')); r=np.hypot(x,y)<5000; print('types inside 5 km',collections.Counter(kind[k&r]).most_common()); print('floors',collections.Counter(f[k&r].tolist()).most_common(12)); say('done')
