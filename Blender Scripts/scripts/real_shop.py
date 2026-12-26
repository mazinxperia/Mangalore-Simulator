# Supermarket on the ground floor of Tower A. Look: builder's video (white room, dark shelves with green edges, LED lines, green and red baskets).
# Frame: s = along the wall from the stairs, d = distance from the outside wall
plain('Shelf Dark',srgb(44,46,50),.5,.2); plain('Shelf Green',srgb(66,150,58),.38); plain('Basket Red',srgb(200,30,36),.4); plain('Basket Green',srgb(24,124,72),.4)
g=mat('Shop Goods'); at_=g.n('ShaderNodeAttribute',attribute_name='col').outputs; ca=at_['Color']; lab=g.m('SUBTRACT',1.,at_['Alpha']); ps=g.sep(g.v('ADD',g.pos(),g.v('SCALE',g.n('ShaderNodeTexNoise',{'Vector':g.pos(),'Scale':3.}).outputs[1],s=.004))); rows=g.m('LESS_THAN',g.m('FRACT',g.mul(ps[2],58.)),.5); lets=g.m('GREATER_THAN',g.noise(150.,2,.7),.47); tx_=g.mul(g.mul(rows,lets),lab); ca=g.mix(g.mul(tx_,.75),ca,(.03,.03,.035,1)); art_=g.mul(g.m('GREATER_THAN',g.noise(17.,3,.6,1.2),.56),g.m('SUBTRACT',1.,lab)); ca=g.mix(g.mul(art_,.55),ca,g.hsv(ca,.62,.8,1.7)); g.surf(g.bsdf(Base_Color=ca,Roughness=g.rng(g.noise(9.,2),.3,.7,.22,.5),Specular_IOR_Level=.5,Normal=g.bump(g.noise(60.,3),.12,.003)))
SF=((0,-17.4),(1,0),(0,1)); SW_,SE_,SD0,SD1,SH_=1.78,11.06,.22,7.85,2.80
def shop_front(b):
    """glass front with green frames and an open door (part of the outside wall)"""
    g_='Shop Green'; OT=NS['OT']
    b.box(4.85,5.05,0,.32,0,FH-.15,WP); b.box(8.0,8.2,0,2.6,0,FH-.15,WP); b.box(8.2,11.1,2.6,2.75,0,FH-.15,WP); b.box(8.2,11.1,-.05,2.6,-.02,.02,'Granite'); b.box(1.75,8.0,-.05,.2,-.02,.02,'Granite')
    for s0,s1 in((1.75,4.85),(5.05,8.0)):
        b.box(s0,s1,.10,.32,2.42,FH-.15,WP); b.box(s0,s1,.02,.10,2.44,2.92,g_); c=[s0,(s0+s1)/2,s1]
        for x in c: a=min(max(x-.035,s0),s1-.07); b.box(a,a+.07,.13,.20,.02,2.42,g_)
        b.box(s0,s1,.13,.20,2.35,2.42,g_)
        for x0,x1 in zip(c,c[1:]):
            if x0==5.05: continue                                               # door opening
            b.box(x0,x1,.13,.20,.02,.12,g_); b.poly([(x0,.165,.12),(x1,.165,.12),(x1,.165,2.35),(x0,.165,2.35)],'Window Glass')
    a=rad(72); X=lambda t:5.13+t*math.cos(a); Y=lambda t:.20+t*math.sin(a)       # glass door stands open to the inside
    b.poly([(X(0),Y(0),.05),(X(1.3),Y(1.3),.05),(X(1.3),Y(1.3),2.30),(X(0),Y(0),2.30)],'Window Glass')
    for z in(.09,2.27): rod(b,(X(0),Y(0),z),(X(1.3),Y(1.3),z),.045,.09,g_)
    for t in(0,1.3): rod(b,(X(t),Y(t),.05),(X(t),Y(t),2.3),.045,.06,g_)
    rod(b,(X(1.2)+.05,Y(1.2),.8),(X(1.2)+.05,Y(1.2),1.4),.03,.03,'Steel')
