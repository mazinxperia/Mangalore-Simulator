"""Driving lanes for the moving traffic (Source/NorthernSkyCity/MGTraffic.cpp): keep left, every road from trunk to residential, curves through the junctions, heights from the road meshes and the old highway deck, stops of the buses; parked vehicles that stand in a lane go out.
-> life/lanes.npz, inst lists of Vehicles without the ones in the way. args: <pylib> [look]"""
import sys,os; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from roadfield import Roads; from scipy.spatial import cKDTree; from collections import defaultdict
os.makedirs(OUT+'life',exist_ok=True); R=np.load(OUT+'roads.npz',allow_pickle=True); X,Y,Z,I,off,C,hw,sh,NX,NY,ow,CL,LVL=[R[k] for k in('X','Y','Z','I','off','C','hw','sh','NX','NY','ow','CL','LVL')]; CL=list(CL)
drop=set(json.load(open(OUT+'drop_segs.json'))) if os.path.exists(OUT+'drop_segs.json') else set(); V0=dict(trunk=13.,primary=10.,secondary=9.,tertiary=7.8,unclassified=6.,residential=5.4); use=[s for s in range(len(C)) if CL[C[s]] in V0 and s not in drop and off[s+1]-off[s]>1]
cnt=np.zeros(len(X),int)
for s in use: i=I[off[s]:off[s+1]]; np.add.at(cnt,i,2); cnt[i[0]]-=1; cnt[i[-1]]-=1
L=[]      # directed lanes: node a, node b, points (x,y), z, class, speed
def smooth(P,k=2):
    for _ in range(k): Q=P.copy(); Q[1:-1]=.25*P[:-2]+.5*P[1:-1]+.25*P[2:]; P=Q
    return P
def resample(P,d=3.):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; n=max(2,int(round(s[-1]/d))+1); t=np.linspace(0,s[-1],n); return np.stack([np.interp(t,s,P[:,k]) for k in range(P.shape[1])],1)
for s in use:
    a,b=off[s],off[s+1]; i=I[a:b]; cut=[0]+[k for k in range(1,b-a-1) if cnt[i[k]]>2]+[b-a-1]
    for p,q in zip(cut,cut[1:]):
        k=np.arange(a+p,a+q+1); P=np.stack([X[I[k]]+NX[k]*sh[k],Y[I[k]]+NY[k]*sh[k],Z[I[k]],hw[k]],1); l=np.hypot(*np.diff(P[:,:2],axis=0).T).sum()
        if l<4: continue
        P=resample(P); h=float(np.median(P[:,3])); big=CL[C[s]] in('trunk','primary','secondary'); two=ow[s] and h>3.1
        for d in((1,) if ow[s] else (1,-1)):
            Q=P if d==1 else P[::-1]; t=np.gradient(Q[:,:2],axis=0); t/=np.maximum(np.hypot(*t.T),1e-6)[:,None]; lf=np.stack([-t[:,1],t[:,0]],1)      # left of the way, x east y north
            for o in((.46,-.46) if two else (0.,) if ow[s] else (min(.5,1.75/h) if h>2.4 else .30,)):
                W=np.c_[Q[:,:2]+lf*(o*Q[:,3])[:,None],Q[:,2]]; W=smooth(W); L.append(dict(a=int(I[k[0]] if d==1 else I[k[-1]]),b=int(I[k[-1]] if d==1 else I[k[0]]),P=W,c=int(C[s]),v=V0[CL[C[s]]],seg=s,o=o))
say('lanes',len(L),'km',round(sum(np.hypot(*np.diff(l['P'][:,:2],axis=0).T).sum() for l in L)/1000,1))
# shorten the ends at real junctions, so the curve through the junction has room
deg=defaultdict(set)
for l in L: deg[l['a']].add(l['b']); deg[l['b']].add(l['a'])
def trim(l,e0,e1):
    P=l['P']; s=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; T=s[-1]; k=min(1.,.55*T/max(e0+e1,1e-6)) if e0+e1>0 else 0; t=np.linspace(e0*k,T-e1*k,max(2,int((T-(e0+e1)*k)/3)+1)); l['P']=np.stack([np.interp(t,s,P[:,q]) for q in range(3)],1)
