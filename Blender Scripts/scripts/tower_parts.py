# continued from build_tower_a.py (shares its variables)
WP='White Paint'
# ============================================================ GROUND FLOOR
print('>> ground floor',flush=True)
b=MB(); b.frame((0,0),(1,0),(0,1)); b.prism(octa(-.6,False),-.6,-.02,'Granite')
for f,(O,S,D) in FACES.items():
    for m in(1,-1):
        b.frame(O,S,D,m)
        if f in('NE','SW'):
            b.box(1.15,1.75,-.10,1.8,-.1,OT,WP); b.box(1.5,1.75,1.8,7,0,FH-.15,WP); b.box(11.1,CX,-.05,1.35,-.1,OT,WP)
            for a in(4.85,8.0): b.box(a,a+.2,0,2.6,0,FH-.15,WP)
            shop=(f=='SW' and m==1)
            if shop:   # small store with green window frames
                for s0,s1 in((1.75,4.85),(5.05,8.0)):
                    n=2; w=(s1-s0)/n; g='Shop Green'
                    b.box(s0,s1,.12,.2,2.35,2.45,g); b.box(s0,s1,.12,.2,.08,.18,g)
                    for i in range(n+1): x=s0+i*w; b.box(min(max(x-.04,s0),s1-.08),min(max(x-.04,s0),s1-.08)+.08,.12,.2,.08,2.45,g)
                    b.poly([(s0,.16,.18),(s1,.16,.18),(s1,.16,2.35),(s0,.16,2.35)],'Window Glass'); b.box(s0,s1,.1,.3,2.45,OT,WP)
                    for z in(.35,.85,1.35,1.85): b.box(s0+.2,s1-.2,.9,1.25,z,z+.03,'Wood')
                b.box(1.75,8.0,5,5.1,0,FH-.15,'Room Wall'); b.box(2.2,7.6,2.4,2.7,2.72,2.76,'Lobby Lamp'); b.box(8.2,11.1,2.6,2.75,0,FH-.15,WP)
            else: b.box(1.75,11.1,2.6,2.75,0,FH-.15,'Balcony White')
            b.box(1.75,11.1,-.05,2.6,-.02,.02,'Granite')
        else:
            for a,e in((3.4,3.6),(6.75,6.95),(8.4,8.6)): b.box(a,e,0,2.8 if a>3.5 else 3.6,0,FH-.15,WP)
            b.box(3.385,3.40,.25,3.6,0,FH-.15,'Red Paint'); b.box(11.08,CY,-.05,2.8,-.1,OT,WP); b.box(3.6,11.08,2.8,2.95,0,FH-.15,'Balcony White')
            b.box(0,3.4,3.6,3.66,2.4,2.5,'Dark Metal'); b.box(0,.04,3.6,3.66,0,2.4,'Dark Metal'); b.box(1.62,1.70,3.6,3.66,0,2.4,'Dark Metal'); b.poly([(0,3.63,0),(3.4,3.63,0),(3.4,3.63,2.4),(0,3.63,2.4)],'Window Glass')
            b.box(1.45,1.49,3.5,3.54,.9,1.6,'Steel'); b.box(0,3.4,-.05,9,-.02,.03,'Granite'); b.box(3.4,11.08,-.05,2.8,-.02,.02,'Granite'); b.box(3.4,3.5,3.6,9,0,FH-.15,'Room Wall'); b.box(0,3.4,9,9.1,0,FH-.15,'Wood')
            for d in(1.2,2.6,4.6,6.6): b.cyl(1.7,d,FH-.19,FH-.16,.11,'Lobby Lamp',12)
            for d in(4.4,6.4,8.2): b.box(.5,2.9,d,d+.35,FH-.20,FH-.17,'Lobby Lamp')
            b.box(.4,3.0,1.3,1.45,FH-.20,FH-.17,'Lobby Lamp'); b.box(0,1.2,7.6,8.3,.02,1.08,'Granite'); b.box(-.0,1.25,7.55,8.35,1.08,1.13,'Balcony White')
            b.box(0,3.4,.0,.22,2.45,OT,WP); b.box(3.6,6.75,1.2,1.35,.0,.55,WP); b.box(3.7,6.65,1.35,2.8,.35,.45,'Soil')
            # honeycomb privacy screen beside the entrance
            q=HEX[0]; X=lambda u:3.65+(u-.1)*5.1; Z=lambda v:2.5-v*1.95
            for u0,v0,u1,v1 in q['edges']:
                if .1<=min(u0,u1) and max(u0,u1)<=.70:
                    c=clip((u0,v0),(u1,v1)); c and b.bar((X(c[0][0]),Z(c[0][1])),(X(c[1][0]),Z(c[1][1])),.03,2.55,2.6,'Screen White')
    if f in('NE','SW'):
        b.frame(O,S,D); stairs(b)
