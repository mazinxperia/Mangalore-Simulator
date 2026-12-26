# gardens, courts and small things on the podium (continued from compound.py)
print('   gardens and courts',flush=True)
rg=random.Random(77)
# ------------------------------------------------------------------ plant models
leaf('Cordyline',srgb(110,22,48),srgb(176,40,84)); leaf('Almond Leaf',srgb(96,128,40),srgb(156,176,70)); leaf('Casuarina Leaf',srgb(52,72,44),srgb(92,112,68)); leaf('Flower Yellow',srgb(236,176,40),srgb(214,86,34)); leaf('Flower White',srgb(236,236,226),srgb(206,214,190)); leaf('Grass Blade',srgb(86,118,40),srgb(142,160,66))
def terminalia(name,h,seed):
    b=MB(); rr=random.Random(seed); b.cyl(0,0,0,h,.075,'Bark',7,r2=.02); nl=5
    for l in range(nl):
        z=h*(.36+.62*l/nl); r=h*(.42-.075*l)*rr.uniform(.9,1.1)
        for k in range(7):
            a=k*6.283/7+l*.5; e=Vector((math.cos(a)*r,math.sin(a)*r,z+r*.18)); o=Vector((0,0,z)); s=Vector((-math.sin(a),math.cos(a),0))*.018; b.poly([tuple(o-s),tuple(o+s),tuple(e+s*.4),tuple(e-s*.4)],'Bark')
            for i in range(40): t=rr.uniform(.2,1.08); p=o.lerp(e,t)+Vector((rr.gauss(0,.16),rr.gauss(0,.16),rr.uniform(-.03,.06)))*(1+r*.25); d=Vector((rr.uniform(-1,1),rr.uniform(-1,1),rr.uniform(-.15,.2))); leafq(b,p,d,Vector((rr.uniform(-.2,.2),rr.uniform(-.2,.2),1)),.23,.14,'Almond Leaf' if rr.random()<.75 else 'Leaf Dark')
    return b.mesh(name)
def casuarina(name,h,seed):
    b=MB(); rr=random.Random(seed); b.cyl(0,0,0,h*.96,.13,'Bark',7,r2=.02)
    for i in range(64):
        t=.14+.84*(i/64); z=h*t; r=h*.26*(1-t)**.7+.3; a=i*2.399; e=Vector((math.cos(a)*r,math.sin(a)*r,z+r*.55)); o=Vector((0,0,z))
        for j in range(30): q=rr.uniform(.15,1.05); p=o.lerp(e,q)+Vector((rr.gauss(0,.2),rr.gauss(0,.2),rr.gauss(0,.2))); leafq(b,p,Vector((math.cos(a)+rr.uniform(-.9,.9),math.sin(a)+rr.uniform(-.9,.9),rr.uniform(-.9,.7))),Vector((0,0,1)),rr.uniform(.55,.95),.13,'Casuarina Leaf')
    return b.mesh(name)
def blades(name,h,n,rad,w,mats,seed,flower=None,fl=.0):
    b=MB(); rr=random.Random(seed)
    for i in range(n):
        a=rr.uniform(0,6.283); r=rad*rr.random()**.5; p=Vector((math.cos(a)*r,math.sin(a)*r,0)); d=Vector((math.cos(a)*rr.uniform(.1,.6),math.sin(a)*rr.uniform(.1,.6),1)).normalized(); l=h*rr.uniform(.7,1.15); s=Vector((-d.y,d.x,0)); s=s.normalized()*w/2 if s.length>1e-3 else Vector((w/2,0,0)); m=p+d*l*.6; e=p+d*l*.9+Vector((d.x,d.y,-.12))*l*.35; mt=mats[rr.random()<.4]; b.poly([tuple(p),tuple(m-s),tuple(e),tuple(m+s)],mt)
        if flower and rr.random()<fl: q=p+Vector((0,0,l*rr.uniform(.85,1.05))); 
        else: continue
        for k in range(3): leafq(b,q,Vector((rr.uniform(-1,1),rr.uniform(-1,1),rr.uniform(0,1))),Vector((0,0,1)),.13,.09,flower)
    return b.mesh(name)
def frangipani(name,seed):
    b=MB(); rr=random.Random(seed); b.cyl(0,0,0,1.1,.06,'Bark',6,r2=.045)
    for i in range(7):
        a=i*.9; e=Vector((math.cos(a)*rr.uniform(.5,.9),math.sin(a)*rr.uniform(.5,.9),rr.uniform(1.7,2.5))); beam(b,(0,0,1.05),tuple(e),.045,.045,'Bark')
        for k in range(26): t=k*2.4; leafq(b,e+Vector((0,0,-.012*k+.1)),Vector((math.cos(t),math.sin(t),rr.uniform(-.5,.9))),Vector((0,0,1)),rr.uniform(.26,.42),.12,'Leaf Dark' if rr.random()<.6 else 'Leaf Light')
    return b.mesh(name)
