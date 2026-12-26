"""Life of the streets with the new free models: panipuri tricycles and bhelpuri carts with seller and customers, tailors with their machine, vegetable sellers on the footpath, sacks before shops, red gas cylinders at the houses, small boats at the river. Everything beside the road, never on a person, a car, a pole or a house.
-> inst/sl_*.bin, index group StreetLife; Details loses its own old gas bottles. args: <pylib>"""
import sys,os; sys.path[:0]=[sys.argv[1],os.path.dirname(os.path.abspath(__file__))]
from mlib import *; from a9_instances import index,quat; from roadfield import Roads; from scipy.spatial import cKDTree
D=OUT+'inst/'; rg=np.random.default_rng(1107); J=json.load(open(D+'index.json')); PI=math.pi
q0=np.load(OUT+'road_samples.npz',allow_pickle=True); X,Y,NX,NY,HW,CL,BRG=[q0[k] for k in('x','y','nx','ny','hw','c','br')]; FL,FR_=q0['fL'],q0['fR']; BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool); CM=np.load(OUT+'compound.npy'); Z=np.load(OUT+'ground.npy',mmap_mode='r'); RD=Roads()
bld=lambda x,y:BR[np.clip(((np.asarray(y)+E)*2).astype(int),0,BR.shape[0]-1),np.clip(((np.asarray(x)+E)*2).astype(int),0,BR.shape[1]-1)]
gr=lambda x,y:np.asarray(Z[np.clip(((E-y)/ST).round().astype(int),0,8128),np.clip(((x+E)/ST).round().astype(int),0,8128)],float)
TRS=cKDTree(np.c_[X,Y]); WID=HW+np.maximum(FL,FR_).clip(0,4)+.2
road=lambda x,y:(lambda a:RD.height(a[0],a[2],a[3],a[4],a[1],.018,x,y))(RD.near(x,y,16))
def h(x,y): x,y=np.asarray(x,float),np.asarray(y,float); d,i=TRS.query(np.c_[x.ravel(),y.ravel()]); on=(d<WID[i]).reshape(x.shape); z=road(x,y); g=gr(x,y); return np.where(on&(np.abs(z-g)<1.2),z,g)      # on the road and its footpath the road counts, beside it the ground
rows=lambda f:np.fromfile(D+f['file']+'.bin','<f4').reshape(-1,10+f['cd'])
obs=[]
for g,r in dict(Vehicles=1.5,People=.45,Poles=.35,Life=1.2,Trees=.5,YardTrees=.5,Clutter=.4,Street=.6,Animals=.7,Gates=1.6).items():
    for f in J.get(g,[]):
        if 'glass' in f['file'] or 'driver' in f['file'] or 'leaves' in f['file'].lower(): continue
        a=rows(f); obs.append(np.c_[a[:,0]/100,-a[:,1]/100,np.full(len(a),r)])
O=np.concatenate(obs); T=cKDTree(O[:,:2]); used=[]
# shop houses: where people buy things
SH=[]
import re
AN={int(k):v['kind'] for k,v in json.load(open(OUT+'anchors.json')).items()}
for f in J['Houses']:
    if AN.get(int(f['mesh'][-3:])) =='shop': a=rows(f); SH.append(np.c_[a[:,0]/100,-a[:,1]/100])
TS=cKDTree(np.concatenate(SH)); near=(np.hypot(X,Y)<4900)&~BRG.astype(bool); busy=near&(TS.query(np.stack([X,Y],1))[0]<24)&np.isin(CL,[1,2,3,4,5]); print('busy road points',int(busy.sum()))
def free(x,y,rad):
    if bld([x+a*rad for a in(-1,0,1,0,0)],[y+a*rad for a in(0,-1,0,1,0)]).any(): return False
    if CM[int(np.clip((E-y)/ST,0,CM.shape[0]-1)),int(np.clip((x+E)/ST,0,CM.shape[1]-1))]: return False
    if any(np.hypot(O[i,0]-x,O[i,1]-y)<O[i,2]+rad for i in T.query_ball_point((x,y),rad+1.7)): return False
    return not any(np.hypot(a-x,b-y)<rad+c for a,b,c in used)
