# room layout of the 3 BHK and 2 BHK flats (continued from flats.py)
def ywall(b,x0,x1,y0,y1,hole,m='Home Wall'):
    """wall across x0..x1 (thin), running along y, with a window hole (y0,y1,z0,z1)"""
    a,c,d,e=hole; b.box(x0,x1,y0,a,0,CH_,m); b.box(x0,x1,c,y1,0,CH_,m); b.box(x0,x1,a,c,0,d,m); b.box(x0,x1,a,c,e,CH_,m)
def rug(b,x,y,w,l,a=0):
    with At(b,x,y,a): b.box(-w/2,w/2,-l/2,l/2,.004,.018,'Rug Pattern')
def floorp(b,x0,x1,y0,y1): b.box(x0,x1,y0,y1,-.0,.004,'Vitrified Tile',skip='b')
def washer(b): b.box(-.3,.3,-.58,0,0,.85,'Gloss White'); n=22; b.poly([(math.cos(i*2*math.pi/n)*.19,-.583,.45+math.sin(i*2*math.pi/n)*.19) for i in range(n)],'Appliance Black'); [beam(b,(math.cos(i*2*math.pi/n)*.2,-.585,.45+math.sin(i*2*math.pi/n)*.2),(math.cos((i+1)*2*math.pi/n)*.2,-.585,.45+math.sin((i+1)*2*math.pi/n)*.2),.03,.03,'Appliance Steel') for i in range(n)]; b.box(-.28,.28,-.585,-.58,.72,.83,'Appliance Steel')
def stool(b): b.cyl(0,0,.70,.76,.18,'Leather Tan',18); [beam(b,(s*.05,t*.05,.70),(s*.17,t*.17,0),.025,.025,'Black Trim') for s in(-1,1) for t in(-1,1)]; b.box(-.13,.13,-.13,-.11,.25,.27,'Black Trim')
def plantpot(b,x,y,k=1.):
    b.cyl(x,y,0,.36*k,.14*k,'Pot White',16,r2=.18*k); rr=random.Random(int(x*50)); 
    for i in range(22): a=i*2.4; leafq(b,Vector((x,y,.34*k)),Vector((math.cos(a)*.6,math.sin(a)*.6,rr.uniform(.7,1.6))),Vector((0,0,1)),rr.uniform(.45,.85)*k,.12*k,'Leaf Dark' if i%3 else 'Leaf Light')