def grasspatch(name,seed):
    b=MB(); rr=random.Random(seed)
    for i in range(420): p=Vector((rr.uniform(-.5,.5),rr.uniform(-.5,.5),0)); d=Vector((rr.uniform(-.5,.5),rr.uniform(-.5,.5),1)); l=rr.uniform(.035,.085); b.poly([tuple(p-Vector((.004,0,0))),tuple(p+Vector((.004,0,0))),tuple(p+d*l)],'Grass Blade')
    return b.mesh(name)
G2=('Leaf Dark','Leaf Light'); PLN={}
PL_=[('almond1',terminalia('Layered Almond Tree A',6.2,1)),('almond2',terminalia('Layered Almond Tree B',4.8,2)),('casu1',casuarina('Casuarina Tree A',12.5,3)),('casu2',casuarina('Casuarina Tree B',9.,4)),('cord',blades('Red Cordyline',1.25,120,.42,.10,('Cordyline','Cordyline'),5)),('ginger',blades('Red Ginger',1.05,110,.45,.09,G2,6,'Flower Pink',.12)),('canna',blades('Yellow Canna',.95,100,.42,.10,G2[::-1],7,'Flower Yellow',.5)),('hedge',bush('Hedge Bush',.62,.95,620,.09,G2,8)),('hedge2',bush('Hedge Bush Light',.6,.85,560,.09,G2[::-1],9)),('ground',bush('Ground Cover White',.55,.32,420,.08,G2[::-1],10,flowers=0.)),('frang',frangipani('Frangipani',11)),('areca',PALM[0]),('areca2',PALM[1]),('boug',TREE[2]),('tree',TREE[0]),('shrub',BUSH[0]),('shrubf',BUSH[2]),('grass',blades('Tall Grass',.6,90,.4,.03,('Grass Blade','Leaf Light'),12)),('vine',VINE[0]),('palm',HI[0]),('palm2',HI[1])]
LP=library('Garden Plants',[m for _,m in PL_]); PI_={k:i for i,(k,_) in enumerate(PL_)}
GP=[]                                                                      # x,y,z,rot,scale,kind   (plan frame)
def plant(k,x,y,z,s=1.,r=None): GP.append((x,y,z,rg.uniform(0,6.28) if r is None else r,s*rg.uniform(.86,1.14),PI_[k]))
WB=PB()                                                                    # garden walls
def planter(x0,x1,y0,y1,h=.5,kinds=('hedge',),dens=1.1,trees=(),base=0.,wall=True,t=.2):
    if wall:
        for a in((x0,x1,y0,y0+t),(x0,x1,y1-t,y1),(x0,x0+t,y0+t,y1-t),(x1-t,x1,y0+t,y1-t)): WB.box(*a,base,base+h,'Sage Wall',skip='b'); WB.box(*a,base+h,base+h+.05,'Coping Stone',skip='b')
    WB.box(x0+t,x1-t,y0+t,y1-t,base,base+h-.05,'Planter Soil',skip='b'); nx1=max(1,int((x1-x0-.5)*dens));ny1=max(1,int((y1-y0-.5)*dens))
    for i in range(nx1):
        for j in range(ny1): plant(rg.choice(kinds),x0+.3+(x1-x0-.6)*(i+rg.uniform(.2,.8))/nx1,y0+.3+(y1-y0-.6)*(j+rg.uniform(.2,.8))/ny1,base+h-.07)
    for k,n in trees:
        for i in range(n): plant(k,x0+(x1-x0)*(i+rg.uniform(.3,.7))/n if x1-x0>y1-y0 else rg.uniform(x0+.6,x1-.6),rg.uniform(y0+.6,y1-.6) if x1-x0>y1-y0 else y0+(y1-y0)*(i+rg.uniform(.3,.7))/n,base+h-.08)
MIX=('hedge','hedge2','shrub','cord'); LOW=('hedge2','canna','ginger','shrubf')
planter(-44.7,-38.5,6.3,22.4,.35,('grass','hedge2','ground'),.55,(('almond1',8),('almond2',5))); planter(-38.4,-31.4,5.,22.,.45,('shrub','hedge2','shrubf','grass'),.55,(('almond1',7),('tree',4)))
planter(-26.6,-15.4,25.6,29.,.5,MIX,.9,(('almond2',3),)); planter(-14.6,11.2,25.9,28.8,.5,('cord','hedge','areca2'),.95,(('casu2',5),)); planter(18.9,28.2,21.8,25.2,.5,('hedge','shrubf','cord'),.9,(('areca',2),('boug',2)))
planter(35.4,58.8,15.4,17.1,.6,('cord','hedge','cord'),1.05,(('casu2',3),)); planter(59.4,69.,12.3,14.,.6,('cord','ginger'),1.05); planter(74.8,88.,.4,2.5,.5,('hedge','ginger','areca2'),1.,(('almond2',2),))
planter(-44.7,-40.2,-11.3,-6.5,.5,MIX,.9,(('palm',1),)); planter(-39.8,-34.6,-13.9,-6.5,.5,MIX,.8,(('almond2',2),)); planter(-19.4,-1.6,-28.7,-25.6,.5,('hedge','hedge2','shrubf'),.95,(('almond2',3),)); planter(15.7,19.6,-38.9,-26.5,.5,MIX,.85,(('boug',3),)); planter(20.3,30.,-41.7,-39.6,.5,('hedge',),1.05); planter(39.2,43.4,-54.,-43.,.5,('hedge','shrubf','cord'),.9,(('almond1',2),)); planter(43.8,54.6,-54.7,-51.6,.5,('hedge','ginger'),.95)
planter(55.1,57.,-65.,-53.4,.5,('hedge',),1.05); planter(66.2,68.,-65.,-53.4,.5,('hedge',),1.05); planter(57.2,66.,-65.,-63.,.5,('hedge',),1.05); planter(71.,93.8,-54.1,-51.9,.5,('hedge','cord'),1.,(('almond2',3),)); planter(100.4,106.8,-66.9,-65.,.5,('hedge',),1.05); planter(107.3,117.,-70.,-66.6,.5,MIX,.95,(('almond2',2),))
planter(104.,122.,-27.4,-24.6,.4,LOW,.8,(('almond1',4),)); planter(104.,113.,-24.2,-19.6,.4,('canna','shrubf','ginger'),.95,(('almond1',2),)); planter(127.4,132.4,-48.,-34.,.45,LOW,.75,(('almond1',4),))
for i in range(12):
    a=np.array((131.4,-85.4))+(np.array((176.4,-103.4))-np.array((131.4,-85.4)))*(i+.5)/12
    for j in range(4): plant(rg.choice(MIX),a[0]+rg.uniform(-1.6,1.6),a[1]+rg.uniform(.7,1.7),0.)
