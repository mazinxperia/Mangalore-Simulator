# Highway frontage near the entrance: shops, billboards, direction boards, traffic. World metres (x east, y north).
print('>> highway shops and traffic',flush=True)
cS4=newcol('4 HIGHWAY SHOPS AND BILLBOARDS',city,'COLOR_07'); c41=newcol('4.1 Shops',cS4,'COLOR_07'); c42=newcol('4.2 Billboards and Direction Boards',cS4,'COLOR_07'); cV=newcol('5 VEHICLES',city,'COLOR_01')
def FRW(O,u,z=0.):
    u=np.array(u,float); u/=np.hypot(*u); b=MB(); b.M=Matrix(((u[0],-u[1],0,O[0]),(u[1],u[0],0,O[1]),(0,0,1,z),(0,0,0,1))); return b
def sign(b,txt,size,x,y,z,mat,c,name=None,font=BOLD,flip=False):
    """text on a board whose outside faces local -y"""
    me=text_mesh(txt,size,.03,mat,font,name or txt); n=b.M.to_3x3()@Vector((0,-1,0)); p=b.M@Vector((x,y,z)); o=put(me,c,'Sign - '+(name or txt)); o.matrix_world=face_mat(p,n); return o
paint('Bawa Brown',srgb(74,58,60),srgb(40,32,32),.3,bumps=.1,bevel=False); paint('Bawa Mustard',srgb(214,166,86),srgb(120,92,50),.3,bumps=.1,bevel=False); paint('Bawa Grey',srgb(70,76,80),srgb(40,44,46),.3,bumps=.1,bevel=False); plain('Navy Board',srgb(28,42,96),.4); plain('Yellow Board',srgb(232,170,40),.4); plain('Red Board',srgb(206,30,40),.4); plain('White Board',srgb(236,236,232),.5); plain('Black Board',srgb(20,20,22),.4); plain('Letter Red',srgb(200,40,44),.4); plain('Letter Yellow',srgb(244,200,60),.4); plain('Letter Black',srgb(20,20,22),.5); plain('Shutter',srgb(150,154,158),.5,.5); plain('Sky Blue Board',srgb(84,164,204),.5); plain('Leaf Board',srgb(60,140,84),.5); plain('Sun Board',srgb(244,196,92),.5); plain('Sea Board',srgb(36,110,150),.5); plain('Red Arrow',srgb(214,30,34),.4)
light('Shop Light',(1,.94,.84,1),8,'city_lights',base=srgb(236,236,230)); light('Billboard Lamp',(1,.95,.86,1),40,'street_lights',base=srgb(230,230,226))
def mat_strip():
    h=newmat('Striped Pavers'); p=h.n('ShaderNodeTexCoord').outputs['Object']; s=h.n('ShaderNodeSeparateXYZ',{0:p}).outputs; k=M_(h,'GREATER_THAN',M_(h,'FRACT',M_(h,'DIVIDE',s[0],2.1)),.5); br=h.n('ShaderNodeTexBrick',{'Vector':h.n('ShaderNodeMapping',{'Vector':p,'Rotation':(0,0,.785)}).outputs[0],'Color1':(1,1,1,1),'Color2':(.82,.82,.82,1),'Mortar':(.35,.35,.35,1),'Scale':1.,'Mortar Size':.008,'Brick Width':.24,'Row Height':.12}); c=mixc(h,k,srgb(176,84,70),srgb(84,88,92)); m=h.n('ShaderNodeMix',data_type='RGBA'); m.blend_type='MULTIPLY'; m.inputs[0].default_value=1.; h.t.links.new(c,m.inputs[6]); h.t.links.new(br.outputs[0],m.inputs[7]); surf(h,bsdf(h,Base_Color=mixc(h,rng(h,noise(h,p,.4,6),.45,.75,0,.4),m.outputs[2],srgb(110,92,80)),Roughness=.85))