for sx in(1,-1):
    for sy in(1,-1): void_walls(b,sx,sy)
add(b.mesh('Ground Floor'),cS,name='Floor 00 (Ground Floor, Lobby, Shop)')
# ============================================================ STAIR GLASS + ROOF
print('>> roof',flush=True)
b=MB(); TOP=ROOF+PAR
for f in('NE','SW'):
    O,S,D=FACES[f]; b.frame(O,S,D); stairglass(b,.12,ROOF+2.35); b.box(-1.75,1.75,-.14,5.6,ROOF+2.35,ROOF+2.5,WP)
    for m in(1,-1): b.frame(O,S,D,m); b.box(1.15,1.75,-.10,.5,ROOF-.5,ROOF+2.35,WP); b.box(1.45,1.75,.5,5.5,ROOF,ROOF+2.35,'Olive Paint')
    b.frame(O,S,D); b.box(-1.75,1.75,5.4,5.5,ROOF,ROOF+2.35,'Olive Paint')
add(b.mesh('Stair Glass'),cS,name='Staircase Glass (both sides)')
b=MB(); b.frame((0,0),(1,0),(0,1)); b.prism(octa(.15,False),ROOF-.15,ROOF+.03,'Roof Tile',bot='Soffit')
def para(b,s0,s1):
    b.box(s0,s1,-.02,.2,ROOF-.5,TOP,WP); b.box(s0-.02,s1+.02,-.09,.30,TOP,TOP+.10,WP); b.box(s0,s1,.2,.22,ROOF,TOP,'Olive Paint')
for f,(O,S,D) in FACES.items():
    for m in(1,-1): b.frame(O,S,D,m); para(b,1.75 if f in('NE','SW') else 0,CX if f in('NE','SW') else CY)
for n,(O,S,D) in CORN.items(): b.frame(O,S,D); para(b,0,L); b.box(0,L,.0,.02,ROOF-.5,ROOF-.44,WP)
b.frame((0,0),(1,0),(0,1)); OL='Olive Paint'
b.cyl(0,0,ROOF,ROOF+4.3,6.06,OL,72); b.cyl(0,0,ROOF+4.3,ROOF+4.5,6.45,WP,72)
for i in range(14):                                                                  # louvre panels round the drum
    a0=2*math.pi*(i+.18)/14; a1=2*math.pi*(i+.82)/14
    for j in range(17):
        z=ROOF+1.3+j*.14; P=[]
        for t in range(5): a=a0+(a1-a0)*t/4; P.append((math.cos(a),math.sin(a)))
        for p,q in zip(P,P[1:]): b.poly([(p[0]*6.16,p[1]*6.16,z),(q[0]*6.16,q[1]*6.16,z),(q[0]*6.08,q[1]*6.08,z+.10),(p[0]*6.08,p[1]*6.08,z+.10)],'Louvre')
def block(x0,x1,y0,y1,h):
    b.box(x0,x1,y0,y1,ROOF,ROOF+h,OL); b.box(x0-.08,x1+.08,y0-.08,y1+.08,ROOF+h,ROOF+h+.12,OL)
