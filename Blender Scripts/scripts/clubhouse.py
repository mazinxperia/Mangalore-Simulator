# Clubhouse: pool, kids pool, deck, green roofs, and every club room. Metres in Tower A frame (same as master plan).
print('>> clubhouse',flush=True)
cH=newcol('2.8 CLUBHOUSE',cC,'COLOR_02'); h1=newcol('2.8.1 Building',cH,'COLOR_02'); h2=newcol('2.8.2 Swimming Pool and Deck',cH,'COLOR_05'); h3=newcol('2.8.3 Gym',cH,'COLOR_02'); h4=newcol('2.8.4 Games Rooms (snooker, table tennis, cards)',cH,'COLOR_02'); h5=newcol('2.8.5 Squash and Yoga',cH,'COLOR_02'); h6=newcol('2.8.6 Lobby and Party Hall',cH,'COLOR_02')
F0,F1,RF=-6.42,-2.95,.5
def mat_club():
    h=newmat('Pool Mosaic'); p=pos_(h); g=h.n('ShaderNodeVectorMath',{0:p,'Scale':16.},operation='SCALE').outputs[0]; r=h.n('ShaderNodeTexWhiteNoise',{'Vector':h.n('ShaderNodeVectorMath',{0:g},operation='FLOOR').outputs[0]},noise_dimensions='3D').outputs[0]; cr=h.n('ShaderNodeValToRGB',{'Fac':r}); e=cr.color_ramp; e.interpolation='CONSTANT'
    for i,(q,c) in enumerate(((0,(18,42,144)),(.35,(26,64,176)),(.65,(14,32,120)),(.86,(40,110,202)))):
        if i>1: e.elements.new(.5)
        e.elements[i].position=q; e.elements[i].color=srgb(*c)
    fr=h.n('ShaderNodeVectorMath',{0:g},operation='FRACTION').outputs[0]; s=h.n('ShaderNodeSeparateXYZ',{0:fr}).outputs; m=M_(h,'MAXIMUM',M_(h,'LESS_THAN',s[0],.07),M_(h,'MAXIMUM',M_(h,'LESS_THAN',s[1],.07),M_(h,'LESS_THAN',s[2],.07))); surf(h,bsdf(h,Base_Color=mixc(h,m,cr.outputs[0],srgb(150,176,214)),Roughness=.15))
    h=newmat('Pool Water'); p=pos_(h); n=bump(h,M_(h,'ADD',noise(h,p,1.6,3,.55),M_(h,'MULTIPLY',noise(h,p,.35,2),1.2)),.16,.12); f=h.n('ShaderNodeFresnel',{'IOR':1.33,'Normal':n}).outputs[0]; rf=h.n('ShaderNodeBsdfRefraction',{'Color':srgb(206,238,250),'Roughness':0.,'IOR':1.33,'Normal':n}).outputs[0]; tr=h.n('ShaderNodeBsdfTransparent',{'Color':srgb(190,230,246)}).outputs[0]; sh=h.n('ShaderNodeLightPath').outputs['Is Shadow Ray']; base=h.n('ShaderNodeMixShader',{0:sh,1:rf,2:tr}).outputs[0]
    surf(h,h.n('ShaderNodeMixShader',{0:f,1:base,2:h.n('ShaderNodeBsdfGlossy',{'Roughness':.0,'Normal':n}).outputs[0]}).outputs[0])
    def planks(name,c1,c2,w,l,rough,rot=0.,gap=.02,dark=.35):
        h=newmat(name); p=h.n('ShaderNodeMapping',{'Vector':pos_(h),'Rotation':(0,0,math.radians(rot))}).outputs[0]; br=h.n('ShaderNodeTexBrick',{'Vector':p,'Color1':c1,'Color2':c2,'Mortar':srgb(20,14,10),'Scale':1.,'Mortar Size':gap*w,'Brick Width':l,'Row Height':w}); g=noise(h,h.n('ShaderNodeVectorMath',{0:p,1:(1.2,26.,1.)},operation='MULTIPLY').outputs[0],1.,6,.7); c=mixc(h,rng(h,g,.35,.7,0,dark),br.outputs[0],srgb(36,24,18)); surf(h,bsdf(h,Base_Color=c,Roughness=rough,Normal=bump(h,M_(h,'ADD',M_(h,'SUBTRACT',1,br.outputs[1]),M_(h,'MULTIPLY',g,.3)),.3,.006)))
    planks('Deck Timber',srgb(134,92,74),srgb(112,76,62),.14,2.6,.6,-40); planks('Club Wood Floor',srgb(98,76,64),srgb(78,60,52),.18,1.3,.28,-40,.008); planks('Squash Floor',srgb(176,150,128),srgb(140,116,98),.09,1.1,.35,-71,.01,.5); planks('Gym Floor',srgb(176,142,108),srgb(166,132,98),.2,1.4,.35,-71,.004,.15)
    h=newmat('Club Tile Grey'); p=h.n('ShaderNodeMapping',{'Vector':pos_(h),'Rotation':(0,0,math.radians(-71))}).outputs[0]; br=h.n('ShaderNodeTexBrick',{'Vector':p,'Color1':srgb(112,114,116),'Color2':srgb(98,100,104),'Mortar':srgb(60,60,62),'Scale':1.,'Mortar Size':.004,'Brick Width':.8,'Row Height':.8},offset=0.); surf(h,bsdf(h,Base_Color=mixc(h,rng(h,noise(h,p,2.4,6),.35,.7,0,.4),br.outputs[0],srgb(70,72,76)),Roughness=.22,Normal=bump(h,M_(h,'SUBTRACT',1,br.outputs[1]),.2,.002)))
    h=newmat('Green Roof'); p=pos_(h); a=noise(h,p,.45,5,.6); f=noise(h,p,14.,5,.7); c=mixc(h,rng(h,a,.44,.56),mixc(h,rng(h,f,.3,.7),srgb(112,68,40),srgb(150,98,60)),mixc(h,rng(h,f,.3,.7),srgb(70,96,32),srgb(128,140,56))); surf(h,bsdf(h,Base_Color=c,Roughness=.95,Normal=bump(h,f,1.,.08)))
    h=newmat('Stone Wall Beige'); uv=h.n('ShaderNodeUVMap').outputs[0]; p=pos_(h); s=h.n('ShaderNodeSeparateXYZ',{0:p}).outputs; v=h.n('ShaderNodeCombineXYZ',{0:M_(h,'ADD',s[0],s[1]),1:s[2]}).outputs[0]; br=h.n('ShaderNodeTexBrick',{'Vector':v,'Color1':srgb(176,160,136),'Color2':srgb(150,134,112),'Mortar':srgb(104,92,76),'Scale':1.,'Mortar Size':.004,'Brick Width':.9,'Row Height':.45}); surf(h,bsdf(h,Base_Color=mixc(h,rng(h,noise(h,p,3.,7,.7),.4,.7,0,.5),br.outputs[0],srgb(120,106,86)),Roughness=.4))