PV,PF,PC=[],[],[]; rs_=random.Random(8)
PAL=[srgb(*c)[:3] for c in((178,34,36),(178,34,36),(214,164,44),(214,164,44),(36,82,148),(36,82,148),(226,224,214),(226,224,214),(226,224,214),(50,112,62),(204,102,42),(92,52,104),(222,200,130),(40,126,150),(186,82,110),(120,80,50),(58,58,62),(196,188,170))]
def gbox(M,x0,x1,y0,y1,z0,z1,ca,cb,cc):
    """one packet: coloured box with a label on the front"""
    def q(P,c): n=len(PV); PV.extend(tuple(M@Vector(p)) for p in P); PF.append([n,n+1,n+2,n+3] if M.to_3x3().determinant()>0 else [n+3,n+2,n+1,n]); PC.append((*c,0. if c is cc_ else 1.))
    cc_=tuple(v*.25+.62 for v in cc); w,h=x1-x0,z1-z0; za,zb=z0+h*.26,z0+h*.68; q([(x0,y0,z0),(x1,y0,z0),(x1,y0,za),(x0,y0,za)],ca); q([(x0,y0,za),(x1,y0,za),(x1,y0,zb),(x0,y0,zb)],cb); q([(x0,y0,zb),(x1,y0,zb),(x1,y0,z1),(x0,y0,z1)],ca)
    q([(x0+w*.12,y0-.002,za+h*.05),(x1-w*.12,y0-.002,za+h*.05),(x1-w*.12,y0-.002,zb-h*.05),(x0+w*.12,y0-.002,zb-h*.05)],cc_); q([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],ca); q([(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],ca); q([(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],ca)
def bottle(M,x,y,z,r,h,ca,cb,cap):
    A=[(math.cos(i*math.pi/4+.39),math.sin(i*math.pi/4+.39)) for i in range(8)]; R_=[(z,r,cb),(z+h*.22,r,ca),(z+h*.58,r,cb),(z+h*.72,r,cb),(z+h*.86,r*.38,cap),(z+h,r*.38,cap)]
    for (za,ra,c),(zb,rb,_) in zip(R_,R_[1:]):
        for a,d in zip(A,A[1:]+A[:1]):
            n=len(PV); PV.extend(tuple(M@Vector(p)) for p in((x+a[0]*ra,y+a[1]*ra,za),(x+d[0]*ra,y+d[1]*ra,za),(x+d[0]*rb,y+d[1]*rb,zb),(x+a[0]*rb,y+a[1]*rb,zb))); PF.append([n,n+1,n+2,n+3] if M.to_3x3().determinant()>0 else [n+3,n+2,n+1,n]); PC.append((*c,1))
def goods(M,x0,x1,z,room,depth,kind):
    """fill one shelf board with groups of equal packets"""
    x=x0+.02
    while x<x1-.07:
        w,h={'carton':(rs_.uniform(.13,.20),rs_.uniform(.20,.29)),'packet':(rs_.uniform(.12,.18),rs_.uniform(.15,.24)),'small':(rs_.uniform(.055,.10),rs_.uniform(.07,.14)),'bottle':(rs_.uniform(.07,.095),rs_.uniform(.18,.28))}[kind]; h=min(h,room-.03); ca,cb,cc=rs_.sample(PAL,3)
        for _ in range(rs_.randint(2,5)):
            if x+w>x1-.02: break
            if rs_.random()<.05: x+=w; continue
            j=rs_.uniform(0,.045); hh=h; h=h*rs_.uniform(.97,1.0)
            if kind=='bottle':
                for r_ in range(2): bottle(M,x+w/2,j+.05+r_*(w+.01),z,w/2-.003,h,ca,cb,cc)
            else:
                gbox(M,x,x+w-.006,j,min(depth,.24),z,z+h,ca,cb,cc)
                if kind=='small' and h*2+.03<room: gbox(M,x+.002,x+w-.008,j+.004,min(depth,.24),z+h,z+h*2,ca,cb,cc)
            x+=w; h=hh
        x+=rs_.uniform(.004,.03)
def shelves(b,x0,x1,double=False,h=2.05,depth=.38,ends=True):
    """row of shelving; frame: x along, y into the shelf"""
    K='Shelf Dark'; Z_=[.16,.52,.87,1.21,1.54,1.84][:6 if h>1.9 else 4]; n=max(1,round((x1-x0)/.95)); W_=(x1-x0)/n; b.box(x0,x1,depth,depth+.03,0,h,K); b.box(x0,x1,.015,depth,0,.12,'Shelf Green'); b.box(x0,x1,.03,depth,.12,.14,K)
    for i in range(n+1): x=x0+i*W_; b.box(x-.018,x+.018,depth-.05,depth+.03,0,h+.04,K)
    for k,z in enumerate(Z_):
        y0=.03 if k==0 else .08; top=(Z_+[h+.1])[k+1]
        if k: b.box(x0,x1,y0,depth,z-.02,z,K); b.box(x0,x1,y0-.012,y0,z-.032,z+.010,'Shelf Green')
        M=b.M@Matrix.Translation((0,y0+.012,0))
        for i in range(n): goods(M,x0+i*W_+.02,x0+(i+1)*W_-.02,z,top-z,depth-y0-.02,rs_.choice(('carton','packet','packet','small','small','bottle')))
    if ends: [b.box(x-.015,x+.015,0,depth+.03,0,h,K) for x in(x0,x1)]
def supermarket():
    b=MB(); b.frame(*SF); W='Shop White'
    P=[(SW_,SD0),(7.98,SD0),(7.98,2.78),(SE_,2.78),(SE_,SD1),(SW_,SD1)]; b.poly([(x,y,.014) for x,y in P],'Shop Floor'); b.poly([(x,y,SH_) for x,y in P[::-1]],W)
    for p,q in(((SW_,SD1),(SW_,SD0)),((SE_,SD1),(SW_,SD1)),((SE_,2.78),(SE_,SD1)),((7.98,2.78),(SE_,2.78)),((7.98,SD0),(7.98,2.78))): b.poly([(*p,0),(*q,0),(*q,SH_),(*p,SH_)][::-1],W)
    def fr(o,dx,dy): b.frame((SF[0][0]+o[0],SF[0][1]+o[1]),dx,dy)
    fr((SW_+.41,0),(0,1),(-1,0)); shelves(b,2.3,7.4); fr((0,SD1-.41),(1,0),(0,1)); shelves(b,2.7,8.6); fr((SE_-.41,0),(0,1),(1,0)); shelves(b,3.1,7.0)
    for s,d0,d1 in((4.75,2.7,6.0),(7.0,3.0,6.0),(9.0,3.9,6.0)):                    # double rows in the middle, with goods on the end facing the door
        fr((s-.41,0),(0,1),(1,0)); shelves(b,d0,d1,h=1.62); fr((s+.41,0),(0,1),(-1,0)); shelves(b,d0,d1,h=1.62); fr((0,d0-.30),(1,0),(0,1)); shelves(b,s-.40,s+.40,h=1.62,depth=.28)
    # drinks fridges
    fr((0,SD1-.62),(1,0),(0,1))
    for x in(8.95,9.85):
        b.box(x,x+.85,.03,.60,0,2.02,'Shelf Dark'); b.box(x+.04,x+.81,.0,.03,1.84,1.98,'Basket Red'); b.box(x+.05,x+.80,.018,.029,.2,1.80,'Rail White'); M=b.M@Matrix.Translation((0,-.10,0))
        for z in(.22,.60,.97,1.34): goods(M,x+.07,x+.78,z,.32,.12,'bottle'); b.box(x+.05,x+.80,-.13,.02,z-.015,z-.003,'Steel')
        b.poly([(x+.03,-.16,.14),(x+.82,-.16,.14),(x+.82,-.16,1.84),(x+.03,-.16,1.84)],'Window Glass'); [b.box(x+a,x+a+.03,-.17,.03,.12,1.86,'Shelf Dark') for a in(0,.82)]; b.box(x,x+.85,-.17,.03,.05,.16,'Shelf Dark'); b.box(x,x+.85,-.17,.03,1.82,2.02,'Basket Red'); b.box(x+.74,x+.765,-.20,-.17,.8,1.3,'Steel')
    # checkout desk, screen, stacked baskets, trolley
    b.frame(*SF); b.box(2.15,3.75,1.05,1.65,0,.86,'Shelf Dark'); b.box(2.12,3.78,1.02,1.68,.86,.90,'Rail White'); b.box(2.15,3.75,1.03,1.05,.3,.62,'Shelf Green'); b.box(3.0,3.46,1.36,1.39,1.02,1.32,'Hall Black'); b.box(3.21,3.25,1.38,1.42,.9,1.05,'Hall Black'); b.box(3.03,3.43,1.352,1.36,1.045,1.295,'Lift Lamp'); b.box(2.3,2.62,1.15,1.45,.90,.98,'Hall Black'); b.box(2.62,2.9,1.2,1.34,.9,1.12,'Shelf Dark')
    for k,(x,y,m) in enumerate(((6.95,.75,'Basket Red'),(7.5,.75,'Basket Green'))):
        for i in range(7 if k==0 else 4):
            z=.02+i*.085; b.box(x-.21,x+.21,y-.15,y+.15,z,z+.012,m)
            for q in((x-.24,x+.24,y-.18,y-.165),(x-.24,x+.24,y+.165,y+.18),(x-.24,x-.225,y-.18,y+.18),(x+.225,x+.24,y-.18,y+.18)): b.box(*q,z+.02,z+.20,m)
    S_='Steel'; x,y=7.55,2.1                                                        # trolley
    for i in range(9): t=i/8; rod(b,(x-.27+.54*t,y-.42,.42),(x-.27+.54*t,y-.46,.98),.006,.006,S_); rod(b,(x-.22+.44*t,y+.40,.46),(x-.22+.44*t,y+.46,.90),.006,.006,S_); rod(b,(x-.27+.54*t,y-.42,.42),(x-.22+.44*t,y+.40,.46),.006,.006,S_)
    for i in range(12):
        t=i/11; yy=y-.42+.82*t; [rod(b,(x+s*(.27-.05*t),yy,.42+.04*t),(x+s*(.27-.05*t),yy+.02,.97-.07*t),.006,.006,S_) for s in(1,-1)]
    for z0,z1 in((.98,.90),(.70,.68)): [rod(b,(x+s*.27,y-.46,z0),(x+s*.22,y+.46,z1),.016,.016,S_) for s in(1,-1)]
    rod(b,(x-.29,y-.55,1.02),(x+.29,y-.55,1.02),.035,.035,'Basket Green'); [rod(b,(x+s*.27,y-.46,.98),(x+s*.27,y-.55,1.02),.02,.02,S_) for s in(1,-1)]
    for s in(1,-1): rod(b,(x+s*.25,y-.45,.96),(x+s*.25,y-.38,.14),.022,.022,S_); rod(b,(x+s*.25,y-.38,.14),(x+s*.2,y+.42,.16),.022,.022,S_); [b.box(x+s*r_-.012,x+s*r_+.012,yy-.05,yy+.05,.015,.115,'Hall Black') for r_,yy in((.25,y-.38),(.2,y+.40))]
    # LED light lines, small spots, air conditioner
    for x0,x1,y0,y1 in((2.6,4.2,1.6,6.4),(5.2,6.6,2.2,6.4),(7.9,10.2,3.6,6.3)):
        for q in((x0,x1,y0,y0+.05),(x0,x1,y1-.05,y1),(x0,x0+.05,y0,y1),(x1-.05,x1,y0,y1)): b.box(*q,SH_-.012,SH_-.002,'Shop LED')
    for x,y in((2.2,.8),(4.6,1.0),(7.2,1.2),(7.4,6.9),(10.6,3.3),(10.6,7.2),(4.7,7.2)): lampdisc(b,x,y,SH_,.08,'Shop LED')
    b.box(2.9,3.9,SD1-.24,SD1-.01,2.32,2.62,'Rail White'); b.box(2.95,3.85,SD1-.25,SD1-.235,2.34,2.38,'Hall Black'); b.box(SW_,SE_,SD1-.012,SD1,2.12,2.22,'Shelf Green'); b.box(SW_,SW_+.012,2.0,SD1,2.12,2.22,'Shelf Green')
    return b
_b=supermarket(); gd=fmesh('Shop Goods',PV,PF,['Shop Goods'],attrs={'col':('FLOAT_COLOR','FACE',PC)}); SHOP=_b.mesh('Supermarket'); print('   shop goods',len(PF)//7,flush=True)
eA,cA=TW['A']; cn_=newcol('A10 Lobby, Lifts, Corridors',cA,'COLOR_03'); o=put(gd,cn_,'Supermarket Goods'); o.parent=eA
light('Shop Sign Lit',(.95,1,.95,1),5,'lobby_lights',base=srgb(244,246,240))
cu=bpy.data.curves.new('t','FONT'); cu.body='SUPERMARKET'; cu.size=.36; cu.extrude=.012; cu.space_character=1.15; cu.align_x='CENTER'; cu.font=bpy.data.fonts.load('C:/Windows/Fonts/segoeuib.ttf',check_existing=True); to=bpy.data.objects.new('t',cu); bpy.context.scene.collection.objects.link(to); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(to.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(to); me.name='Supermarket Sign'; me.materials.clear(); me.materials.append(bpy.data.materials['Shop Sign Lit']); o=put(me,cn_,'Supermarket Sign'); o.parent=eA; o.matrix_basis=Matrix(((1,0,0,3.3),(0,0,-1,-17.4+.005),(0,1,0,2.555),(0,0,0,1)))