mat_strip()
# ------------------------------------------------------------------ Bawa Builders block
O=(-212.,3.2); U_=(3.,-30.); z0=float(Gz(-216,-12))+.12; b=FRW(O,U_,z0); L_=30.; D_=17.
b.box(-1,L_+1,-10.6,0,-.6,.0,'Striped Pavers'); b.box(0,L_,.0,D_,-1.5,.9,'Bawa Brown'); b.box(0,L_,2.2,D_,.9,17.6,'Bawa Brown'); b.box(-.3,L_+.3,-.2,D_+.3,17.6,17.9,'Bawa Grey')
fl_=[.9,4.6,8.1,11.4,14.6,17.6]
for k in range(5): b.box(0,L_,0,2.2,fl_[k]-.25,fl_[k],'Bawa Grey')
for k in range(2,5):                                                              # upper floors: glass bays with frames
    z,zt=fl_[k],fl_[k+1]-.25; right=17.
    for i in range(6): x=1.+i*2.65; b.box(x-.1,x+.1,.3,2.2,z,zt,'White Board'); b.poly([(x+.1,.9,z+.1),(x+2.55,.9,z+.1),(x+2.55,.9,zt),(x+.1,.9,zt)],'Car Glass'); b.box(x+1.28,x+1.34,.85,.95,z,zt,'Dark Metal'); b.box(x+.1,x+2.55,.86,.92,z+1.0,z+1.06,'Dark Metal')
    b.box(0,right,.25,.45,z,z+.75,'Bawa Brown' if k!=3 else 'Bawa Grey'); 
    if k==3: [b.box(1.2+i*.28,1.26+i*.28,.2,.26,z+.75,zt,'White Board') for i in range(36)]
    for i in range(4): x=right+.6+i*3.05; b.box(x,x+.2,.2,2.2,z,zt,'White Board'); b.poly([(x+.2,.12,z+.08),(x+3.05,.12,z+.08),(x+3.05,.12,z+1.),(x+.2,.12,z+1.)],'Rail Glass'); b.box(x+.2,x+3.05,.1,.15,z+1.,z+1.04,'Metal Cap'); b.box(x+.5,x+2.6,2.1,2.2,z+.1,z+2.4,'Car Glass'); k<4 and b.box(x+.2,x+3.05,.0,.2,z-.75,z+.0,'Bawa Mustard')
b.box(3.4,3.9,-.35,.4,8.1,17.6,'Bawa Mustard'); b.box(11.8,12.3,-.35,.4,8.1,17.6,'Bawa Mustard'); b.box(3.4,12.3,-.35,.4,17.0,17.6,'Bawa Mustard'); b.box(3.4,12.3,-.35,.4,7.7,8.2,'Bawa Mustard'); b.box(16.4,17.2,-.5,2.2,8.1,17.9,'Bawa Grey'); b.box(29.4,30.2,-.5,2.2,8.1,17.9,'Bawa Grey')
# Tamam showroom, two storeys
b.box(-.6,17.,-.5,.1,.9,7.9,'Navy Board'); b.box(17.,27.,-.45,.1,5.6,7.9,'Yellow Board'); 
for q in((-.7,27.1,7.75,8.05),(-.7,-.35,.9,7.9),(3.6,17.,3.95,4.2),(4.2,21.,7.0,7.2)): b.box(q[0],q[1],-.62,-.45,q[2],q[3],'Yellow Board')
b.poly([(4.4,-.52,4.6),(20.6,-.52,4.6),(20.6,-.52,6.95),(4.9,-.52,6.95)],'Car Glass'); b.poly([(3.6,-.52,1.5),(16.4,-.52,1.5),(16.4,-.52,3.9),(4.2,-.52,3.9)],'Car Glass'); b.box(3.4,16.8,-1.1,-.4,.25,1.05,'Red Board'); 
for i in range(4):
    for j in range(2): b.box(.0+j*1.7,1.4+j*1.7,-.55,-.5,2.0+i*1.0,2.65+i*1.0,('White Board','Leaf Board','Sky Blue Board','Black Board','Yellow Board','White Board','Sky Blue Board','White Board')[i*2+j])
