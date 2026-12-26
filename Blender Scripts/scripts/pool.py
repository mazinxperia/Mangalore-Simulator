# swimming pool, kids pool, timber deck, big concrete frame, bridge walkway (continued from clubhouse.py)
print('   pool',flush=True)
PR=(-97.,53.5); PLAT_=ccw([PR,(-92.2,31.4),(-76.75,24.4),(-76.75,52.6),(-83.4,52.6),(-85.6,49.6)]); WL=-.02
POOL=ccw([(-93.3,46.2),(-91.0,48.3),(-85.5,48.0),(-82.7,34.5),(-90.0,32.7),(-91.4,34.0)]); KID=ccw([(-89.0,31.9),(-82.5,33.5),(-79.6,31.6),(-78.9,28.0)])
def rampdist(a,p,q):
    a,p,q=map(np.array,(a,p,q)); t=np.clip((a-p)@(q-p)/((q-p)@(q-p)),0,1); return float(np.hypot(*(a-p-t*(q-p))))
def tank_(b,P_,zt,zb):
    b.poly([(x,y,zb) for x,y in P_],'Pool Mosaic')
    for p,q in zip(P_,P_[1:]+P_[:1]): b.poly([(q[0],q[1],zb),(p[0],p[1],zb),(p[0],p[1],zt),(q[0],q[1],zt)],'Pool Mosaic')
b=PB(); tank_(b,POOL,.06,-1.55); tank_(b,KID,.06,-.65); put(b.mesh('Pool Tiles'),h2,'Swimming Pool and Kids Pool (blue mosaic)')
b=PB(); b.poly([(x,y,WL) for x,y in offset(POOL,-.02)],'Pool Water'); put(b.mesh('Pool Water Surface'),h2,'Pool Water'); b=PB(); b.poly([(x,y,WL) for x,y in offset(KID,-.02)],'Pool Water'); put(b.mesh('Kids Pool Water'),h2)
def ringpoly(b,OUT,INN,z,mat):
    for i in range(len(OUT)): j=(i+1)%len(OUT); b.poly([(*OUT[i],z),(*OUT[j],z),(*INN[j],z),(*INN[i],z)],mat)
b=PB(); 
for P_ in(POOL,KID): O_=offset(P_,-.34); ringpoly(b,O_,P_,.075,'Coping Stone'); [b.poly([(*O_[i],-.02),(*O_[(i+1)%len(O_)],-.02),(*O_[(i+1)%len(O_)],.075),(*O_[i],.075)],'Coping Stone') for i in range(len(O_))]
put(b.mesh('Pool Edge Stone'),h2)
# platform top: tessellated around the pools
from mathutils.geometry import tessellate_polygon
def holed(b,OUT,HOLES,z,mat,up=True):
    loops=[[Vector((x,y,0)) for x,y in OUT]]+[[Vector((x,y,0)) for x,y in H_] for H_ in HOLES]; allp=[v for l in loops for v in l]
    for t in tessellate_polygon(loops):
        q=[allp[i] for i in t]; a=(q[1]-q[0]).cross(q[2]-q[0]).z; q=q if (a>0)==up else q[::-1]; b.poly([(v.x,v.y,z) for v in q],mat)