b=PB(); flat(b,[(180.8,-49.6),(193.4,-53.8),(189.8,-62.4),(184.6,-60.2)],.02,'Lawn'); flat(b,[(166.,-96.),(176.4,-100.6),(180.,-92.),(176.,-89.6)],.02,'Lawn')
flat(b,[(28.6,-9),(41.4,-9),(41.4,-15.4),(28.6,-15.4)],.02,'Lawn'); flat(b,[(28.6,-17.4),(41.4,-17.4),(41.4,-27.6),(28.6,-27.6)],.02,'Lawn'); flat(b,[(29,-30),(41,-30),(42,-34.6),(36,-35.8),(30,-34.6)],.02,'Lawn'); put(b.mesh('Podium Lawns'),c21)
for x,y in((184,-54),(188,-55.5),(187,-59),(172,-94),(170,-95.6),(176,-96)): plant('almond1',x,y,0.)
# tree court between A and B: grey cube planters, benches
CUBE=[(30.2,-10.4),(34.8,-13.6),(39.8,-10.6),(30.6,-19.6),(39.4,-18.8),(35.,-22.4),(30.4,-25.8),(39.6,-26.),(35,-32.4)]
for i,(x,y) in enumerate(CUBE): planter(x-.85,x+.85,y-.85,y+.85,1.0,('ground',),1.2,((('frang','tree','areca','frang','boug')[i%5],1),),t=.16)
for x,y in((33.4,-18.6),(36.8,-26.4),(33,-11)): planter(x-1.7,x+1.7,y-.5,y+.5,.45,('cord','hedge2'),1.4,wall=False)
put(WB.mesh('Garden Walls'),c26,'Garden Bed Walls and Soil')
def bench(b,x,y,a):
    M0=b.M.copy(); b.M=M0@Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z'); b.box(-1.1,1.1,-.24,.24,0,.42,'Bench Stone',skip='b')
    for i in range(3): b.box(-.75,.75,-.21+i*.145,-.09+i*.145,.42,.46,'Bench Timber')
    for i in range(2): b.box(-.75,.75,.24,.28,.55+i*.15,.67+i*.15,'Bench Timber')
    for s in(-.6,.6): b.box(s-.03,s+.03,.24,.27,.42,.84,'Dark Metal')
    b.M=M0
b=PB()
for x,y,a in((33,-9.7,0),(37,-9.7,0),(28.9,-22.4,90),(41.1,-22.4,-90),(33,-28.,180),(37.,-28.,180),(-24,24.4,20),(8,-26.4,0),(3,-26.4,0),(-2,24.6,180),(61,-62.2,180),(59,-54.4,0),(63,-54.4,0),(80,1.2,180),(-32,24.2,-90),(-32,27.6,-90),(127,-31,90),(147,-37.4,-35),(182.,-66,-68)): bench(b,x,y,math.radians(a))
put(b.mesh('Benches'),c26)
def perg(b,x,y,L_,W_,a,h=2.75,slats=18,fins=False):
    M0=b.M.copy(); b.M=M0@Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(a),4,'Z'); n=max(2,round(L_/2.6)+1)
    for i in range(n):
        X=-L_/2+L_*i/(n-1)
        for s in(-1,1): b.box(X-.07,X+.07,s*W_/2-.07,s*W_/2+.07,0,h,'Pergola Steel',skip='b')
        b.box(X-.05,X+.05,-W_/2,W_/2,h-.14,h,'Pergola Steel')
    for s in(-1,1): b.box(-L_/2-.07,L_/2+.07,s*W_/2-.07,s*W_/2+.07,h-.02,h+.13,'Pergola Steel')
    for i in range(slats): Y=-W_/2+W_*(i+.5)/slats; b.box(-L_/2,L_/2,Y-.018,Y+.018,h+.02,h+.09,'Pergola Steel')
    if fins:
        for i in range(12): X=-L_/2+L_*(i+.5)/12; b.box(X-.02,X+.02,W_/2-.04,W_/2+.04,.45,h,'Pergola Steel')
    b.M=M0