for i in range(3): b.box(5.+i*4,8.4+i*4,-.3,.05,-.0,.25,'Shutter') if 0 else b.box(5.+i*4,8.4+i*4,-.05,.0,.0,.9,'Shop Light')
for i in range(6): b.box(17.4,21.6,-2.2+i*.32,0,0+i*.15,.15+i*.15,'Bench Stone')
b.box(22,29.6,-.35,.2,3.7,4.5,'White Board'); b.box(17.4,21.8,-.35,.2,3.7,4.5,'Navy Board')
for i in range(3): b.box(22.2+i*2.5,24.4+i*2.5,.0,.12,.95,3.6,'Shutter' if i!=1 else 'Shop Light')
for k in range(5):                                                               # windows on the back and the sides
    z=fl_[k]+.9
    for i in range(9): b.box(1.2+i*3.2,3.2+i*3.2,D_-.02,D_+.05,z,z+1.5,'Car Glass'); b.box(1.1+i*3.2,3.3+i*3.2,D_-.02,D_+.12,z+1.5,z+1.6,'White Board')
    for i in range(4): [b.box(x-.05,x+.05,3.8+i*3.4,5.6+i*3.4,z,z+1.5,'Car Glass') for x in(0.,L_)]
    b.box(-.06,L_+.06,2.3,D_+.08,fl_[k+1]-.32,fl_[k+1]-.02,'Bawa Mustard' if k%2 else 'Bawa Grey')
put(b.mesh('Bawa Builders Block'),c41,'Bawa Builders Block (Tamam, Best Super Market)'); b.box(0,0,0,0,0,0,'White Board')
b2=FRW(O,U_,z0); b2.box(17.5,29.2,-.55,-.4,15.9,17.4,'White Board'); put(b2.mesh('Bawa Sign Board'),c41)
sign(b,'BAWA BUILDERS',1.12,23.35,-.6,16.65,'Letter Red',c41); sign(b,'TAMAM',1.2,24.1,-.5,7.0,'White Board',c41); sign(b,'FURNITURE WORLD',.46,24.1,-.5,6.05,'Navy Board',c41); sign(b,'BEST SUPER MARKET',.72,10.1,-1.14,.66,'White Board',c41); sign(b,'TAMAM',.5,19.6,-.4,4.1,'White Board',c41,'TAMAM small'); sign(b,'ECCO CITY',.62,27.2,-.4,4.1,'Letter Black',c41); sign(b,'STUDIO',.5,23.4,-.4,4.1,'Letter Red',c41)
# ------------------------------------------------------------------ KAT bike garage, tyre shop, Royal used cars, car wash board, old block
def shed(O,U_,L_,D_,H_,wall,roof,name,arch=False,door=True):
    z=float(Gz(*O))+.05; b=FRW(O,U_,z); b.box(0,L_,0,D_,-.8,H_,wall)
    if arch:
        n=10
        for i in range(n): a0,a1=[(-.5+D_*0+ (D_+1.)*t/n) for t in(i,i+1)]; f=lambda y:H_+1.+1.9*math.sin(math.pi*(y+.5)/(D_+1.)); b.poly([(-.8,a0,f(a0)),(L_+.8,a0,f(a0)),(L_+.8,a1,f(a1)),(-.8,a1,f(a1))],roof)
        for x in(0,L_/2,L_): beam(b,(x,0,H_),(x,0,H_+1.1),.1,.1,'Dark Metal'); beam(b,(x,D_,H_),(x,D_,H_+1.1),.1,.1,'Dark Metal')
    else: b.poly([(-.6,-1.6,H_-.1),(L_+.6,-1.6,H_-.1),(L_+.6,D_+.4,H_+.8),(-.6,D_+.4,H_+.8)],roof)
    if door:
        for i in range(max(1,int(L_/3.4))): b.box(.5+i*3.4,3.2+i*3.4,-.04,0,0,min(2.7,H_-.3),'Shutter')
    return b
