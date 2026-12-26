"""More trees and tall plants in bare yards, plot corners and along compound walls, existing models only. -> inst/yt_*.bin, inst/pending_YardTrees.json
Run after a42 (keeps clear of its things)."""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from a9_instances import save,tilt; from scipy.ndimage import distance_transform_edt as edt,map_coordinates; from scipy.spatial import cKDTree; from PIL import Image,ImageDraw
from roadfield import Roads; from a2_roads import HW as HWP
rg=np.random.default_rng(4301); TARGET=53000
Z=np.load(OUT+'ground.npy'); DR=np.load(OUT+'droad.npy').astype(np.float32); CM=np.load(OUT+'compound.npy'); C=np.load(OUT+'chm.npy')
WET=np.unpackbits(np.load(OUT+'wetmask.npy'),count=N*N).reshape(N,N).astype(bool)|np.unpackbits(np.load(OUT+'water.npz')['mask'],count=N*N).reshape(N,N).astype(bool)
BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool); yy=((E-np.arange(N)*ST+E)*2).astype(int).clip(0,20319); xx=((np.arange(N)*ST)*2).astype(int).clip(0,20319); db=(edt(~BR[yy][:,xx])*ST).astype(np.float32); del BR
def farfrom(X,Y):
    k=(abs(X)<E-5)&(abs(Y)<E-5); m=np.ones((N,N),bool); m[((E-Y[k])/ST).astype(int),((X[k]+E)/ST).astype(int)]=False; return (edt(m)*ST).astype(np.float32)
rl=Roads(rails=True); drl=farfrom(rl.x,rl.y); dhw=farfrom(HWP[:,0],HWP[:,1])
# sports grounds, playgrounds, railway land, cemeteries stay empty
im=Image.new('L',(N,N),0); g=ImageDraw.Draw(im)
for ge,st,cl in pq('land_use','select geometry,subtype,class from $T'):
    if st in('recreation','transportation','cemetery','landfill') or cl in('schoolyard','pitch','playground'):
        k,v=wkb(ge)
        if k=='P':
            for ri in v: g.polygon([((x+E)/ST,(E-y)/ST) for x,y in ll2xy(ri[0])],fill=1,outline=1)
SP=np.asarray(im)>0
free=(DR>1.0)&(db>.9)&~CM&~WET&(drl>4.)&(dhw>3.5)&~SP; say('free ground',round(float(free.mean()),3))
# ---------------- what is there already
IDX=json.load(open(OUT+'inst/index.json'))
def rd(e): A=np.fromfile(OUT+f"inst/{e['file']}.bin",'<f4').reshape(-1,10+e.get('cd',0)).astype(float); return A
TX=np.concatenate([rd(e)[:,:2] for e in IDX['Trees']]); TX=np.stack([TX[:,0]/100,-TX[:,1]/100],1)
H=[]
AR=json.load(open(OUT+'archetypes.json'))
for e in IDX['Houses']:
    A=rd(e); q=AR[int(e['mesh'].rsplit('_',1)[1])]; H.append(np.stack([A[:,0]/100,-A[:,1]/100,-2*np.arctan2(A[:,5],A[:,6]),q['a']*np.abs(A[:,7]),q['b']*np.abs(A[:,8])],1))
H=np.concatenate(H); HT_=cKDTree(H[:,:2])
def house_gap(x,y):
    """distance from each point to the nearest house box (negative inside)"""
    q=np.stack([x,y],1); _,J=HT_.query(q,k=10,workers=-1,distance_upper_bound=60.); J=np.where(J<len(H),J,0); du=x[:,None]-H[J,0]; dv=y[:,None]-H[J,1]; c,s=np.cos(H[J,2]),np.sin(H[J,2]); u=np.abs(du*c+dv*s)-H[J,3]/2; v=np.abs(-du*s+dv*c)-H[J,4]/2
    return (np.hypot(np.maximum(u,0),np.maximum(v,0))+np.minimum(np.maximum(u,v),0)).min(1)