mat_club(); paint('Club Wall',srgb(238,236,230),srgb(210,206,196),.1,bumps=.5,bevel=False); plain('Ceiling White',srgb(232,230,224),.9); plain('Baize Green',srgb(18,118,58),.95); plain('Mahogany',srgb(74,24,18),.25,var=.2); plain('TT Blue',srgb(52,58,128),.3); plain('TT Red',srgb(178,34,38),.35); plain('Leather Green',srgb(74,86,48),.35); plain('Leather Yellow',srgb(214,158,44),.38); plain('Velvet Blue',srgb(28,72,148),.75); plain('Fabric Beige',srgb(196,180,154),.9,bump=.2,bscale=200); plain('Gym Black',srgb(24,24,26),.4); plain('Gym Silver',srgb(170,174,178),.3,.8); plain('Mat Red',srgb(196,54,54),.9); plain('Mat Tan',srgb(186,146,96),.9); plain('Mat Pink',srgb(206,112,110),.9); plain('Chair Green',srgb(120,214,150),.4); plain('Chair Orange',srgb(230,120,44),.4); plain('Ply Board',srgb(206,172,118),.5); plain('Gold Paint',srgb(206,170,60),.6); plain('Squash Line',srgb(196,34,40),.6); plain('Art Black',srgb(30,30,32),.5); plain('Art Paper',srgb(226,224,216),.8,var=.3); plain('Mirror',srgb(236,238,240),.0,1.); plain('Umbrella Cloth',srgb(232,226,208),.8)
light('Club Light Panel',(1,.95,.86,1),44,'inside_lights',base=srgb(236,236,232)); light('Club Spot',(1,.88,.72,1),230,'inside_lights',base=srgb(236,230,216)); light('Gold Cove',(1,.80,.44,1),9,'inside_lights',base=srgb(206,170,60)); light('Pool Lamp',(.62,.88,1,1),210,'facade_lights',base=srgb(226,236,240)); light('Table Lamp Light',(1,.92,.74,1),34,'inside_lights',base=srgb(240,240,230))
def FR(O,u):
    """builder in a local frame: x along u, y to the left of u, z up"""
    u=np.array(u,float); u/=np.hypot(*u); b=PB(); b.M=b.M@Matrix(((u[0],-u[1],0,O[0]),(u[1],u[0],0,O[1]),(0,0,1,0),(0,0,0,1))); return b