def flat3():
    b=MB(); floorp(b,.0,3.48,1.94,8.86); floorp(b,3.48,6.76,1.34,8.86); floorp(b,6.76,12.13,1.34,8.68); floorp(b,1.44,6.76,8.86,12.16)
    b.box(0,.08,1.94,8.86,0,CH_,'Home Wall'); rwall(b,3.42,3.54,1.3,5.26); rwall(b,3.42,6.76,5.2,5.32,door=(5.78,.85,-80)); rwall(b,6.70,6.82,1.3,5.32); rwall(b,6.70,6.82,6.2,12.16); rwall(b,8.36,8.48,1.5,5.16,door=(4.2,.82,82)); rwall(b,6.82,8.36,3.65,3.77); rwall(b,8.36,12.13,5.10,5.22); rwall(b,8.36,8.48,5.22,8.7,door=(5.3,.82,-84)); rwall(b,6.82,8.36,6.2,6.32,door=(7.25,.72,78)); rwall(b,6.82,12.13,8.62,8.74)
    ywall(b,12.115,12.135,1.64,5.1,(3.88,5.09,.93,2.32)); ywall(b,12.115,12.135,5.22,8.62,(5.49,6.71,.93,2.32))
    rwall(b,0,1.5,8.80,8.92,door=(.28,1.0,0)); b.box(.30,1.26,8.84,8.88,.005,2.14,'Walnut'); b.box(.38,.42,8.74,8.84,1.0,1.04,'Gold Line'); rwall(b,1.38,1.5,8.86,12.16); rwall(b,1.5,6.76,12.1,12.22); rwall(b,4.05,4.17,8.86,10.47); rwall(b,4.05,6.76,8.80,8.92,door=(4.55,.72,-76)); rwall(b,4.05,6.70,10.35,10.47); b.box(1.5,4.05,8.80,8.92,2.35,CH_,'Home Wall')
    # living
    cove(b,.10,3.40,2.15,6.5); cove(b,3.75,6.66,5.55,8.7,.5); curtains(b,.35,3.15,1.98)
    b.box(3.404,3.42,2.0,5.2,.09,CH_-.15,'Wallpaper Chevron')
    with At(b,.10,4.3,90): tvwall(b,2.9)
    with At(b,2.93,4.35,-90): sofaH(b,2.25)
    with At(b,2.15,2.72,168): armchair(b)
    with At(b,1.35,6.12,12): armchair(b)
    rug(b,1.95,4.3,2.1,2.9); 
    with At(b,1.78,4.3,10): octtable(b)
    with At(b,1.75,4.3): chandelier(b)
    for s in(2.6,4.9): 
        with At(b,3.40,s,-90,1.95): b.cyl(0,-.09,-.10,.10,.045,'Cabinet Glass',12,False); b.cyl(0,-.09,-.07,.05,.025,'Bulb Amber',8); b.box(-.03,.03,-.09,0,-.14,-.11,'Black Trim')
    plantpot(b,.45,2.35,1.05)
    for i in range(9): b.box(.12+i*.10,.16+i*.10,7.42,7.50,0,CH_-.02,'Panel Charcoal')                    # black slat screen by the entrance
    b.box(.10,1.1,7.16,7.48,.78,.84,'Marble White'); b.box(.10,1.1,7.18,7.48,.66,.78,'Gloss Grey'); b.cyl(.4,7.32,.84,1.02,.05,'Vase Teal',14,r2=.03); [leafq(b,Vector((.4,7.32,1.0)),Vector((math.cos(k*.9)*.4,math.sin(k*.9)*.4,1.5)),Vector((0,0,1)),.34,.05,'Flower White') for k in range(7)]
    # dining
    with At(b,5.1,7.1): dining(b,1.55,.88); pendant(b,3)
    with At(b,6.69,7.35,-90): crockery(b,1.75)
    art(b,3.48,0,0,0,.01,.01) if 0 else art(b,4.75,5.33,180,1.65,.62,.85); b.box(4.2,4.45,8.70,8.80,1.3,1.32,'Oak') if 0 else None
    # kitchen
    with At(b,1.5,10.55,90): kitchen_run(b,3.0,[(-.35,'hob')])
    with At(b,2.55,12.1,0): kitchen_run(b,2.1,[(.35,'sink')])
    with At(b,3.55,12.1,0): b.box(-.46,.46,-.62,0,1.86,2.5,'Gloss White'); fridge(b)
    with At(b,4.05,9.55,-90): ovent(b)
    b.box(1.5,2.95,8.95,9.42,.10,.90,'Gloss White'); b.box(1.45,3.0,8.90,9.47,.90,.94,'Marble White'); b.box(1.55,2.9,8.945,8.95,.10,.115,'Home LED'); b.box(1.55,2.9,8.92,8.945,.84,.855,'Home LED')
    for x in(1.95,2.55):
        with At(b,x,8.62): stool(b)
    for x,y in((2.3,9.9),(3.4,9.9),(2.3,11.2),(3.4,11.1)): b.cyl(x,y,CH_-.012,CH_-.002,.05,'Home Spot',12)
    with At(b,5.9,12.1,0): kitchen_run(b,1.5,[(.2,'sink')],upper=False,m='Gloss Grey',back='Bath Tile White',led=False)
    with At(b,4.75,12.1,0): washer(b)
    spots(b,[(5.4,11.2)])
    # bedroom 1
    with At(b,4.70,3.05,90): bed(b,1.5,2.0,'Bed Sheet White','tan','Vase Teal' if 0 else 'Pillow Pattern')
    with At(b,4.55,5.2,0): wardrobe(b,1.85,2.45,'Gloss White')
    curtains(b,4.95,6.45,1.42); art(b,6.68,3.2,-90,1.6,.8,1.05); rug(b,5.9,3.1,1.0,1.8); spots(b,[(4.4,2.),(6.,2.),(4.4,4.2),(6.,4.2)])
    # master bedroom
    with At(b,10.25,3.98,0): bed(b,1.8,2.05,'Bed Sheet Grey','wood')
    with At(b,10.25,5.1,0,1.72): shelf(b)
    with At(b,12.11,2.72,-90): wardrobe(b,1.9)
    curtains(b,8.75,10.93,1.68); rug(b,9.7,2.5,2.4,1.1); cove(b,8.55,12.05,1.85,5.05,.5); art(b,8.49,2.4,90,1.6,.7,.95)
    # bedroom 2
    with At(b,10.35,7.5,0): bed(b,1.6,2.0,'Bed Runner','cream','Pillow White')
    with At(b,8.48,7.55,90): wardrobe(b,1.7,2.45,'Gloss White')
    drape(b,12.06,12.06,0,0,0,'Drape Beige',1) if 0 else None; b.box(12.04,12.10,5.45,6.75,.95,2.36,'Walnut') if 0 else [b.box(12.02,12.09,5.46,6.74,1.0+i*.055,1.03+i*.055,'Walnut') for i in range(24)]
    rug(b,10.35,6.1,2.2,1.); spots(b,[(9.4,6.),(11.2,6.),(9.4,7.6),(11.2,7.6)]); art(b,9.2,5.23,180,1.6,.6,.8)
    # passage and bathrooms
    with At(b,7.55,3.77,180): basin(b,1.15)
    spots(b,[(7.5,5.5),(7.5,4.5)])
    bath(b,6.82,8.36,1.5,3.65,dict(fit=[(lambda b:basin(b,.78),7.28,3.63,0),(wc,6.835,2.55,90)],shower=(6.84,8.34,2.12,2.14),head=(7.6,1.515,180),skip=lambda q:q[0]>8.3 or q[3]<1.6))
    bath(b,6.82,8.36,6.32,8.62,dict(fit=[(lambda b:basin(b,.9),8.345,7.55,-90),(wc,6.835,7.3,90)],shower=(6.84,8.34,7.98,8.0),head=(7.6,8.605,0),skip=lambda q:q[3]<6.4))
    bath(b,4.17,6.70,8.92,10.35,dict(fit=[(lambda b:basin(b,.9),6.0,10.335,0),(wc,6.685,9.45,-90)],shower=(5.05,5.07,8.94,10.33),head=(4.185,9.65,90),skip=lambda q:q[3]<9.0))
    return b.mesh('Flat 3 BHK (furnished)')
