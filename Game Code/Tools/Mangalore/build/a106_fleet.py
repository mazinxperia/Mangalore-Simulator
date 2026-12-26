"""The second fleet on the parking places of the first one: every place keeps its spot, the models are the rebuilt ones (v2_*.glb), own colours, a little crooked as people park, glass as extra copies (see-through near, dark far), drivers in some autos, animals and things of the street.
-> inst/v2_*.bin, index groups Vehicles and Animals (old list kept as inst/vehicles_first_fleet.json). args: <pylib>"""
import sys,os; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]
from mlib import *; from a9_instances import index,quat; from roadfield import Roads; from scipy.spatial import cKDTree
D=OUT+'inst/'; rg=np.random.default_rng(2612); J=json.load(open(D+'index.json')); KEEP=D+'vehicles_first_fleet.json'
if not os.path.exists(KEEP): json.dump(J['Vehicles'],open(KEEP,'w'))
OLD=json.load(open(KEEP)); info=lambda n:json.load(open(OUT+f'v2_{n}.json')) if os.path.exists(OUT+f'v2_{n}.json') else dict(glass=1)
W,SI,GY,BK,RD,BL,BR,GO,GN,YE,CR,LB=(.66,.66,.64),(.40,.41,.42),(.12,.125,.13),(.012,.012,.013),(.29,.012,.013),(.014,.045,.18),(.13,.070,.040),(.36,.29,.19),(.014,.10,.045),(.58,.33,.02),(.56,.50,.38),(.10,.25,.40)
PAL=dict(swift=[(W,30),(SI,14),(GY,12),(RD,20),(BL,14),(BK,4),(GO,3)],alto=[(W,40),(SI,22),(GY,10),(RD,12),(BL,8),(GO,4),(GN,4)],honda_city=[(W,38),(SI,20),(GY,12),(BK,10),(RD,8),(BR,8)],duster=[(W,34),(SI,18),(GY,14),(BR,16),(BK,8),(RD,6)],landcruiser=[(W,52),(BK,20),(SI,14),(GO,8)],audi=[(W,40),(BK,24),(GY,16),(BL,12)],carry=[(W,62),(SI,12),(GN,8),(BL,8),(CR,10)],ambassador=[(W,58),(CR,20),(BK,14),(LB,8)],minitruck=[(W,58),(BL,14),(RD,10),(SI,10),(CR,8)],bus=[(W,34),(LB,16),(BL,14),(RD,14),(GN,8),(CR,14)],
 ola=[(BK,20),(W,18),(GY,18),(BL,16),(RD,14),(SI,8),(YE,6)],vespa=[(LB,18),(GN,14),(W,16),(GY,18),(RD,14),(CR,12),(SI,8)],scooter_v=[(LB,20),(W,20),(RD,16),(GY,16),(GN,14),(CR,14)],pulsar=[(BK,40),(RD,22),(BL,20),(GY,18)],jawa=[(RD,40),(BK,34),(GN,14),(BL,12)],bic_v=[(BK,40),(RD,20),(BL,20),(GN,20)],lorry=None,jcb=None,auto=None)
def rows(q): return np.fromfile(D+q['file']+'.bin','<f4').reshape(-1,10+q['cd'])[:,:10]
P={q['file'][4:]:rows(q) for q in OLD}; pool=lambda *k:np.concatenate([P[a] for a in k if a in P]); NEW={}
def share(A,**s):      # splits the places by chance
    n=list(s); p=np.array([s[k] for k in n],float); c=rg.choice(len(n),len(A),p=p/p.sum())
    for i,k in enumerate(n): NEW.setdefault(k,[]).append(A[c==i])
