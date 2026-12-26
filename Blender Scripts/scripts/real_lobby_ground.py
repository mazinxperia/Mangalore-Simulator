# Ground floor: outside walls, orange entrance tunnel, glass door, visitors' lobby, lift cabin; then place everything in the three towers
WP='White Paint'; TUN,VES,DW=4.4,6.4,14.2           # tunnel ends, door wall depth from the facade, x of the door wall
def ground_outside(shop):
    b=MB(); b.frame((0,0),(1,0),(0,1)); b.prism(NS['octa'](-.6,False),-.6,-.02,'Granite'); OT=NS['OT']; HX_c,HEXQ=NS['clip'],NS['HEX'][0]
    for f,(O,S,D) in NS['FACES'].items():
        for m in(1,-1):
            b.frame(O,S,D,m)
            if f in('NE','SW'):
                sh=shop and f=='SW' and m==1; b.box(1.15,1.75,-.10,1.8,-.1,OT,WP); b.box(1.5,1.75,1.8,7,0,FH-.15,WP); b.box(11.1,12.05,-.05,1.35,-.1,OT,WP)
                if not sh:
                    for a in(4.85,8.0): b.box(a,a+.2,0,2.6,0,FH-.15,WP)
                    b.box(1.75,11.1,2.6,2.75,0,FH-.15,'Balcony White'); b.box(1.75,11.1,-.05,2.6,-.02,.02,'Granite')
                else: shop_front(b)
            else:
                for a,e in((3.4,3.6),(6.75,6.95),(8.4,8.6)): b.box(a,e,0,2.8 if a>3.5 else 3.6,0,FH-.15,WP)
                b.box(11.08,11.55,-.05,2.8,-.1,OT,WP); b.box(3.6,11.08,2.8,2.95,0,FH-.15,'Balcony White'); b.box(3.4,11.08,-.05,2.8,-.02,.02,'Granite')
                b.box(0,3.4,.0,.22,2.45,OT+.2,WP); b.box(3.6,6.75,1.2,1.35,.0,.55,WP); b.box(3.7,6.65,1.35,2.8,.35,.45,'Soil')
                X=lambda u:3.65+(u-.1)*5.1; Z=lambda v:2.5-v*1.95
                for u0,v0,u1,v1 in HEXQ['edges']:
                    if .1<=min(u0,u1) and max(u0,u1)<=.70:
                        c=HX_c((u0,v0),(u1,v1)); c and b.bar((X(c[0][0]),Z(c[0][1])),(X(c[1][0]),Z(c[1][1])),.03,2.55,2.6,'Screen White')
                # orange tunnel, brown ceiling, grey tiles
                b.box(2.2,3.40,.24,TUN,0,FH-.15,'Lobby Orange'); b.box(0,3.4,-.05,VES,-.02,.010,'Tile Grey',skip='b'); b.poly([(0,.2,2.53),(0,TUN,2.53),(2.25,TUN,2.53),(2.25,.2,2.53)],'Tunnel Brown'); b.box(2.19,2.2,.24,TUN,.01,.10,'Hall Black')
                for d in(1.7,3.3): lampdisc(b,.72,d,2.53,.27,'Tunnel Lamp')
                b.poly([(0,TUN,2.74),(0,VES,2.74),(3.4,VES,2.74),(3.4,TUN,2.74)],'Lobby Ceiling'); b.box(3.385,3.5,TUN,VES,0,FH-.15,'Lobby White'); b.box(0,3.4,TUN-.02,TUN,2.53,2.9,'Lobby White'); lampdisc(b,1.7,5.4,2.74)
                # door wall: dark frame, double glass door, honeycomb screens
                W='Lobby White'; b.box(1.29,1.62,VES,VES+.16,0,FH-.15,W); b.box(3.28,3.4,VES,VES+.16,0,FH-.15,W); b.box(0,3.4,VES,VES+.16,2.52,FH-.15,W); b.box(1.62,3.28,VES,VES+.16,0,.32,W); b.box(1.62,3.28,VES+.30,VES+.32,.3,2.55,'Shaft Dark'); K='Hall Black'
                b.box(1.20,1.29,VES-.06,VES+.18,0,2.52,K); b.box(0,1.29,VES-.06,VES+.18,2.42,2.52,K); X2=lambda u:1.62+u*1.66; Z2=lambda v:2.52-v*1.1; k_=.4512; u_=.05 if f=='SE' else .5
                for u0,v0,u1,v1 in HEXQ['edges']:
                    if u_-.1<=min(u0,u1) and max(u0,u1)<=u_+k_+.1:
                        c=HX_c(((u0-u_)/k_,v0),((u1-u_)/k_,v1)); c and [b.bar((X2(c[0][0]),Z2(c[0][1])-r_),(X2(c[1][0]),Z2(c[1][1])-r_),.030,VES+.05,VES+.10,'Screen White') for r_ in(0,1.1)]
                th=rad(82); y=VES+.06; gx=lambda t:1.18-t*math.cos(th); gy=lambda t:y+t*math.sin(th)                  # glass leaves stand open
                b.poly([(gx(0),gy(0),.02),(gx(1.16),gy(1.16),.02),(gx(1.16),gy(1.16),2.40),(gx(0),gy(0),2.40)],'Window Glass')
                for t0,t1,z0,z1 in((0,1.16,.02,.10),(0,1.16,2.33,2.40)): rod(b,(gx(t0),gy(t0),(z0+z1)/2),(gx(t1),gy(t1),(z0+z1)/2),.03,z1-z0,'Lift Steel')
                for o in(-.045,.045): rod(b,(gx(1.05)+o*math.sin(th),gy(1.05)+o*math.cos(th),.75),(gx(1.05)+o*math.sin(th),gy(1.05)+o*math.cos(th),1.85),.03,.03,'Lift Steel')
        if f in('NE','SW'): b.frame(O,S,D); NS['stairs'](b)
    for sx in(1,-1):
        for sy in(1,-1): NS['void_walls'](b,sx,sy)
    return b.mesh('Ground Floor (with shop)' if shop else 'Ground Floor (lobby)')