DB_=np.load(OUT+'dbuild.npy',mmap_mode='r'); nearb=lambda x,y:float(DB_[int(np.clip((E-y)/ST+.5,0,8128)),int(np.clip((x+E)/ST+.5,0,8128))])      # metres to the next house
def spots(n,sel,lo,hi,rad,gap):      # free places where people sell: on the footpath, or on the bare strip before a shop (a house within 5 m), never in a field. x, y, direction to the road, height
    o=[]; k=rg.permutation(np.flatnonzero(sel))
    for step in(0,1):
        for j in k:
            if len(o)>=n: break
            s=1 if rg.random()<.5 else -1; fw=float(FL[j] if s>0 else FR_[j])
            if step==0:
                if fw<.9: continue
                f=HW[j]+max(fw-rad*rg.uniform(.35,.75),rad*.55)
            else:
                if fw>.3: continue
                f=HW[j]+rg.uniform(.1,.7)+rad
            x,y=X[j]+s*NX[j]*f,Y[j]+s*NY[j]*f
            if step==1 and not .8<nearb(x,y)<5.: continue
            if any(np.hypot(a[0]-x,a[1]-y)<gap for a in o) or not free(x,y,rad): continue
            q=h([x,x+rad*.8,x-rad*.8,x,x],[y,y,y,y+rad*.8,y-rad*.8])
            if q.max()-q.min()>.16+rad*.12: continue
            ex,ey=np.array([X[j]+s*NX[j]*HW[j]]),np.array([Y[j]+s*NY[j]*HW[j]])
            if abs(float(road(ex,ey)[0])-float(gr(np.array([x]),np.array([y]))[0]))>.34: continue      # behind a wall or on a bank below the road nobody sells
            o.append((x,y,math.atan2(-s*NY[j],-s*NX[j]),float(q[0]))); used.append((x,y,rad))
        print('   places',len(o),'of',n,'after step',step)
    return np.array(o).reshape(-1,4)
OUTL={}
def put(mesh,x,y,z,yaw,s=1.,cd=None,far=120,coll=1,shadow=1,wind=None):
    if not len(x): return
    q=quat(np.asarray(yaw,float)); s=np.broadcast_to(np.asarray(s,float),(len(x),)); A=np.c_[np.asarray(x)*100,-np.asarray(y)*100,np.asarray(z)*100,q,s,s,s]; A=A if cd is None else np.c_[A,cd]; o=OUTL.setdefault(mesh,dict(rows=[],cd=0 if cd is None else cd.shape[1],coll=coll,shadow=shadow,far=far)); o['rows'].append(A)
    if wind: o['wind']=wind
PEO={f['mesh'].split('SM_')[1]:f for f in J['People']}
def person(kind,x,y,face,dz=0.,z=None):      # face: direction he looks to (radians); people look to -y in the mesh
    x,y=np.asarray(x,float),np.asarray(y,float); ok=~bld(x,y)
    if not ok.any(): return
    x,y,face=x[ok],y[ok],np.broadcast_to(face,ok.shape)[ok]; z=h(x,y) if z is None else np.broadcast_to(z,ok.shape)[ok]; w=rg.integers(0,len(kind),len(x)); f0=PEO[kind[0]]
    for i,k in enumerate(kind):
        m=w==i
        if m.any(): put('People/SM_'+k,x[m],y[m],z[m]+dz,face[m]+PI/2+rg.normal(0,.12,m.sum()),1.,np.c_[np.zeros(m.sum()),rg.random(m.sum())] if PEO[k]['cd'] else None,far=150,wind=PEO[k].get('wind'))
