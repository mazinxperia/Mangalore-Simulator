"""Where people walk and stand (footpaths and road edges near shops), and test routes for the walking man. -> people.json, routes.json, spots.json, roadcheck.json"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from roadfield import Roads; from scipy.spatial import cKDTree; import scipy.sparse as sp; from scipy.sparse.csgraph import dijkstra
rg=np.random.default_rng(101); q0=np.load(OUT+'road_samples.npz',allow_pickle=True); q={k:q0[k] for k in q0.files}; RD=Roads(); X,Y,NX,NY,HW,C=[q[k] for k in('x','y','nx','ny','hw','c')]; BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool); CM=np.load(OUT+'compound.npy'); J=json.load(open(OUT+'inst/index.json')); obs=[]
for g in('Poles','Vehicles','Life','Trees'):
    for f in J[g]:
        if g=='Life' and not f['file'].startswith(('stall','bus','heap')): continue
        a=np.fromfile(OUT+f"inst/{f['file']}.bin",'<f4').reshape(-1,10+f['cd']); obs.append(np.stack([a[:,0]/100,-a[:,1]/100,np.full(len(a),{'Poles':.45,'Vehicles':1.5,'Life':1.4,'Trees':.5}[g])],1))
obs=np.concatenate(obs); OT=cKDTree(obs[:,:2]); hub=[(-480,640,300,26),(-1290,170,320,24),(-2850,640,420,30),(-3350,150,350,14),(-1480,980,260,8),(-150,150,260,8),(300,1500,400,6)]; O=[]
def ok(x,y): return not BR[int((y+E)*2),int((x+E)*2)] and not CM[int((E-y)/ST),int((x+E)/ST)] and not any(math.hypot(obs[i,0]-x,obs[i,1]-y)<obs[i,2]+.35 for i in OT.query_ball_point((x,y),2.2))
def h(x,y): a=RD.near(np.array([x]),np.array([y]),16); d=a[4].min(); z=float(RD.height(a[0],a[2],a[3],a[4],a[1],.018,np.array([x]),np.array([y]))[0]); return z+(.16 if d>0 else 0)
P=np.load(OUT+'plan.npz'); sh=np.isin(P['kind'],['shop','office'])&(P['arch']>=0); T=cKDTree(np.stack([P['x'][sh],P['y'][sh]],1)); ds,_=T.query(np.stack([X,Y],1),distance_upper_bound=40.)
for hx,hy,r,n in hub:
    k=np.flatnonzero((np.hypot(X-hx,Y-hy)<r)&np.isin(C,[1,2,3,4,5])&(ds<16)&~q['br']); rg.shuffle(k); m=0
    for j in k:
        if m>=n: break
        s=1 if rg.random()<.5 else -1; f=q['fL'][j] if s>0 else q['fR'][j]; off=HW[j]+f*.5 if f>.9 else HW[j]-.45; w=rg.random()<.58; pts=[]
        for t in np.linspace(0,1,2 if not w else int(rg.integers(4,9))):
            i=int(np.clip(j+t*rg.choice([18,30,45]) if w else j,0,len(X)-1)); 
            if q['seg'][i]!=q['seg'][j]: break
            x,y=X[i]+s*NX[i]*off,Y[i]+s*NY[i]*off
            if not ok(x,y): break
            pts.append((round(float(x),2),round(float(y),2),round(h(x,y),2)))
        if not pts or (w and len(pts)<3): continue
        if any(math.hypot(p['route'][0][0]-pts[0][0],p['route'][0][1]-pts[0][1])<2.2 for p in O): continue
        pts=pts if w else pts[:1]; O.append(dict(name=f'MG {len(O):03d}',route=pts+(pts[-2:0:-1] if w else []),look=round(math.degrees(math.atan2(-s*NY[j],-s*NX[j]))+float(rg.normal(0,40)),1),speed=int(rg.integers(95,140)),size=[round(float(v),3) for v in rg.normal(1,.03,3).clip(.92,1.08)],pal=int(rg.integers(16)))); m+=1
json.dump(O,open(OUT+'people.json','w')); print('people',len(O),'walking',sum(len(p['route'])>1 for p in O))
# ---------------------------------------------------------------- routes from the gate to places up to 3 km away, along the real roads
r0=np.load(OUT+'roads.npz',allow_pickle=True); r={k:r0[k] for k in r0.files}; I,off_,SG=r['I'],r['off'],r['SG']; last=np.zeros(len(I),bool); last[off_[1:]-1]=True; e=np.flatnonzero(~last); cl=r['C'][SG[e]]; e=e[(cl!=15)&~(r['fix'][I[e]]&r['fix'][I[e+1]])]; a,b=I[e],I[e+1]; L=np.hypot(r['X'][a]-r['X'][b],r['Y'][a]-r['Y'][b]); n=len(r['X']); G=sp.coo_matrix((np.concatenate([L,L]),(np.concatenate([a,b]),np.concatenate([b,a]))),shape=(n,n)).tocsr(); us=np.unique(np.concatenate([a,b])); TT=cKDTree(np.stack([r['X'][us],r['Y'][us]],1)); s0=us[TT.query((-150,40))[1]]; D,pr=dijkstra(G,indices=s0,return_predecessors=True); print('reachable road points %.1f %%'%(100*np.isfinite(D[us]).mean())); R=[]
sh_=r['sh']; cx=np.zeros(n); cy=np.zeros(n); cn=np.zeros(n); np.add.at(cx,I,r['X'][I]+r['NX']*sh_); np.add.at(cy,I,r['Y'][I]+r['NY']*sh_); np.add.at(cn,I,1); cx/=np.maximum(cn,1); cy/=np.maximum(cn,1)
for nm,x,y in(('Pumpwell',-480,700),('Kankanady market',-1290,170),('Bendoorwell',-1180,1330),('Nanthoor',-280,2560),('Maroli',1120,1650),('Padil',2330,1080),('Bajal',1240,-1190),('Jeppu',-2130,-1400),('Hampankatta',-2880,690)):
    t=us[TT.query((x,y))[1]]; p=[t]
    if not np.isfinite(D[t]): print('no way to',nm); continue
    while p[-1]!=s0: p.append(pr[p[-1]])
    p=p[::-1]; R.append(dict(name=nm,km=round(float(D[t])/1000,2),pts=[(round(float(cx[i]),2),round(float(cy[i]),2),round(float(r['Z'][i]),2)) for i in p]))
json.dump(R,open(OUT+'routes.json','w')); print([(q_['name'],q_['km']) for q_ in R])
RD3=Roads(step=3.0); k=(np.hypot(RD3.x,RD3.y)<5000)&(RD3.hw>.6)&~CM[((E-RD3.y)/ST).round().astype(int).clip(0,N-1),((RD3.x+E)/ST).round().astype(int).clip(0,N-1)]; a=RD3.near(RD3.x[k],RD3.y[k],16); z=RD3.height(a[0],a[2],a[3],a[4],a[1],.018,RD3.x[k],RD3.y[k]); json.dump([[round(float(v),2) for v in v_] for v_ in zip(RD3.x[k],RD3.y[k],z)],open(OUT+'roadcheck.json','w')); say('check points',k.sum())