SPOTS=[]                                              # (place, direction, watts) of wall lamps
def wall_lamp(b,x,z,up=True,down=True,power=5.):
    """black up-and-down lamp; frame: x along wall, y into wall"""
    b.box(x-.055,x+.055,-.115,-.005,z-.07,z+.07,'Hall Black',skip='tb'); b.box(x-.02,x+.02,-.008,0,z-.03,z+.03,'Hall Black')
    for on,s in((up,1),(down,-1)):
        zz=z+s*.05; P=[(x-.05,-.11,zz),(x+.05,-.11,zz),(x+.05,-.01,zz),(x-.05,-.01,zz)]; b.poly(P if s>0 else P[::-1],'Corridor Lamp')
        if on: SPOTS.append((tuple(b.M@Vector((x,-.075,z+s*.085))),s,power))
def creeper(b,x,z,seed,n=150):
    """black triangle wall planters with a hanging creeper"""
    rr=random.Random(seed); T_=[(0,0),(-.20,-.26),(.20,-.26)]
    for i,(tx,tz) in enumerate(T_):
        s=.17; A=[(x+tx-s,z+tz-s*.75),(x+tx+s,z+tz-s*.75),(x+tx,z+tz+s*.9)]
        for p,q in zip(A,A[1:]+A[:1]): b.bar(p,q,.035,-.14,0,'Hall Black')
        b.box(x+tx-s*.8,x+tx+s*.8,-.12,-.01,z+tz-s*.72,z+tz-s*.45,'Planter Soil')
    for i in range(n):
        tx,tz=T_[rr.choice((0,1,1,2,2))]; l=abs(rr.gauss(0,.38)); p=Vector((x+tx+rr.gauss(0,.08+l*.05),-.09-rr.random()*.08,z+tz+.05-l)); a=rr.uniform(-1.2,1.2); d=Vector((math.sin(a),-.35-rr.random()*.3,-math.cos(a)*.9)).normalized(); s=Vector((math.cos(a),0,math.sin(a))); w=rr.uniform(.035,.065); L_=w*1.9; m=p+d*L_*.42; e=p+d*L_
        b.poly([tuple(p),tuple(m-s*w*.55),tuple(e),tuple(m+s*w*.55)],'Leaf Dark' if rr.random()<.6 else 'Leaf Light')
    for i in range(9): t=rr.choice(T_); h=rr.uniform(.3,.85); xx=x+t[0]+rr.gauss(0,.06); b.box(xx-.003,xx+.003,-.10,-.094,z+t[1]-h,z+t[1],'Leaf Dark')