block(5.2,10.4,-3.3,3.3,5.3); block(-9.6,-5.2,-2.5,2.5,4.9); block(-2.6,2.6,5.4,8.4,3.2); block(-2.6,2.6,-8.4,-5.4,3.2)
b.box(6.6,8.6,-3.42,-3.28,ROOF+2.2,ROOF+4.4,'Soffit'); b.box(6.7,8.5,-3.44,-3.40,ROOF+2.3,ROOF+4.3,'Shaft Dark')
for i in range(12): b.box(6.75,8.45,-3.48,-3.42,ROOF+2.4+i*.155,ROOF+2.45+i*.155,'Louvre')
def cage(pts,z,tilt=.35,h=1.05,closed=True):
    """white safety railing leaning outwards"""
    n=len(pts); cx=sum(p[0] for p in pts)/n; cy=sum(p[1] for p in pts)/n
    def o(p,t): dx,dy=p[0]-cx,p[1]-cy; l=math.hypot(dx,dy); return(p[0]+dx/l*t,p[1]+dy/l*t)
    for p,q in zip(pts,pts[1:]+pts[:1]):
        l=math.dist(p,q); k=max(1,round(l/1.1))
        for i in range(k):
            a=(p[0]+(q[0]-p[0])*i/k,p[1]+(q[1]-p[1])*i/k); t=o(a,tilt); r=.02
            b.poly([(a[0]-r,a[1]-r,z),(a[0]+r,a[1]+r,z),(t[0]+r,t[1]+r,z+h),(t[0]-r,t[1]-r,z+h)],'Screen White'); b.poly([(a[0]-r,a[1]+r,z),(a[0]+r,a[1]-r,z),(t[0]+r,t[1]-r,z+h),(t[0]-r,t[1]+r,z+h)],'Screen White')
        for j in range(1,6):
            f=j/5; a,c=o(p,tilt*f),o(q,tilt*f); zz=z+h*f; b.poly([(a[0],a[1],zz-.016),(c[0],c[1],zz-.016),(c[0],c[1],zz+.016),(a[0],a[1],zz+.016)],'Screen White')
cage([(6.3*math.cos(i*math.pi/18),6.3*math.sin(i*math.pi/18)) for i in range(36)],ROOF+4.5)
cage([(5.2,-3.3),(10.4,-3.3),(10.4,3.3),(5.2,3.3)],ROOF+5.42); cage([(-9.6,-2.5),(-5.2,-2.5),(-5.2,2.5),(-9.6,2.5)],ROOF+5.02)
for x0,x1,y0,y1 in((3.2,10.6,3.4,7.6),(-9.8,-3.2,2.7,7.0),(3.2,10.6,-7.6,-3.4),(-9.8,-3.2,-7.0,-2.7)):   # lean-to sheets
    s=1 if y1>0 else -1; hi,lo=(y0,y1) if s>0 else (y1,y0)
    b.poly([(x0,hi,ROOF+2.5),(x1,hi,ROOF+2.5),(x1,lo,ROOF+1.95),(x0,lo,ROOF+1.95)],'Canopy Sheet',rev=s<0)
    for x in(x0+.1,(x0+x1)/2,x1-.1): b.box(x-.04,x+.04,lo-.04,lo+.04,ROOF,ROOF+1.95,'Dark Metal')
    b.box(x0,x1,min(hi,lo),max(hi,lo),ROOF+1.9,ROOF+1.93,'Dark Metal',skip='tb')
def pergola(x0,y0,x1,y1):
    for x in(x0,x1):
        for y in(y0,y1): b.box(x-.06,x+.06,y-.06,y+.06,ROOF,ROOF+2.5,'Dark Metal')
    for i in range(13): x=x0+(x1-x0)*i/12; b.box(x-.03,x+.03,y0-.1,y1+.1,ROOF+2.5,ROOF+2.62,'Dark Metal')
    for y in(y0,y1): b.box(x0-.1,x1+.1,y-.05,y+.05,ROOF+2.38,ROOF+2.5,'Dark Metal')
pergola(11.6,-10.2,17.4,-6.4); pergola(-17.4,6.4,-11.6,10.2)
for i in range(3):
    for j in range(5):                                                               # solar water heaters / panels, north side
        x=-9+j*1.75; y=10.6+i*1.7; b.poly([(x,y,ROOF+.45),(x+1.6,y,ROOF+.45),(x+1.6,y+1.1,ROOF+1.15),(x,y+1.1,ROOF+1.15)],'Solar'); b.poly([(x,y+1.1,ROOF+1.13),(x+1.6,y+1.1,ROOF+1.13),(x+1.6,y,ROOF+.43),(x,y,ROOF+.43)],'Steel')
        for xx in(x+.1,x+1.5): b.box(xx-.02,xx+.02,y+1.0,y+1.04,ROOF,ROOF+1.1,'Steel')