plain('Sheet Red',srgb(150,60,48),.5,.2,var=.2); plain('Sheet Grey',srgb(140,144,146),.5,.4,var=.2)
b=shed((-207.,-40.),(4.,-12.),12.,7.,3.4,'White Paint','Sheet Grey','kat'); b.box(-.2,12.2,-1.7,-1.6,2.3,4.8,'Black Board'); b.box(1.,4.4,-1.75,-1.7,.4,1.9,'Red Board'); put(b.mesh('KAT Garage'),c41,'KAT Bike Garage'); sign(b,'KAT',1.3,3.,-1.74,3.9,'White Board',c41); sign(b,'BIKE GARAGE',.55,8.4,-1.74,3.9,'Letter Yellow',c41); sign(b,'ENGINE OIL',.42,2.7,-1.79,1.2,'White Board',c41)
b=shed((-201.,-90.),(2.,-13.),13.,9.,5.8,'White Paint','Sheet Red','tyre',True); b.box(.4,12.6,-.3,-.2,3.4,4.4,'Navy Board'); b.box(6.4,12.6,-.32,-.29,3.4,4.4,'Yellow Board'); put(b.mesh('Tyre Shop'),c41,'Tyre Shop (arched red roof)'); sign(b,'AUTO CARE',.62,3.4,-.36,3.9,'White Board',c41); sign(b,'TYRE CARE',.62,9.5,-.38,3.9,'Letter Red',c41)
z=float(Gz(-206,-107)); b=FRW((-207.,-106.5),(.1,-1.),z); b.cyl(.2,0,0,5.6,.07,'Dark Metal',10); b.cyl(2.6,0,0,5.6,.07,'Dark Metal',10); b.box(0,2.8,-.08,.08,3.2,5.8,'Navy Board'); b.box(0,2.8,-.1,.1,3.2,3.8,'Red Board'); put(b.mesh('Royal Cars Board'),c42); sign(b,'ROYAL',.62,1.4,-.12,5.2,'White Board',c42); sign(b,'USED CARS',.42,1.4,-.12,4.4,'White Board',c42); sign(b,'BUY  SELL',.36,1.4,-.14,3.5,'White Board',c42)
def board(O,U_,w,h_,zb,mat,name,posts=2):
    z=float(Tz(*O)); b=FRW(O,U_,z); [b.cyl(.15*w+(w*.7)*i/max(1,posts-1),.05,-.4,zb+h_,.045,'Dark Metal',8) for i in range(posts)]; b.box(0,w,-.05,.03,zb,zb+h_,mat); put(b.mesh(name),c42); return b