def art(b,x,z,k=1.):
    """yellow, orange and red panels that overlap"""
    for i,(x0,z0,w,h,m) in enumerate(((-.62,.18,.78,.56,'Art Yellow'),(-.06,-.10,.62,.92,'Art Orange'),(-.36,-.52,.62,.86,'Art Red'))):
        a,c=x+x0*k,z+z0*k; w*=k; h*=k; y=-.02-.022*i; b.box(a,a+w,y-.012,y,c,c+h,m)
        for q in((a-.02,a+w+.02,c-.02,c+.018),(a-.02,a+w+.02,c+h-.018,c+h+.02),(a-.02,a+.018,c,c+h),(a+w-.018,a+w+.02,c,c+h)): b.box(q[0],q[1],y-.026,y+.004,q[2],q[3],'Hall Black')
def picture(b,x,z,w=.62,h=.44): b.box(x-w/2,x+w/2,-.03,0,z-h/2,z+h/2,'Hall Black'); b.box(x-w/2+.03,x+w/2-.03,-.032,-.03,z-h/2+.03,z+h/2-.03,'Rail White'); b.box(x-w/2+.09,x+w/2-.09,-.034,-.032,z-h/2+.09,z+h/2-.09,'Picture Grey')
def bench(b,x0,x1): b.box(x0,x1,-.50,-.06,.36,.44,'Hall Black'); [b.box(a-.03,a+.03,-.46,-.10,.012,.36,'Hall Black') for a in(x0+.18,x1-.18)]
def visitors_lobby():
    b=MB(); ZC=2.74; W='Lobby White'; M='Marble Cream'; C='Lobby Ceiling'; core(b,True,ZC,((1,1),)); b.frame((0,0),(1,0),(0,1))
    b.box(-WX,WX,-WY,WY,-.018,.012,M,skip='b'); disc(b,RL-.01,.0125,M)
    for s in(1,-1):
        b.frame((0,0),(1,0),(0,1)); b.box(-WX2,WX2,s*WY,s*WY2,-.018,.012,M,skip='b'); b.box(-CNS,CNS,s*WY2,s*ENDY,-.018,.012,M,skip='b'); b.box(s*WX,s*(DW+.02),-2.0,2.0,-.018,.012,M,skip='b')
        hexfloor(b,s*11.7,0,.50,[(0,0),(1,0),(0,1),(1,-1)],.05,.0135,'Inlay Black',(3,9)); hexfloor(b,s*7.0,0,.46,[(0,0),(1,0),(0,1)],.05,.0135,'Inlay Black',(5,)); hexfloor(b,.1,s*8.6,.46,[(0,0),(0,1),(1,-1)],.05,.0135,'Inlay Black',(2,8),.5)
        # ceilings
        def ceil(x0,x1,y0,y1): x0,x1=sorted((x0,x1)); y0,y1=sorted((y0,y1)); b.poly([(x0,y0,ZC),(x0,y1,ZC),(x1,y1,ZC),(x1,y0,ZC)],C)
        ceil(s*WX,s*(DW+.02),-2.0,2.0); ceil(s*5.40,s*WX,-CEW-.06,CEW+.06); ceil(s*2.2,s*5.44,-RAIL-.03,RAIL+.03); ceil(-RAIL-.03,RAIL+.03,s*2.2,s*5.44); ceil(-CNS-.1,CNS+.1,s*5.40,s*ENDY)
        for x in(3.9,6.9,9.6,12.4): lampdisc(b,s*x,0,ZC,.09)
        for y in(3.9,7.2,10.4): lampdisc(b,0,s*y,ZC,.09)
        for m in(1,-1):
            b.frame((0,0),(s,0),(0,m)); b.box(5.62,WX,CEW,CEW+.06,ZC,TOPZ,W); b.box(CNS,CNS+.10,5.55,WY2,ZC,TOPZ,W); b.box(CNS,CNS+.10,WY2,ENDY,0,TOPZ,W); b.box(CNS,CNS+.22,WY2-.32,WY2,0,TOPZ,W)
            b.frame((0,m*2.0),(s,0),(0,m)); b.box(WX,DW+.02,0,.12,0,TOPZ,W); skirt(b,WX,DW)                                     # hall behind the glass door
            q=(s,m); slat=q in((1,1),(-1,-1))
            if m*s>0: art(b,10.6,1.50,.95); wall_lamp(b,10.6,2.42,False,True)
            else: b.box(9.05,9.55,-.03,.0,1.15,1.95,'Fire Red'); b.box(9.09,9.51,-.034,-.03,1.2,1.9,'Fire Red'); b.box(9.45,9.48,-.055,-.034,1.5,1.62,'Steel'); picture(b,11.8,1.6); picture(b,12.7,1.6)
            # creepers on the white ends of the round wall, left and right of the way to the lifts
            polar_out(b,q,rad(14.6),RDO+.006); creeper(b,0,1.95,3+s+2*m); wall_lamp(b,0,2.45,True,True,3.5)
            if slat:                                                        # tall dark slats round the core
                quarter(b,q); arcwall(b,RDO+.004,RDO+.02,rad(22.5),rad(69),.012,2.86,'Slat Wood')
                for i in range(41): polar(b,q,rad(22.8+45.9*i/40),RDO); b.box(-.024,.024,.02,.155,.012,2.98,'Slat Wood')
            else: polar_out(b,q,rad(46),RDO); picture(b,0,1.62,.8,.56); wall_lamp(b,-.95,2.05); wall_lamp(b,.95,2.05)
            # walls of the light wells
            b.frame((s*WX,0),(0,m),(s,0)); skirt(b,2.0,WY)
            if slat:                                                        # deep niche with one lamp
                for k,(w,h) in enumerate(((.72,2.45),(.58,2.33),(.46,2.22))): b.box(4.3-w,4.3+w,-.050+.016*k,-.034+.016*k,.012,h,('Niche Light','Lobby White','Niche Brown')[k]) if k<2 else b.box(4.3-w,4.3+w,-.0181,-.0165,.012,h,'Niche Brown')
                b.box(4.3-.46,4.3+.46,-.036,-.0335,.012,2.22,'Niche Brown'); wall_lamp(b,4.3,1.75,True,True,6.)
            else: b.box(2.35,WY-.05,-.03,0,.012,2.72,'Hall Dark Grey'); hexwall(b,3.6,1.75,.23,[(0,0),(1,0),(0,1),(1,-1),(2,-1)],.028,-.052,-.032,'LED Hexagon',(4,11,17)); hexwall(b,5.0,1.25,.19,[(0,0),(0,1),(1,0)],.025,-.052,-.032,'LED Hexagon',(2,9)); bench(b,2.8,4.6)
            b.frame((0,m*WY),(s,0),(0,m)); skirt(b,WX2,WX)
            if slat: art(b,6.0,1.45,1.15); wall_lamp(b,6.0,2.40,False,True)
            else: creeper(b,4.9,1.9,11+s); wall_lamp(b,4.9,2.45); picture(b,6.6,1.6); picture(b,7.4,1.6)
            for O_,S_,D_,L_ in(((s*WX,0),(0,m),(s,0),(2.6,5.9)),((0,m*WY),(s,0),(0,m),(4.1,7.9))):       # strong up-and-down lamps that light the tall wells
                b.frame(O_,S_,D_); [wall_lamp(b,x_,2.62,True,True,26.) for x_ in L_]
            b.frame((s*WX2,0),(0,m),(s,0)); skirt(b,WY,WY2); b.frame((0,m*WY2),(s,0),(0,m)); skirt(b,CNS+.22,WX2); picture(b,2.6,1.6,.7,.5)
            b.frame((s*CNS,0),(0,m),(s,0)); skirt(b,WY2,ENDY)
    well_walls(b,True); stairs_real(b); b.frame((0,0),(1,0),(0,1)); hexfloor(b,0,0,.52,[(0,0),(1,0),(0,1),(1,-1),(-1,1)],.055,.0145,'Inlay Black',(4,9,15))
    return b.mesh('Visitors Lobby')