wide=defaultdict(float)
for l in L:
    for n in(l['a'],l['b']): wide[n]=max(wide[n],float(np.median(hw[off[l['seg']]:off[l['seg']+1]])))
for l in L: trim(l,*[(wide[n]+3.5 if len(deg[n])>2 else 1.) for n in(l['a'],l['b'])])
out=defaultdict(list); [out[l['a']].append(i) for i,l in enumerate(L)]; n0=len(L); nxt=[[] for _ in L]; J=[-1]*n0; hd=lambda P:np.arctan2(P[1,1]-P[0,1],P[1,0]-P[0,0])
for i in range(n0):
    l=L[i]; e=hd(l['P'][-2:]); cand=[]
    for k in out[l['b']]:
        m=L[k]
        if m['b']==l['a'] and m['seg']==l['seg']: continue
        tu=(hd(m['P'][:2])-e+np.pi)%(2*np.pi)-np.pi
        if abs(tu)<2.45: cand.append((k,tu))
    same=defaultdict(list); [same[(L[k]['seg'],L[k]['b'])].append((k,tu)) for k,tu in cand]
    for q in same.values():      # two lanes: stay in the own one
        k,tu=min(q,key=lambda z:abs(L[z[0]]['o']-l['o'])); m=L[k]; A,B=l['P'][-1],m['P'][0]; ta=l['P'][-1]-l['P'][-2]; tb=m['P'][1]-m['P'][0]; ta/=max(np.linalg.norm(ta),1e-6); tb/=max(np.linalg.norm(tb),1e-6); D=np.linalg.norm(B-A)
        if D>45: continue
        t=np.linspace(0,1,max(3,int(D/1.6)+2))[:,None]; q_=D*.40; c=A*(1-t)**3+3*(A+ta*q_)*t*(1-t)**2+3*(B-tb*q_)*t*t*(1-t)+B*t**3; nxt[i].append(len(L)); L.append(dict(P=c,c=max(l['c'],m['c']),v=max(3.6,min(l['v'],m['v'],9.-3.6*abs(tu)))if abs(tu)>.35 else min(l['v'],m['v']),seg=-1,to=k)); J.append(l['b'] if len(deg[l['b']])>2 else -1); nxt.append([k])
say('with curves',len(L),'ends',sum(not n for n in nxt[:n0]))
# exact heights: road surface where the road tiles are, the deck where the old highway is
P=np.concatenate([l['P'] for l in L]); RD=Roads(); ii,ok,t,l_,de=RD.near(P[:,0],P[:,1],16); z=RD.height(ii,t,l_,de,ok,.018,P[:,0],P[:,1]); on=de.min(1)<1.; zz=np.where(on&(abs(z-P[:,2])<3.5),z,np.nan)
b=open(OUT+'glb/oldhw.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); base=28+n
def arr(i,k): q=j['accessors'][i]; v=j['bufferViews'][q['bufferView']]; t={5126:'<f4',5125:'<u4',5123:'<u2'}[q['componentType']]; return np.frombuffer(b,t,q['count']*k,base+v.get('byteOffset',0)+q.get('byteOffset',0)).reshape(-1,k)
G_=[]
for m in j['meshes']:
    for p in m['primitives']:
        if j['materials'][p['material']]['name']!='Road_Highway' and not('Deck' in m['name']): continue
        V=arr(p['attributes']['POSITION'],3)[:,[0,2,1]]*[1,-1,1]; q=V[arr(p['indices'],1).ravel().reshape(-1,3)].astype(float); c=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); G_.append(q[c[:,2]>.7*np.linalg.norm(c,axis=1)])