def glaze(b,x0,x1,y,z0,z1,n,m='Window Glass',fr='Frame White',t=.05,door=None):
    """glazed wall along x"""
    for i in range(n+1): x=x0+(x1-x0)*i/n; b.box(x-t/2,x+t/2,y-.05,y+.05,z0,z1,fr)
    for z in(z0,z1-t): b.box(x0,x1,y-.05,y+.05,z,z+t,fr)
    b.poly([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def glazey(b,y0,y1,x,z0,z1,n,m='Window Glass',fr='Frame White',t=.05):
    for i in range(n+1): y=y0+(y1-y0)*i/n; b.box(x-.05,x+.05,y-t/2,y+t/2,z0,z1,fr)
    for z in(z0,z1-t): b.box(x-.05,x+.05,y0,y1,z,z+t,fr)
    b.poly([(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)],m)
WHT='Clubhouse White'; CW_='Club Wall'
# ================================================================== BACK BUILDING (gym, party hall, squash) along the stream
BO=(-72.,50.2); BU=np.array((28.,-17.2)); BL=float(np.hypot(*BU)); BWD=8.8; b=FR(BO,BU); th=.25
b.box(0,BL,0,BWD,F0-.4,F0,'Club Tile Grey'); SQ=BL-10.2                                        # squash court starts here
b.box(0,SQ,0,BWD,F1-.35,F1,'Club Tile Grey'); b.box(0,SQ,.02,BWD-.02,F1-.37,F1-.355,'Ceiling White'); b.box(-.9,BL+.5,-.35,BWD+.7,RF-.35,RF-.02,WHT); b.box(.1,BL-.1,.1,BWD-.1,RF-.37,RF-.355,'Ceiling White')
b.box(0,BL,0,BWD,RF-.02,RF,'Green Roof',skip='b')
for x0,x1,y0,y1 in((-.9,BL+.5,-.35,-.1),(-.9,BL+.5,BWD+.45,BWD+.7),(-.9,-.65,-.1,BWD+.45),(BL+.25,BL+.5,-.1,BWD+.45)): b.box(x0,x1,y0,y1,RF-.35,RF+.42,WHT); b.box(x0,x1,y0,y1,RF+.42,RF+.47,'Coping Stone')
for i in range(9): b.box(3+i*.62,3.4+i*.62,3+(i%3)*.3,3.6+(i%3)*.3,RF,RF+.04,'Bench Stone'); b.box(17+i*.62,17.4+i*.62,4.4,5.2+(i%2)*.4,RF,RF+.04,'Bench Stone')
b.box(20.6,23.4,3.4,6.6,RF,RF+.04,'Bench Stone')
# end wall towards the lawn: three tall bays, balcony on the upper floor
for i in range(4): y=.0+i*(BWD-.0)/3; b.box(-.9,.25,max(0,y-.2),min(BWD,y+.2),F0,RF-.35,WHT)
b.box(-.95,-.0,-.2,BWD+.2,F1-.42,F1+.12,WHT)
for i in range(3): y0=.2+i*BWD/3+.0;y1=(i+1)*BWD/3-.2; glazey(b,y0,y1,.12,F0,F1-.42,3); glazey(b,y0,y1,.12,F1+.0,RF-.4,2); b.poly([(-.88,y0,F1+.14),(-.88,y1,F1+.14),(-.88,y1,F1+1.1),(-.88,y0,F1+1.1)],'Rail Glass'); b.box(-.91,-.85,y0,y1,F1+1.1,F1+1.14,'Metal Cap')
b.box(-.9,.25,BWD,BWD+3.4,F0,F1-.2,WHT); b.box(-.9,.25,BWD+3.2,BWD+3.4,F0,F1-.2,WHT)
# stream side: strip windows, courtyard side: big glass
def sidewall(b,y,s,wins,z0,z1,sill,head,X1):
    x=0.
    for a,c,n in wins+[(X1,X1,0)]:
        b.box(x,a,min(y,y+s*th),max(y,y+s*th),z0,z1,WHT)
        if n: b.box(a,c,min(y,y+s*th),max(y,y+s*th),z0,z0+sill,WHT); b.box(a,c,min(y,y+s*th),max(y,y+s*th),z0+head,z1,WHT); glaze(b,a,c,y+s*th/2,z0+sill,z0+head,n)
        x=c
sidewall(b,BWD,-1,[(1.2,6.6,5),(7.8,13.2,5),(15.,21.4,6)],F0,F1-.35,.1,2.6,SQ); sidewall(b,BWD,-1,[(.8,7.2,6),(8.,14.6,6),(16.6,21.6,4)],F1,RF-.35,.35,2.75,SQ); b.box(SQ,BL,BWD-th,BWD,F0,RF-.35,WHT)
sidewall(b,0,1,[(2.,8.,5),(9.6,13.4,4),(16.6,20.4,3)],F0,F1-.35,.1,2.6,SQ); sidewall(b,0,1,[(3.,8.6,5),(10.,14.,3),(17,20.6,3)],F1,RF-.35,.9,2.7,SQ); b.box(SQ,BL,0,th,F0,RF-.35,WHT); b.box(BL-th,BL,0,BWD,F0,RF-.35,WHT)
b.box(SQ-.2,SQ,th,BWD-th,F0,RF-.35,CW_); PX=14.4; b.box(PX,PX+.15,th,BWD-th,F0,F1-.35,CW_); b.box(PX+.4,PX+.55,th,BWD-th,F1,RF-.35,CW_)                                    # partitions
put(b.mesh('Back Building'),h1,'Back Building (gym above, party hall below, squash)')
# ------------------------------------------------------------------ party hall + yoga (ground), gym + table tennis (upper), squash
b=FR(BO,BU)
b.box(.25,PX,th,BWD-th,F0,F0+.012,'Club Tile Grey',skip='b')
for x in(4.8,9.6): b.box(x-.22,x+.22,BWD/2-.22,BWD/2+.22,F0,F1-.37,CW_)
for i in range(5):
    for j in range(3): x,y=1.8+i*2.7,1.7+j*2.7; b.box(x-.3,x+.3,y-.3,y+.3,F1-.40,F1-.372,'Club Light Panel')
b.box(PX-3.4,PX-.05,1.6,7.2,F0,F0+.35,'Club Wood Floor')                                         # small stage
def stackchair(b,x,y,a,m):
    M0=b.M.copy(); b.M=M0@Matrix.Translation((x,y,F0))@Matrix.Rotation(a,4,'Z')
    for i in(-.19,.19):
        for j in(-.19,.19): b.box(i-.014,i+.014,j-.014,j+.014,0,.44,'Gym Silver')
    b.box(-.22,.22,-.22,.22,.44,.50,m); b.box(-.21,.21,.18,.23,.52,.92,m); b.M=M0
for i in range(4):
    for j in range(7): stackchair(b,3.4+i*1.15,1.5+j*.92,math.radians(90),'Seat Black')
b.box(PX-.4,PX-.12,3.,5.8,F0+.6,F0+2.,'Black Trim'); b.poly([(PX-.41,3.1,F0+.7),(PX-.41,5.7,F0+.7),(PX-.41,5.7,F0+1.9),(PX-.41,3.1,F0+1.9)][::-1],'Bus Stripe'); put(b.mesh('Party Hall'),h6,'Party Hall (stage, chairs, screen)')
b=FR(BO,BU); b.box(PX+.15,SQ-.2,th,BWD-th,F0,F0+.014,'Club Wood Floor',skip='b')
for i,(m,x,y) in enumerate((('Mat Red',16.2,2.),('Mat Tan',16.2,3.6),('Mat Pink',16.2,5.2),('Mat Red',16.2,6.8),('Mat Pink',19.2,2.8),('Mat Tan',19.2,4.4),('Mat Red',19.2,6.))): b.box(x-.9,x+.9,y-.31,y+.31,F0+.014,F0+.022,m)
b.box(SQ-.23,SQ-.205,1.,7.8,F0+.2,F0+2.4,'Mirror')
for x in(16.4,19.6):
    for y in(2.4,6.2): b.cyl(x,y,F1-.39,F1-.372,.14,'Club Spot',16)
put(b.mesh('Yoga Room'),h5)
b=FR(BO,BU); G0,G1=.25,PX+.4; b.box(G0,G1,th,BWD-th,F1,F1+.012,'Gym Floor',skip='b'); zc=RF-.37
for cx,cy,rx,ry in((3.,4.4,1.5,.85),(7.2,3.1,1.7,.9),(7.2,6.4,1.3,.75),(11.6,4.6,1.7,1.0)):       # golden oval ceilings
    n=36; O_=[(cx+math.cos(a*2*math.pi/n)*rx,cy+math.sin(a*2*math.pi/n)*ry) for a in range(n)]; I_=[(cx+(x-cx)*.9,cy+(y-cy)*.9) for x,y in O_]; b.poly([(x,y,zc-.004) for x,y in O_[::-1]],'Gold Paint')
    for i in range(n): j=(i+1)%n; b.poly([(*O_[i],zc-.012),(*I_[i],zc-.012),(*I_[j],zc-.012),(*O_[j],zc-.012)],'Gold Cove'); b.poly([(*O_[i],zc-.09),(*O_[j],zc-.09),(*O_[j],zc),(*O_[i],zc)],'Ceiling White')
for i in range(6):
    for j in range(3): b.cyl(1.6+i*2.4,1.5+j*2.9,zc-.02,zc-.002,.09,'Club Spot',14)
for i in range(4):
    for j in(1.0,7.6): b.box(1.4+i*3.4,2.6+i*3.4,j-.12,j+.12,zc-.03,zc-.002,'Club Light Panel')
b.box(4.6,13.8,th,th+.03,F1+.25,F1+.9,'Mirror') if 0 else b.box(G1-.04,G1-.012,.8,8.,F1+.15,F1+2.3,'Mirror')
def treadmill(b,x,y,a):
    M0=b.M.copy(); b.M=M0@Matrix.Translation((x,y,F1))@Matrix.Rotation(a,4,'Z'); b.box(-.95,.75,-.40,.40,.05,.20,'Gym Black'); b.box(-.90,.62,-.27,.27,.20,.212,'Seat Black'); b.box(.52,.98,-.42,.42,.05,.32,'Gym Silver')
    for s in(1,-1): beam(b,(.72,s*.38,.2),(.98,s*.38,1.30),.07,.06,'Gym Silver'); beam(b,(.95,s*.38,1.12),(.38,s*.38,1.02),.05,.05,'Gym Black')
    beam(b,(.98,-.40,1.30),(.98,.40,1.30),.10,.10,'Gym Black'); M1=b.M.copy(); b.M=b.M@Matrix.Translation((1.0,0,1.45))@Matrix.Rotation(math.radians(-28),4,'Y'); b.box(-.03,.03,-.34,.34,-.20,.26,'Gym Black'); b.poly([(-.032,-.24,-.08),(-.032,.24,-.08),(-.032,.24,.18),(-.032,-.24,.18)][::-1],'Bus Stripe'); b.M=M0
def cross(b,x,y,a):
    M0=b.M.copy(); b.M=M0@Matrix.Translation((x,y,F1))@Matrix.Rotation(a,4,'Z'); b.box(-.85,.85,-.28,.28,.03,.10,'Gym Black'); b.cyl(.55,0,.10,.8,.24,'Gym Black',16); beam(b,(.45,0,.5),(.40,0,1.55),.09,.09,'Gym Silver'); b.box(.34,.44,-.17,.17,1.45,1.72,'Gym Black')
    for s in(1,-1): beam(b,(.30,s*.24,.55),(.02,s*.30,1.62),.04,.04,'Gym Silver'); beam(b,(.55,s*.2,.45),(-.6,s*.2,.30),.05,.06,'Gym Silver'); b.box(-.45,-.08,s*.2-.09,s*.2+.09,.34,.38,'Gym Black')
    b.M=M0
def station(b,x,y,a):
    M0=b.M.copy(); b.M=M0@Matrix.Translation((x,y,F1))@Matrix.Rotation(a,4,'Z'); b.box(-.25,.25,-.42,-.12,0,2.05,'Gym Black'); b.box(-.17,.17,-.43,-.425,.3,1.6,'Gym Silver')
    for i in range(12): b.box(-.16,.16,-.12,-.115,.25+i*.09,.32+i*.09,'Gym Silver')
    b.box(-.09,.09,-.12,1.1,.08,.16,'Gym Silver'); b.box(-.22,.22,.55,1.0,.46,.56,'Seat Black'); b.box(-.05,.05,.7,.8,.1,.46,'Gym Silver'); b.box(-.2,.2,.98,1.08,.6,1.25,'Seat Black') if 0 else b.box(-.17,.17,.36,.46,.62,1.2,'Seat Black')
    beam(b,(0,-.2,2.05),(0,.75,2.12),.07,.07,'Gym Silver'); beam(b,(-.55,.75,2.),(.55,.75,2.),.035,.035,'Gym Black'); beam(b,(0,.75,2.12),(0,.75,2.),.012,.012,'Gym Black'); b.M=M0
def benchpress(b,x,y,a):
    M0=b.M.copy(); b.M=M0@Matrix.Translation((x,y,F1))@Matrix.Rotation(a,4,'Z'); b.box(-.15,.15,-.6,.65,.40,.48,'Seat Black'); b.box(-.05,.05,-.5,.55,.06,.40,'Gym Silver'); b.box(-.35,.35,-.55,-.47,0,.06,'Gym Silver')
    for s in(1,-1): b.box(s*.55-.035,s*.55+.035,.5,.57,0,1.15,'Gym Silver'); b.M=b.M; 
    beam(b,(-1.0,.54,1.12),(1.0,.54,1.12),.03,.03,'Gym Silver')
    for s in(1,-1):
        for k,r in((.74,.22),(.80,.22),(.86,.16)): n=18; P_=[(s*k,.54+math.cos(t*2*math.pi/n)*r,1.12+math.sin(t*2*math.pi/n)*r) for t in range(n)]; b.poly(P_,'Gym Black'); b.poly([(p[0]+s*.045,p[1],p[2]) for p in P_[::-1]],'Gym Black'); [b.poly([P_[i],P_[(i+1)%n],(P_[(i+1)%n][0]+s*.045,*P_[(i+1)%n][1:]),(P_[i][0]+s*.045,*P_[i][1:])],'Gym Black') for i in range(n)]
    b.M=M0
for i in range(5): treadmill(b,1.5+i*1.12,7.15,math.radians(90))
for i in range(4): cross(b,8.8+i*1.05,7.1,math.radians(90))
station(b,3.,3.7,0); station(b,5.2,3.7,math.radians(180)); station(b,7.6,3.6,math.radians(90)); station(b,10.,3.2,0); benchpress(b,12.6,5.2,0); benchpress(b,12.6,2.6,0)
b.box(1.,3.4,.35,.75,F1+.0,F1+.9,'Gym Black')
for r_ in range(3):
    for i in range(9): x=1.15+i*.26; z=F1+.35+r_*.3; b.cyl(x,.42+0*r_,0,0,0,'Gym Black',3,False) if 0 else None; b.box(x-.05,x+.05,.34,.80,z-.015,z+.015,'Gym Silver'); b.box(x-.07,x+.07,.30,.42,z-.07,z+.07,'Seat Black'); b.box(x-.07,x+.07,.70,.82,z-.07,z+.07,'Seat Black')
for x,y in((4.2,1.3),(5.2,1.1)): b.cyl(x,y,F1,F1+.0,0.,'Gym Black',3,False) if 0 else None
put(b.mesh('Gym'),h3,'Gym (treadmills, cross trainers, weights)')
b=FR(BO,BU); b.box(PX+.55,SQ-.2,th,BWD-th,F1,F1+.014,'Club Tile Grey',skip='b')
def ttable(b,x,y,a,z0):
    M0=b.M.copy(); b.M=M0@Matrix.Translation((x,y,z0))@Matrix.Rotation(a,4,'Z'); b.box(-1.37,1.37,-.7625,.7625,.735,.76,'TT Blue'); b.box(-1.37,1.37,-.7625,.7625,.70,.735,'TT Red')
    for a_ in((-1.37,1.37,-.7625,-.7425),(-1.37,1.37,.7425,.7625),(-1.37,-1.35,-.7625,.7625),(1.35,1.37,-.7625,.7625),(-1.37,1.37,-.0015,.0015)): b.box(*a_,.76,.7612,'Goal White',skip='b')
    b.box(-.004,.004,-.9,.9,.77,.915,'Fence Mesh'); b.box(-.006,.006,-.9,.9,.90,.918,'Goal White')
    for s in(1,-1): b.box(-.02,.02,s*.9-.02,s*.9+.02,.7,.92,'Gym Black')
    for sx1 in(-.95,-.35,.35,.95):
        for s in(1,-1): b.box(sx1-.025,sx1+.025,s*.55-.025,s*.55+.025,.08,.7,'Gym Black' if abs(sx1)>.5 else 'TT Red')
        b.box(sx1-.03,sx1+.03,-.6,.6,.10,.15,'TT Red' if abs(sx1)<.5 else 'Gym Black')
    [(b.cyl(bx,by,.7612,.774,.076,'TT Red',20),b.box(bx+s_*.07,bx+s_*.17,by-.014,by+.014,.7612,.782,'Ply Board') if s_>0 else b.box(bx-.17,bx-.07,by-.014,by+.014,.7612,.782,'Ply Board')) for bx,by,s_ in((-.8,.25,-1),(.95,-.3,1))]; b.cyl(.5,-.3,.7612,.80,.02,'Goal White',10); b.M=M0
ttable(b,17.0,2.5,math.radians(90),F1); ttable(b,17.0,6.2,math.radians(90),F1) if 0 else None; ttable(b,19.9,4.4,math.radians(90),F1); ttable(b,17.2,6.0,math.radians(90),F1) if 0 else None
for x in(16.6,19.8):
    for y in(2.4,6.2): b.box(x-.6,x+.6,y-.1,y+.1,RF-.40,RF-.372,'Club Light Panel')
b.box(SQ-.23,SQ-.205,3.,3.28,F1+1.1,F1+1.6,'Pipe Red'); put(b.mesh('Table Tennis Room'),h4)
b=FR(BO,BU); s0,s1=SQ,SQ+9.75; y0=(BWD-6.4)/2; y1=y0+6.4; zf=F0+.014                               # squash court 9.75 x 6.40
b.box(s0,BL-th,th,BWD-th,F0,zf,'Squash Floor',skip='b'); b.box(s0,BL-th,th,y0,zf,RF-.36,CW_); b.box(s0,BL-th,y1,BWD-th,zf,RF-.36,CW_); b.box(BL-th-.12,BL-th,y0,y1,zf,RF-.36,CW_); FX=BL-th-.121
for z in(.48,1.78,4.57): b.box(FX-.004,FX,y0,y1,zf+z-.025,zf+z+.025,'Squash Line')
b.box(FX-5.49-.025,FX-5.49+.025,y0,y1,zf,zf+.003,'Squash Line',skip='b'); b.box(s0,FX-5.49,(y0+y1)/2-.025,(y0+y1)/2+.025,zf,zf+.003,'Squash Line',skip='b')
for s,ya in((1,y0),(-1,y1)): q=sorted((ya,ya+s*1.6)); b.box(FX-5.49-1.6,FX-5.49,q[1 if s>0 else 0]-.025,q[1 if s>0 else 0]+.025,zf,zf+.003,'Squash Line',skip='b'); b.box(FX-5.49-1.625,FX-5.49-1.575,q[0],q[1],zf,zf+.003,'Squash Line',skip='b'); yy=ya+s*.004; b.poly([(FX,yy,zf+4.545),(FX,yy,zf+4.595),(s0+.0,yy,zf+2.155),(s0+.0,yy,zf+2.105)][::(1 if s>0 else -1)],'Squash Line')
for i in range(3):
    for j in range(2): b.box(s0+1.6+i*2.9-.6,s0+1.6+i*2.9+.6,y0+1.7+j*3-.15,y0+1.7+j*3+.15,RF-.40,RF-.37,'Club Light Panel')
put(b.mesh('Squash Court'),h5)
# ================================================================== FRONT BUILDING (lobby, games, snooker) along the drop-off
FBP=(-76.6,30.); b=FR(FBP,(1,0)); XL,YL=19.6,8.2; X2,Y2=31.1,3.8
b.box(0,X2,0,Y2,F0-.4,F0,'Club Tile Grey'); b.box(0,XL,Y2,YL,F0-.4,F0,'Club Tile Grey'); b.box(0,XL,0,YL,F1-.35,F1,'Club Tile Grey'); b.box(XL,X2,0,Y2,F1-.35,F1,'Club Tile Grey'); b.box(.05,XL-.05,.05,YL-.05,F1-.37,F1-.355,'Ceiling White')
b.box(-.3,XL+.3,-.3,YL+.3,RF-.35,RF-.02,WHT); b.box(.1,XL-.1,.1,YL-.1,RF-.37,RF-.355,'Ceiling White'); b.box(.1,XL-.1,.1,YL-.1,RF-.02,RF,'Green Roof',skip='b'); b.box(XL+.3,X2+.2,-.3,Y2+.2,-.33,0.02,WHT); b.box(XL+.3,X2+.2,-.05,Y2+.1,.02,.035,'Deck Timber',skip='b')
for a in((-.3,XL+.3,-.3,-.05),(-.3,XL+.3,YL+.05,YL+.3),(-.3,-.05,-.05,YL+.05),(XL+.05,XL+.3,-.05,YL+.05)): b.box(*a,RF-.35,RF+.42,WHT); b.box(*a,RF+.42,RF+.47,'Coping Stone')
for i in range(20): b.box(1.2+i*.88,1.75+i*.88,4.6,5.05,RF,RF+.04,'Bench Stone')
def wall_holes(b,x0,x1,y0,y1,z0,z1,holes,mat):
    x=x0
    for a,c,s,h_,n in holes: b.box(x,a,y0,y1,z0,z1,mat); s and b.box(a,c,y0,y1,z0,z0+s,mat); b.box(a,c,y0,y1,z0+h_,z1,mat); glaze(b,a,c,(y0+y1)/2,z0+s,z0+h_,n); x=c
    b.box(x,x1,y0,y1,z0,z1,mat)
wall_holes(b,0,X2,0,.25,F0,F1-.35,[(1.2,4.4,.9,2.5,3),(9.4,13.6,0,2.7,4),(15.4,16.6,1.2,2.4,1),(18,19.2,1.2,2.4,1),(22,23.,1.2,2.4,1),(25,26,1.2,2.4,1),(28,29,1.2,2.4,1)],WHT); wall_holes(b,0,X2,0,.25,F1-.35,RF-.35 if 0 else -.33,[(1.6,2.8,1.3,2.5,1),(4.6,5.8,1.3,2.5,1),(7.6,8.8,1.3,2.5,1),(11,12.2,1.3,2.5,1),(14.4,15.6,1.3,2.5,1),(17.4,18.6,1.3,2.5,1),(22,23,1.3,2.5,1),(25,26,1.3,2.5,1),(28,29,1.3,2.5,1)],WHT); b.box(0,XL,0,.25,-.33,RF-.35,WHT)
wall_holes(b,0,XL,YL-.25,YL,F0,F1-.35,[(1,6.,.1,2.6,5),(7.4,9.4,.0,2.4,2),(11.4,17.6,.5,2.6,6)],WHT); wall_holes(b,0,XL,YL-.25,YL,F1,RF-.35,[(1.,8.6,.7,2.6,7),(10.8,18.4,.7,2.6,7)],WHT); b.box(0,.25,.25,YL-.25,F0,RF-.35,WHT); b.box(XL-.25,XL,Y2,YL-.25,F0,RF-.35,WHT); b.box(XL-.25,XL,.25,Y2,F0,RF-.35,CW_); b.box(X2-.25,X2,.25,Y2,F0,-.33,WHT); b.box(XL,X2,Y2-.25,Y2,F0,-.33,WHT)
b.box(8.8,14.2,-1.9,-.0,F0+2.75,F0+2.95,WHT); b.box(8.9,9.1,-1.8,-1.6,F0,F0+2.75,'Pergola Steel'); b.box(13.9,14.1,-1.8,-1.6,F0,F0+2.75,'Pergola Steel'); b.box(9.4,13.6,-1.9,0,F0-.1,F0+.02,'Slate Strip')
PF=9.0; b.box(PF,PF+.15,.25,2.4,F0,F1-.35,CW_); b.box(PF,PF+.15,4.6,YL-.25,F0,F1-.35,CW_); b.box(PF,PF+.15,2.4,4.6,F0+2.4,F1-.35,CW_); PU=9.6; b.box(PU,PU+.15,.25,YL-.25,F1,RF-.35,CW_)
put(b.mesh('Front Building'),h1,'Front Building (lobby, games, snooker)')
def sofa3(b,x,y,a,z0,L_,m,tuft=True,legs='Gym Silver',arm=True,hb=.95):
    M0=b.M.copy(); b.M=M0@Matrix.Translation((x,y,z0))@Matrix.Rotation(a,4,'Z'); n=max(1,round(L_/.68)); b.box(-L_/2,L_/2,-.42,.36,.16,.30,m)
    for i in range(n): x0=-L_/2+(L_)*i/n; b.box(x0+.01,x0+L_/n-.01,-.44,.18,.30,.46,m); b.poly([(x0+.01,.14,.44),(x0+L_/n-.01,.14,.44),(x0+L_/n-.01,.32,hb),(x0+.01,.32,hb)],m); b.poly([(x0+.01,.42,.2),(x0+.01,.42,hb),(x0+L_/n-.01,.42,hb),(x0+L_/n-.01,.42,.2)],m); b.box(x0+.01,x0+L_/n-.01,.32,.42,.3,hb,m)
    if tuft:
        for i in range(n*2):
            for j in range(2): u=-L_/2+(i+.5)*L_/n/2; t=.35+.35*j; b.cyl(u,.14+.18*t-.012,.44+(hb-.44)*t-.012,.44+(hb-.44)*t+.012,.014,m,6)
    if arm: b.box(-L_/2-.16,-L_/2,-.42,.42,.12,.66,m); b.box(L_/2,L_/2+.16,-.42,.42,.12,.66,m)
    for s in(-L_/2+.08,L_/2-.08):
        for t in(-.34,.32): b.box(s-.02,s+.02,t-.02,t+.02,0,.16,legs)
    b.M=M0
def frame_(b,x,y,a,z,w,h_,m='Art Paper'):
    M0=b.M.copy(); b.M=M0@Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z'); b.box(-w/2,w/2,-.02,.0,-h_/2,h_/2,'Art Black'); b.box(-w/2+.05,w/2-.05,-.026,-.02,-h_/2+.05,h_/2-.05,m); r=random.Random(int(x*77+y*31))
    for i in range(16): u,v=r.uniform(-w/2+.14,w/2-.14),r.uniform(-h_/2+.14,h_/2-.14); s=r.uniform(.03,.11); b.box(u-s,u+s*.6,-.028,-.026,v-s*.5,v+s*.8,'Art Black')
    b.M=M0
def potplant(b,x,y,z,k=1.): b.cyl(x,y,z,z+.38*k,.15*k,'Pot White',16,r2=.19*k); b.cyl(x,y,z+.34*k,z+.36*k,.17*k,'Soil',14)
INP=[]                                                                                       # indoor plants (plan frame)
def inplant(b,x,y,z,k=1.): potplant(b,x,y,z,k); v=b.M@Vector((x,y,z+.33*k)); INP.append((v.x,v.y,v.z,k))
b=FR(FBP,(1,0)); b.box(.25,PF,.25,YL-.25,F0,F0+.014,'Club Wood Floor',skip='b'); b.box(.25,.32,.25,YL-.25,F0,F1-.37,'Stone Wall Beige')
sofa3(b,.95,2.3,math.radians(90),F0+.014,2.5,'Leather Green',arm=False,hb=.98); sofa3(b,2.0,.95,math.radians(180),F0+.014,1.4,'Leather Yellow',arm=False,hb=.9); sofa3(b,.98,6.,math.radians(90),F0+.014,2.0,'Velvet Blue',legs='Mahogany',hb=.8); sofa3(b,3.4,6.9,math.radians(0),F0+.014,.8,'Fabric Beige',legs='Mahogany',hb=.82)
b.box(1.7,2.5,2.0,2.8,F0+.38,F0+.42,'Mahogany'); b.box(1.8,2.4,2.1,2.7,F0,F0+.38,'Dark Metal'); b.box(6.6,8.4,1.0,1.55,F0,F0+1.05,'Granite'); b.box(6.5,8.5,.9,1.65,F0+1.05,F0+1.10,'Bench Stone')
b.box(7.6,8.95,.26,.40,F0+.8,F0+1.9,'Mahogany') if 0 else None
for i in range(8):
    for j in range(5): b.box(4.6+i*.22,4.8+i*.22,.26,.36,F0+.9+j*.2,F0+1.08+j*.2,'Art Black'); b.box(4.62+i*.22,4.78+i*.22,.36,.362,F0+.92+j*.2,F0+1.06+j*.2,'Gym Silver')
frame_(b,3.2,7.92,0,F0+1.75,.9,1.15); frame_(b,.36,6.0,math.radians(90),F0+1.8,.8,.9); frame_(b,6.2,7.92,0,F0+1.75,.7,.8)
inplant(b,.75,4.4,F0); inplant(b,8.4,7.4,F0,1.1); inplant(b,3.1,.75,F0)
for x in(1.8,4.6,7.4):
    for y in(1.8,4.2,6.4): b.cyl(x,y,F1-.39,F1-.372,.09,'Club Spot',14)
b.box(2.6,6.8,3.1,3.3,F1-.40,F1-.372,'Club Light Panel'); b.box(2.6,6.8,5.2,5.4,F1-.40,F1-.372,'Club Light Panel')
put(b.mesh('Lobby'),h6,'Clubhouse Lobby (sofas, reception, letter boxes)')
b=FR(FBP,(1,0)); b.box(PF+.15,XL-.25,.25,YL-.25,F0,F0+.014,'Club Tile Grey',skip='b')
def poker(b,x,y,z0):
    n=36; O_=[(x+math.cos(t*2*math.pi/n)*.68,y+math.sin(t*2*math.pi/n)*.68) for t in range(n)]; I_=[(x+math.cos(t*2*math.pi/n)*.54,y+math.sin(t*2*math.pi/n)*.54) for t in range(n)]; J_=[(x+math.cos(t*2*math.pi/n)*.48,y+math.sin(t*2*math.pi/n)*.48) for t in range(n)]
    b.prism(O_,z0+.70,z0+.77,'Seat Black'); b.poly([(*p,z0+.772) for p in I_],'TT Red'); b.poly([(*p,z0+.774) for p in J_],'Art Black'); b.cyl(x,y,z0+.03,z0+.70,.15,'Gym Black',20); b.cyl(x,y,z0,z0+.03,.34,'Gym Black',24)
    for k in(.3,.36,.42): b.cyl(x,y,z0+k,z0+k+.02,.152,'Gym Silver',20)
poker(b,11.4,1.9,F0); poker(b,13.6,1.9,F0); poker(b,11.4,6.6,F0)
def carrom(b,x,y,z0,mm):
    b.box(x-.43,x+.43,y-.43,y+.43,z0+.70,z0+.72,'Ply Board'); 
    for a in((-.47,.47,-.47,-.41),(-.47,.47,.41,.47),(-.47,-.41,-.41,.41),(.41,.47,-.41,.41)): b.box(x+a[0],x+a[1],y+a[2],y+a[3],z0+.69,z0+.755,'Art Black')
    for s in(1,-1):
        for t in(1,-1): b.cyl(x+s*.38,y+t*.38,z0+.72,z0+.722,.03,'Art Black',12)
    b.cyl(x,y,z0+.72,z0+.7215,.09,'TT Red',20); beam(b,(x-.35,y-.3,z0),(x+.35,y+.3,z0+.69),.03,.03,'Gym Silver'); beam(b,(x+.35,y-.3,z0),(x-.35,y+.3,z0+.69),.03,.03,'Gym Silver')
    for i in range(4): a=i*math.pi/2; M0=b.M.copy(); b.M=M0@Matrix.Translation((x+math.sin(a)*.82,y-math.cos(a)*.82,z0))@Matrix.Rotation(a+math.pi,4,'Z'); [b.box(p-.015,p+.015,q-.015,q+.015,0,.44,'Gym Silver') for p in(-.18,.18) for q in(-.18,.18)]; b.box(-.22,.22,-.22,.22,.44,.47,mm); b.box(-.21,.21,.18,.215,.47,.84,mm); b.M=M0
carrom(b,14.,6.3,F0,'Chair Green'); carrom(b,17.4,6.3,F0,'Chair Orange')
def foos(b,x,y,z0):
    b.box(x-.71,x+.71,y-.38,y+.38,z0+.62,z0+.90,'Velvet Blue'); b.box(x-.64,x+.64,y-.33,y+.33,z0+.885,z0+.901,'Baize Green',skip='b'); 
    for a in((-.75,.75,-.42,-.36),(-.75,.75,.36,.42),(-.75,-.68,-.36,.36),(.68,.75,-.36,.36)): b.box(x+a[0],x+a[1],y+a[2],y+a[3],z0+.86,z0+.96,'Gym Black')
    for i in range(8): X=x-.56+i*.16; s=1 if i%2 else -1; beam(b,(X,y-.62,z0+.945),(X,y+.62,z0+.945),.016,.016,'Gym Silver'); b.box(X-.02,X+.02,y+s*.62-.06,y+s*.62+.06,z0+.925,z0+.965,'Gym Black'); [b.box(X-.012,X+.012,y+q-.014,y+q+.014,z0+.90,z0+.965,'TT Red' if i%2 else 'Goal White') for q in(-.2,0,.2)]
    for s in(1,-1):
        for t in(1,-1): b.box(x+s*.6-.06,x+s*.6+.06,y+t*.3-.06,y+t*.3+.06,z0,z0+.62,'Gym Black')
foos(b,16.9,2.1,F0)
for x in(11.4,14.4,17.4):
    for y in(2.1,6.2): b.box(x-.3,x+.3,y-.3,y+.3,F1-.40,F1-.372,'Club Light Panel')
inplant(b,18.9,3.9,F0,1.1); put(b.mesh('Games Room'),h4,'Games Room (card tables, carrom, foosball)')
b=FR(FBP,(1,0)); z0=F1+.014; b.box(.25,XL-.25,.25,YL-.25,F1,z0,'Club Tile Grey',skip='b')
def snooker(b,x,y,a):
    M0=b.M.copy(); b.M=M0@Matrix.Translation((x,y,z0))@Matrix.Rotation(a,4,'Z'); L_,W_=1.5,.82; b.box(-L_,L_,-W_,W_,.62,.80,'Mahogany'); b.box(-L_+.12,L_-.12,-W_+.12,W_-.12,.80,.812,'Baize Green',skip='b')
    for q in((-L_,L_,-W_,-W_+.12),(-L_,L_,W_-.12,W_),(-L_,-L_+.12,-W_+.12,W_-.12),(L_-.12,L_,-W_+.12,W_-.12)): b.box(*q,.80,.845,'Mahogany')
    for q in((-L_+.12,L_-.12,-W_+.12,-W_+.165),(-L_+.12,L_-.12,W_-.165,W_-.12),(-L_+.12,-L_+.165,-W_+.12,W_-.12),(L_-.165,L_-.12,-W_+.12,W_-.12)): b.box(*q,.812,.842,'Baize Green')
    for sx1 in(-1.,0,1.):
        for s in(1,-1):
            X,Y=sx1*(L_-.10),s*(W_-.10); b.cyl(X,Y,.812,.848,.055,'Art Black',14)
    for sx1 in(-1.2,0,1.2):
        for s in(1,-1): X,Y=sx1,s*.62; [b.cyl(X,Y,c0,c1,r0,'Mahogany',14,False,r2=r1) for c0,c1,r0,r1 in((0,.08,.075,.06),(.08,.18,.05,.10),(.18,.36,.10,.085),(.36,.42,.06,.06),(.42,.62,.075,.095))]
    r=random.Random(4); k=0
    for i in range(5):
        for j in range(i+1): b.cyl(.62+i*.046,(j-i/2)*.053,.812,.862,.026,('TT Red','Leather Yellow','Velvet Blue','Goal White','TT Red')[k%5],10,r2=.018); k+=1
    b.cyl(-.8,.1,.812,.862,.026,'Goal White',10,r2=.018); beam(b,(-1.3,.3,.87),(-.85,.12,.87),.018,.018,'Ply Board')
    beam(b,(-1.,0,1.95),(1.,0,1.95),.035,.035,'Gold Paint')
    for s in(-.8,.8): beam(b,(s,0,1.95),(s,0,3.1),.012,.012,'Gold Paint')
    for X in(-.75,0,.75): n=16; b.cyl(X,0,1.66,1.90,.23,'Baize Green',n,False,r2=.05); b.poly([(X+math.cos(-t*2*math.pi/n)*.20,math.sin(-t*2*math.pi/n)*.20,1.675) for t in range(n)],'Table Lamp Light')
    b.M=M0
snooker(b,3.,4.2,math.radians(90)); snooker(b,6.8,4.2,math.radians(90)); 
for i in range(7): beam(b,(.33,1.+i*.08,z0+.5),(.33,1.+i*.08,z0+1.9),.02,.02,'Ply Board')
b.box(.26,.36,.9,1.7,z0+.42,z0+.5,'Mahogany'); b.box(.26,.36,.9,1.7,z0+1.4,z0+1.46,'Mahogany')
for y in(1.4,7.): b.box(4.6,5.2,y-.3,y+.3,RF-.40,RF-.372,'Club Light Panel')
put(b.mesh('Snooker Room'),h4,'Snooker Room (two tables)'); b=FR(FBP,(1,0)); ttable(b,12.4,4.1,math.radians(90),z0); ttable(b,16.6,4.1,math.radians(90),z0)
for x in(12.4,16.6):
    for y in(2.2,6.2): b.box(x-.6,x+.6,y-.12,y+.12,RF-.40,RF-.372,'Club Light Panel')
put(b.mesh('Table Tennis Hall'),h4,'Second Table Tennis Room'); exec(open(os.path.join(HERE,'pool.py'),encoding='utf-8').read())