b=PB()
for a in((-28.4,27.6,10.5,3.0,0,2.8,20),(-22.6,22.6,5.2,2.8,-35,2.7,16),(29.6,18.2,0,0,0),(61.4,-58.,5.,3.4,0,2.7,16,True),(70.9,7.6,6.4,2.2,90,2.7,14,True),(28.4,-4.8+0,0,0,0),(12.,-25.8,5.6,2.2,0,2.6,14,True),(129.5,-55.,5.,2.6,55,2.7,14),(101.4,-20.,5.4,2.4,90,2.7,14,True)):
    if a[2]: perg(b,*a)
put(b.mesh('Pergolas'),c26); 
for i in range(26): plant('vine',-33.4+i*.4,29.1 if i%2 else 26.1,2.9,.9)
# climbers hanging over the podium edge, and big trees just outside it
for p,q in zip(DECK,DECK[1:]+DECK[:1]):
    l=math.dist(p,q); u=(np.array(q)-p)/max(l,1e-6); n_=np.array((u[1],-u[0])); a=math.atan2(n_[0],-n_[1])
    for i in range(int(l/1.5)):
        x,y=np.array(p)+u*(i+.5)*1.5+n_*.08
        if rg.random()<.62: plant('vine',x,y,rg.choice((.1,.35,-.2)),rg.uniform(.9,1.6),a)
        if rg.random()<.42: plant('vine',x,y,L1+.8,rg.uniform(1.,1.7),a)
sx_=np.array([(-30,38.4),(-20,36.6),(-10,34.5),(0,33.6),(9,33.4),(18,30.4),(26,29.4),(33,22.4),(42,21.4),(51,21.6),(60,20),(68,18),(77,14),(84,8),(93,5),(101,1.2),(110,-5.6),(120,-11),(130,-18),(140,-24),(150,-30),(160,-34.6),(170,-39)])
for i,(x,y) in enumerate(sx_):
    for d in range(2): plant(rg.choice(('casu1','casu1','casu2','palm2','palm')),x+rg.uniform(-3,3),y+rg.uniform(-1.6,2.4),-8.0,rg.uniform(.85,1.2))
for x,y in((-37,-18),(-30,-23),(-24,-28.6),(-12,-33),(0,-33.6),(10,-34),(24,-46.6),(33,-47),(36,-54),(46,-60),(75,-75),(88,-74.6),(100,-72.6),(112,-75),(124,-88),(140,-95.4),(156,-102)): plant(rg.choice(('palm','palm2','palm2','almond1','tree')),x+rg.uniform(-2,2),y+rg.uniform(-2,1),-7.6,rg.uniform(.9,1.25))
# ------------------------------------------------------------------ play area, skating rink
b=PB(); PLAY=catmull([(31.4,2.6),(31,6),(33,10.4),(37,13.8),(42,14.9)],5)+[(42,2.6)]; SK=[(42.3,2.6)]+catmull([(42.3,14.9),(49,14.9),(56,13.2),(63,11.),(68.6,9.6)],5)+[(68.6,2.6)]
flat(b,PLAY,.03,'Rubber Waves'); flat(b,SK,.05,'Skating Concrete'); put(b.mesh('Play and Skating Floor'),c25,'Play Area (rubber waves) and Skating Rink')
b=PB()
for L_ in(PLAY,SK):
    for p,q in zip(L_,L_[1:]+L_[:1]):
        l=math.dist(p,q); 
        if l<.05: continue
        n_=np.array((q[1]-p[1],-(q[0]-p[0])))/l
        if min(p[1],q[1])<2.7 and abs(p[1]-q[1])<.1: h_=.18
        elif abs(p[0]-q[0])<.35 and l>5: h_=.0
        else: h_=.42
        if h_: a,c=np.array(p),np.array(q); d=(c-a)/l*.02; o=n_*.22; Q_=[a-d,c+d,c+d+o,a-d+o]; Q_=ccw([tuple(v) for v in Q_]); b.prism(Q_,0,h_,'Sage Wall',top='Coping Stone')
def hoops(b,P_,z,step=1.5,h=.62):
    r=resample(P_,step)
    for p,q in zip(r,r[1:]): u=(np.array(q)-p); a=np.array(p)+u*.06; c=np.array(p)+u*.94; beam(b,(*a,z),(*a,z+h),.045,.045,'Steel'); beam(b,(*c,z),(*c,z+h),.045,.045,'Steel'); beam(b,(*a,z+h),(*c,z+h),.045,.045,'Steel')