for k in('swift','alto','honda_city','duster','landcruiser','audi','bus'): NEW[k]=[P[k]]
NEW['auto']=[pool('auto_black','auto')]; NEW['minitruck']=[P['mini_truck']]; share(P['nano'],carry=.64,ambassador=.36); share(P['lorry'],lorry=.80,jcb=.20)
two=pool('bike_gd_scooter_green','bike_gd_scooter_pale','bike_gd_scooter_blue','bike_gd_rest','vespa_scooter_blue','vespa_scooter_green','vespa_scooter_lightblue','vespa_scooter_pale'); share(two,ola=.50,vespa=.26,scooter_v=.24); share(pool('bike_red','bike_rx'),pulsar=.50,jawa=.20,old_rx=.30); NEW['bic_v']=[pool('bicycle_bicycle_cruiser','bicycle_bicycle_red','bicycle_bicycle_blue')]
G=[]; tot={}; J2={}
def put(name,mesh,A,cd=None,**o): B=A if cd is None else np.c_[A,cd]; B.astype('<f4').tofile(D+name+'.bin'); G.append(dict(file=name,mesh=mesh,n=len(A),cd=0 if cd is None else cd.shape[1],**o)); return A
for k,L in NEW.items():
    A=np.concatenate(L).copy(); n=len(A)
    if not n: continue
    A[:,7:10]=1.
    if k=='old_rx':
        q=next(q for q in OLD if q['file']=='veh_bike_rx'); C=np.array([c for c,_ in [(BK,0),(RD,0),(BL,0),(GN,0)]])[rg.integers(0,4,n)]; put('v2_old_rx',q['mesh'],A,C,coll=1,shadow=1,far=200); tot[k]=n; continue
    bike=k in('ola','vespa','scooter_v','pulsar','jawa','bic_v'); j=np.radians(rg.normal(0,5. if bike else 2.2,n)); q=quat(j); a,b=A[:,3:7].copy(),q      # a small turn on top of the old one (about the vertical)
    A[:,3:7]=np.stack([a[:,3]*b[:,0]+a[:,0]*b[:,3]+a[:,1]*b[:,2]-a[:,2]*b[:,1],a[:,3]*b[:,1]-a[:,0]*b[:,2]+a[:,1]*b[:,3]+a[:,2]*b[:,0],a[:,3]*b[:,2]+a[:,0]*b[:,1]-a[:,1]*b[:,0]+a[:,2]*b[:,3],a[:,3]*b[:,3]-a[:,0]*b[:,0]-a[:,1]*b[:,1]-a[:,2]*b[:,2]],1); A[:,3:7]/=np.linalg.norm(A[:,3:7],axis=1)[:,None]
    C=np.full((n,3),-1.)
    if PAL.get(k): c=np.array([c for c,_ in PAL[k]]); w=np.array([w for _,w in PAL[k]],float); C=c[rg.choice(len(c),n,p=w/w.sum())]*rg.uniform(.86,1.08,(n,1))
    far=220 if bike else 480 if k in('bus','lorry') else 420; m=f'Cars2/SM_V2_{k}'; put('v2_'+k,m,A,C,coll=1,shadow=1,far=far); tot[k]=n
    if info(k)['glass'] or k=='auto': put(f'v2_{k}_glass',m+'_Glass',A,None,coll=0,shadow=0,far=62 if not bike else 40); put(f'v2_{k}_glassfar',m+'_GlassFar',A,None,coll=0,shadow=0,far=far,mind=56 if not bike else 36)
    if k=='auto': J2['auto']=A
# drivers who wait in their auto: sitting people, feet on the floor of the cabin
A=J2['auto']; sel=rg.random(len(A))<.16; A=A[sel]; yaw=2*np.arctan2(A[:,5],A[:,6]); S=[q for q in J['People'] if q['file'] in('pp_P1_sit','pp_P4_sit','pp_P3_sit')]; c=rg.integers(0,max(len(S),1),len(A))
for i,q in enumerate(S):
    B=A[c==i]; y=yaw[c==i]; o=np.zeros((len(B),10),'f4'); o[:,0]=B[:,0]+np.cos(y)*26.; o[:,1]=B[:,1]+np.sin(y)*26.; o[:,2]=B[:,2]+34.; h=(y-np.pi/2)/2; o[:,5]=np.sin(h); o[:,6]=np.cos(h); o[:,7:]=1.; put('v2_driver_'+q['file'][3:],q['mesh'],o,np.c_[np.zeros(len(B)),np.random.default_rng(i).random(len(B))] if q['cd'] else None,coll=0,shadow=1,far=90)