b=PB(); H1,H2=offset(POOL,-.33),offset(KID,-.33); holed(b,offset(PLAT_,.05),[H1,H2],.062,'Deck Timber'); [flat(b,q,.075,'Planter Soil') for q in([(-96.6,52.9),(-92.05,32.2),(-91.75,33.6),(-93.75,45.9),(-91.2,48.95),(-85.9,48.6),(-85.9,49.3)],[(-91.9,31.75),(-76.95,24.95),(-76.95,26.2),(-79.2,27.4),(-89.6,31.35)])]; put(b.mesh('Pool Garden Soil'),h2,'Timber Pool Deck and Flower Beds')
DK=ccw([(-85.2,48.7),(-82.1,34.2),(-79.4,32.2),(-77.0,28.6),(-76.8,30.),(-76.8,52.4),(-83.3,52.4),(-85.3,49.4)]); b=PB(); fas=[]                                                                                 # white concrete rim, deep on the pool side
for p,q in zip(PLAT_,PLAT_[1:]+PLAT_[:1]):
    out=min(p[0],q[0])<-83 or max(p[1],q[1])<31.5 or (abs(p[0]-q[0])<.1 and max(p[1],q[1])<30.); inner=abs(p[0]+76.75)<.1 and abs(q[0]+76.75)<.1
    zb=-1.95 if out or not inner else -.35; zt=.62 if not inner else .03; b.poly([(*p,zb),(*q,zb),(*q,zt),(*p,zt)],'Clubhouse White')
    if not inner:
        u=np.array(q)-p; u/=np.hypot(*u); n_=np.array((-u[1],u[0]))*.24; b.poly([(*q,.05),(*p,.05),(*p,zt),(*q,zt)],'Clubhouse White') if 0 else None; i0,i1=np.array(p)+n_+u*.2,np.array(q)+n_-u*.2; b.poly([(*i1,.04),(*i0,.04),(*i0,zt),(*i1,zt)],'Clubhouse White'); b.poly([(*p,zt),(*q,zt),(*i1,zt),(*i0,zt)],'Coping Stone')
        L_=float(np.hypot(*(np.array(q)-p))); m=max(1,round(L_/1.6)); r0,r1=np.array(p)+n_*.5,np.array(q)+n_*.5
        for k in range(m+1): r_=r0+(r1-r0)*k/m; b.box(r_[0]-.025,r_[0]+.025,r_[1]-.025,r_[1]+.025,zt,zt+.95,'Pergola Steel')
        for z in(.32,.62,.95): beam(b,(*r0,zt+z),(*r1,zt+z),.045 if z>.9 else .025,.04 if z>.9 else .025,'Pergola Steel')
b.poly([(x,y,-1.95) for x,y in PLAT_[::-1]],'Clubhouse White')
for (x,y),(w,d),a in(((-94.6,48.6),(1.7,1.0),-76),((-92.6,39.6),(1.5,.9),-76),((-90.2,32.2),(1.4,.9),-24),((-84.6,29.6),(1.3,.9),-24),((-78.4,26.8),(1.3,.9),-24),((-86.4,46.4),(.8,.8),0),((-84.6,37.),(.8,.8),0)):
    M0=b.M.copy(); b.M=M0@Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(a),4,'Z'); b.box(-w/2,w/2,-d/2,d/2,-6.9,-1.95,'Clubhouse White',skip='tb'); b.M=M0
beam(b,(-94.4,48.,-3.1),(-86.4,46.6,-3.1),.6,.7,'Clubhouse White'); beam(b,(-92.4,39.4,-3.1),(-84.6,37.2,-3.1),.6,.7,'Clubhouse White')
put(b.mesh('Pool Structure'),h1,'Pool Structure (white concrete frame on piers)')
b=PB(); b.box(-83.6,-76.75,33.6,50.4,F0-.3,F0,'Club Tile Grey'); b.box(-83.6,-76.75,33.6,33.85,F0,-1.95,'Clubhouse White'); b.box(-83.6,-76.75,50.15,50.4,F0,-1.95,'Clubhouse White'); b.box(-83.6,-83.35,33.85,38.,F0,-1.95,'Clubhouse White'); b.box(-83.6,-83.35,46.8,50.15,F0,-1.95,'Clubhouse White'); b.box(-83.6,-83.35,38.,46.8,F0+2.7,-1.95,'Clubhouse White'); glazey(b,38.,46.8,-83.48,F0+.1,F0+2.7,7)
b.box(-79.6,-79.45,33.85,50.15,F0,-1.95,'Club Wall'); b.box(-83.3,-79.6,33.9,50.1,F0,F0+.014,'Club Wood Floor',skip='b')
for y in(36,40,44,48): b.cyl(-81.5,y,-2.0,-1.97,.12,'Club Spot',14); b.box(-79.98,-79.62,y-1.2,y+1.2,F0,F0+.45,'Bench Timber'); [b.box(-79.8,-79.62,y-1.2+i*.4,y-.82+i*.4,F0+.9,F0+1.9,'Gate Blue') for i in range(6)]
put(b.mesh('Changing Rooms'),h1,'Changing Rooms under the Pool')
# steel pergola with concrete beam on the lawn
b=PB(); a0=np.array((-94.,35.6)); u=np.array((-.80,-.60)); u/=np.hypot(*u); nn=np.array((-u[1],u[0]))
beam(b,(*(a0-u*2.),-3.15),(*(a0+u*9.5),-3.15),.9,.45,'Clubhouse White')
for i in range(5):
    for s in(-.55,.55): p=a0+u*(i*2.1+.2)+nn*s; b.box(p[0]-.08,p[0]+.08,p[1]-.08,p[1]+.08,-6.7,-1.7-.25*i,'Pergola Steel')