def flat2():
    b=MB(); floorp(b,1.62,4.92,1.94,8.06); floorp(b,4.92,11.92,1.14,8.0); floorp(b,3.62,8.1,8.0,10.66)
    rwall(b,1.62,1.74,1.9,8.06,door=(6.75,1.0,0)); b.box(1.66,1.70,6.77,7.73,.005,2.14,'Walnut'); rwall(b,4.86,4.98,1.3,5.16); rwall(b,4.86,8.17,5.10,5.22,door=(7.15,.82,-82)); rwall(b,8.05,8.17,1.1,5.22); rwall(b,8.17,11.92,5.0,5.12,door=(8.26,.8,0)); rwall(b,8.05,8.17,6.2,8.06); rwall(b,8.05,9.98,6.12,6.24,door=(8.35,.72,80)); rwall(b,9.9,10.02,5.12,7.95); rwall(b,8.05,11.92,7.86,7.98)
    ywall(b,11.895,11.915,1.3,5.05,(2.52,3.74,.93,2.32)); rwall(b,1.62,3.74,8.0,8.12); rwall(b,3.62,3.74,8.06,10.66); rwall(b,3.62,8.17,10.6,10.72); rwall(b,6.82,6.94,8.8,10.6); rwall(b,6.82,8.17,8.0,8.12); rwall(b,8.05,8.17,8.0,10.66); b.box(3.74,6.94,8.0,8.12,2.35,CH_,'Home Wall'); b.box(11.8,11.915,5.12,7.9,0,CH_,'Home Wall')
    cove(b,1.80,4.80,2.15,5.6); cove(b,4.6,7.9,5.5,7.9,.45); curtains(b,1.98,4.62,1.98)
    with At(b,1.76,4.0,90): tvwall(b,2.7)
    b.box(4.845,4.86,2.0,5.0,.09,CH_-.15,'Wallpaper Chevron')
    with At(b,4.38,3.95,-90): sofaH(b,2.1,'Headboard Tan')
    with At(b,3.4,2.65,170): armchair(b,'Headboard Tan')
    rug(b,3.35,3.95,2.,2.6)
    with At(b,3.25,3.95,0): octtable(b)
    with At(b,3.25,3.95): chandelier(b)
    for s,z in((3.2,1.6),(3.95,1.6),(4.7,1.6)): art(b,4.845,s,-90,z,.34,.9)
    with At(b,5.75,6.75): dining(b,1.5,.86,'Headboard Cream'); pendant(b,3)
    b.box(8.0,8.045,6.3,7.95,.1,2.3,'Mirror'); plantpot(b,2.1,5.9,.95); art(b,2.75,7.99,0,1.6,.7,.95)
    with At(b,5.05,10.6,0): kitchen_run(b,2.6,[(-.45,'hob'),(.65,'sink')],back='Bath Tile White')
    with At(b,6.38,10.6,0): b.box(-.44,.44,-.62,0,1.86,2.5,'Gloss White'); fridge(b)
    with At(b,3.74,9.2,90): ovent(b)
    b.box(4.4,5.9,8.15,8.55,.0,.90,'Gloss White'); b.box(4.35,5.95,8.1,8.6,.90,.94,'Counter Black'); b.box(4.45,5.85,8.14,8.15,.08,.10,'Home LED')
    with At(b,7.5,10.6,0): washer(b)
    spots(b,[(4.6,9.3),(5.8,9.3),(7.5,9.4),(2.6,7.),(8.6,5.6),(7.5,6.6)])
    with At(b,6.0,3.0,90): bed(b,1.5,2.0,'Bed Runner','cream','Pillow White')
    with At(b,6.0,5.1,0): wardrobe(b,1.9,2.45,'Gloss White')
    curtains(b,6.35,7.75,1.22); spots(b,[(5.6,2.),(7.3,2.),(5.6,4.),(7.3,4.)]); art(b,8.04,3.2,-90,1.6,.7,.95)
    with At(b,10.35,3.9,0): bed(b,1.7,2.05,'Bed Sheet White','tan')
    with At(b,8.17,2.8,90): wardrobe(b,1.9,2.45,'Gloss Grey')
    curtains(b,8.4,10.9,1.42); cove(b,8.25,11.85,1.6,4.95,.45); rug(b,10.2,2.3,2.2,1.0)
    bath(b,8.17,9.9,6.24,7.86,dict(fit=[(lambda b:basin(b,.8),9.35,7.845,0),(wc,9.885,6.9,-90)],shower=(8.98,9.0,6.7,7.84),head=(8.185,7.4,90),skip=lambda q:q[3]<6.3))
    bath(b,10.02,11.8,5.12,7.86,dict(fit=[(lambda b:basin(b,.95),11.785,5.85,-90),(wc,10.035,6.3,90)],shower=(10.04,11.78,6.95,6.97),head=(10.9,7.845,0)))
    with At(b,9.45,5.12,180): basin(b,.8,False)
    return b.mesh('Flat 2 BHK (furnished)')