def cabin(depth=1.72,w=.86):
    """lift car: brushed steel, mirror on the back wall, granite floor"""
    b=MB(); b.frame((0,0),(1,0),(0,1)); S_='Lift Steel'; h=2.25; b.box(-w,w,0,depth,-.06,0,'Stair Granite'); b.box(-w-.03,-w,0,depth,0,h,S_); b.box(w,w+.03,0,depth,0,h,S_); b.box(-w,w,depth,depth+.03,0,h,S_); b.box(-w,w,0,depth,h,h+.04,'Rail White')
    b.box(-w+.05,w-.05,depth-.008,depth-.003,.95,2.1,'Mirror Clear')
    for x in(-w*.55,0,w*.55): b.box(x-.12,x+.12,.35,depth-.3,h-.012,h-.004,'Lift Lamp')
    for s in(1,-1): b.box(s*(w-.055),s*(w-.03),.25,depth-.12,.88,.92,'Steel'); b.box(s*.47,s*w,0,.05,0,h,S_)
    b.box(-w+.05,w-.05,depth-.055,depth-.03,.88,.92,'Steel'); b.box(-.47,.47,0,.05,2.10,h,S_); b.box(w-.02,w-.004,.10,.30,.85,1.75,S_); b.box(w-.024,w-.02,.13,.27,1.55,1.68,'Hall Black'); b.box(w-.026,w-.024,.18,.22,1.58,1.65,'Lift Digits')
    for i in range(10):
        for j in range(3): b.box(w-.028,w-.02,.135+j*.047,.165+j*.047,.92+i*.057,.95+i*.057,'Rail White')
    for s in(1,-1): b.box(s*.47,s*.86,-.05,-.02,0,2.10,S_)                      # open landing doors
    return b.mesh('Lift Cabin')