put(b.mesh('Lawn Pergola'),h1,'Tall Steel Posts and Beam')
# white bridge walkway across the roofs
b=FR((-69.3,28.6),(12.6,22.2)); L_=26.4; b.box(0,L_,-.95,.95,RF+.15,RF+.42,'Clubhouse White'); b.box(.1,L_-.1,-.7,.7,RF+.42,RF+.43,'Coping Stone',skip='b')
for s in(-1,1): b.box(0,L_,s*.85-.1,s*.85+.1,RF+.42,RF+.85,'Clubhouse White')
for x in(.6,L_-.6): b.box(x-.3,x+.3,-.8,.8,-6.9,RF+.15,'Clubhouse White')
put(b.mesh('Roof Bridge'),h1,'White Bridge across the Roofs')
# slab paths between the two buildings, link to podium, roof lawn, courtyard
b=PB(); PATHC=[(-45.4,30.8),(-38.1,30.8),(-38.1,33.),(-38.4,39.6),(-43.8,32.2),(-45.4,33.9),(-56.9,38.6),(-56.9,40.6),(-76.7,40.6),(-76.7,38.5),(-57.4,38.5),(-46.,33.8)]
def slabp(P_,z1,z0,top,side_='Clubhouse White'): b.prism(ccw(P_),z0,z1,side_,top=top)
slabp([(-45.6,30.7),(-38.05,30.7),(-38.05,40.),(-39.2,40.2),(-44.2,33.),(-45.6,33.9)],.012,-.3,'Deck Timber'); slabp([(-45.6,33.95),(-44.3,33.2),(-43.2,34.8),(-57.,41.4),(-76.7,41.4),(-76.7,38.6),(-57.,38.6)],.02,-.3,'Slate Strip'); slabp([(-76.7,41.4),(-71.4,41.4),(-71.4,47.6),(-76.7,47.6)],.10,-.35,'Lawn'); slabp([(-76.7,47.6),(-73.6,47.6),(-72.6,49.8),(-76.7,52.4)],.02,-.3,'Slate Strip')
put(b.mesh('Roof Paths'),h1,'Paths and Lawn between the Buildings'); b=PB(); flat(b,[(-76.7,41.),(-57,41.),(-46,34.),(-44.6,33.4),(-61,43.6),(-72,50.)],F0+.03,'Lawn'); put(b.mesh('Courtyard'),h1,'Courtyard Garden')
b=PB(); rails=[((-71.4,41.4),(-71.4,47.6)),((-71.4,47.6),(-73.6,47.6)),((-73.6,47.6),(-72.6,49.8)),((-71.4,41.4),(-57.,41.4)),((-57.,41.4),(-44.6,35.6)),((-38.05,33.2),(-38.05,40.))]
for p,q in rails:
    p,q=np.array(p),np.array(q); m=max(1,round(np.hypot(*(q-p))/1.5))
    for k in range(m+1): r_=p+(q-p)*k/m; b.box(r_[0]-.025,r_[0]+.025,r_[1]-.025,r_[1]+.025,0,1.05,'Pergola Steel')
    for z in(.4,.72,1.05): beam(b,(*p,z),(*q,z),.04,.04,'Pergola Steel')