for x,y,l,w in((14.8,2,1,9),(-15.6,-3,1,8),(4,13.4,6,1),(4,-14.4,6,1)): b.box(x,x+l,y,y+w,ROOF,ROOF+.55,OL); b.box(x+.1,x+l-.1,y+.1,y+w-.1,ROOF+.5,ROOF+.56,'Soil')
for x,y in((9.8,-3.5),(9.5,-3.5),(-9.0,2.7),(6.2,3.5)): b.cyl(x,y,ROOF,ROOF+5.2,.05,'Steel',8)
b.cyl(0,0,ROOF+4.5,ROOF+9.5,.035,'Steel',8,r2=.012); b.box(-.35,.35,-.02,.02,ROOF+8.6,ROOF+8.63,'Steel'); b.cyl(8,0,ROOF+5.4,ROOF+7.6,.03,'Steel',8)
add(b.mesh('Roof'),cR,name='Roof, Railing Wall and Plant Rooms')
# ------------------------------------------------------------ sign on the parapet that faces the clubhouse (NW)
b=MB(); O,S,D=FACES['NW']; b.frame(O,(0,-1),D)                       # reads correctly from outside
for i in range(4):
    z=TOP+.25+i*.42; w=1.0
    for sgn in(1,-1): b.poly([(-9.6,.05,z+.52),(-9.6+sgn*w,.05,z),(-9.6+sgn*w,.05,z+.20),(-9.6,.05,z+.72)],'Sign Light' if i%2==0 else 'Sign Blue')
add(b.mesh('Sign Logo'),cSg,name='Sign - Logo Arrows')
cu=bpy.data.curves.new('NORTHERNSKY','FONT'); cu.body='NORTHERNSKY'; cu.size=1.75; cu.extrude=.05; cu.space_character=1.12
for fp in('C:/Windows/Fonts/bahnschrift.ttf','C:/Windows/Fonts/segoeuib.ttf','C:/Windows/Fonts/arialbd.ttf'):
    if os.path.exists(fp): cu.font=bpy.data.fonts.load(fp); break
to=bpy.data.objects.new('tmp',cu); sc.collection.objects.link(to); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); tm=bpy.data.meshes.new_from_object(to.evaluated_get(dg)); tm.name='Sign Letters'; bpy.data.objects.remove(to)
tw=max(v.co.x for v in tm.vertices); tm.materials.clear(); tm.materials.append(bpy.data.materials['Sign Light'])
add(tm,cSg,name='Sign - NORTHERNSKY Letters',M=Matrix(((0,0,-1,-HX-.02),(-1,0,0,8.0),(0,1,0,TOP+.35),(0,0,0,1)))@Matrix.Diagonal((17.6/tw,1,1,1)))
b=MB(); b.frame(O,(0,-1),D); b.box(-10.7,9.8,.05,.09,TOP+.12,TOP+.17,'Dark Metal')
for i in range(12): b.box(-10.4+i*1.8,-10.36+i*1.8,.05,.09,TOP,TOP+1.7,'Dark Metal')
add(b.mesh('Sign Frame'),cSg,name='Sign - Metal Frame')
# ============================================================ LED LINES
b=MB()
for f,(O,S,D) in FACES.items():
    h=(CX if f in('NE','SW') else CY)-.12
    for m in(1,-1):
        b.frame(O,S,D,m); b.box(h-.04,h,-.075,-.055,FH,TOP,'LED Line'); b.box(1.75 if f in('NE','SW') else 0,h,-.115,-.092,TOP+.02,TOP+.05,'LED Line')
add(b.mesh('Facade LED Lines'),cL)
# ============================================================ PROPS
print('>> props',flush=True)
def curtain(name,n,amp,seed):
    b=MB(); rr=random.Random(seed); ph=[rr.uniform(0,6.28) for _ in range(3)]
    f=lambda x:amp*(math.sin(x*n*6.283+ph[0])+.35*math.sin(x*n*2.7*6.283+ph[1])); N_=n*8
    for i in range(N_): x0,x1=i/N_,(i+1)/N_; b.poly([(x0,f(x0),0),(x1,f(x1),0),(x1,f(x1)*.8,1),(x0,f(x0)*.8,1)],'Curtain')
    return b.mesh(name,True)