kinds=lambda *k:[q for q in k if q in PEO]
# 1. panipuri tricycles: long side to the road, seller behind, customers before
P=spots(170,busy,.75,1.6,1.15,55.); x,y,d,z=P.T; flip=rg.integers(0,2,len(P)); put('Cars2/SM_V2_panipuri',x,y,z,d+PI/2+flip*PI+rg.normal(0,.08,len(P)),1.12,far=200)
person(kinds('P5_hand','P1_hand'),x-np.cos(d)*.86,y-np.sin(d)*.86,d); n1=len(P)
for sx,ch in((-.55,.85),(.15,.6),(.8,.35)): k=rg.random(len(P))<ch; person(kinds('P2_stand','P4_stand','P6_stand','P7_stand','P8_stand','P3_stand'),(x+np.cos(d)*rg.uniform(.92,1.1,len(P))-np.sin(d)*sx)[k],(y+np.sin(d)*1.0+np.cos(d)*sx)[k],(d+PI+rg.normal(0,.3,len(P)))[k])
# 2. bhelpuri carts: the name to the road, seller at the open side
P=spots(90,busy,.5,1.5,1.0,80.); x,y,d,z=P.T; put('Cars2/SM_V2_bhelpuri',x,y,z,d+rg.normal(0,.06,len(P)),1.1,far=200); person(kinds('P5_hand','P1_hand'),x-np.cos(d)*1.0,y-np.sin(d)*1.0,d); n2=len(P)
k=rg.random(n2)<.75; person(kinds('P2_stand','P6_stand','P8_stand','P4_stand'),(x+np.cos(d)*1.05-np.sin(d)*.3)[k],(y+np.sin(d)*1.05+np.cos(d)*.3)[k],(d+PI)[k])
# 3. tailors: he sits on the stool (+x of the model) and looks at the machine
P=spots(60,busy,.6,2.6,.85,90.); x,y,d,z=P.T; w=d+rg.normal(0,.2,len(P)); put('Cars2/SM_V2_sewing',x,y,z,w,1.,far=110); person(kinds('P4_sit','P1_sit','P3_sit'),x+np.cos(w)*.26,y+np.sin(w)*.26,w+PI,z=z); n3=len(P)
# 4. vegetable sellers: goods on the ground, she sits behind them
P=spots(190,busy,.3,1.5,.85,45.); x,y,d,z=P.T; [put('Cars2/SM_V2_fruits',x+np.cos(d)*(.12+u_)-np.sin(d)*v_,y+np.sin(d)*(.12+u_)+np.cos(d)*v_,h(x+np.cos(d)*(.12+u_)-np.sin(d)*v_,y+np.sin(d)*(.12+u_)+np.cos(d)*v_)-.005,d+PI/2+rg.uniform(-.5,.5,len(P))+rg.integers(0,2,len(P))*PI,rg.uniform(.40,.48,len(P)),far=90) for u_,v_ in((0.,-.52),(0.,0.),(0.,.52),(.36,-.27),(.36,.27))];      # five small heaps of real size
person(kinds('P3_sit','P7_sit','P1_sit'),x-np.cos(d)*.55,y-np.sin(d)*.55,d); n4=len(P)
k=rg.random(n4)<.45; person(kinds('P7_stand','P3_stand','P2_stand','P8_stand'),(x+np.cos(d)*1.15)[k],(y+np.sin(d)*1.15)[k],(d+PI)[k])
# 5. sacks in small heaps before shops
P=spots(620,busy,.1,2.4,.5,12.); x,y,d,z=P.T; n5=0
for i in range(3):
    k=rg.random(len(P))<(1.,.75,.5)[i]; a=d+PI/2+(i-1)*.0; ox,oy=(-.28,.28,0.)[i],(0.,.03,-.38)[i]; xx,yy=x-np.sin(d)*ox+np.cos(d)*oy,y+np.cos(d)*ox+np.sin(d)*oy; put('Cars2/SM_V2_sack' if i!=1 else 'Cars2/SM_V2_sack1',xx[k],yy[k],h(xx,yy)[k]-.01,rg.uniform(0,2*PI,k.sum()),rg.uniform(.85,1.08,k.sum()),far=80); n5+=int(k.sum())
# 6. gas cylinders: two real ones at every place of the old pair (origin at the wall, the pair stands along it)
f=next((q for q in J['Details'] if q['file']=='dt_GasPair'),None) or json.load(open(D+'gaspair_first.json')); json.dump(f,open(D+'gaspair_first.json','w')); A=rows(f)[:,:10]; w=-2*np.arctan2(A[:,5],A[:,6])      # direction counter-clockwise
for i,sx in enumerate((-.17,.17)):
    k=np.ones(len(A),bool) if i==0 else rg.random(len(A))<.7; put('Cars2/SM_V2_lpg',(A[:,0]/100+np.cos(w)*sx+np.sin(w)*.20)[k],(-A[:,1]/100+np.sin(w)*sx-np.cos(w)*.20)[k],(A[:,2]/100)[k],rg.uniform(0,2*PI,k.sum()),1.,far=70,coll=0)
J=json.load(open(D+'index.json')); J['Details']=[q for q in J['Details'] if q['file']!='dt_GasPair']; json.dump(J,open(D+'index.json','w'),indent=0)
# 7. small boats at the river beside the old wooden canoes
f=next(q for q in J['Shore'] if q['file']=='sh_canoe_wood'); A=rows(f); w=-2*np.arctan2(A[:,5],A[:,6]); bx=[];
for r,a in zip(A,w):
    for s in(-1,1):
        x,y=r[0]/100+np.cos(a+PI/2)*s*2.9,-r[1]/100+np.sin(a+PI/2)*s*2.9; g=gr(np.array([x,x+1.,x-1.]),np.array([y,y,y]))
        if abs(g[0]-r[2]/100)<.7 and g.max()-g.min()<.7 and free(x,y,1.1) and rg.random()<.75: bx.append((x,y,g[0]-.04,a+rg.normal(0,.25))); used.append((x,y,1.6))
bx=np.array(bx).reshape(-1,4); put('Cars2/SM_V2_boat_b',*bx.T[:3],bx[:,3],rg.uniform(1.,1.2,len(bx)),far=320)
L=[]
for m,o in OUTL.items():
    A=np.concatenate(o['rows']).astype('<f4'); n='sl_'+m.split('SM_')[1]; A.tofile(D+n+'.bin'); q=dict(file=n,mesh=m,n=len(A),cd=o['cd'],coll=o['coll'],shadow=o['shadow'],df=0,far=o['far'])
    if o.get('wind'): q['wind']=o['wind']
    L.append(q)
index('StreetLife',L); print(dict(panipuri=n1,bhelpuri=n2,tailors=n3,vegetables=n4,sacks=n5,boats=len(bx),people=sum(q['n'] for q in L if q['mesh'].startswith('People')),gas=sum(q['n'] for q in L if 'lpg' in q['mesh'])))
