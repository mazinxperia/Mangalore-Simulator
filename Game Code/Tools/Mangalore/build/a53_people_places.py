"""Where the people of the town stand and sit: sellers at stalls and in shops, customers, people on stools, benches and platforms, in bus stops, at petrol pumps, talking pairs. One list per person and pose -> inst/pp_<P#>_<pose>.bin, index group People (custom data: 0 = hidden 0/1, 1 = seed 0..1). args: <pylib>"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from a9_instances import save,index,quat; import re
src=open(__file__.replace('a53_people_places','a48_night_lights'),encoding='utf-8').read(); exec(src[src.index('def raw('):src.index('def h01(')])          # raw, spots, rows, put
J=json.load(open(OUT+'inst/index.json')); rg=np.random.default_rng(2024); O={}
SELL=['P1_stand','P1_hand','P2_stand','P5_hand','P5_stand','P8_stand','P4_stand']; SELLSIT=['P1_sit','P3_sit','P7_sit']; CUST=['P2_talk','P3_stand','P4_stand','P5_talk','P6_stand','P6_talk','P7_stand','P8_talk','P2_stand','P4_talk']; SIT=['P3_sit','P4_sit','P7_sit','P1_sit']; TALK=['P2_talk','P2_talk2','P4_talk','P5_talk','P6_talk','P8_talk']
def person(names,x,y,z,yaw): n=names[int(rg.integers(len(names)))]; O.setdefault(n,[]).append((x,y,z,yaw))
def yawof(A): return np.degrees(-2*np.arctan2(A[:,5],A[:,6]))          # counter-clockwise, north up
def local(A,x,y,z=0.): w=put(A,[x,-y,z]); return w[:,0]/100,-w[:,1]/100,w[:,2]/100
NS=np.array([(-480,640),(-1290,170),(-2850,640),(-3350,150),(-150,150),(-1480,980),(300,1500)]); near=lambda x,y:np.min(np.hypot(np.asarray(x)[:,None]-NS[:,0],np.asarray(y)[:,None]-NS[:,1]),1)
stool=[]
for q in J['Life']:
    if q['file'].startswith('stall_'):
        A=rows(q); yw=yawof(A); X,Y,Z_=local(A,0.,.82); C1=local(A,-.55,-1.05); C2=local(A,.5,-1.1); C3=local(A,1.5,-.9)
        for i in range(len(A)):
            person(SELL,X[i],Y[i],A[i,2]/100,yw[i]+rg.normal(0,12))
            for C_,p in((C1,.62),(C2,.42),(C3,.2)):
                if rg.random()<p: person(CUST,C_[0][i],C_[1][i],A[i,2]/100,yw[i]+180+rg.normal(0,22))
    if q['file']=='bus_stop':
        A=rows(q); yw=yawof(A)
        for i in range(len(A)):
            for x in rg.permutation([-1.9,-1.0,-.1,.8,1.7])[:int(rg.integers(2,5))]: P_=local(A[i:i+1],float(x)+rg.normal(0,.1),rg.uniform(-.5,.15)); person(CUST,P_[0][0],P_[1][0],A[i,2]/100+.12,yw[i]+rg.normal(0,28))
def goods():
    """floor point 0.75 m in front of the goods of every shop, and the direction to the street"""
    for i in range(13):
        j,acc=raw(OUT+f'glb/house_{i:02d}.glb'); M=[m['name'] for m in j['materials']]
        if 'H_Goods' not in M: continue
        k=M.index('H_Goods')
        for m in j['meshes']:
            for p in m['primitives']:
                if p['material']!=k: continue
                P=acc(p['attributes']['POSITION'])[:,[0,2,1]].astype(float); N=acc(p['attributes']['NORMAL'])[:,[0,2,1]].astype(float); q=[]
                for v,n in zip(P,N):
                    for a in q:
                        if np.linalg.norm((a[0]/a[2]-v)[:2])<2.2: a[0]+=v; a[1]+=n; a[2]+=1; a[3]=min(a[3],v[2]); break
                    else: q.append([v.copy(),n.copy(),1,v[2]])
                for a in q:
                    n=a[1]/max(np.linalg.norm(a[1]),1e-6)
                    if abs(n[2])<.3: yield m['name'],a[0]/a[2],n,a[3]
H={q['mesh'].split('/')[-1]:q for q in J['Houses']}; ns=0
for mn,c,n,zf in goods():
    if mn not in H: continue
    A=rows(H[mn]); w=put(A,[c[0]+n[0]*.75,c[1]+n[1]*.75,zf]); v=put(A,[c[0]+n[0]*1.75,c[1]+n[1]*1.75,zf])-w; x,y,z=w[:,0]/100,-w[:,1]/100,w[:,2]/100; d=near(x,y); k=np.flatnonzero((rg.random(len(A))<np.where(d<330,.34,np.where(d<900,.10,.045)))&(np.hypot(x,y)<5000)); yw=np.degrees(np.arctan2(-v[:,1],v[:,0]))+90
    for i in k: person(SELL,x[i],y[i],z[i],yw[i]+rg.normal(0,14)); ns+=1
for g,f,h,p in(('Details','dt_Stool',.44,.16),('Details','dt_Chair',.43,.11),('Stations','st_station_bench2',.45,.34)):
    q=next(q for q in J[g] if q['file']==f); A=rows(q); yw=yawof(A); k=np.flatnonzero(rg.random(len(A))<p)
    for i in k: P_=local(A[i:i+1],rg.uniform(-.5,.5) if 'bench' in f else 0.,.02); person(SIT,P_[0][0],P_[1][0],A[i,2]/100+h-.37,yw[i]+(rg.normal(0,8) if 'Stool' not in f else rg.normal(0,30)))
q=next(q for q in J['Stations'] if 'teastall' in q['file']); A=rows(q); yw=yawof(A); X,Y,Z_=local(A,0.,.45); C1=local(A,.4,-1.0)
for i in range(len(A)): person(SELL,X[i],Y[i],A[i,2]/100,yw[i]); person(CUST,C1[0][i],C1[1][i],A[i,2]/100,yw[i]+180)
q=next(q for q in J['Stations'] if q['file']=='st_station_roof'); A=rows(q); yw=yawof(A)          # waiting on the platforms
for i in np.flatnonzero(rg.random(len(A))<.75):
    s=1 if rg.random()<.5 else -1; P_=local(A[i:i+1],s*rg.uniform(1.2,2.3),rg.uniform(-2.5,2.5)); person(CUST,P_[0][0],P_[1][0],A[i,2]/100,yw[i]+90*s+rg.normal(0,40))
for q in J['Pumps']:
    A=rows(q); yw=yawof(A)
    for i in range(len(A)):
        for x,y in((-4.3,8.4),(1.6,10.6)): P_=local(A[i:i+1],x,y); person(['P2_stand','P4_stand'],P_[0][0],P_[1][0],A[i,2]/100+.05,yw[i]+rg.uniform(0,360))
# talking pairs next to the walkers' places
W=json.load(open(OUT+'people.json')); m=0
for e in W:
    x,y,z=e['route'][0]
    if rg.random()<.55: a=rg.uniform(0,6.28); x+=1.6*math.cos(a+1.5); y+=1.6*math.sin(a+1.5); r=.48; person(TALK,x+r*math.cos(a),y+r*math.sin(a),z,math.degrees(a)-90); person(TALK,x-r*math.cos(a),y-r*math.sin(a),z,math.degrees(a)+90); m+=1
L=[]
for n,v in sorted(O.items()): v=np.array(v); L.append(save('pp_'+n,'People/SM_'+n,v[:,0],v[:,1],v[:,2],quat(np.radians(v[:,3])),1.,cd=np.c_[np.zeros(len(v)),np.modf(np.arange(len(v))*.6180339)[0]],coll=1,shadow=1,df=0,far=150,wind=45))
index('People',L); print({q['file'][3:]:q['n'] for q in L},'shops',ns,'pairs',m)