CUR=[curtain(f'Curtain {i}',n,.035,i) for i,n in enumerate((6,9,13))]
def quad(name,w,l,mat): b=MB(); b.poly([(-w/2,-l/2,0),(-w/2,l/2,0),(w/2,l/2,0),(w/2,-l/2,0)],mat); return b.mesh(name)
LAMP={k:quad('Lamp '+k,.9,.9,'Lamp '+k) for k in('Warm','Neutral','Cool')}; b=MB(); b.poly([(-.55,0,0),(.55,0,0),(.55,0,.62),(-.55,0,.62)],'Lamp TV'); TVL=b.mesh('TV glow')
b=MB(); b.cyl(0,0,0,.05,.09,'Balcony Lamp',12); BAL=b.mesh('Balcony lamp')
def ac():
    b=MB(); w,h,d=.82,.56,.30; b.box(-w/2,w/2,0,d,0,h,'AC White');
    cx,cz,r=-.11,h/2,.225; A=[(math.cos(i*math.pi/12),math.sin(i*math.pi/12)) for i in range(24)]
    b.poly([(cx+a*r,-.004,cz+c*r) for a,c in A],'AC Dark')
    for rr in(.225,.17,.115,.06):
        for p,q in zip(A,A[1:]+A[:1]): b.poly([(cx+p[0]*rr,-.012,cz+p[1]*rr),(cx+q[0]*rr,-.012,cz+q[1]*rr),(cx+q[0]*(rr+.010),-.012,cz+q[1]*(rr+.010)),(cx+p[0]*(rr+.010),-.012,cz+p[1]*(rr+.010))],'AC White')
    for k in range(3): t=k*2.094; b.poly([(cx,-.008,cz),(cx+.2*math.cos(t),-.008,cz+.2*math.sin(t)),(cx+.2*math.cos(t+.7),-.008,cz+.2*math.sin(t+.7))],'AC White')
    for i in range(8): b.box(.17,.38,-.006,0,.08+i*.05,.095+i*.05,'AC Dark')
    for x in(-.3,.3): b.box(x-.015,x+.015,-.02,.36,-.05,-.01,'Steel'); b.box(x-.015,x+.015,.33,.36,-.28,0,'Steel')
    b.box(.41,.44,.12,.17,.05,.2,'AC Dark'); b.box(.42,.45,.14,.17,-.75,.12,'AC White')
    return b.mesh('AC Unit')
AC=ac()
def sofa():
    b=MB(); b.box(-1,1,0,.85,.12,.42,'Sofa'); b.box(-1,1,.65,.9,.42,.85,'Sofa'); b.box(-1.15,-1,0,.9,.12,.6,'Sofa'); b.box(1,1.15,0,.9,.12,.6,'Sofa')
    b.box(-.5,.5,-1.1,-.6,.3,.36,'Wood'); 
    for x in(-.42,.42): b.box(x-.03,x+.03,-1.05,-.65,0,.3,'Wood')
    b.box(-.7,-.1,.935,.95,1.2,1.75,'Wood'); b.box(.15,.8,.935,.95,1.25,1.7,'Laundry'); return b.mesh('Sofa Set')
def bed():
    b=MB(); b.box(-.9,.9,0,2.0,.1,.35,'Wood'); b.box(-.88,.88,.02,1.95,.35,.58,'Bed Linen'); b.box(-.95,.95,2.0,2.08,.1,1.15,'Wood')
    for x in(-.45,.45): b.box(x-.32,x+.32,1.5,1.9,.58,.72,'Bed Linen')
    b.box(-.9,.9,.1,.9,.58,.61,'Curtain'); return b.mesh('Bed Set')
SOFA,BED=sofa(),bed()
def chair(mat):
    b=MB()
    for x in(-.22,.22):
        for y in(-.2,.2): b.box(x-.02,x+.02,y-.02,y+.02,0,.43,mat)
        b.box(x-.02,x+.02,.18,.22,.43,.9,mat); b.box(x-.03,x+.03,-.2,.2,.62,.65,mat)
    b.box(-.24,.24,-.22,.22,.43,.46,mat); b.box(-.22,.22,.19,.21,.6,.9,mat); return b.mesh('Chair '+mat)
CH=[chair('Plastic Blue'),chair('Wood'),chair('Pot White')]
b=MB(); b.cyl(0,0,.68,.71,.35,'Wood',20); b.cyl(0,0,0,.68,.03,'Dark Metal',8); b.cyl(0,0,0,.03,.22,'Dark Metal',16); TABLE=b.mesh('Balcony Table')
def rack():
    b=MB(); r=.012; W_=.62
    for x in(-W_,W_):
        for s in(1,-1): b.poly([(x-r,-s*.3,0),(x+r,-s*.3,0),(x+r,s*.18,1.05),(x-r,s*.18,1.05)],'Steel')
    for y in(-.3,-.18,-.06,.06,.18,.3): b.box(-W_,W_,y-.008,y+.008,.98,.996,'Steel')
    return b.mesh('Drying Rack')