def corridor():
    b=MB(); 
    for s in(1,-1):
        b.box(min(s*0,s*11.75),max(s*0,s*11.75),-1.47,1.47,0,.004,'Vitrified Tile',skip='b'); b.box(-1.68,1.68,min(s*1.47,s*12.),max(s*1.47,s*12.),0,.004,'Vitrified Tile',skip='b')
        for t in(1,-1):
            q=sorted((s*2.6,s*11.75)); w=sorted((t*1.35,t*1.47)); 
            if 1: b.box(q[0] if s<0 else 2.6,(8.45 if s>0 else -2.6),w[0],w[1],0,CH_,'Home Wall') if s>0 else b.box(-8.45,-2.6,w[0],w[1],0,CH_,'Home Wall')
            w=sorted((t*1.62,t*1.74)); q=(2.35,9.4) if s>0 else (-9.4,-2.35); b.box(w[0],w[1],q[0],q[1],0,CH_,'Home Wall')
            # diagonal corner with lift
            a=math.degrees(math.atan2(t,s)); 
            with At(b,s*2.12,t*1.86,a-90):                                                      # local -y faces the lobby
                b.box(-.78,.78,0,.12,0,CH_,'Stone Wall Beige')
                if not(s<0 and t<0): b.box(-.52,.52,-.03,0,0,2.2,'Gloss Grey'); b.box(-.46,-.003,-.045,-.02,.01,2.14,'Appliance Steel'); b.box(.003,.46,-.045,-.02,.01,2.14,'Appliance Steel'); b.box(.60,.68,-.02,0,1.05,1.25,'Appliance Black'); b.box(-.14,.14,-.03,-.01,2.28,2.38,'Appliance Black'); b.box(-.05,.05,-.034,-.03,2.30,2.36,'Home Cove')
                else: b.box(-.45,.45,-.03,0,1.0,1.8,'Panel Charcoal')
        for k in range(4): c=s*(3.2+k*2.2); b.box(c-.3,c+.3,-.3,.3,CH_-.03,CH_-.005,'Home LED'); (k<4 and abs(c)<11) and b.box(-.3,.3,c-.3,c+.3,CH_-.03,CH_-.005,'Home LED')
    n=40
    for i in range(n): a0,a1=i*2*math.pi/n,(i+1)*2*math.pi/n; r0,r1=1.35,1.55; b.poly([(math.cos(a0)*r0,math.sin(a0)*r0,CH_-.05),(math.cos(a0)*r1,math.sin(a0)*r1,CH_-.05),(math.cos(a1)*r1,math.sin(a1)*r1,CH_-.05),(math.cos(a1)*r0,math.sin(a1)*r0,CH_-.05)][::-1],'Home LED')
    b.box(-1.62,1.62,11.9,12.0,0,0,'Home Wall') if 0 else None; return b.mesh('Corridor and Lift Lobby')