hoops(b,SK[1:],.42); hoops(b,[(42.15,2.9),(42.15,14.6)],.0,1.6,.85); put(b.mesh('Skating Rails'),c25,'Skating Rink and Play Area Walls, Rails')
plain('Toy Yellow',srgb(236,184,34),.35); plain('Toy Blue',srgb(28,96,176),.35); plain('Toy Red',srgb(204,44,40),.35); plain('Toy Green',srgb(58,150,70),.35)
b=PB(); x,y=36.6,10.2                                                       # slide tower
for a in(-.7,.7):
    for c in(-.7,.7): b.box(x+a-.05,x+a+.05,y+c-.05,y+c+.05,0,2.9,'Toy Blue')
b.box(x-.75,x+.75,y-.75,y+.75,1.3,1.38,'Toy Yellow'); b.poly([(x-.95,y-.95,2.8),(x+.95,y-.95,2.8),(x,y,3.6)],'Toy Red'); b.poly([(x+.95,y-.95,2.8),(x+.95,y+.95,2.8),(x,y,3.6)],'Toy Red'); b.poly([(x+.95,y+.95,2.8),(x-.95,y+.95,2.8),(x,y,3.6)],'Toy Red'); b.poly([(x-.95,y+.95,2.8),(x-.95,y-.95,2.8),(x,y,3.6)],'Toy Red')
sl=[(x,y-.75,1.36),(x,y-1.6,1.0),(x,y-2.5,.52),(x,y-3.2,.24),(x,y-3.7,.2)]
for p,q in zip(sl,sl[1:]): b.poly([(p[0]-.27,p[1],p[2]),(q[0]-.27,q[1],q[2]),(q[0]+.27,q[1],q[2]),(p[0]+.27,p[1],p[2])],'Toy Yellow'); [beam(b,(p[0]+s*.29,p[1],p[2]+.1),(q[0]+s*.29,q[1],q[2]+.1),.05,.2,'Toy Yellow') for s in(-1,1)]
for i in range(5): b.box(x+.75,x+1.15+.0,y-.3,y+.3,.22+i*.26-.02,.24+i*.26,'Toy Green') if 0 else b.box(x+.72+(4-i)*.22,x+.94+(4-i)*.22,y-.3,y+.3,.2+i*.26,.24+i*.26,'Toy Green')
x,y=35.,5.6                                                                 # swings
for s in(-1.9,1.9): beam(b,(x+s,y-.8,0),(x+s,y,2.3),.07,.07,'Toy Blue'); beam(b,(x+s,y+.8,0),(x+s,y,2.3),.07,.07,'Toy Blue')
beam(b,(x-1.9,y,2.3),(x+1.9,y,2.3),.08,.08,'Toy Blue')
for s in(-.8,.8): b.box(x+s-.24,x+s+.24,y-.09,y+.09,.48,.52,'Black Trim'); beam(b,(x+s-.22,y,.5),(x+s-.22,y,2.3),.015,.015,'Steel'); beam(b,(x+s+.22,y,.5),(x+s+.22,y,2.3),.015,.015,'Steel')
beam(b,(39,4.4,.35),(41.2,5.6,.75),.14,.06,'Toy Red'); b.box(40,40.2,4.9,5.1,0,.55,'Toy Blue')
for i,(x,y) in enumerate(((39.4,12.6),(40.8,10.6))): b.cyl(x,y,0,.35,.09,'Steel',10); b.box(x-.32,x+.32,y-.07,y+.07,.35,.8,('Toy Red','Toy Green')[i]); b.box(x+.18,x+.34,y-.06,y+.06,.8,1.0,('Toy Yellow','Toy Blue')[i])
put(b.mesh('Play Equipment'),c25,'Slide, Swings, See-saw')
# ------------------------------------------------------------------ courts
def ln(b,x0,y0,x1,y1,z,w=.05,m='White Paint Line'):
    if abs(x1-x0)>abs(y1-y0): b.box(min(x0,x1),max(x0,x1),y0-w/2,y0+w/2,z,z+.003,m,skip='b')
    else: b.box(x0-w/2,x0+w/2,min(y0,y1),max(y0,y1),z,z+.003,m,skip='b')
def arc(b,cx,cy,r,a0,a1,z,w=.05,n=28):
    for i in range(n): p,q=[(cx+math.cos(t)*r,cy+math.sin(t)*r) for t in(a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n)]; u=np.array(q)-p; u/=max(np.hypot(*u),1e-6); nn=np.array((-u[1],u[0]))*w/2; b.poly([(*(np.array(p)-nn),z),(*(np.array(q)-nn),z),(*(np.array(q)+nn),z),(*(np.array(p)+nn),z)],'White Paint Line')