RACK=rack()
def garment(name,w,h,seed):
    b=MB(); rr=random.Random(seed); n=6; p=rr.uniform(0,6)
    f=lambda i,j:.03*math.sin(i*1.7+p)*(j/4); 
    for i in range(n):
        for j in range(4):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; b.poly([(-w/2+w*a/n,f(a,c),-h*c/4) for a,c in reversed(q)],'Laundry')
    return b.mesh(name,True)
GAR=[garment('Towel',.55,.85,1),garment('Shirt',.5,.65,2),garment('Sheet',.95,.95,3),garment('Small Cloth',.3,.4,4)]
def leafq(b,p,dr,up,l,w,mat):
    dr=dr.normalized(); sd=dr.cross(up); sd=sd.normalized() if sd.length>1e-3 else Vector((1,0,0)); m=p+dr*l*.45+up*l*.06; t=p+dr*l
    b.poly([tuple(p),tuple(m-sd*w/2),tuple(t-Vector((0,0,l*.15))),tuple(m+sd*w/2)],mat)
def bush(name,rad,h,n,lf,mats,seed,trunk=0,flowers=0):
    b=MB(); rr=random.Random(seed)
    if trunk:
        b.cyl(0,0,0,trunk+h*.3,.05,'Bark',7,r2=.025)
        for i in range(5): a=rr.uniform(0,6.28); b.poly([(0,0,trunk*.8),(.03,0,trunk*.8),(rad*.6*math.cos(a)+.01,rad*.6*math.sin(a),trunk+h*.5),(rad*.6*math.cos(a),rad*.6*math.sin(a),trunk+h*.5)],'Bark')
    for i in range(n):
        u=rr.uniform(-1,1); a=rr.uniform(0,6.283); r=rr.uniform(.55,1)**.6; s=math.sqrt(1-u*u); lump=1+.22*math.sin(a*3+seed)+.15*math.sin(u*5+seed)
        p=Vector((rad*r*s*math.cos(a)*lump,rad*r*s*math.sin(a)*lump,trunk+h/2+h/2*r*u*lump)); dr=Vector((math.cos(a)*s+rr.uniform(-.6,.6),math.sin(a)*s+rr.uniform(-.6,.6),u*.5+rr.uniform(-.5,.4)))
        leafq(b,p,dr,Vector((rr.uniform(-.3,.3),rr.uniform(-.3,.3),1)),lf*rr.uniform(.7,1.3),lf*.45,'Flower Pink' if rr.random()<flowers else mats[rr.random()<.35])
    return b.mesh(name)
def areca(name,h,fr,seed,pot=False):
    b=MB(); rr=random.Random(seed)
    for i in range(fr):
        a=i*2.4+rr.uniform(-.3,.3); ln=h*rr.uniform(.75,1.05); lean=rr.uniform(.25,.75); P=[]
        for k in range(15):
            t=k/14; P.append(Vector((math.cos(a)*ln*lean*t**1.5,math.sin(a)*ln*lean*t**1.5,ln*(t-.38*t**3*lean*1.4))))
        for p,q in zip(P,P[1:]): s=Vector((-math.sin(a),math.cos(a),0))*.012; b.poly([tuple(p-s),tuple(p+s),tuple(q+s),tuple(q-s)],'Leaf Light')
        for k in range(4,15):
            d=(P[k]-P[k-1]).normalized(); sd=Vector((-math.sin(a),math.cos(a),0)); l=h*.26*math.sin(math.pi*min(1,(k-2)/13)**.8)+.05
            for s in(1,-1): leafq(b,P[k],(sd*s+d*.7+Vector((0,0,-.25))),Vector((0,0,1)),l,l*.13,'Leaf Dark' if rr.random()<.55 else 'Leaf Light')
    return b.mesh(name)