G_=np.concatenate(G_); H=defaultdict(list)
for i,q in enumerate(G_):
    for a in range(int(q[:,0].min()//8),int(q[:,0].max()//8)+1):
        for c in range(int(q[:,1].min()//8),int(q[:,1].max()//8)+1): H[a,c].append(i)
nd=0
for i in np.flatnonzero(np.isnan(zz)|(de.min(1)>-.2)):
    c=H.get((int(P[i,0]//8),int(P[i,1]//8)))
    if not c: continue
    q=G_[c]; a,b_,c_=q[:,0],q[:,1],q[:,2]; d=(b_[:,1]-c_[:,1])*(a[:,0]-c_[:,0])+(c_[:,0]-b_[:,0])*(a[:,1]-c_[:,1]); d=np.where(abs(d)<1e-9,1e-9,d); u=((b_[:,1]-c_[:,1])*(P[i,0]-c_[:,0])+(c_[:,0]-b_[:,0])*(P[i,1]-c_[:,1]))/d; v=((c_[:,1]-a[:,1])*(P[i,0]-c_[:,0])+(a[:,0]-c_[:,0])*(P[i,1]-c_[:,1]))/d; k=(u>=-.01)&(v>=-.01)&(u+v<=1.01)
    if k.any(): h=(u*a[:,2]+v*b_[:,2]+(1-u-v)*c_[:,2])[k]; h=h[abs(h-P[i,2]).argmin()]; (abs(h-P[i,2])<4) and (zz.__setitem__(i,h),nd:=nd+1)
fr=np.r_[0,np.cumsum([len(l['P']) for l in L])]; bad=np.zeros(len(L),bool)
for i,l in enumerate(L):
    z=zz[fr[i]:fr[i+1]]; g=np.isfinite(z); s=np.arange(len(z)); bad[i]=g.mean()<.5
    if not bad[i]: z=np.interp(s,s[g],z[g]); l['P'][:,2]=z+.01; bad[i]=abs(np.diff(z)).max()/max(np.hypot(*np.diff(l['P'][:,:2],axis=0).T).min(),.3)>.45
say('points on the old deck',nd,'lanes without good height',int(bad.sum()),'of them trunk',sum(1 for i in range(n0) if bad[i] and L[i]['c']==0))
keep=~bad
for i in range(n0,len(L)): keep[i]&=keep[L[i]['to']]
new=np.cumsum(keep)-1; K=np.flatnonzero(keep); NX_=[[int(new[k]) for k in nxt[i] if keep[k]] for i in K]; LL=[L[i] for i in K]; JJ=[J[i] for i in K]
# small streets: the parked vehicles stay, a lane that is blocked by one is not driven
IX=json.load(open(OUT+'inst/index.json')); D=OUT+'inst/'; back=D+'parked_all.json'
if not os.path.exists(back):
    import shutil; os.makedirs(D+'parked_all',exist_ok=True); [shutil.copy(D+q['file']+'.bin',D+'parked_all/') for q in IX['Vehicles']]; json.dump(IX['Vehicles'],open(back,'w'))
def feet(q,a):
    bike=q['far']<=220; hl,wd=(.9,.3) if bike else (5.0,1.2) if any(k in q['file'] for k in('bus','lorry')) else (1.9,.75); yaw=2*np.arctan2(a[:,5],a[:,6]); p=np.stack([a[:,0]/100,-a[:,1]/100,a[:,2]/100],1); dr=np.stack([np.cos(yaw),-np.sin(yaw),0*yaw],1); return [p+dr*hl*f for f in(-1,-.5,0,.5,1)],wd
PK=[];PW=[]
for q in json.load(open(back)):
    if 'glass' in q['file'].lower(): continue
    f,wd=feet(q,np.fromfile(D+'parked_all/'+q['file']+'.bin','<f4').reshape(-1,10+q['cd'])); [(PK.append(x),PW.append(np.full(len(x),wd))) for x in f]
PK=cKDTree(np.concatenate(PK)); PW=np.concatenate(PW); stay=np.ones(len(LL),bool); BK=cKDTree(np.load(OUT+'life/blocked.npy')) if os.path.exists(OUT+'life/blocked.npy') and len(np.load(OUT+'life/blocked.npy')) else None      # a real building stands there
for i,l in enumerate(LL):
    if BK: Q=resample(l['P'],1.5)+[0,0,1.6]; stay[i]=not np.isfinite(BK.query(Q,distance_upper_bound=1.7)[0]).any()
for i,l in enumerate(LL):
    if l['c']<=3: continue
    d,e=PK.query(resample(l['P'],1.),distance_upper_bound=3); g=np.isfinite(d); stay[i]&=not (d[g]<PW[e[g]]+.80).any()
for i,l in enumerate(LL): stay[i]&=len(NX_[i])>0 or l['c']<=3
for _ in range(6):      # no way into a street without a way on
    for i in range(len(LL)): stay[i]&=any(stay[k] for k in NX_[i]) or (LL[i]['c']<=3 and not NX_[i])
new=np.cumsum(stay)-1; K=np.flatnonzero(stay); NX_=[[int(new[k]) for k in NX_[i] if stay[k]] for i in K]; LL=[LL[i] for i in K]; JJ=[JJ[i] for i in K]; say('lanes after the parked vehicles of small streets',len(LL),'left out',int((~stay).sum()))
# speed in bends
SP=[]
for l in LL:
    Q=l['P'][:,:2]; v=np.full(len(Q),l['v'])
    if len(Q)>2: a,b_,c_=Q[:-2],Q[1:-1],Q[2:]; A2=abs((b_[:,0]-a[:,0])*(c_[:,1]-a[:,1])-(b_[:,1]-a[:,1])*(c_[:,0]-a[:,0])); r=np.hypot(*(b_-a).T)*np.hypot(*(c_-b_).T)*np.hypot(*(c_-a).T)/np.maximum(2*A2,1e-6); v[1:-1]=np.minimum(v[1:-1],np.maximum(np.sqrt(1.9*r),2.6)); v[0]=min(v[0],v[1]); v[-1]=min(v[-1],v[-2])
    SP.append(v)
# bus stops: the shelter is on the left of the lane
ALLP=np.concatenate([l['P'] for l in LL]); F=np.r_[0,np.cumsum([len(l['P']) for l in LL])]; who=np.repeat(np.arange(len(LL)),np.diff(F)); T=cKDTree(ALLP[:,:2]); stop=np.full(len(LL),-1.); ns=0
for q in np.fromfile(OUT+'inst/bus_stop.bin','<f4').reshape(-1,10):
    x=np.array([q[0]/100,-q[1]/100]); d,i=T.query(x,k=24,distance_upper_bound=13)
    for e in i[np.isfinite(d)]:
        w=who[e]
        if JJ[w]>=0 or LL[w]['c']>3: continue
        k=min(max(e,F[w]),F[w+1]-2); t=ALLP[k+1,:2]-ALLP[k,:2]; r=x-ALLP[e,:2]
        if t[0]*r[1]-t[1]*r[0]>0: s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(LL[w]['P'],axis=0),axis=1))]; stop[w]=(s[e-F[w]]+3)*100; ns+=1; break
# parked vehicles in a lane
IX['Vehicles']=json.load(open(back)); fine=cKDTree(np.concatenate([resample(l['P'],1.)[:,:3] for l in LL if l['c']<=3])); gone=0
for q in [q for q in IX['Vehicles'] if 'glass' not in q['file'].lower()]:
    a=np.fromfile(D+'parked_all/'+q['file']+'.bin','<f4').reshape(-1,10+q['cd']); f_,wd=feet(q,a); hit=np.zeros(len(a),bool)
    for x_ in f_: d,_=fine.query(x_,distance_upper_bound=4); hit|=d<wd+.92
    gone+=int(hit.sum()); a[~hit].tofile(D+q['file']+'.bin'); q['n']=int((~hit).sum())
    for g in IX['Vehicles']:
        if g['file'] in(q['file']+'_glass',q['file']+'_glassfar'): b_=np.fromfile(D+'parked_all/'+g['file']+'.bin','<f4').reshape(-1,10+g['cd']); assert len(b_)==len(hit),g['file']; b_[~hit].tofile(D+g['file']+'.bin'); g['n']=q['n']
json.dump(IX,open(D+'index.json','w'))
np.savez_compressed(OUT+'life/lanes.npz',P=ALLP.astype('f4'),V=np.concatenate(SP).astype('f4'),first=F,nf=np.r_[0,np.cumsum([len(n) for n in NX_])],nl=np.array([k for n in NX_ for k in n]),J=np.array(JJ),rank=np.array([l['c'] for l in LL]),stop=stop)
sl=np.concatenate([np.abs(np.diff(l['P'][:,2]))/np.maximum(np.hypot(*np.diff(l['P'][:,:2],axis=0).T),.3) for l in LL]); say('lanes in the game',len(LL),'points',len(ALLP),'steepest 99.9%',np.percentile(sl,99.9).round(3),'bus stops',ns,'dead ends',sum(not n for n in NX_),'parked vehicles out of the lane',gone,'near home',int((np.hypot(ALLP[:,0]+230,ALLP[:,1]-100)<150).sum()),'ALLDONE')