PROP=np.concatenate([rd(e)[:,:2] for e in json.load(open(OUT+'inst/pending_Details.json'))]); PT=cKDTree(np.stack([PROP[:,0]/100,-PROP[:,1]/100],1))
# poles and the service lines from pole to house (as a12 draws them)
q=np.load(OUT+'poles.npz'); PX_,PY_=q['x'],q['y']; T=cKDTree(np.stack([PX_,PY_],1)); d,j=T.query(H[:,:2]); k=(d<30)&(d>5); t=np.linspace(0,1,21)
WL=np.stack([(PX_[j[k],None]+(H[k,0]-PX_[j[k]])[:,None]*t).ravel(),(PY_[j[k],None]+(H[k,1]-PY_[j[k]])[:,None]*t).ravel()],1); WLT=cKDTree(WL.astype(np.float32),balanced_tree=False,compact_nodes=False)
# wires along the road, pole to pole
a,b=cKDTree(np.stack([PX_,PY_],1)).query_pairs(40.,output_type='ndarray').T; t=np.linspace(0,1,31); RW=cKDTree(np.stack([(PX_[a,None]+(PX_[b]-PX_[a])[:,None]*t).ravel(),(PY_[a,None]+(PY_[b]-PY_[a])[:,None]*t).ravel()],1).astype(np.float32),balanced_tree=False,compact_nodes=False)
say('existing trees',len(TX),'houses',len(H))
# ---------------- where groups start
PL=np.load(OUT+'plots.npz'); n=len(PL['X']); c,s=np.cos(PL['yaw']),np.sin(PL['yaw']); x0,x1,y0,y1=[PL[k] for k in('x0','x1','y0','y1')]
def plotpt(j,u,v): return PL['X'][j]+u*c[j]-v*s[j], PL['Y'][j]+u*s[j]+v*c[j]
GX=[];GY=[];SRC=[]
j=rg.integers(n,size=60000); u=np.where(rg.random(len(j))<.5,x0[j]+rg.uniform(.7,1.3,len(j)),x1[j]-rg.uniform(.7,1.3,len(j))); v=np.where(rg.random(len(j))<.72,y1[j]-rg.uniform(.7,1.3,len(j)),y0[j]+rg.uniform(.8,1.5,len(j))); X,Y=plotpt(j,u,v); GX.append(X);GY.append(Y);SRC.append(np.zeros(len(j)))                                   # corners
j=rg.integers(n,size=60000); side=rg.integers(3,size=len(j)); w=rg.uniform(.08,.92,len(j)); u=np.where(side==0,x0[j]+rg.uniform(.7,1.2,len(j)),np.where(side==1,x1[j]-rg.uniform(.7,1.2,len(j)),x0[j]+w*(x1-x0)[j])); v=np.where(side==2,y1[j]-rg.uniform(.7,1.3,len(j)),y0[j]+w*(y1-y0)[j]); X,Y=plotpt(j,u,v); GX.append(X);GY.append(Y);SRC.append(np.ones(len(j)))      # along walls
m=np.flatnonzero((free&(db>1.5)&(db<22)&(C<2.5)).ravel()[::7])*7; m=m[rg.integers(len(m),size=60000)]; r_,c_=np.divmod(m,N); GX.append(-E+(c_+rg.uniform(-.5,.5,len(m)))*ST); GY.append(E-(r_+rg.uniform(-.5,.5,len(m)))*ST); SRC.append(np.full(len(m),2))   # open bare ground
GX,GY,SRC=[np.concatenate(v_) for v_ in(GX,GY,SRC)]
# few in the old town; bare = little canopy now
dt=np.minimum(np.hypot(GX+3400,GY-300),np.hypot(GX+2900,GY-600)); keep=np.clip((dt-450)/900,.10,1.)
ij=lambda x,y:(((E-y)/ST).round().astype(int).clip(0,N-1),((x+E)/ST).round().astype(int).clip(0,N-1))
r_,c_=ij(GX,GY); ok=(rg.random(len(GX))<keep)&(np.hypot(GX,GY)<5060)&free[r_,c_]&(C[r_,c_]<4); GX,GY,SRC=GX[ok],GY[ok],SRC[ok]; o=rg.permutation(len(GX)); GX,GY,SRC=GX[o],GY[o],SRC[o]; ng=len(GX); say('group places',ng)
KN=['coco','banana','areca','mango','jack','neem','teak']; share=np.array([.53,.16,.11,.08,.06,.04,.02]); size=np.array([3.0,2.3,2.4,1,1,1,1]); share_eff=np.array([1.0,1.05,1.05,1.25,1.35,1.3,1.3]); pk=share*share_eff/size; pk/=pk.sum(); gk=rg.choice(7,ng,p=pk)
cnt=np.where(gk==0,rg.choice([2,3,4,5],ng,p=[.38,.34,.18,.10]),np.where(gk==1,rg.choice([2,3,4],ng,p=[.6,.3,.1]),np.where(gk==2,rg.choice([2,3,4],ng,p=[.5,.35,.15]),1)))
I=np.repeat(np.arange(ng),cnt); first=np.concatenate([[True],I[1:]!=I[:-1]]); ang=rg.uniform(0,6.283,len(I)); rad=np.where(first,0,np.where(gk[I]==0,rg.uniform(1.9,3.8,len(I)),np.where(gk[I]==1,rg.uniform(1.0,2.0,len(I)),rg.uniform(1.0,2.2,len(I))))); x=GX[I]+rad*np.cos(ang); y=GY[I]+rad*np.sin(ang); kd=gk[I]; say('candidates',len(x))
# ---------------- the rules
r_,c_=ij(x,y); gap=house_gap(x,y); need=np.array([1.2,1.4,1.0,2.6,2.6,2.6,1.8])[kd]; drn=np.array([1.2,1.0,1.0,2.6,2.6,2.6,2.2])[kd]
RD=Roads(); de=np.concatenate([RD.near(x[k:k+300000],y[k:k+300000],10,14.)[4].min(1) for k in range(0,len(x),300000)])
q2=np.stack([x,y],1); dex=cKDTree(TX).query(q2,workers=-1,distance_upper_bound=8.)[0]; dpr=PT.query(q2,workers=-1,distance_upper_bound=4.)[0]; dwl=WLT.query(q2,workers=-1,distance_upper_bound=4.)[0]; drw=RW.query(q2,workers=-1,distance_upper_bound=5.)[0]; dpl=T.query(q2,workers=-1,distance_upper_bound=5.)[0]
WP=np.load(OUT+'wall_pieces.npz'); tt=np.linspace(0,1,9); WT=cKDTree(np.stack([(WP['px'][:,None]+(WP['qx']-WP['px'])[:,None]*tt).ravel(),(WP['py'][:,None]+(WP['qy']-WP['py'])[:,None]*tt).ravel()],1).astype(np.float32),balanced_tree=False,compact_nodes=False); dcw=WT.query(q2,workers=-1,distance_upper_bound=2.)[0]
low=kd==1
ok=free[r_,c_]&(np.hypot(x,y)<5070)&(gap>need)&(de>drn)&(DR[r_,c_]>.9)&(dex>np.where(low,1.6,2.4))&(dpr>np.where(low,1.0,.7))&(dcw>.45)&(low|((dwl>1.2)&(drw>np.where(kd>=3,3.0,1.8))&(dpl>2.5)))
say('allowed',int(ok.sum()))
# greedy spacing, whole groups at a time in random order
cell={}; acc=np.zeros(len(x),bool); total=0; start=np.flatnonzero(first); end=np.append(start[1:],len(x)); xl,yl,okl,kl=x.tolist(),y.tolist(),ok.tolist(),kd.tolist()
SPACE=[1.8,.9,1.0,4.5,4.5,4.0,2.8]
for a_,b_ in zip(start.tolist(),end.tolist()):
    got=[]
    for i in range(a_,b_):
        if not okl[i]: continue
        X,Y,k=xl[i],yl[i],kl[i]; cx,cy=int(X//5),int(Y//5); good=True
        for p in(cx-1,cx,cx+1):
            for q_ in(cy-1,cy,cy+1):
                for U,V,K in cell.get((p,q_),()):
                    m=max(SPACE[k],SPACE[K]) if (k!=K or k>=3) else SPACE[k]
                    if (X-U)**2+(Y-V)**2<m*m: good=False; break
                if not good: break
            if not good: break
        if good: cell.setdefault((cx,cy),[]).append((X,Y,k)); got.append(i)
    if got: acc[got]=True; total+=len(got)
    if total>=TARGET: break
x,y,kd=x[acc],y[acc],kd[acc]; gap,de=gap[acc],de[acc]; say('kept',len(x))
# ---------------- models as in a11
P='/Game/NorthernSky/Plants/'; TS=json.load(open(OUT+'tree_sizes.json')); t_=lambda k,i:(f'Trees/SM_T_{k}_{i}',TS[f'{k}_{i}']['h'])
AS=dict(coco=[t_('coco',i) for i in range(4)],banana=[(P+'SM_Part_banana2',3.2),(P+'SM_Part_banana',3.6)],areca=[t_('areca',0),t_('areca',1)],mango=[t_('mango',0),t_('mango',1)],jack=[t_('jack',0),t_('jack',1)],neem=[t_('neem',0),t_('neem',1)],teak=[t_('teak',0),t_('teak',1)])
FAR=dict(coco=430,banana=130,areca=290,mango=350,jack=350,neem=330,teak=340); HR=dict(coco=(8.5,16.5),banana=(2.6,4.2),areca=(6.5,11.5),mango=(5.,9.),jack=(5.,9.5),neem=(5.,9.),teak=(7.,11.5))
zz=map_coordinates(Z,[(E-y)/ST,(x+E)/ST],order=1,prefilter=False); L=[]
for k,nm in enumerate(KN):
    I=np.flatnonzero(kd==k); A=AS[nm]; h=rg.uniform(*HR[nm],len(I)); hs=np.array([q_[1] for q_ in A])
    pick=np.where(rg.random(len(I))<.8,0,1) if nm=='banana' else np.abs(np.log(h)[:,None]-np.log(hs)+rg.normal(0,.16,(len(I),len(A)))).argmin(1)
    for v,(mesh,ah) in enumerate(A):
        J=np.flatnonzero(pick==v)
        if not len(J): continue
        K=I[J]; s=np.clip(h[J]/ah,.45,1.7); s=np.clip(s,.72,1.28) if nm=='coco' else s; wd=s*rg.uniform(.88,1.14,len(K)) if nm!='coco' else rg.uniform(.86,1.1,len(K)); q=tilt(rg.uniform(0,6.283,len(K)),rg.normal(0,.035,len(K)),rg.normal(0,.035,len(K)))
        L.append(save(f'yt_{nm}_{v}',mesh,x[K],y[K],zz[K]-.08,q,np.stack([wd,wd,s],1),coll=0 if nm=='banana' else 1,shadow=1,df=0,far=FAR[nm],wind=38))
json.dump(L,open(OUT+'inst/pending_YardTrees.json','w'),indent=0)
say('trees',sum(q_['n'] for q_ in L),{nm:int((kd==k).sum()) for k,nm in enumerate(KN)})
r_,c_=ij(x,y); g2=house_gap(x,y)
say('CHECK trunks in a house:',int((g2<0).sum()),'closer than 1 m to a wall or window:',int((g2<.99).sum()),'within 0.9 m of a road:',int((de<.9).sum()),'on water/sports/compound:',int((WET[r_,c_]|SP[r_,c_]|CM[r_,c_]).sum()),'old town within 700 m of (-3400,300):',int((np.hypot(x+3400,y-300)<700).sum()))