def vine(name,w,n,seed):
    b=MB(); rr=random.Random(seed)
    for i in range(n): x=rr.uniform(-w/2,w/2); dl=.5+.45*math.sin(x*3+seed); z=-abs(rr.gauss(0,.45))*dl*1.2; leafq(b,Vector((x,-.02-rr.random()*.1,z+rr.random()*.25)),Vector((rr.uniform(-.5,.5),-.4,-1)),Vector((0,-1,.3)),.10,.06,'Leaf Dark' if rr.random()<.5 else 'Leaf Light')
    return b.mesh(name)
G2=('Leaf Dark','Leaf Light')
BUSH=[bush('Shrub A',.55,.9,520,.13,G2,1),bush('Shrub B',.45,.7,420,.12,G2[::-1],2),bush('Shrub Flower',.6,.9,560,.11,G2,3,flowers=.16)]
TREE=[bush('Garden Tree A',.95,1.7,1500,.18,G2,4,1.0),bush('Garden Tree B',.75,1.5,1200,.15,G2[::-1],5,.8),bush('Bougainvillea',.9,1.2,1300,.10,G2,6,.4,flowers=.4)]
PALM=[areca('Areca A',2.4,13,1),areca('Areca B',1.8,11,2)]; VINE=[vine('Vine A',1.8,420,1),vine('Vine B',1.2,300,2)]
def potted(name,pl,mat,r=.17,h=.3):
    b=MB(); b.cyl(0,0,0,h,r*.75,mat,14,r2=r); b.cyl(0,0,h-.02,h,r*1.06,mat,14); me=b.mesh(name); return me
POT=[potted('Pot A',0,'Terracotta'),potted('Pot B',0,'Pot White',.2,.36),potted('Pot C',0,'Plastic Blue',.15,.26)]
SMALL=[bush('Pot Plant A',.26,.5,190,.11,G2,11),areca('Pot Plant B',.85,9,12),bush('Pot Plant C',.22,.42,170,.09,G2[::-1],13,flowers=.2),bush('Pot Plant D',.3,.75,230,.13,G2,14)]
# ============================================================ PLACE: rooms, balconies
print('>> placing',flush=True)
def pot(face,s,d,z,m):
    add(random.choice(POT),cN,at(face,s,d,z,0,m)); k=random.uniform(.8,1.25); add(random.choice(SMALL),cN,at(face,s,d,z+.28,R()*6.28,m,(k,k,k)))