b=board((-226.6,20.5),(.55,-.83),2.5,3.6,1.3,'Black Board','Car Wash Board'); sign(b,'CAR WASH',.42,1.25,-.08,4.1,'White Board',c42); sign(b,'<----',.6,1.25,-.08,3.5,'Letter Yellow',c42,'Car Wash Arrow'); sign(b,'De-C-Adda',.42,1.25,-.08,2.2,'Letter Yellow',c42)
b=board((-232.4,77.5),(.18,-1.),1.7,1.15,1.7,'White Board','Way to NorthernSky City Board',1); sign(b,'WAY TO',.22,.85,-.08,2.62,'Letter Black',c42); sign(b,'NORTHERNSKY CITY',.165,.85,-.08,2.36,'Letter Black',c42,'NORTHERNSKY CITY (road board)'); sign(b,'---->',.42,.85,-.08,2.0,'Red Arrow',c42,'Road Board Arrow')
z=float(Tz(-229.6,60.4)); b=FRW((-229.8,61.),(.35,-1.),z); b.cyl(.5,.05,-.4,1.2,.05,'Dark Metal',8); b.cyl(1.9,.05,-.4,1.2,.05,'Dark Metal',8); P_=[(0,1.95),(.5,1.1),(2.5,1.1),(2.5,2.9),(.5,2.9)]; b.poly([(x,-.05,q) for x,q in P_],'White Board'); b.poly([(x,.05,q) for x,q in P_[::-1]],'White Board')
for i in range(3): [b.poly([(1.5,-.06,1.85+i*.24+.34),(1.5+s*.5,-.06,1.85+i*.24+.06),(1.5+s*.5,-.06,1.85+i*.24-.06),(1.5,-.06,1.85+i*.24+.2)][::s],'Letter Blue') for s in(1,-1)]
put(b.mesh('Chevron Sign'),c42,'White Arrow Sign with NorthernSky Logo'); sign(b,'NORTHERNSKY CITY',.16,1.5,-.07,1.42,'Letter Black',c42,'NORTHERNSKY CITY (arrow sign)')
# ------------------------------------------------------------------ big billboards (invented posters)
def billboard(O,U_,w,h_,zb,style,name):
    z=float(Tz(*O)); b=FRW(O,U_,z); n=max(3,int(w/2.4))
    for i in range(n+1):
        x=w*i/n; b.box(x-.07,x+.07,.12,.26,-.6,zb+h_,'Dark Metal'); beam(b,(x,.2,zb+h_*.8),(x,2.2,-.4),.08,.08,'Dark Metal')
    for q in(zb,zb+h_/2,zb+h_): b.box(0,w,.10,.2,q-.05,q+.05,'Dark Metal')
    y=-.0; b.box(0,w,.0,.08,zb,zb+h_,'White Board')
    if style==0:
        b.box(0,w,-.012,.0,zb,zb+h_,'Sky Blue Board'); b.box(0,w,-.016,-.012,zb,zb+h_*.30,'Sea Board'); n2=28; b.poly([(w*.80+math.cos(t*2*math.pi/n2)*h_*.17,-.02,zb+h_*.52+math.sin(t*2*math.pi/n2)*h_*.17) for t in range(n2)],'Sun Board'); b.poly([(0,-.022,zb),(w,-.022,zb),(w,-.022,zb+h_*.10),(w*.55,-.022,zb+h_*.2),(0,-.022,zb+h_*.13)],'Leaf Board')
        for px_ in(w*.90,w*.95,w*.70): 
            beam(b,(px_,-.03,zb+.1),(px_-.3,-.03,zb+h_*.62),.02,.14,'Leaf Board'); [b.poly([(px_-.3,-.035,zb+h_*.62),(px_-.3+math.cos(a)*1.1,-.035,zb+h_*.62+math.sin(a)*.7+.2),(px_-.3+math.cos(a)*1.7,-.035,zb+h_*.62+math.sin(a)*1.0-.25),(px_-.3+math.cos(a)*1.,-.035,zb+h_*.62+math.sin(a)*.62-.1)],'Leaf Board') for a in(.2,.9,1.6,2.3,3.,-.3,3.5)]
        kn=kan_sign('kannada_namma.png',min(h_*.36,w*.56/7.6),'Namma Mangaluru (Kannada)',(250,250,246)); put(kn,c42,f'{name} Kannada title').matrix_world=face_mat(b.M@Vector((w*.33,-.04,zb+h_*.74)),b.M.to_3x3()@Vector((0,-1,0))); T_=[('CLEAN CITY  GREEN CITY',h_*.115,w*.33,zb+h_*.49,'Navy Board',BOLD),('Pumpwell Welcomes You',h_*.10,w*.30,zb+h_*.24,'White Board',BOLD)]
    elif style==1:
        b.box(0,w,-.012,.0,zb,zb+h_,'White Board'); b.box(0,w,-.016,-.012,zb,zb+h_*.24,'Red Board'); b.box(w*.62,w,-.018,-.012,zb+h_*.24,zb+h_,'Yellow Board'); T_=[('GRAND ONAM SALE',h_*.2,w*.31,zb+h_*.72,'Letter Red',BOLD),('Gold  Silks  Homes',h_*.12,w*.31,zb+h_*.45,'Letter Black',BOLD),('50% OFF',h_*.23,w*.81,zb+h_*.62,'Letter Red',BOLD),('Opposite Pumpwell Flyover',h_*.10,w*.5,zb+h_*.12,'White Board',BOLD)]
    else:
        b.box(0,w,-.012,.0,zb,zb+h_,'Navy Board'); b.box(0,w,-.016,-.012,zb+h_*.8,zb+h_*.84,'Yellow Board'); T_=[('MANGALORE FILTER COFFEE',h_*.15,w*.5,zb+h_*.6,'White Board',BOLD),('Fresh every morning',h_*.13,w*.5,zb+h_*.34,'Letter Yellow',BOLD)]
    k=max(3,int(w/2.2))
    for i in range(k): x=w*(i+.5)/k; beam(b,(x,.1,zb+h_),(x,-1.5,zb+h_+1.0),.05,.05,'Dark Metal'); b.box(x-.2,x+.2,-1.62,-1.38,zb+h_+.92,zb+h_+1.05,'Dark Metal'); b.poly([(x-.17,-1.6,zb+h_+.915),(x-.17,-1.4,zb+h_+.915),(x+.17,-1.4,zb+h_+.915),(x+.17,-1.6,zb+h_+.915)],'Billboard Lamp')
    put(b.mesh(name),c42)
    for i,(t_,s,x,q,m,f) in enumerate(T_): sign(b,t_,s,x,-.05,q,m,c42,f'{name} text {i+1}',f)