import bmesh
def soft(me,ang=48,d=1e-4):
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=d); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.set_sharp_from_angle(angle=math.radians(ang)); me.update(); return me
F3,F2,CO_=soft(flat3()),soft(flat2()),corridor(); print('   faces 3BHK',len(F3.polygons),'2BHK',len(F2.polygons),flush=True)
NO={('NW',1):'02',('NW',-1):'01',('SE',1):'05',('SE',-1):'06',('NE',1):'04',('NE',-1):'03',('SW',1):'07',('SW',-1):'08'}
def bev(o,w=.006,seg=2):
    m=o.modifiers.new('Soft edges','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(50); m.show_viewport=False; return o
for (f,m),n in sorted(NO.items(),key=lambda q:q[1]):
    big=f in('SE','NW'); o=bpy.data.objects.new(f'Flat {SHOWF}{n} ({"3" if big else "2"} BHK, furnished)',F3 if big else F2); o.parent=E; o.matrix_basis=at(f,0,0,HZ,0,m); c19.objects.link(o); bev(o)
o=bpy.data.objects.new(f'Floor {SHOWF} Corridor and Lift Lobby',CO_); o.parent=E; o.matrix_basis=T((0,0,HZ)); c19.objects.link(o)
FW=lambda f,m:Matrix.Rotation(math.radians(-40),4,'Z')@at(f,0,0,HZ,0,m); CAMS=globals().get('CAMS',[])
def cf(nm,f,m,p,t,ln): M1=FW(f,m); CAMS.append((nm,tuple(M1@Vector(p)),tuple(M1@Vector(t)),ln))
cf('Camera 40 - Flat B Living Room','NW',1,(3.05,7.35,1.5),(1.45,2.6,.95),17); cf('Camera 41 - Flat B Dining and Kitchen','NW',1,(1.0,2.5,1.5),(4.5,9.2,1.05),17); cf('Camera 42 - Flat B Kitchen','NW',1,(3.25,8.98,1.6),(2.1,12.,1.0),16); cf('Camera 43 - Flat B Master Bedroom','NW',1,(8.7,1.95,1.5),(11.1,4.7,.75),17); cf('Camera 44 - Flat B Bedroom','NW',1,(11.8,5.5,1.55),(9.5,8.3,.7),17); cf('Camera 45 - Flat B Bathroom','NW',1,(8.22,2.3,1.6),(7.0,3.5,1.0),15); cf('Camera 46 - Balcony View from Flat B','NW',1,(2.3,.95,1.62),(.6,-14.,-.6),22); cf('Camera 47 - Flat C Living Room (2 BHK)','SW',1,(2.4,7.4,1.45),(3.7,2.4,1.0),17)
CAMS.append((f'Camera 48 - Lift Lobby Floor {SHOWF}',tuple(Matrix.Rotation(math.radians(-40),4,'Z')@Vector((-6.2,-.5,HZ+1.6))),tuple(Matrix.Rotation(math.radians(-40),4,'Z')@Vector((3.,.9,HZ+1.25))),18))
for o in list(h2.objects)+list(h3.objects)+list(h4.objects)+list(h5.objects)+list(h6.objects):
    if o.type=='MESH' and 'Water' not in o.name: soft(o.data,40); bev(o,.008)
for k_,m_ in VM.items(): soft(m_,38,1e-3)