put(b.mesh('Clubhouse Rails'),h1)
# loungers, umbrellas, ladders, rails, shower
b=PB()
def lounger(b,x,y,a):
    M0=b.M.copy(); b.M=M0@Matrix.Translation((x,y,.062))@Matrix.Rotation(math.radians(a),4,'Z'); b.box(-.95,.35,-.32,.32,.27,.31,'Bench Timber'); b.box(-.93,.33,-.29,.29,.31,.38,'Umbrella Cloth'); b.poly([(.35,-.32,.29),(.35,.32,.29),(.95,.32,.72),(.95,-.32,.72)],'Bench Timber'); b.poly([(.34,-.29,.38),(.92,-.29,.79),(.92,.29,.79),(.34,.29,.38)][::-1],'Umbrella Cloth')
    for x_ in(-.85,.3): 
        for s in(-.27,.27): b.box(x_-.03,x_+.03,s-.03,s+.03,0,.27,'Bench Timber')
    b.M=M0
for i,y in enumerate((36.6,38.6,42.6,44.6,48.4)): lounger(b,-78.6,y,180+(-6,4,-3,5,2)[i])
for y in(37.6,43.6):
    b.cyl(-78.2,y,.06,2.5,.03,'Bench Timber',10); n=8; 
    for i in range(n): a0,a1=i*2*math.pi/n,(i+1)*2*math.pi/n; b.poly([(-78.2+math.cos(a0)*1.35,y+math.sin(a0)*1.35,2.15),(-78.2+math.cos(a1)*1.35,y+math.sin(a1)*1.35,2.15),(-78.2,y,2.62)],'Umbrella Cloth')
    b.cyl(-78.2,y,.06,.16,.26,'Bench Stone',16); b.box(-78.95,-78.55,y-.2,y+.2,.06,.42,'Bench Timber') if 0 else None
def ladder(b,x,y,a):
    M0=b.M.copy(); b.M=M0@Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(a),4,'Z')
    for s in(-.24,.24):
        P_=[(.55,s,.07),(.55,s,.75),(.42,s,.93),(.18,s,.95),(.0,s,.80),(-.08,s,.3),(-.08,s,-1.1)]
        for p,q in zip(P_,P_[1:]): beam(b,p,q,.042,.042,'Steel')
    for z in(-.25,-.55,-.85): b.box(-.14,-.02,-.24,.24,z,z+.03,'Steel')
    b.M=M0
ladder(b,-83.5,38.3,12); ladder(b,-85.15,46.4,12); ladder(b,-81.2,32.75,-35)
hoops(b,[(-89.4,32.45),(-83.0,33.95)],.075,1.45,.42)
b.cyl(-77.4,50.8,.06,2.3,.03,'Steel',10); beam(b,(-77.4,50.8,2.28),(-77.9,50.8,2.28),.03,.03,'Steel'); b.cyl(-77.9,50.8,2.2,2.27,.09,'Steel',14)
for P_,lst in((POOL,((-92.3,40.,-.75),(-92.9,44.,-.75),(-83.6,38.9,-.75),(-84.8,44.6,-.75),(-88.2,48.1,-.75),(-91.,34.2,-.75))),(KID,((-84.6,30.1,-.4),(-79.3,29.8,-.4)))):
    for x,y,z in lst:                                                                     # flat round lamps set in the pool walls
        k=min(((p,q) for p,q in zip(P_,P_[1:]+P_[:1])),key=lambda e:rampdist((x,y),*e)); p,q=np.array(k[0]),np.array(k[1]); d=(q-p)/np.hypot(*(q-p)); c=p+d*np.clip(((x,y)-p)@d,.3,np.hypot(*(q-p))-.3); n=np.array([-d[1],d[0]])
        for r_,o,m in((.125,.012,'Steel'),(.095,.02,'Pool Lamp')): b.poly([(*(c+n*o-d*r_*math.cos(a*math.pi/9)),z+r_*math.sin(a*math.pi/9)) for a in range(18)],m)
put(b.mesh('Pool Furniture'),h2,'Loungers, Umbrellas, Ladders, Shower')
# plants of the clubhouse
CP=[]; 
def cplant(k,x,y,z,s=1.): CP.append((*W3(x,y,z),rg.uniform(0,6.28),s*rg.uniform(.85,1.15),PI_[k]))
for p,q,n in(((-96.2,51.4),(-93.4,37.),16),((-93.2,36.),(-92.2,33.),4),((-91.,31.7),(-78.,25.9),16),((-95.,52.),(-86.6,49.4),10),((-94.4,50.4),(-92.4,49.3),4)):
    for i in range(n): t=(i+.5)/n; cplant(rg.choice(('ginger','ginger','grass','hedge2','canna')),p[0]+(q[0]-p[0])*t+rg.uniform(-.2,.2),p[1]+(q[1]-p[1])*t+rg.uniform(-.2,.2),.05,.8)