billboard((-236.4,99.),(.22,-1.),17.,6.6,1.9,0,'Billboard A (Namma Mangaluru)'); billboard((-214.6,104.),(-1.,-.25),0.1,.1,0,2,'x') if 0 else None; billboard((-243.4,136.),(.22,-1.),11.,4.8,2.2,1,'Billboard B (sale)'); billboard((-279.,-20.),(-.12,1.),12.,5.,2.,2,'Billboard C (coffee)')
b=FRW((-233.,103.),(.22,-1.),float(Tz(-233,103))); [b.cyl(x,.1,-.5,6.4,.06,'Dark Metal',8) for x in(.3,3.1)]; b.box(0,3.4,-.05,.05,4.9,6.4,'White Board'); put(b.mesh('Inspire Board'),c42); sign(b,'INSPIRE',.62,1.7,-.08,5.35,'Letter Black',c42)
# signs on known buildings around
def bsign(pt,txt,size,mat,facing,zup,bg=None):
    o=min(BLD,key=lambda o:math.hypot(np.mean([p[0] for p in o['p']])-pt[0],np.mean([p[1] for p in o['p']])-pt[1])-math.sqrt(o['a'])*.3); P_=np.array(o['p']); f=np.array(facing,float); f/=np.hypot(*f); best=None
    for p,q in zip(P_,np.roll(P_,-1,0)):
        e=q-p; l=np.hypot(*e); n=np.array((e[1],-e[0]))/max(l,1e-6); s=l*max(0,float(n@f))
        if best is None or s>best[0]: best=(s,p,q,n,l)
    _,p,q,n,l=best; zg=float(np.mean(Gz(P_[:,0],P_[:,1]))); h_=min(o['h'],130); size=min(size,l/(len(txt)*.62)); m=(p+q)/2+n*.25; me=text_mesh(txt,size,.08,mat,BOLD); put(me,c41,'Sign - '+txt).matrix_world=face_mat(Vector((m[0],m[1],zg+h_*zup)),Vector((n[0],n[1],0)))
