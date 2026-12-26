"""Things on the streets: parked autos, scooters, cars, buses; stalls with umbrellas, bus stops, fallen leaves, manholes, potholes with water, rubbish. -> glb/life.glb, inst Vehicles, Life, Potholes"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from kit import MB; from a9_instances import save,index,quat,tilt; from roadfield import Roads; from scipy.spatial import cKDTree; import colorsys
rg=np.random.default_rng(81); RD=Roads(); q0=np.load(OUT+'road_samples.npz',allow_pickle=True); q={k:q0[k] for k in q0.files}; X,Y,NX,NY,HW,C,SL,SF=[q[k] for k in('x','y','nx','ny','hw','c','slope','surf')]; TX,TY=NY,-NX; Z=np.load(OUT+'ground.npy'); DR=np.load(OUT+'droad.npy').astype(np.float32); CM=np.load(OUT+'compound.npy'); WET=np.unpackbits(np.load(OUT+'wetmask.npy'),count=N*N).reshape(N,N).astype(bool); BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool)
def ij(x,y): return ((E-y)/ST).round().astype(int).clip(0,N-1),((x+E)/ST).round().astype(int).clip(0,N-1)
def zg(x,y): r,c=((E-y)/ST).clip(0,N-1.01),((x+E)/ST).clip(0,N-1.01); i,j=r.astype(int),c.astype(int); a,b=r-i,c-j; return (Z[i,j]*(1-b)+Z[i,j+1]*b)*(1-a)+(Z[i+1,j]*(1-b)+Z[i+1,j+1]*b)*a
def grad(x,y,e=.9): return (zs(x+e,y)-zs(x-e,y))/(2*e),(zs(x,y+e)-zs(x,y-e))/(2*e)
def zs(x,y):
    """height of what you stand on: road surface or ground"""
    ii,ok,t,l,de=RD.near(x,y,16); h=RD.height(ii,t,l,de,ok,.018,x,y); d=de.min(1); f=np.where(t>0,q['fL'][ii],q['fR'][ii]); w=(ok&(de<f)&(de>0)).any(1); return np.where(d<=0,h,np.where(w,h+.16,zg(x,y)))
def clear(x,y,r=1.):
    o=np.ones(len(x),bool)
    for a in(0,1.57,3.14,4.71,None): u,v=(x,y) if a is None else (x+r*math.cos(a),y+r*math.sin(a)); o&=~BR[((v+E)*2).astype(int).clip(0,20319),((u+E)*2).astype(int).clip(0,20319)]; i,j=ij(u,v); o&=~CM[i,j]&~WET[i,j]
    return o
inb=(np.hypot(X,Y)<4980)&~q['br']; _p=np.load(OUT+'plan.npz'); P={k:_p[k] for k in _p.files}; sh=np.isin(P['kind'],['shop','office'])&(P['arch']>=0); ST_=cKDTree(np.stack([P['x'][sh],P['y'][sh]],1)); d,_=ST_.query(np.stack([X,Y],1),distance_upper_bound=60.); nearshop=d<17; HT_=cKDTree(np.stack([P['x'][P['arch']>=0],P['y'][P['arch']>=0]],1)); dh,_=HT_.query(np.stack([X,Y],1),distance_upper_bound=60.); homes=dh<24
V={}; taken=[]
def addv(k,x,y,yaw,r):
    gx,gy=grad(x,y); V.setdefault(k,[]).append(np.stack([x,y,zs(x,y),yaw,gx,gy],1)); taken.append(np.stack([x,y,np.full(len(x),r)],1))
def free(x,y,r):
    o=clear(x,y,r*.7)
    if taken: T=np.concatenate(taken); t=cKDTree(T[:,:2]); dd,j=t.query(np.stack([x,y],1)); o&=dd>r+T[j,2]
    k=np.zeros(len(x),bool); t=cKDTree(np.stack([x,y],1)); drop=set()
    for a,b in t.query_pairs(2*r): 
        if a not in drop: drop.add(b)
    k[list(drop)]=True; return o&~k
def along(n,m,off,jit=.25,side=None):
    j=np.flatnonzero(m); j=rg.choice(j,min(n,len(j)),replace=False); s=np.where(rg.random(len(j))<.5,1,-1) if side is None else np.full(len(j),side); s=np.where(q['opp'][j],1,s); f=np.where(s>0,q['fL'][j],q['fR'][j]); o=HW[j]+f*0+off+rg.uniform(-jit,jit,len(j)); return X[j]+s*NX[j]*o,Y[j]+s*NY[j]*o,np.arctan2(TY[j],TX[j]),s,j
# buses at the kerb, lorries, cars, autos, two wheelers
main=np.isin(C,[0,1,2])&inb; mid=np.isin(C,[1,2,3])&inb; lane=np.isin(C,[4,5,7,8])&inb&(HW>1.7)
def put(names,prob,n,m,off,r,jit=.2,turn=.05):
    x,y,a,s,j=along(n,m,off,jit); o=free(x,y,r); x,y,a,s=x[o],y[o],a[o],s[o]; yw=a+np.where(s<0,math.pi,0)*1.+rg.normal(0,turn,len(x)); w=rg.choice(len(names),len(x),p=np.array(prob)/sum(prob)); [addv(nm,x[w==i],y[w==i],yw[w==i],r) for i,nm in enumerate(names) if (w==i).any()]
CARS=(['swift','alto','honda_city','duster','nano','landcruiser','audi'],[30,26,16,12,8,5,3])
put(['bus'],[1],170,main&nearshop&(HW>3.6),-1.55,6.); put(['lorry','mini_truck'],[.35,.65],420,mid&(HW>2.8),-1.35,4.4); put(['auto_black','auto'],[.7,.3],1500,mid&nearshop,-1.0,1.9,.15,.08); put(*CARS,2600,mid&nearshop&(HW>2.7),-1.15,2.8); put(*CARS,2300,lane&homes,.95,2.7,.25,.06); put(['auto_black','auto'],[.7,.3],650,lane&homes,.75,1.8)
# auto stands: rows of autos near junctions
x,y,a,s,j=along(110,np.isin(C,[1,2,3])&inb&nearshop&(HW>2.7),-1.0); 
for k in range(5): xx,yy=x+np.cos(a)*3.15*k,y+np.sin(a)*3.15*k; o=free(xx,yy,1.45)&(np.abs(RD.near(xx,yy,6)[4].min(1)+1.)<.9); nm='auto_black' if k%3 else 'auto'; addv(nm,xx[o],yy[o],(a+np.where(s<0,math.pi,0))[o],1.4)
# scooters and bikes stand side by side in front of shops
B=['bike_gd','vespa','bike_red','bike_rx']; x,y,a,s,j=along(1500,np.isin(C,[1,2,3,4,5])&inb&nearshop,.45,.1); n=rg.integers(2,9,len(x))
for k in range(8): m=k<n; xx,yy=x[m]+np.cos(a[m])*.78*k,y[m]+np.sin(a[m])*.78*k; o=free(xx,yy,.38); yw=a[m]+s[m]*(math.pi/2-.5)+rg.normal(0,.09,m.sum()); w=rg.choice(4,m.sum(),p=[.34,.36,.12,.18]); [addv(B[i],xx[o&(w==i)],yy[o&(w==i)],yw[o&(w==i)],.36) for i in range(4) if (o&(w==i)).any()]
put(B+['bicycle'],[.3,.34,.1,.16,.1],1700,lane&homes,.55,.9,.2,.3)
# in the yards behind the gate
_q=np.load(OUT+'plots.npz'); L=_q['has']&(_q['gw']>3)&(rg.random(len(_q['has']))<.24)&(_q['F']>4.4); c_,s_=np.cos(_q['yaw'][L]),np.sin(_q['yaw'][L]); u,v=_q['gx'][L],_q['y0'][L]+2.9; x,y=_q['X'][L]+u*c_-v*s_,_q['Y'][L]+u*s_+v*c_; o=clear(x,y,1.2)&(np.hypot(x,y)<4980); w=rg.choice(7,len(x),p=np.array(CARS[1])/100.); [addv(CARS[0][i],x[o&(w==i)],y[o&(w==i)],_q['yaw'][L][o&(w==i)]+math.pi/2*np.where(rg.random((o&(w==i)).sum())<.5,1,-1),2.4) for i in range(7)]
VZ=dict(alto=.04,audi=.08,auto=0,auto_black=.10,bicycle=.02,bike_gd=0,bike_red=0,bike_rx=.02,bus=0,duster=.14,honda_city=.02,landcruiser=.05,lorry=0,mini_truck=0,nano=.07,swift=.09,vespa=.01); FARV=dict(bus=480,lorry=420,mini_truck=330); I=[]; NWAY=0; RS=np.stack([X,Y],1)[::2]; RT_=cKDTree(RS); DIM=dict(alto=(3.5,1.8),audi=(4.6,2.1),auto=(2.7,1.4),auto_black=(2.7,1.5),bicycle=(1.8,.6),bike_gd=(2.,.7),bike_red=(2.,.9),bike_rx=(2.1,.9),bus=(10.6,2.6),duster=(4.3,2.),honda_city=(4.6,2.),landcruiser=(5.,2.3),lorry=(7.2,3.),mini_truck=(4.3,2.2),nano=(3.1,2.),swift=(3.8,1.9),vespa=(1.8,.8))
def inway(A,L,W):
    q_=RT_.query_ball_point(A[:,:2],L/2+1.2); o=np.zeros(len(A),bool)
    for i,j in enumerate(q_):
        if j: d=RS[j]-A[i,:2]; c,s=math.cos(A[i,3]),math.sin(A[i,3]); u=np.abs(d[:,0]*c+d[:,1]*s); v=np.abs(-d[:,0]*s+d[:,1]*c); o[i]=((u<L/2+.25)&(v<W/2+.42)).any()
    return o
for k,A in V.items(): A=np.concatenate(A); w_=inway(A,*DIM[k]); NWAY+=int(w_.sum()); A=A[~w_]; i,j=ij(A[:,0],A[:,1]); g=np.clip(A[:,4:],-.3,.3); I.append(save('veh_'+k,'/Game/NorthernSky/Vehicles/SM_Part_'+k,A[:,0],A[:,1],A[:,2]+VZ[k],tilt(A[:,3],g[:,0],g[:,1]),1.,coll=1,shadow=1,df=0,far=FARV.get(k,150 if ('bike' in k or k in('vespa','bicycle')) else 260)))
index('Vehicles',I); print('vehicles in the way taken out',NWAY); print({q_['file'][4:]:q_['n'] for q_ in I})
# ---------------------------------------------------------------- small shapes
from street_shapes import life_glb                                               # stalls, bus stop, rubbish, leaves, covers, potholes
BL_=life_glb(OUT+'glb/life.glb',OUT+'potholes_shape.json'); H=np.load(OUT+'potholes.npz'); p,pz,gx,gy=H['p'],H['z'],H['gx'],H['gy']; I=[]; wet=(np.hypot(gx,gy)<.045)|(rg.random(len(p))<.25)
for v in range(len(BL_)): k=p[:,4].astype(int)==v; Q=tilt(p[k,3],gx[k],gy[k]); s=p[k,2]; S3=np.stack([s,s,np.clip(s*1.5,.5,1.1)],1); I.append(save(f'pothole_{v:02d}',f'Life/SM_Pothole_{v:02d}',p[k,0],p[k,1],pz[k],Q,S3,coll=1,shadow=0,far=140)); w=k&wet; I.append(save(f'potwater_{v:02d}',f'Life/SM_Pothole_Water_{v:02d}',p[w,0],p[w,1],pz[w],tilt(p[w,3],gx[w]*.4,gy[w]*.4),np.stack([p[w,2],p[w,2],np.clip(p[w,2]*1.5,.5,1.1)],1),coll=0,shadow=0,far=140))
index('Potholes',I); print('potholes',len(p),'with water',wet.sum())
# ---------------------------------------------------------------- where they go
I=[]
def place(name,mesh,x,y,yaw,s=1.,dz=0.,lean=True,**o): g=grad(x,y,.6) if lean else (0*x,0*x); I.append(save(name,'Life/'+mesh,x,y,zs(x,y)+dz,tilt(yaw,*g),s,**o))
def ground_only(x,y,yaw): return x,y,yaw
mk=[(-1290,170),(-2850,640),(-3300,330),(-3450,60),(-2700,430),(-500,640),(-1480,980),(-2650,1500),(-3000,900)]; md=np.min([np.hypot(X-a,Y-b) for a,b in mk],0); x,y,a,s,j=along(520,np.isin(C,[1,2,3,4,5])&inb&((md<330)|(nearshop&(rg.random(len(X))<.12))),.95,.2); o=free(x,y,1.1)&(RT_.query(np.stack([x,y],1))[0]>1.75); x,y,a,s=x[o],y[o],a[o],s[o]; taken.append(np.stack([x,y,x*0+1.1],1)); w=rg.integers(6,size=len(x)); yw=a+np.where(s>0,0,math.pi)
for i in range(6): k=w==i; place(f'stall_{i}',f'SM_Stall_{i}',x[k],y[k],yw[k],coll=1,shadow=1,far=220,lean=False)
bs=[ll2xy(np.array([r[0],r[1]])) for r in pq('infrastructure',"select (bbox.xmin+bbox.xmax)/2,(bbox.ymin+bbox.ymax)/2 from $T where class='bus_stop'")]; T=cKDTree(np.stack([X[main],Y[main]],1)); mi=np.flatnonzero(main); B_=[]
for bx,by in bs:
    d,j=T.query((bx,by)); 
    if d>40: continue
    j=mi[j]; s=1 if (bx-X[j])*NX[j]+(by-Y[j])*NY[j]>=0 else -1; f=q['fL'][j] if s>0 else q['fR'][j]; o=HW[j]+max(f*.5,1.35); B_.append((X[j]+s*NX[j]*o,Y[j]+s*NY[j]*o,math.atan2(TY[j],TX[j])+(0 if s>0 else math.pi)))
x,y,a,s,j=along(90,main&nearshop,1.4,.1); B_+=list(zip(x,y,a+np.where(s>0,0,math.pi))); B_=np.array(B_); o=free(B_[:,0],B_[:,1],3.)&(RT_.query(B_[:,:2])[0]>2.3); B_=B_[o]; place('bus_stop','SM_Bus_Stop',*B_.T,coll=1,shadow=1,far=360,lean=False); print('stalls',len(w),'bus stops',len(B_))
x,y,a,s,j=along(1500,np.isin(C,[2,3,4,5,7,8])&inb&homes,.9,.3); o=clear(x,y,.6); w=rg.integers(3,size=len(x)); [place(f'heap_{i}',f'SM_Heap_{i}',x[o&(w==i)],y[o&(w==i)],a[o&(w==i)],rg.uniform(.6,1.3,((o&(w==i)).sum(),1))*np.ones((1,3)),dz=-.02,coll=0,shadow=1,far=110) for i in range(3)]
chm=np.load(OUT+'chm.npy',mmap_mode='r'); r_,c__=ij(X,Y); from scipy.ndimage import maximum_filter; CH=maximum_filter(np.asarray(chm),7); under=CH[r_,c__]>4
for nm,ms,n,off,far in(('leaves_edge','SM_Leaves_Edge',16000,-1.02,75),('leaves_all','SM_Leaves_All',9000,-.4,75)):
    x,y,a,s,j=along(n,inb&under&(HW>1.2)&(SF<3),off,.12 if off<-1 else 1.2); o=(RD.near(x,y,6)[4].min(1)<-.9); x,y,a,s=x[o],y[o],a[o],s[o]; place(nm,ms,x,y,a-np.where(s>0,math.pi/2,-math.pi/2)*1.+rg.normal(0,.1,len(x)) if off<-1 else rg.uniform(0,6.28,len(x)),rg.uniform(.75,1.2,(len(x),1))*np.ones((1,3)),dz=.013,coll=0,shadow=0,far=far)
x,y,a,s,j=along(1900,inb&np.isin(C,[1,2,3,5])&(HW>1.7),-1.3,.9); o=RD.near(x,y,6)[4].min(1)<-.6; w=rg.integers(3,size=len(x)); [place(f'manhole_{i}',f'SM_Manhole_{i}',x[o&(w==i)],y[o&(w==i)],a[o&(w==i)],dz=.009,coll=0,shadow=0,far=90) for i in range(3)]
x,y,a,s,j=along(3600,inb&(SF==0)&(HW>1.7),-1.6,1.1); o=RD.near(x,y,6)[4].min(1)<-1.25; place('tar_patch','SM_Tar_Patch',x[o],y[o],a[o]+rg.integers(4,size=o.sum())*math.pi/2,rg.uniform(.5,1.05,(o.sum(),1))*np.ones((1,3)),dz=.007,coll=0,shadow=0,far=130); index('Life',I); say('ALLDONE')