b=PB(); x0,x1,y0,y1=68.6,94.9,-70.,-54.8; cx,cy=(x0+x1)/2,(y0+y1)/2; b.box(x0,x1,y0,y1,0,.02,'Acrylic Terracotta',skip='b'); X0,X1,Y0,Y1=x0+.9,x1-.9,y0+.7,y1-.7; b.box(X0,X0+4.9,cy-2.2,cy+2.2,.02,.022,'Acrylic Green',skip='b'); b.box(X1-4.9,X1,cy-2.2,cy+2.2,.02,.022,'Acrylic Green',skip='b')
for a in((X0,Y0,X1,Y0),(X0,Y1,X1,Y1),(X0,Y0,X0,Y1),(X1,Y0,X1,Y1),(cx,Y0,cx,Y1),(X0,cy-2.2,X0+4.9,cy-2.2),(X0,cy+2.2,X0+4.9,cy+2.2),(X0+4.9,cy-2.2,X0+4.9,cy+2.2),(X1-4.9,cy-2.2,X1,cy-2.2),(X1-4.9,cy+2.2,X1,cy+2.2),(X1-4.9,cy-2.2,X1-4.9,cy+2.2)): ln(b,*a,.024)
arc(b,cx,cy,1.8,0,6.2832,.026); arc(b,X0+1.3,cy,6.1,-1.35,1.35,.026); arc(b,X1-1.3,cy,6.1,math.pi-1.35,math.pi+1.35,.026); arc(b,X0+4.9,cy,1.8,-math.pi/2,math.pi/2,.026); arc(b,X1-4.9,cy,1.8,math.pi/2,1.5*math.pi,.026)
for s,x in((1,X0-.5),(-1,X1+.5)):
    b.cyl(x,cy,0,3.2,.09,'Bus Stripe',12); beam(b,(x,cy,3.1),(x+s*1.5,cy,3.35),.1,.1,'Bus Stripe'); b.box(x+s*1.5-.03,x+s*1.5+.03,cy-.9,cy+.9,2.9,3.95,'Goal White'); b.box(x+s*1.5+s*.031,x+s*1.5+s*.04,cy-.3,cy+.3,3.05,3.5,'Pipe Red'); n=16
    for i in range(n): a0,a1=i*2*math.pi/n,(i+1)*2*math.pi/n; beam(b,(x+s*1.8+math.cos(a0)*.23,cy+math.sin(a0)*.23,3.05),(x+s*1.8+math.cos(a1)*.23,cy+math.sin(a1)*.23,3.05),.025,.025,'Boom Orange'); beam(b,(x+s*1.8+math.cos(a0)*.23,cy+math.sin(a0)*.23,3.05),(x+s*1.8+math.cos(a0)*.14,cy+math.sin(a0)*.14,2.62),.008,.008,'Goal White')
put(b.mesh('Basketball Court'),c25)
def cage_(name,x0,x1,y0,y1,h,gate=None,step=3.1):
    b=PB(); C_=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for p,q in zip(C_,C_[1:]+C_[:1]):
        r=resample([p,q],step)
        for a,c in zip(r,r[1:]):
            b.cyl(a[0],a[1],0,h,.045,'Fence Green',8)
            for z in(.08,h/2,h): beam(b,(*a,z),(*c,z),.045,.045,'Fence Green')
            b.poly([(*a,.08),(*c,.08),(*c,h),(*a,h)],'Fence Mesh')
    put(b.mesh(name),c25)
cage_('Basketball Fence',68.45,95.05,-70.15,-54.65,4.2); cage_('Football Fence',101.4,124.3,-61.6,-29.6,5.2)
b=PB(); x0,x1,y0,y1=102.6,123.1,-60.6,-30.6; b.box(x0-1.1,x1+1.1,y0-.9,y1+.9,0,.014,'Bench Stone',skip='b'); b.box(x0,x1,y0,y1,0,.03,'Turf',skip='b'); X0,X1,Y0,Y1=x0+.8,x1-.8,y0+.8,y1-.8; cx,cy=(x0+x1)/2,(y0+y1)/2
for a in((X0,Y0,X1,Y0),(X0,Y1,X1,Y1),(X0,Y0,X0,Y1),(X1,Y0,X1,Y1),(X0,cy,X1,cy),(cx-4,Y0+3.4,cx+4,Y0+3.4),(cx-4,Y0,cx-4,Y0+3.4),(cx+4,Y0,cx+4,Y0+3.4),(cx-4,Y1-3.4,cx+4,Y1-3.4),(cx-4,Y1-3.4,cx-4,Y1),(cx+4,Y1-3.4,cx+4,Y1)): ln(b,*a,.034,.09)
arc(b,cx,cy,2.6,0,6.2832,.036,.09)
for s,y in((1,Y0),(-1,Y1)):
    for x in(cx-1.5,cx+1.5): b.box(x-.04,x+.04,y-.04,y+.04,0,2.05,'Goal White'); beam(b,(x,y,2.02),(x,y-s*.75,.05),.04,.04,'Goal White')
    beam(b,(cx-1.5,y,2.02),(cx+1.5,y,2.02),.08,.08,'Goal White'); b.poly([(cx-1.5,y,2.02),(cx+1.5,y,2.02),(cx+1.5,y-s*.75,.05),(cx-1.5,y-s*.75,.05)],'Fence Mesh')
for x in(x0-1.6,x1+1.6):
    for y in(y0+5,y1-5):
        b.cyl(x,y,0,8.5,.08,'Pergola Steel',10,r2=.05); s=1 if x<cx else -1
        for d in(-.35,.35): b.box(x+s*.05,x+s*.4,y+d-.22,y+d+.22,8.2,8.5,'Black Trim'); b.poly([(x+s*.41,y+d-.2,8.22),(x+s*.41,y+d+.2,8.22),(x+s*.30,y+d+.2,8.14),(x+s*.30,y+d-.2,8.14)][::s],'Street Lamp')