bsign((-482,694),'VISHWAS HEIGHTS',2.2,'Letter Red',(-1,-.6),.93); bsign((-482,694),'GATE WAY OF PUMPWELL',1.1,'White Board',(-1,-.6),.34); bsign((-240,438),'INDIANA HOSPITAL',2.4,'Letter Red',(-1,-.2),.94); bsign((-764,371),'FATHER MULLER HOSPITAL',2.4,'Letter Red',(1,0),.92)
# banana plants and creepers beside the garage
BN=[]
def banana(name,seed):
    b=MB(); rr=random.Random(seed)
    for t in range(3):
        o=Vector((rr.uniform(-.8,.8),rr.uniform(-.8,.8),0)); h_=rr.uniform(1.8,2.8); b.cyl(o.x,o.y,0,h_,.12,'Leaf Light',8,r2=.07)
        for i in range(8):
            a=i*2.4; d=Vector((math.cos(a),math.sin(a),0)); p=o+Vector((0,0,h_)); s=Vector((-d.y,d.x,0)); L1_=rr.uniform(1.6,2.4); Q=[p+d*L1_*t+Vector((0,0,L1_*(.75*t-1.0*t*t)))for t in(0,.25,.5,.75,1.)]; W1_=(.05,.26,.30,.24,.03)
            for j in range(4):
                for sg in(1,-1): b.poly([tuple(Q[j]),tuple(Q[j+1]),tuple(Q[j+1]+s*sg*W1_[j+1]-Vector((0,0,.05))),tuple(Q[j]+s*sg*W1_[j]-Vector((0,0,.05)))][::sg],'Leaf Light' if rr.random()<.6 else 'Leaf Dark')
    return b.mesh(name)
LB=library('Banana Plants',[banana('Banana A',1),banana('Banana B',2)]); rb_=random.Random(8); P_=[(x+rb_.uniform(-2,2),y+rb_.uniform(-2,2)) for x,y in((-203,-58),(-200,-62),(-205,-66),(-199,-69),(-204,-73),(-198,-76),(-203,-79),(-222,40),(-219,47),(-216,36),(-212,52),(-206,46))]; scatter('Banana Plants',[(x,y,float(Tz(x,y))) for x,y in P_],[rb_.uniform(0,6) for _ in P_],[rb_.uniform(.9,1.4) for _ in P_],[i%2 for i in range(len(P_))],LB,c36,False)
# ------------------------------------------------------------------ traffic (India: keep left)
TR=[]; rt=random.Random(19)
def drive(x,y,z,a,k,s=1.): TR.append((x,y,z,a,s,VI[k]))
MIXV=('hatch','hatch','sedan','suv','suv','mpv','auto','auto','scoot','scoot2','scoot','lorry','bus','tempo','busy')
for s in(-1,1):
    y=-2300.
    while y<2040:
        y+=rt.uniform(13,62) if -450<y<900 else rt.uniform(30,110); ln_=rt.choice((-1.9,1.9)); p,n=HP(min(y,2050),s*float(interp(y,hy,hs))+ln_,.06); d=Vector((-n.y,n.x,0)); d=d if s<0 else -d
        if d.y*(1 if s<0 else -1)<0: d=-d
        drive(p.x,p.y,p.z,math.atan2(d.y,d.x),rt.choice(MIXV))
def along(pts,gap,off,kinds,zadd=.16,both=True):
    r=resample(pts,1e9); L1_=np.r_[0,np.cumsum([math.dist(a,c) for a,c in zip(pts,pts[1:])])]; s=rt.uniform(3,gap[1])
    while s<L1_[-1]-3:
        i=int(np.searchsorted(L1_,s)-1); _q=pts[i]
        if abs(_q[0]-interp(_q[1],hy,hc))<interp(_q[1],hy,hs)+9 and abs(interp(_q[1],hy,hz)-Gz(*_q))<3.4: s+=12.; continue
        a,c=np.array(pts[i]),np.array(pts[i+1]); u=(c-a)/max(np.hypot(*(c-a)),1e-6); t=s-L1_[i]; w=rt.random()<.5 and both; dr=-u if w else u; l=np.array((-dr[1],dr[0])); p=a+u*t+l*off; drive(p[0],p[1],max(float(Gz(*p)),float(Tz(*p)))+zadd,math.atan2(dr[1],dr[0]),rt.choice(kinds)); s+=rt.uniform(*gap)