for k in range(1,NF):
    z=k*FH
    for f in FACES:
        bays=BAY2 if f in('NE','SW') else BAY3
        for m in(1,-1):
            CTX=f'Floor {k:02d} - {SIDE[f]}'; home=R()<.93; owner=R(); style=random.choice(('Warm','Warm','Warm','Neutral','Neutral','Cool'))
            ins=home and k!=SHOWF
            for nm,s0,s1,dp,kind,ho in bays:
                w=ho[1]-ho[0]; cd=dp+.24; hh=ho[3]-ho[2]
                if kind!='vent' and ins:                                              # curtains
                    q=R(); me=CUR[2] if w>2 else CUR[0]; full=(1,1,1)
                    def c(a,wd): add(CUR[1] if wd>1 else CUR[0],cI,at(f,a,cd,z+ho[2]+.02,0,m,(wd,1,hh)))
                    if q<.30: c(ho[0],w)
                    elif q<.62: t=w*random.uniform(.16,.3); c(ho[0],t); c(ho[1]-t,t)
                    elif q<.84: t=w*random.uniform(.4,.7); c(ho[0] if R()<.5 else ho[1]-t,t)
                if ins and R()<{'liv':.62,'win':.34,'mas':.40,'toi':.25}[nm]:          # room lamp
                    add(LAMP[style if R()<.8 else 'Neutral'],cL,at(f,(s0+s1)/2+random.uniform(-.3,.3),dp+random.uniform(1.1,1.9),z+FH-.21,0,m))
                    if nm=='liv' and R()<.35: add(TVL,cL,at(f,s1-.5,5.2,z+.9,0,m))
                if ins and nm=='liv': add(SOFA,cI,at(f,(s0+s1)/2,dp+3.4,z+.02,0,m))
                if ins and nm in('win','mas'): add(BED,cI,at(f,(s0+s1)/2,dp+1.25,z+.02,0,m))
                if ins and nm=='liv' and R()<.10: add(BAL,cL,at(f,(s0+s1)/2,.95,z+FH-.21,0,m))
            if not home: continue
            # air conditioners
            if f in('NE','SW'):
                if R()<.85: add(AC,cP,at(f,5.75,1.0-.36,z+random.choice((1.62,1.72,.35)),0,m))
                if R()<.40: add(AC,cP,at(f,random.choice((2.35,4.3)),1.8-.36,z+2.42-.56,0,m,(.98,1,.98))) if R()<.4 else add(AC,cP,at(f,8.75,1.2-.36,z+.12,0,m))
            else:
                if R()<.88: add(AC,cP,at(f,4.45,1.2-.36,z+1.72,0,m))
                if R()<.45: add(AC,cP,at(f,4.45,1.2-.36,z+1.08,0,m))
                if R()<.65: add(AC,cP,at(f,8.12,.72,z+1.62,math.radians(-78),m))
            # balcony life
            for nm,s0,s1,dp,kind,ho in bays:
                if kind=='vent': continue
                q=R(); mid=(s0+s1)/2
                if kind=='door':
                    if q<.24:
                        add(RACK,cP,at(f,mid+random.uniform(-.5,.5),.75,z+.02,0,m))
                        for i in range(random.randint(3,5)): add(random.choice(GAR),cP,at(f,mid-.45+i*.24,.50+random.choice((0,.12,.24,.36)),z+1.0,0,m,(.55,1,.75)))
                    elif q<.36:
                        n=random.randint(3,6); a=s0+.35; zz=z+2.12; bpy_line=None
                        for i in range(n): add(random.choice(GAR),cP,at(f,a+i*(s1-s0-.7)/n+.2,.55,zz,0,m))
                    elif q<.52:
                        add(TABLE,cP,at(f,mid,.75,z+.02,0,m)); ck=random.choice(CH)
                        for sg in(1,-1): add(ck,cP,at(f,mid+sg*.68,.75,z+.02,math.radians(-90*sg+random.uniform(-20,20)),m))
                    if R()<.42:
                        for i in range(random.randint(1,5)): pot(f,random.uniform(s0+.25,s1-.25),random.uniform(.32,.5),z+.02,m)
                elif R()<.30:
                    for i in range(random.randint(1,4)): pot(f,random.uniform(s0+.5,s1-.5),random.uniform(.3,.45),z+.02,m)
# ============================================================ SKY GARDENS
for n in CORN:
    st=stack(n)
    for k,t in enumerate(st):
        if t!='G': continue
        z=k*FH+.72; q=R(); CTX=f'Floor {k:02d} - {SIDE[n]}'; PLACE='Sky Garden Plants'
        if q<.16:                                                                       # almost bare
            for i in range(2): add(BUSH[1],cN,at(n,random.uniform(1.5,7.5),.7,z,R()*6,1,(.5,.5,.5)))
            continue
        lush=q>.5; cnt=random.randint(6,9) if lush else random.randint(3,5)
        for i in range(cnt):
            s=S0+.7+(S1-S0-1.4)*(i+random.uniform(.1,.9))/cnt; d=random.uniform(.55,1.1); r=R(); sz=random.uniform(.75,1.2)*(1 if lush else .8)
            me=random.choice(TREE) if r<.28 else random.choice(PALM) if r<.52 else random.choice(BUSH)
            add(me,cN,at(n,s,d,z-.03,R()*6.28,1,(sz,sz,sz)))
        if lush:
            for i in range(random.randint(1,3)): add(random.choice(VINE),cN,at(n,random.uniform(1.6,7.2),-.03,k*FH+1.34,0,1))
CTX='Roof'; PLACE='Roof Plants'
for x,y,l,w in((14.8,2,1,9),(-15.6,-3,1,8),(4,13.4,6,1),(4,-14.4,6,1)):                 # roof planters
    for i in range(6): add(random.choice(BUSH+PALM[1:]),cN,T((x+l*(.5 if l<2 else (i+.5)/6),y+w*(.5 if w<2 else (i+.5)/6),ROOF+.5))@Matrix.Rotation(R()*6,4,'Z')@Matrix.Scale(random.uniform(.8,1.2),4))
CTX='Entrance'; PLACE='Entrance Plants'
for m in(1,-1):
    for f in('SE','NW'):
        for i in range(3): add(random.choice(PALM+BUSH),cN,at(f,4.1+i*.95,2.0,.42,R()*6,m,(.8,.8,.8)))
