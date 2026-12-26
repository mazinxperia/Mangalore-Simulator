"""Data for the menus and maps: 14 well-known places with a free spot to stand on (footpath or road edge, true height, direction along the road) and all pins. python a86_ui_data.py <pylib> -> SourceFiles/Mangalore/ui/ui_data.json"""
import sys; sys.path[:0]=[sys.argv[1],__file__.rsplit('\\',1)[0].rsplit('/',1)[0]]
from mlib import *; from roadfield import Roads; from scipy.spatial import cKDTree
q0=np.load(OUT+'road_samples.npz',allow_pickle=True); q={k:q0[k] for k in q0.files}; RD=Roads(); X,Y,NX,NY,HW,C=[q[k] for k in('x','y','nx','ny','hw','c')]; BR=np.unpackbits(np.load(OUT+'bld_final.npy'),axis=1).astype(bool); CM=np.load(OUT+'compound.npy'); J=json.load(open(OUT+'inst/index.json')); obs=[]; SP={s['name']:s for s in json.load(open(OUT+'spots.json'))}
for g,r in dict(Poles=.5,Vehicles=1.7,Life=1.5,Trees=.6,YardTrees=.6,Stations=1.,Details=.5).items():
    for f in J.get(g,[]): a=np.fromfile(OUT+f"inst/{f['file']}.bin",'<f4').reshape(-1,10+f['cd']); obs.append(np.stack([a[:,0]/100,-a[:,1]/100,np.full(len(a),r)],1))
obs=np.concatenate(obs); OT=cKDTree(obs[:,:2]); KN=cKDTree(np.stack([X,Y],1))
def ok(x,y,m=.55): return abs(x)<E-60 and abs(y)<E-60 and not BR[int((y+E)*2)-1:int((y+E)*2)+2,int((x+E)*2)-1:int((x+E)*2)+2].any() and not CM[int((E-y)/ST),int((x+E)/ST)] and not any(math.hypot(obs[i,0]-x,obs[i,1]-y)<obs[i,2]+m for i in OT.query_ball_point((x,y),3.))
def h(x,y): a=RD.near(np.array([x]),np.array([y]),16); d=a[4].min(); return float(RD.height(a[0],a[2],a[3],a[4],a[1],.018,np.array([x]),np.array([y]))[0])+(.16 if d>0 else 0)
# name, where (metres), look at (metres) or None = along the road, street classes that are allowed, how far away the spot may be
W=[('NorthernSky',None,None,None,0),('Pumpwell',(-505,694),(-484,563),(1,2,3,4,5),90),('Kankanady',(-1240,715),(-1300,745),(1,2,3,4,5),90),('Hampankatta',(-2850,491),(-2900,560),(1,2,3,4,5),90),('Central Station',(-2703,-145),(-2715,-200),(1,2,3,4,5,6,7,8),140),('State Bank',(-3470,-20),(-3444,-166),(1,2,3,4,5),110),
   ('Mangaladevi Temple',(-2462,-1588),(-2462,-1588),(1,2,3,4,5,6,7),110),('Netravati Bridge',(-938.3,-2458.,-5.0,78.),None,None,-1),('Kudroli Temple',(-4002,1373),(-4002,1373),(1,2,3,4,5,6,7),150),('Lalbagh',(-3245,2409),(-3165,2054),(1,2,3,4,5),90),('Kadri Temple',(-1423,2426),(-1423,2426),(1,2,3,4,5,6,7),150),('Nanthoor',(-309,2524),(-522,2221),(1,2,3,4,5),90),('Kulshekar',(1272,2362),(1486,2329),(1,2,3,4,5),100),('Padil',(2341,1082),(2770,1326),(1,2,3,4,5),120)]
P=[]
for nm,at_,look,cl,far in W:
    if at_ is None: s=SP['gate']; P.append(dict(name=nm,x=s['x'],y=s['y'],z=s['z'],yaw=-s['yaw'],km=0.)); continue
    if far<0: P.append(dict(name=nm,x=at_[0],y=at_[1],z=at_[2],yaw=at_[3],km=round(math.hypot(at_[0]-10,at_[1]+60)/1000,1))); continue      # the handmade river bridge: outer edge of the lane
    k=[i for i in KN.query_ball_point(at_,far) if C[i] in cl]; k.sort(key=lambda i:math.hypot(X[i]-at_[0],Y[i]-at_[1])+(0 if q['fL'][i]>.9 or q['fR'][i]>.9 else 14)); hit=None
    for i in k[::3]:
        if q['br'][i] and nm!='Netravati Bridge': continue
        for s in (1,-1):
            f=q['fL'][i] if s>0 else q['fR'][i]; o=HW[i]+f*.5 if f>.9 else HW[i]-.7; x,y=X[i]+s*NX[i]*o,Y[i]+s*NY[i]*o
            if o>.5 and ok(x,y): hit=(i,x,y); break
        if hit: break
    if not hit: print('NO PLACE',nm); continue
    i,x,y=hit; tx,ty=NY[i],-NX[i]; d=(look[0]-x)*tx+(look[1]-y)*ty; a=math.atan2(ty,tx) if d>=0 else math.atan2(-ty,-tx); P.append(dict(name=nm,x=round(float(x),2),y=round(float(y),2),z=round(h(x,y),2),yaw=round(-math.degrees(a),1),km=round(math.hypot(x-10,y+60)/1000,1),cl=str(RD.CL[C[i]]),d=round(math.hypot(x-at_[0],y-at_[1]))))
pins=[dict(kind='home',x=10,y=-60)]+[dict(kind='station',x=-2715,y=-200),dict(kind='station',x=1265,y=300)]+[dict(kind='petrol',x=round(p['x'],1),y=round(p['y'],1)) for p in json.load(open(OUT+'pumps.json'))]+[dict(kind='place',x=p['x'],y=p['y'],name=p['name']) for p in P[1:]]
json.dump(dict(places=P,pins=pins),open(OUT+'ui/ui_data.json','w'),indent=1); say('places',len(P),'pins',len(pins))
for p in P: print(p)