exec(compile(open(os.path.join(HERE,'real_shop.py'),encoding='utf-8').read(),'real_shop.py','exec'),globals())
GNS,GSH=ground_outside(False),ground_outside(True)
for me in(GNS,GSH): bm=bmesh.new(); bm.from_mesh(me); clean_stairs(bm,me); bm.to_mesh(me); bm.free()
LOB=visitors_lobby(); CAB=cabin(); print('   lobby faces',len(LOB.polygons),'ground',len(GSH.polygons),flush=True)
lights_=[]
for q,(e,c) in TW.items():
    cf=next(k for k in c.children if k.name==f'{q}1 Floors and Balconies'); cn=newcol(f'{q}10 Lobby, Lifts, Corridors',c,'COLOR_03'); cl=newcol(f'{q}10 - Lobby Wall Lamps',cn,'COLOR_02'); pre='' if q=='A' else f'Tower {q} - '
    for o in cf.objects:
        if o.data.name.startswith('Ground Floor'): o.data=GSH if q=='A' else GNS
    def link(me,name,z=0.,M=None): o=put(me,cn,pre+name); o.parent=e; o.matrix_basis=M or Matrix.Translation((0,0,z)); return o
    link(LOB,'Visitors Lobby (ground floor)'); k=math.sqrt(.5); link(CAB,'Lift 1 Cabin (at ground floor)',0,Matrix(((k,k,0,k*2.60),(-k,k,0,k*2.60),(0,0,1,.020),(0,0,0,1))))
    for f in range(1,29): link(TYP,f'Floor {f:02d} - Lift Hall and Corridors',f*FH)
    if q=='A': link(SHOP,'Supermarket (inside)')
    for i,(p,s,w) in enumerate(SPOTS):
        nm=f'Wall Lamp {"up" if s>0 else "down"} {w:g}'; ld=bpy.data.lights.get(nm)
        if not ld: ld=bpy.data.lights.new(nm,'SPOT'); ld.energy=w; ld.color=(1,.80,.56); ld.spot_size=rad(78); ld.spot_blend=.45; ld.shadow_soft_size=.02
        o=bpy.data.objects.new(f'{pre}{nm} {i+1}',ld); cl.objects.link(o); o.parent=e; o.matrix_basis=Matrix.Translation(p)@Matrix.Rotation(math.pi if s>0 else 0,4,'X')
for n in('Ground Floor','Ground Floor (no shop)'):
    me=bpy.data.meshes.get(n)
    if me and me.users==0: bpy.data.meshes.remove(me)
print('   placed in towers; wall lamps',len(SPOTS)*3,flush=True)