CITYV=('hatch','sedan','suv','auto','auto','auto','scoot','scoot2','scoot','tempo','busy','mpv')
for r in LN['roads']:
    d0=min(math.hypot(*q) for q in r['p']); dp_=min(math.dist(q,(-490,612)) for q in r['p'])
    if r['c']=='tertiary' and (d0<520 or dp_<420): along(r['p'],(12,48),1.5,CITYV,both=False)
    elif r['c'] in('primary','secondary') and d0<1700: along(r['p'],(18,70),2.0,CITYV+('bus',))
    elif r['c']=='trunk' and d0<2300 and not all(abs(q[0]-interp(q[1],hy,hc))<14 for q in r['p']): along(r['p'],(20,80),1.9,MIXV,both=False)
    elif r['c'] in('residential','unclassified') and d0<700 and rt.random()<.75: along(r['p'],(45,170),.9,('hatch','scoot','scoot2','auto','sedan'))
B_=FRW(O,U_,z0).M
for x,y,a,k in((3.,-5.6,92,'hatch'),(8.,-4.8,88,'suv'),(24.6,-6.2,12,'sedan'),(1.2,-4.6,80,'scoot'),(13.4,-3.2,95,'scoot2'),(14.4,-3.2,88,'scoot'),(20,-7.4,4,'mpv'),(28.,-3.4,90,'auto')): v=B_@Vector((x,y,.01)); drive(v.x,v.y,v.z,math.radians(a)+math.atan2(U_[1],U_[0]),k)
for i in range(9): x,y=-205.+(i%3)*3.2+rt.uniform(-.2,.2),-111.-(i//3)*5.2; drive(x,y,float(Tz(x,y))+.05,math.radians(100+rt.uniform(-4,4)),rt.choice(('hatch','suv','mpv','sedan')))
for i in range(6): x,y=-464.+i*.9,596.+i*3.1; drive(x,y,float(Tz(x,y))+.12,math.radians(112),'auto')
for i,(x,y,a,k) in enumerate(((-120,27,55,'hatch'),(-115.5,31.6,58,'suv'),(-93,27.4,-22,'auto'),(-27.4,-8.4,0,'suv'),(-27.4,8.2,2,'hatch'),(24.6,8.6,90,'sedan'))): X,Y,_=W3(x,y); z_=GZ+.05 if x<-90 else (float(np.interp(x,RL_[:,0],rz))+.03 if x<-34 else .03); drive(X,Y,z_,math.radians(a-40),k)
o_=bpy.data.objects.new('Car going up the Ramp',VM['hatch']); cV.objects.link(o_); i=int(np.argmin(np.abs(RL_[:,0]+84.))); f_=lambda k: Vector((*W3(*side_of(RL_,-1.6)[k],0)[:2],float(rz[k]))); x_=(f_(i+2)-f_(i-2)).normalized(); y_=Vector((0,0,1)).cross(x_).normalized(); zc=x_.cross(y_); o_.matrix_world=Matrix.Translation(f_(i)+zc*.015)@Matrix((x_,y_,zc)).transposed().to_4x4()   # tilted like the ramp
A=np.array(TR); scatter('Traffic and Parked Vehicles',A[:,:3],A[:,3],A[:,4],A[:,5].astype(int),LV,cV); print('   vehicles on roads',len(TR),flush=True)
CAMS=globals().get('CAMS',[]); CAMS+= [('Camera 50 - Shops on the Highway',tuple(HP(-1.,float(interp(-1.,hy,E_))-1.2,2.6)[0]),(-208,-13,z0+6.6),17.5),('Camera 51 - Entrance from the Highway',tuple(HP(48.,float(interp(48.,hy,E_))-1.2,2.4)[0]),(-222,84,z0+1.4),20)]