index('Vehicles',G); print(tot)
# ---- animals: cows at the edge of quiet roads and on grass, dogs asleep and awake near stalls, crows by the rubbish, cats on walls' feet, hens at old houses
q0=np.load(OUT+'road_samples.npz',allow_pickle=True); X,Y,NX,NY,HW,CL=[q0[k] for k in('x','y','nx','ny','hw','c')]; BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool); CM=np.load(OUT+'compound.npy'); Z=np.load(OUT+'ground.npy',mmap_mode='r'); RD=Roads(); obs=[]
for g,r in dict(Vehicles=1.3,People=.5,Poles=.4,Life=1.2,Trees=.6,Clutter=.4,Street=.4).items():
    for f in json.load(open(D+'index.json')).get(g,[]):
        if 'glass' in f['file'] or 'driver' in f['file'] or 'leaves' in f['file']: continue
        a=np.fromfile(D+f['file']+'.bin','<f4').reshape(-1,10+f['cd']); obs.append(np.c_[a[:,0]/100,-a[:,1]/100,np.full(len(a),r)])
O=np.concatenate(obs); T=cKDTree(O[:,:2]); G=[]; used=[]
gr=lambda x,y:np.asarray(Z[np.clip(((E-y)/ST).round().astype(int),0,8128),np.clip(((x+E)/ST).round().astype(int),0,8128)],float)
TRS=cKDTree(np.c_[X,Y]); WID=HW+np.maximum(q0['fL'],q0['fR']).clip(0,4)+.2
def h(x,y): a=RD.near(x,y,16); z=RD.height(a[0],a[2],a[3],a[4],a[1],.018,x,y); g=gr(x,y); d,i=TRS.query(np.c_[x,y]); return np.where((d<WID[i])&(np.abs(z-g)<1.2),z,g)      # on the road and its footpath the road counts, beside it the ground
def spots(n,sel,lo,hi,rad):      # n places beside the roads that fit sel, lo..hi metres off the edge
    k=rg.permutation(np.flatnonzero(sel)); o=[]
    for j in k:
        if len(o)>=n: break
        s=1 if rg.random()<.5 else -1; f=HW[j]+rg.uniform(lo,hi); x,y=X[j]+s*NX[j]*f,Y[j]+s*NY[j]*f
        if BR[int(np.clip((y+E)*2,0,BR.shape[0]-1)),int(np.clip((x+E)*2,0,BR.shape[1]-1))] or CM[int(np.clip((E-y)/ST,0,CM.shape[0]-1)),int(np.clip((x+E)/ST,0,CM.shape[1]-1))]: continue
        if any(np.hypot(O[i,0]-x,O[i,1]-y)<O[i,2]+rad for i in T.query_ball_point((x,y),2.5)): continue
        if any(abs(a-x)+abs(b-y)<rad*1.5 for a,b in used[-60:]): continue
        o.append((x,y)); used.append((x,y))
    return np.array(o)
near=np.hypot(X,Y)<4600; quiet=near&np.isin(CL,[5,6,7,8,9,10,11,12]); shops=near&np.isin(CL,[2,3,4,5])
def an(name,mesh,Q,sc=(.9,1.1),sink=0.,far=130,coll=1,tint=None):
    if not len(Q): return
    n=len(Q); s=rg.uniform(*sc,n); A=np.zeros((n,10)); A[:,0]=Q[:,0]*100; A[:,1]=-Q[:,1]*100; A[:,2]=(h(Q[:,0],Q[:,1])-sink)*100; A[:,3:7]=quat(rg.uniform(0,2*np.pi,n)); A[:,7:]=s[:,None]; A.astype('<f4').tofile(D+name+'.bin'); G.append(dict(file=name,mesh=mesh,n=n,cd=0,coll=coll,shadow=1,far=far)); print(name,n)
an('an_zebu','Cars2/SM_V2_zebu',spots(150,quiet,.3,3.5,1.6),far=220); an('an_cow','Cars2/SM_V2_cow_f',spots(70,quiet,1.,5.,1.6),far=220)
an('an_dog','Cars2/SM_V2_dog',spots(150,shops|quiet,-.6,1.2,.7),(.95,1.25)); an('an_dog_sit','Cars2/SM_V2_dog_shiba',spots(240,shops|quiet,-.5,1.5,.7),(.95,1.2)); an('an_cat','Cars2/SM_V2_cat',spots(110,quiet,.4,2.5,.5),(.95,1.15),far=70)
an('an_hen','Cars2/SM_V2_chicken',spots(220,quiet,.6,4.,.35),(.8,1.05),far=70); an('an_crow','Cars2/SM_V2_crow',spots(700,shops|quiet,-1.2,2.5,.35),(.85,1.05),far=80,coll=0)
index('Animals',G)
