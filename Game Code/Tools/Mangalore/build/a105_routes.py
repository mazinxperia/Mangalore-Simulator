"""Routes of the walking people again (Codex audit: 35 of 66 turned back, 13 went through somebody). Every walker keeps his place on the map, gets one straight stretch along the footpath, free of standing people, poles, stalls, parked vehicles and clutter; turns only at the end. Also a walking style and speed that fits it.
-> people.json (old one kept as people_before_routes.json). args: <pylib> [check]"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from roadfield import Roads; from scipy.spatial import cKDTree; import shutil,os
rg=np.random.default_rng(2412); q0=np.load(OUT+'road_samples.npz',allow_pickle=True); q={k:q0[k] for k in q0.files}; X,Y,NX,NY,HW=[q[k] for k in('x','y','nx','ny','hw')]; SEG=q['seg']; BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool); CM=np.load(OUT+'compound.npy'); J=json.load(open(OUT+'inst/index.json')); RD=Roads(); obs=[]
RAD=dict(Poles=.30,Vehicles=1.05,Life=1.0,Trees=.35,People=.42,Clutter=.35,Street=.35,Stations=.5,YardTrees=.35,Pumps=.6)
for g,r in RAD.items():
    for f in J.get(g,[]):
        n=f['file']
        if g=='Life' and not n.startswith(('stall','bus','heap')): continue
        a=np.fromfile(OUT+f"inst/{n}.bin",'<f4').reshape(-1,10+f['cd']); rr=r*(1.6 if 'bus' in n or 'lorry' in n else .55 if any(k in n for k in('bike','scooter','bicycle','vespa')) else 1.); P=np.stack([a[:,0]/100,-a[:,1]/100],1); obs.append(np.c_[P,np.full(len(a),rr)])
        if g=='Vehicles' and rr>.9:      # long things block along their length
            qz,qw=a[:,5],a[:,6]; yaw=-2*np.arctan2(qz,qw); L=(5. if rr>1.2 else 1.5)
            for t in(-1,-.5,.5,1): obs.append(np.c_[P+np.stack([np.cos(yaw),np.sin(yaw)],1)*L*t,np.full(len(a),rr)])
O=np.concatenate(obs); T=cKDTree(O[:,:2]); say('obstacles',len(O))
bx=lambda x,y:BR[np.clip(((y+E)*2).astype(int),0,BR.shape[0]-1),np.clip(((x+E)*2).astype(int),0,BR.shape[1]-1)]
def free(P,own=None):
    if bx(P[:,0],P[:,1]).any() or CM[np.clip(((E-P[:,1])/ST).astype(int),0,CM.shape[0]-1),np.clip(((P[:,0]+E)/ST).astype(int),0,CM.shape[1]-1)].any(): return 0
    for k,c in enumerate(T.query_ball_point(P,2.1)):
        for i in c:
            if np.hypot(*(O[i,:2]-P[k]))<O[i,2]+.30: return k
    return len(P)
def h(x,y): a=RD.near(np.array([x]),np.array([y]),16); d=a[4].min(); z=float(RD.height(a[0],a[2],a[3],a[4],a[1],.018,np.array([x]),np.array([y]))[0]); return z+(.16 if d>0 else 0)
def stretch(j,s,dr,L):      # the footpath from sample j, one side, one direction, up to L metres: a point every 1.2 m
    i=[j]; d=0.
    while d<L:
        k=i[-1]+dr
        if k<0 or k>=len(X) or SEG[k]!=SEG[j] or q['br'][k]: break
        d+=math.hypot(X[k]-X[i[-1]],Y[k]-Y[i[-1]]); i.append(k)
    i=np.array(i); f=np.where(s>0,q['fL'][i],q['fR'][i]); off=np.where(f>.9,HW[i]+f*.5,np.maximum(HW[i]-.45,.3)); from scipy.ndimage import uniform_filter1d
    off=uniform_filter1d(off,9,mode='nearest'); P=np.stack([X[i]+s*NX[i]*off,Y[i]+s*NY[i]*off],1); c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; g=c[1:]>c[:-1]+1e-3; g=np.r_[True,g]; P,c=P[g],c[g]
    if c[-1]<8: return None
    t=np.arange(0,c[-1],1.2); return np.stack([np.interp(t,c,P[:,0]),np.interp(t,c,P[:,1])],1)
W=json.load(open(OUT+'people.json')); PT=cKDTree(np.stack([X,Y],1)); out=[]; n=0; short=0; STY=[('W_Neutral',.79,'I_Neutral',4),('W_Pockets',None,'I_Pockets',2),('W_PhoneL',None,'I_PhoneL',2),('W_PhoneR',None,'I_PhoneR',1),('W_Heavy',None,'I_Heavy',2),('W_Proud',None,'I_Neutral',3),('W_Followed',None,'I_Neutral',2),('W_Behind',None,'I_Behind',2)]
if 'check' not in sys.argv:
    if not os.path.exists(OUT+'people_before_routes.json'): shutil.copy(OUT+'people.json',OUT+'people_before_routes.json')
    taken=[]
    for p in json.load(open(OUT+'people_before_routes.json')):
        if len(p['route'])<2: out.append(p); taken.append(p['route'][0][:2]); continue
        x,y,_=p['route'][0]; best=None
        for j in PT.query((x,y),24)[1][::3]:
            for s in(1,-1):
                for dr in(1,-1):
                    P=stretch(int(j),s,dr,float(rg.choice([26,38,52])))
                    if P is None: continue
                    k=free(P)
                    if k>=8 and (best is None or k>best[0]) and all(np.hypot(P[:k,0]-a,P[:k,1]-b).min()>1.1 for a,b in taken): best=(k,P[:k])
        if best is None: p=dict(p,route=p['route'][:1]); short+=1; out.append(p); continue
        P=best[1]; keep=[0]
        for i in range(1,len(P)-1):      # points only where the way bends or every 8 m
            a=P[i]-P[keep[-1]]; b=P[i+1]-P[i]; bend=abs(a[0]*b[1]-a[1]*b[0])/(np.linalg.norm(a)*np.linalg.norm(b)+1e-9)
            if np.linalg.norm(a)>8 or bend>.10: keep.append(i)
        keep.append(len(P)-1); Q=np.concatenate([a+(b-a)*np.linspace(0,1,max(2,int(np.linalg.norm(b-a)/.25)))[:,None] for a,b in zip(P[keep],P[keep][1:])]); near=min([np.hypot(*(O[i,:2]-Q[k_]))-O[i,2] for k_,cc in enumerate(T.query_ball_point(Q,1.8)) for i in cc] or [9]); keep=keep if near>.22 else list(range(len(P))); w=[(round(float(a),2),round(float(b),2),round(h(a,b),2)) for a,b in P[keep]]; taken.append(w[0][:2]); out.append(dict(p,route=w+w[-2:0:-1])); n+=1
    json.dump(out,open(OUT+'people.json','w')); W=out; say('walkers with a new way',n,'standing now',short)
bad=[0,0,0]; L=[]
for p in W:
    r=np.array([a[:2] for a in p['route']]); 
    if len(r)<2: continue
    r=r[:len(r)//2+1]; v=np.diff(r,axis=0); l=np.linalg.norm(v,axis=1); bad[0]+=int((l<.3).any()); c=(v[1:]*v[:-1]).sum(1)/(l[1:]*l[:-1]+1e-9); bad[1]+=int((c<0).any()); Q=np.concatenate([a+(b-a)*np.linspace(0,1,max(2,int(np.linalg.norm(b-a)/.25)))[:,None] for a,b in zip(r,r[1:])]); ds=[np.hypot(*(O[i,:2]-Q[k]))-O[i,2] for k,cc in enumerate(T.query_ball_point(Q,1.6)) for i in cc]; bad[2]+=int(min(ds or [9])<.12); L.append(l.sum())
say('ways',len(L),'length %.0f..%.0f m'%(min(L),max(L)),'double points',bad[0],'turning back',bad[1],'through something',bad[2])