fb=FR(FBP,(1,0)).M; bb=FR(BO,BU).M; iv=PB().M.inverted()
for M1,XX_,YY_,n in((bb,BL,BWD,70),(fb,XL,YL,40)):
    for i in range(n): v=M1@Vector((rg.uniform(.6,XX_-.6),rg.uniform(.6,YY_-.6),RF)); CP.append((v.x,v.y,v.z-.05,rg.uniform(0,6.28),rg.uniform(.35,.7),PI_[rg.choice(('grass','ground','ground','hedge2'))]))
for i in range(26): x=-91.6+i*1.18; cplant(rg.choice(('hedge2','canna','cord','ginger','shrubf')),-76.+i*1.18,28.75+rg.uniform(-.15,.1),GZ+.05,.7) if not(-68.4<-76.+i*1.18<-62.2) else None
for x,y in((-59.,25.6),(-53.,25.4),(-48.,25.6)): cplant('almond2',x,y,GZ,.95)
for x,y in((-67.2,43.6),(-63.2,42.6),(-69.,45.2)): cplant('areca',x,y,F0,.9)
for i in range(16): cplant('vine',-44.9+rg.uniform(-.1,.1),31.2+i*.15,-.1,1.) if i<3 else None
for x,y,z,k in INP: CP.append((x,y,z,rg.uniform(0,6.28),.5*k,PI_['areca2']))
b=PB(); flat(b,[(-118,48.6),(-104.4,39.2),(-95.4,33.),(-91.8,30.4),(-96.4,53.4),(-85.6,50.2),(-83.2,53.),(-72.6,58.),(-84.,62.),(-98.,63.),(-107,68.)],GZ-.09,'Lawn'); put(b.mesh('Club Lawn'),h1,'Clubhouse Lawn'); b=PB(); flat(b,[(-93.,39.),(-91.,31.8),(-83.4,29.),(-76.8,29.8),(-76.8,33.6),(-83.6,33.6),(-83.6,50.4),(-94.8,50.)],GZ-.06,'Slate Strip'); put(b.mesh('Undercroft Floor'),h1)
A=np.array(CP); scatter('Clubhouse Plants',A[:,:3],A[:,3],A[:,4],A[:,5].astype(int),LP,h1,False)
CAMS=globals().get('CAMS',[])
def cl(nm,M1,p,t,ln): CAMS.append((nm,tuple(M1@Vector(p)),tuple(M1@Vector(t)),ln))
cp('Camera 20 - Swimming Pool',(-77.6,27.6,2.05),(-89.5,45.5,-.5),22); cp('Camera 21 - Clubhouse from the Lawn',(-113.5,52.5,-4.7),(-88,43.5,-2.6),22); cp('Camera 22 - Clubhouse from Above',(-38,14,24),(-74,44,-2),26)
cl('Camera 23 - Gym',bb,(.7,1.0,F1+1.6),(11,6.2,F1+1.0),17); cl('Camera 24 - Snooker Room',fb,(9.2,.7,F1+1.7),(3.2,5.6,F1+.95),18); cl('Camera 25 - Squash Court',bb,(SQ+.5,2.0,F0+1.7),(SQ+9,5.0,F0+1.5),17); cl('Camera 26 - Table Tennis',bb,(PX+.9,.8,F1+1.7),(20,6.6,F1+.8),18); cl('Camera 27 - Clubhouse Lobby',fb,(7.4,6.6,F0+1.6),(1.,2.4,F0+.9),18); cl('Camera 28 - Games Room',fb,(PF+.7,4.1,F0+1.65),(17.6,4.4,F0+.75),17); cl('Camera 29 - Yoga Room',bb,(PX+.6,1.0,F0+1.5),(20.6,7.,F0+.6),18); cl('Camera 30 - Party Hall',bb,(.9,1.2,F0+1.6),(13.,6.4,F0+1.),18)