put(b.mesh('Football Court'),c25,'Football Court, Goals, Floodlights')
b=PB(); a=np.array((187.6,-64.)); e=np.array((176.8,-90.6)); u=(e-a)/np.hypot(*(e-a)); n_=np.array((-u[1],u[0]))*1.75; flat(b,[tuple(a-n_),tuple(a+n_),tuple(e+n_),tuple(e-n_)],.03,'Turf'); L_=float(np.hypot(*(e-a)))
c1=a+u*(L_/2-10.06);c2=a+u*(L_/2+10.06); pn=n_*.75; flat(b,[tuple(c1-pn),tuple(c1+pn),tuple(c2+pn),tuple(c2-pn)],.036,'Skating Concrete')
for c in(c1,c2):
    for k in(-.11,0,.11): p=c+n_/1.75*k; b.cyl(p[0],p[1],0,.72,.02,'Toy Yellow',8)
for i in range(10):
    p=a+(e-a)*i/9
    for s in(-1,1): q=p+n_*1.06*s; b.cyl(q[0],q[1],0,3.4,.035,'Fence Green',8)
    beam(b,(*(p-n_*1.06),3.4),(*(p+n_*1.06),3.4),.04,.04,'Fence Green')
for s in(-1,1): b.poly([(*(a+n_*1.06*s),.05),(*(e+n_*1.06*s),.05),(*(e+n_*1.06*s),3.4),(*(a+n_*1.06*s),3.4)],'Fence Mesh')
put(b.mesh('Cricket Net'),c25,'Cricket Practice Pitch')
# ------------------------------------------------------------------ lamps, bins, boundary wall, empty places
def walk(P_,st):
    P_=np.array(P_); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P_,axis=0).T))]; q=np.arange(st/2,s[-1],st); return [(float(np.interp(a,s,P_[:,0])),float(np.interp(a,s,P_[:,1]))) for a in q]
def lamp_():
    b=MB(); b.cyl(0,0,0,3.7,.055,'Black Trim',10,r2=.038); b.cyl(0,0,0,.35,.085,'Black Trim',10); b.cyl(0,0,3.66,3.78,.10,'Black Trim',14,r2=.36); b.cyl(0,0,3.78,3.82,.37,'Bench Stone',18); b.poly([(math.cos(-a*math.pi/8)*.30,math.sin(-a*math.pi/8)*.30,3.655) for a in range(16)],'Garden Lamp'); return b.mesh('Garden Lamp Post')
def bin_(): b=MB(); b.box(-.22,.22,-.22,.22,.08,.85,'Pipe Red'); b.box(-.24,.24,-.24,.24,.85,.92,'Pipe Red'); return b.mesh('Red Dustbin')
LG=library('Garden Lamps and Bins',[lamp_(),bin_()]); lp=[]
for q,o,st in((JA,3.4,15.),(JB,-3.3,14.),(JC,-3.,13.),(JD,2.9,13.)):
    r=np.array(walk(q,st)); s=side_of(r,o)
    for x,y in s:
        if inD([x],[y],.9)[0] and not(-20.9<x<20.9 and -17.8<y<17.8) and not pip([x],[y],[(101,-62),(125,-62),(125,-29),(101,-29)])[0]: lp.append((x,y,0.,0))
WK=None
lp+=[(-44.4,2.9,0,0),(-103,16.6,GZ,0),(-88,29.6,GZ,0),(-62.4,28.8,GZ,0),(-97,36,GZ,0),(-95.6,48.4,.06,0),(-93.4,38.,.06,0),(-91.,31.4,.06,0),(-78.2,25.6,.06,0),(-77.3,38.6,.06,0),(-84.2,50.4,.06,0),(41.4,1.7,0,1),(69.4,3.4,0,1),(29.,-8.4,0,1),(-31.6,24.6,0,1),(100.6,-28.4,0,1)]
for i in range(5,len(ER)-12,7): p=side_of(ER,-5.6)[i]; lp.append((p[0],p[1],float(ERZ[i])+.1,0))
scatter('Garden Lamp Posts and Bins',[W3(x,y,z) for x,y,z,_ in lp],np.zeros(len(lp)),np.ones(len(lp)),[k for *_,k in lp],LG,c26)
BW=[W2P(*p) for p in SITE]; BW=[tuple(p) for p in BW]
def bwall(P_,name,mat='Old Concrete',h=2.1):
    r=np.array(resample(P_,3.)); w=np.array([P2W(*p) for p in r]); z=np.maximum(Gz(w[:,0],w[:,1]),-9.); wallstrip(r,z-1.2,z+h,.2,mat,'Concrete Plain',c26,name,False)
bwall(BW[:12],'Boundary Wall - Stream Side'); bwall(BW[12:23],'Boundary Wall - West Side'); bwall(BW[23:25]+[(-102.5,16.2),(-101,18.6)],'Boundary Wall - Gate Side') if 0 else None
b=PB(); octB=[(20.6,-11.55),(20.6,11.55),(12.05,17.4),(-12.05,17.4),(-20.6,11.55),(-20.6,-11.55),(-12.05,-17.4),(12.05,-17.4)]
BC=dict(B=((70.07,-26.72),0.),C=((154.68,-63.78),-19.))
# trees along the entrance road
for i in range(5,len(ER)-15):
    if i%2==0: p=side_of(ER,5.6)[i]; plant('almond2',p[0],p[1],float(ERZ[i]),rg.uniform(.9,1.2))
    p=side_of(ER,-6.4)[i]; plant(rg.choice(('ginger','areca2','shrub','hedge2','areca','ground')),p[0],p[1],float(ERZ[i])); p=side_of(ER,-8.2)[i]; plant(rg.choice(('palm','palm2','areca','tree','boug')) if i%2 else 'shrub',p[0],p[1],float(ERZ[i]),rg.uniform(.9,1.2)); p=side_of(ER,4.4)[i]; plant('ground',p[0],p[1],float(ERZ[i]))
for i in range(11): t=21.2+i*1.02; p=GO+GU*t-GN*1.55; plant('hedge2',p[0],p[1],GZ+.2,.62); p=GO+GU*(t+.4)-GN*2.4; plant(rg.choice(('ground','ground','hedge2')),p[0],p[1],GZ+.2,.55)
for t,d in((-3.4,-2.),(-2.6,3.4),(33.5,-2.6),(35.4,-2.),(37.6,-2.2)): p=GO+GU*t+GN*d; plant('palm' if t<0 else 'ginger',p[0],p[1],GZ,1.1)
# hedge between ramp and drop-off, ramp side beds, clubhouse garden trees
for i in range(len(R3)-2): 
    for d in(-5.2,-4.6):
        p=side_of(R3,d)[i]
        if np.min(np.hypot(RL_[:,0]-p[0],RL_[:,1]-p[1]))<5.: continue
        plant('shrubf' if rg.random()<.4 else 'hedge',p[0],p[1],GZ,.95)
for i in range(4,len(RL_)-2): p=side_of(RL_,-5.1)[i]; plant('hedge' if i%3 else 'shrubf',p[0],p[1],max(-6.9,float(rz[i])-1.4),1.); 
for x,y in((-57,11),(-53,8),(-49,12),(-55,7.4),(-48.4,7.4),(-50.6,14.)): plant(rg.choice(('almond1','tree','almond1')),x,y,-6.9,rg.uniform(1.,1.35))
for x,y in((-103,41.4),(-98.6,38.),(-97.,61.6),(-90,60.6),(-85.4,60.6),(-109,57)): plant(rg.choice(('almond1','almond1','areca')),x,y,-6.5,rg.uniform(1.,1.3))
for i in range(46): x,y=rg.uniform(-116,-84),rg.uniform(60,72); (pip([P2W(x,y)[0]],[P2W(x,y)[1]],SITE)[0] and plant(rg.choice(('casu1','palm','palm2','tree','casu2')),x,y,-7.,rg.uniform(.9,1.25)))
for i in range(30):
    x=rg.uniform(-80,-40); y=65.4-(x+80)*.614+rg.uniform(4.6,8.4); plant(rg.choice(('casu1','casu1','casu2','palm2')),x,y,-7.3,rg.uniform(.9,1.2))
A=np.array(GP); big=np.isin(A[:,5],[PI_[k] for k in('palm','palm2','casu1','casu2','tree','almond1','almond2','boug')])
for nm,m in(('Garden Trees and Palms',big),('Garden Shrubs, Hedges, Flowers, Creepers',~big)): Q_=A[m]; scatter(nm,[W3(*q[:3]) for q in Q_],Q_[:,3]-math.radians(40),Q_[:,4],Q_[:,5].astype(int),LP,c27,False)
print('   garden plants',len(GP),flush=True)
# stream water
sv,sf,so=[],[],0
for s in LN['stream']:
    if s['c']=='river' or min(math.hypot(*q) for q in s['p'])>1500: continue
    pp=np.array(resample(s['p'],6.)); V,F,uv=strip(pp,3.4,np.minimum(Gz(pp[:,0],pp[:,1])-1.05,99)); sv.append(V);sf.append(F+so);so+=len(V)
sv and put(fmesh('Stream',np.concatenate(sv),np.concatenate(sf),['River Water']),c31,'Stream beside the Compound')
CAMS=globals().get('CAMS',[])
def cp(nm,p,t,ln): CAMS.append((nm,W3(*p),W3(*t),ln))
cp('Camera 10 - Main Gate',(-113.6,1.2,-4.7),(-113.4,27.,-3.3),20); cp('Camera 11 - Podium Garden, Skating, Play Area',(26,3.6,2.0),(56,10,.9),22); cp('Camera 12 - Football Court',(97.6,-64.5,5.5),(116,-42,0),22); cp('Camera 13 - Parking Below',(3.,-11.2,-1.75),(46,-14,-2.9),20); cp('Camera 14 - Tree Court',(24.8,-20,1.7),(40,-20,.9),22); cp('Camera 15 - Ramp up to the Podium',(-101,27,-4.6),(-60,8,-2.),24)
