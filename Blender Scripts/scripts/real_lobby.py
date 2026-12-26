# Lobby, round lift hall, lifts, light wells, corridors and stairs of every tower.
# Sizes: brochure floor plan (page 10). Look: builder's video of the visitors' lobby.
# Tower frame: x = long axis, y = short axis, metres, 0,0 = middle of the lift hall.
import bmesh
say('lobby, lifts, corridors')
NS=dict(math=math,json=json,os=os,random=random,Vector=Vector,Matrix=Matrix,HERE=HERE,bpy=bpy,FH=3.05,NF=29,HX=20.6,HY=17.4,CX=12.05,CY=11.55,ROOF=29*3.05,PAR=1.2,OB=.10,OT=2.55)
_t=open(os.path.join(HERE,'build_tower_a.py'),encoding='utf-8').read(); exec(_t[_t.index('# ------------------------------------------------------------ frames'):_t.index('# ------------------------------------------------------------ scene plumbing')],NS); NS['SHELL']=False
FH=3.05; TOPZ=2.90                                    # storey height, underside of the next slab
RL,RDI,RDO=2.38,5.42,5.77                             # lift hall radius; round core wall inside / outside
RAIL,CEW,CNS=.97,1.28,1.40                            # half widths: walkway inside the core, east-west corridor, north-south corridor
WX,WY,WX2,WY2=8.37,6.67,3.60,9.27                     # light well limits (outer walls of the flats)
ENDX,ENDY=11.60,12.0                                  # end wall with two flat doors; stair door
QD=[(1,1),(-1,1),(-1,-1),(1,-1)]; DEEP={(1,1):4.52,(-1,1):4.52,(-1,-1):5.02}      # three lifts (third is the big one), fourth quarter = pipe and cable ducts
rad=math.radians; ang=lambda lat,r:math.asin(lat/r)
# ------------------------------------------------------------------ surfaces
def stone(name,t,tint,size,rough,amount=.8,joint=.8,jc=.75,vein=None,veinamt=.35):
    """polished stone slabs with thin joints"""
    g=mat(name); d=g.v('MULTIPLY',g.two(t,'Diffuse',size),tuple(1/np.maximum(tmean(t),.01))); c=g.v('MULTIPLY',tuple(tint[:3]),g.mix(amount,(1,1,1,1),d)); g._q=g.sc(1.,math.radians(40))
    if vein: w=g.noise(1.5,9,.60,.9); v_=g.mul(g.rng(g.m('ABSOLUTE',g.m('SUBTRACT',w,.5)),.0,.030,1.,0.,True),g.rng(g.noise(.9,4),.46,.66,0.,veinamt)); c=g.mix(v_,c,(*vein[:3],1)); c=g.v('SCALE',c,s=g.rng(g.noise(.9,7,.65,.6),.3,.7,.90,1.08))
    br=g.n('ShaderNodeTexBrick',{'Vector':g._q,'Color1':(1,1,1,1),'Color2':(.93,.93,.93,1),'Mortar':(jc,jc,jc,1),'Scale':1.,'Mortar Size':.0016,'Brick Width':joint,'Row Height':joint},offset=0.); c=g.v('MULTIPLY',c,br.outputs[0]); ro=g.rng(g.noise(3.2,5),.3,.7,rough*.7,rough*1.5); return g.surf(g.bsdf(Base_Color=c,Roughness=ro,Specular_IOR_Level=.5),avg=tuple(tint[:3]))
stone('Marble Cream','marble_01',srgb(224,205,168),2.2,.09,.55,.8,.86,srgb(176,146,102)); stone('Marble Dark Brown','marble_01',srgb(58,44,35),1.8,.10,.7,.8,.7,srgb(150,120,92)); stone('Tile Grey','granite_tile',srgb(124,121,114),1.5,.36,.6,.6,.55); stone('Stair Granite','granite_tile',srgb(52,49,48),1.,.16,.6,2.,.9); stone('Shop Floor','marble_01',srgb(226,228,224),2.6,.10,.2,.6,.90)
plain('Inlay Black',srgb(20,20,22),.12); plain('Inlay Cream',srgb(214,197,162),.14); plain('Hall Black',srgb(24,24,25),.45,.2); plain('Window Back',srgb(96,98,94),.7); plain('Door Groove',srgb(22,14,10),.6); plain('Rail White',srgb(236,235,230),.35); plain('Fire Red',srgb(176,28,22),.32); plain('Exit Green',srgb(20,128,66),.4)
def wallpaint(name,col,rough=.75,bump=.10,dist=.0022,rough2=False):
    g=mat(name); c=g.v('SCALE',tuple(col[:3]),s=g.rng(g.noise(.8,3),.3,.7,.965,1.03)); h=g.add(g.noise(170.,3,.6),g.mul(g.noise(14.,3,.5),1.6)); nr=g.bump(h,bump,dist)
    if rough2: nr=g.bump(g.n('ShaderNodeTexNoise',{'Vector':g.v('MULTIPLY',g.pos(),(4.2,4.2,1.5)),'Scale':2.2,'Detail':6,'Roughness':.55,'Distortion':.7}).outputs[0],.38,.02,nr)       # hand-made plaster strokes
    return g.surf(g.bsdf(Base_Color=c,Roughness=rough,Specular_IOR_Level=.35,Normal=nr),avg=tuple(col[:3]))
wallpaint('Lobby White',srgb(237,232,220)); wallpaint('Lobby Textured',srgb(236,230,216),.8,rough2=True); wallpaint('Lobby Ceiling',srgb(242,240,234),.85); wallpaint('Lobby Orange',srgb(214,88,22),.6); wallpaint('Tunnel Brown',srgb(92,34,20),.6); wallpaint('Hall Dark Grey',srgb(66,68,65),.6); wallpaint('Niche Brown',srgb(104,88,70),.6); wallpaint('Niche Light',srgb(168,152,128),.6); wallpaint('Well White',srgb(228,224,214),.85); wallpaint('Shop White',srgb(238,240,238),.7)
g=mat('Lift Steel'); br_=g.n('ShaderNodeTexNoise',{'Vector':g.v('MULTIPLY',g.pos(),(420.,420.,3.)),'Scale':1.,'Detail':2}).outputs[0]; g.surf(g.bsdf(Base_Color=g.v('SCALE',(.60,.595,.58),s=g.rng(br_,.3,.7,.975,1.02)),Metallic=1.,Roughness=g.rng(br_,.3,.7,.27,.32)),avg=(.5,.49,.46))
g=mat('Slat Wood'); d_=g.v('MULTIPLY',g.tex('dark_wood','Diffuse',g.v('MULTIPLY',g.pos(),(1.2,1.2,.45))),tuple(1/tmean('dark_wood'))); g.surf(g.bsdf(Base_Color=g.v('MULTIPLY',srgb(48,39,33)[:3],d_),Roughness=.42),avg=srgb(48,39,33)[:3])
g=mat('Door Walnut'); g._p=g.n('ShaderNodeTexCoord').outputs['Object']; d_=g.v('MULTIPLY',g.tex('walnut_veneer_02','Diffuse',g.v('MULTIPLY',g.pos(),(.9,.9,.5))),tuple(1/tmean('walnut_veneer_02'))); g.surf(g.bsdf(Base_Color=g.v('MULTIPLY',srgb(76,48,33)[:3],g.mix(.85,(1,1,1,1),d_)),Roughness=.36,Coat_Weight=.15,Coat_Roughness=.2),avg=srgb(76,48,33)[:3])
g=mat('Mirror Clear'); g.surf(g.bsdf(Base_Color=(.86,.89,.88,1),Metallic=1.,Roughness=.02))
g=mat('Picture Grey'); g._p=g.n('ShaderNodeTexCoord').outputs['Object']; g.surf(g.bsdf(Base_Color=g.ramp(g.noise(3.1,8,.66,.8),[(.32,(.02,.02,.02)),(.5,(.22,.22,.22)),(.62,(.75,.75,.74))]),Roughness=.25))
for n,c in(('Art Yellow',srgb(214,172,18)),('Art Orange',srgb(212,96,20)),('Art Red',srgb(178,34,20))): plain(n,c,.16)
light('Corridor Lamp',(1,.88,.73,1),210,'lobby_lights'); light('Tunnel Lamp',(1,.86,.68,1),26,'lobby_lights'); light('LED Hexagon',(1,.95,.86,1),14,'lobby_lights'); light('Lift Lamp',(1,.93,.82,1),20,'lobby_lights'); light('Lift Digits',(1,.16,.06,1),6,'lobby_lights'); light('Exit Lamp',(.10,1,.42,1),2.2,'lobby_lights',base=srgb(18,120,62)); light('Shop LED',(.95,.98,1,1),13,'lobby_lights')
# ------------------------------------------------------------------ building blocks
def arcwall(b,r0,r1,a0,a1,z0,z1,mi,mo=None,n=None,ends=True,caps='tb'):
    """curved wall between two radii and two angles (radians)"""
    n=n or max(2,round((a1-a0)*r1/.22)); mo=mo or mi; A=[a0+(a1-a0)*i/n for i in range(n+1)]; p=lambda r,a,z:(r*math.cos(a),r*math.sin(a),z)
    for a,c in zip(A,A[1:]):
        b.poly([p(r0,c,z0),p(r0,a,z0),p(r0,a,z1),p(r0,c,z1)],mi); b.poly([p(r1,a,z0),p(r1,c,z0),p(r1,c,z1),p(r1,a,z1)],mo)
        if 't' in caps: b.poly([p(r0,a,z1),p(r1,a,z1),p(r1,c,z1),p(r0,c,z1)],mi)
        if 'b' in caps: b.poly([p(r0,c,z0),p(r1,c,z0),p(r1,a,z0),p(r0,a,z0)],mi)
    if ends: b.poly([p(r0,a0,z0),p(r1,a0,z0),p(r1,a0,z1),p(r0,a0,z1)],mi); b.poly([p(r1,a1,z0),p(r0,a1,z0),p(r0,a1,z1),p(r1,a1,z1)],mi)
def disc(b,r,z,m,up=True,n=56,r0=0.):
    P=[(math.cos(i*2*math.pi/n),math.sin(i*2*math.pi/n)) for i in range(n)]
    if not r0: b.poly([(x*r,y*r,z) for x,y in (P if up else P[::-1])],m); return
    for p,q in zip(P,P[1:]+P[:1]): Q=[(p[0]*r0,p[1]*r0,z),(p[0]*r,p[1]*r,z),(q[0]*r,q[1]*r,z),(q[0]*r0,q[1]*r0,z)]; b.poly(Q if up else Q[::-1],m)
def hexedges(cells,R,drop=()):
    E={}
    for q,r in cells:
        x,y=1.5*R*q,math.sqrt(3)*R*(r+q/2); C=[(x+R*math.cos(i*math.pi/3),y+R*math.sin(i*math.pi/3)) for i in range(6)]
        for i in range(6): p,s=C[i],C[(i+1)%6]; E.setdefault((round((p[0]+s[0])/2,3),round((p[1]+s[1])/2,3)),(p,s))
    return [e for i,e in enumerate(E.values()) if i not in drop]
def hexfloor(b,cx,cy,R,cells,w,z,m,drop=(),rot=0.):
    c_,s_=math.cos(rot),math.sin(rot)
    for p,q in hexedges(cells,R,drop):
        l=math.dist(p,q); ux,uy=(q[0]-p[0])/l,(q[1]-p[1])/l; e=w*.29; a=(p[0]-ux*e,p[1]-uy*e); d=(q[0]+ux*e,q[1]+uy*e); nx,ny=-uy*w/2,ux*w/2; b.poly([(cx+x*c_-y*s_,cy+x*s_+y*c_,z) for x,y in((a[0]-nx,a[1]-ny),(d[0]-nx,d[1]-ny),(d[0]+nx,d[1]+ny),(a[0]+nx,a[1]+ny))],m)
def hexwall(b,cx,cz,R,cells,w,y0,y1,m,drop=()):
    for p,q in hexedges(cells,R,drop): b.bar((cx+p[0],cz+p[1]),(cx+q[0],cz+q[1]),w,y0,y1,m)
def lampdisc(b,x,y,z,r=.075,m='Corridor Lamp'):
    n=14; b.poly([(x+math.cos(-i*2*math.pi/n)*r,y+math.sin(-i*2*math.pi/n)*r,z-.004) for i in range(n)],m); b.cyl(x,y,z-.012,z,r+.018,'Rail White',n,cap=False)
    for i in range(n): a,c=[(math.cos(t),math.sin(t)) for t in(-i*2*math.pi/n,-(i+1)*2*math.pi/n)]; b.poly([(x+a[0]*r,y+a[1]*r,z-.012),(x+a[0]*(r+.018),y+a[1]*(r+.018),z-.012),(x+c[0]*(r+.018),y+c[1]*(r+.018),z-.012),(x+c[0]*r,y+c[1]*r,z-.012)][::-1],'Rail White')
def railing(b,p,q,h=1.06,m='Rail White',step=.115,kerb=.10):
    """white bar railing"""
    l=math.dist(p,q); u=((q[0]-p[0])/l,(q[1]-p[1])/l); n=max(1,round(l/step)); rod(b,(*p,h),(*q,h),.05,.04,m); rod(b,(*p,kerb+.05),(*q,kerb+.05),.03,.03,m)
    if kerb: rod(b,(*p,kerb/2),(*q,kerb/2),.10,kerb,'Well White')
    for i in range(n+1): x,y=p[0]+u[0]*l*i/n,p[1]+u[1]*l*i/n; r=.018 if i%10==0 else .007; b.box(x-r,x+r,y-r,y+r,kerb,h,m,skip='tb')
def flatdoor(b,s0,w,h=2.12,number=True,lamp=1):
    """walnut flat door with engraved hexagon lines; frame: x along wall, y into the wall (0 = wall face)"""
    b.box(s0-.06,s0,-.02,.05,0,h+.06,'Door Groove'); b.box(s0+w,s0+w+.06,-.02,.05,0,h+.06,'Door Groove'); b.box(s0,s0+w,-.02,.05,h,h+.06,'Door Groove'); b.box(s0,s0+w,-.004,.04,.008,h,'Door Walnut')
    X,Z=s0+w*.62,1.18; R=.30; L_=[((0,0),(0,h)),]; J=[((X-.0,Z+R),(X-.26,Z+R/2)),((X-.26,Z+R/2),(X-.26,Z-R/2)),((X-.26,Z-R/2),(X,Z-R)),((X,Z+R),(X+.26,Z+R/2)),((X,Z+R),(X,h-.01)),((X-.26,Z-R/2),(s0+.01,Z-R*1.05)),((X-.26,Z+R/2),(s0+.01,Z+R*1.05)),((X,Z-R),(X,.02)),((X+.26,Z+R/2),(s0+w-.01,Z+R*.86)),((X,Z-R),(s0+w-.01,Z-R*1.45))]
    for p,q in J: b.bar(p,q,.007,-.0055,-.003,'Door Groove')
    e=s0+w-.09 if lamp>0 else s0+.09; b.box(e-.022,e+.022,-.012,-.003,.93,1.17,'Steel'); b.box(e-.012 if lamp<0 else e-.13,e+.13 if lamp<0 else e+.012,-.055,-.035,1.05,1.075,'Steel'); b.box(e-.01,e+.01,-.05,-.01,1.05,1.075,'Steel'); b.cyl(s0+w/2,-.006,1.50,1.51,.012,'Steel',10)
    lx=s0+w+.17 if lamp>0 else s0-.17; b.box(lx-.045,lx+.045,-.09,0,1.76,1.90,'Hall Black'); b.poly([(lx-.03,-.075,1.9005),(lx+.03,-.075,1.9005),(lx+.03,-.02,1.9005),(lx-.03,-.02,1.9005)],'Corridor Lamp'); b.poly([(lx-.03,-.02,1.7595),(lx+.03,-.02,1.7595),(lx+.03,-.075,1.7595),(lx-.03,-.075,1.7595)],'Corridor Lamp'); b.box(lx-.035,lx+.035,-.02,0,1.28,1.40,'Gloss White' if 'Gloss White' in bpy.data.materials else 'Rail White')
def skirt(b,s0,s1,m='Hall Black',h=.09): b.box(s0,s1,-.012,0,.012,h,m,skip='b')
def quarter(b,q): b.frame((0,0),(q[0],0),(0,q[1])); return b
def diag(b,q): k=math.sqrt(.5); b.frame((0,0),(q[0]*k,-q[1]*k),(q[0]*k,q[1]*k)); return b
def polar(b,q,a,r): b.frame((q[0]*math.cos(a)*r,q[1]*math.sin(a)*r),(q[0]*math.sin(a),-q[1]*math.cos(a)),(q[0]*math.cos(a),q[1]*math.sin(a))); return b      # x along the curve, y outwards
def polar_out(b,q,a,r): b.frame((q[0]*math.cos(a)*r,q[1]*math.sin(a)*r),(q[0]*math.sin(a),-q[1]*math.cos(a)),(-q[0]*math.cos(a),-q[1]*math.sin(a))); return b      # the same, but for somebody standing outside the round wall
WELL=[(math.sqrt(RDO**2-1.34**2),1.34),(WX-.01,1.34),(WX-.01,WY-.01),(WX2-.01,WY-.01),(WX2-.01,WY2-.01),(1.52,WY2-.01)]+ar(RDO,math.acos(1.52/RDO),math.asin(1.34/RDO),14)
def inner_hole(r): l=1.03; return ar(RDI,ang(l,RDI),math.acos(l/RDI),14)+ar(r,math.acos(l/r),ang(l,r),8)
def slab(b):
    b.frame((0,0),(1,0),(0,1)); H_=quad4(WELL)+STW
    for q in QD: P=[(q[0]*x,q[1]*y) for x,y in inner_hole(3.86 if q==(1,-1) else 2.62)]; H_.append(P if q[0]*q[1]>0 else P[::-1])
    holed(b,NS['octa'](.2),[h if sum(h[i-1][0]*h[i][1]-h[i][0]*h[i-1][1] for i in range(len(h)))>0 else h[::-1] for h in H_],-.15,0,'Core','Soffit','Well White')
def lift_front(b,q,doors=True):
    """door side and shaft of one lift; frame: x sideways, y away from the hall"""
    d=DEEP[q]; diag(b,q); W='Lobby White'
    for s in(1,-1):
        b.box(s*.47,s*.62,2.33,2.52,0,TOPZ,W); b.box(s*.47,s*1.0,2.50,2.62,0,TOPZ,W); b.box(s*1.0,s*1.14,2.46,d+.14,0,TOPZ,'Well White'); b.box(s*.468,s*.535,2.305,2.34,.012,2.17,'Lift Steel')
    b.box(-1.0,1.0,d,d+.14,0,TOPZ,'Well White'); b.box(-.62,.62,2.35,2.52,2.10,TOPZ,W); b.box(-.535,.535,2.305,2.36,2.10,2.17,'Lift Steel'); b.box(-.47,.47,2.33,2.60,.0,.016,'Lift Steel'); b.box(-.17,.17,2.335,2.352,2.27,2.39,'Hall Black')
    b.poly([(-.05,2.334,2.30),(.05,2.334,2.30),(0,2.334,2.36)],'Lift Digits'); b.box(.075,.095,2.333,2.335,2.30,2.36,'Lift Digits')
    if doors:
        for s in(1,-1): b.box(s*.002,s*.47,2.42,2.45,.016,2.10,'Lift Steel')
    polar(b,q,rad(62.5),RL); b.box(-.05,.05,-.016,.0,.98,1.26,'Lift Steel'); b.box(-.03,.03,-.018,-.016,1.17,1.23,'Hall Black'); b.box(-.012,.012,-.020,-.018,1.185,1.215,'Lift Digits')
    for z in(1.05,1.11): b.cyl(0,-.018,z,z+.028,.014,'Rail White',10)
def core(b,ground=False,zc=2.62,opened=()):
    up=.20 if zc<2.7 else .13
    """round lift hall, shafts and the round wall; same on every storey"""
    W='Lobby White'
    for q in QD:
        quarter(b,q)
        if q!=(1,-1):
            for a0,a1 in((17,33.9),(56.1,73)): arcwall(b,RL,RL+.14,rad(a0),rad(a1),0,TOPZ,W)
        else:
            arcwall(b,RL,RL+.12,rad(17),rad(73),0,TOPZ,W); arcwall(b,3.74,3.86,ang(RAIL,3.74),math.pi/2-ang(RAIL,3.74),0,TOPZ,'Well White')
            for k in(0,1): (b.box(2.3,3.80,RAIL,RAIL+.06,0,TOPZ,W) if k==0 else b.box(RAIL,RAIL+.06,2.3,3.80,0,TOPZ,W))
            for a,w in((29,.62),(45,.78),(61,.62)):                              # service doors of the electric, fire and cable ducts
                polar(b,q,rad(a),RL-.028); b.box(-w/2,w/2,-.012,.02,.10,2.12,'Rail White'); b.box(-w/2-.02,-w/2,-.02,.03,.08,2.14,'Lift Steel'); b.box(w/2,w/2+.02,-.02,.03,.08,2.14,'Lift Steel'); b.box(-w/2-.02,w/2+.02,-.02,.03,2.12,2.14,'Lift Steel'); b.box(w/2-.09,w/2-.05,-.02,-.012,1.0,1.12,'Steel')
            quarter(b,q)
        # round wall: solid at ground, open band above (the white curved beams of the light wells)
        a0,a1=ang(.72,RDO),math.pi/2-ang(.72,RDO); lo,hi=rad(22),rad(68)
        if ground: arcwall(b,RDI,RDO,a0,a1,0,TOPZ,W,'Lobby Textured')
        else:
            arcwall(b,RDI,RDO,a0,lo,0,TOPZ,W); arcwall(b,RDI,RDO,hi,a1,0,TOPZ,W); arcwall(b,RDI,RDO,lo,hi,0,.95,'Well White',ends=False); arcwall(b,RDI,RDO,lo,hi,2.45,TOPZ,'Well White',ends=False)
        s=3.70 if q==(1,-1) else 2.42; e=math.sqrt(RDI**2-RAIL**2)
        railing(b,(s,RAIL+.02),(e,RAIL+.02)); railing(b,(RAIL+.02,s),(RAIL+.02,e))
        b.box(s,e,RAIL,RAIL+.05,zc,TOPZ,W); b.box(RAIL,RAIL+.05,s,e,zc,TOPZ,W)
    for q in DEEP: lift_front(b,q,q not in opened)
    b.frame((0,0),(1,0),(0,1)); C='Lobby Ceiling'; disc(b,RL+.1,zc,C,False,r0=2.02); disc(b,2.02,zc+up,C,False); n=56
    for i in range(n): a,c=[(2.02*math.cos(t),2.02*math.sin(t)) for t in(i*2*math.pi/n,(i+1)*2*math.pi/n)]; b.poly([(*c,zc),(*a,zc),(*a,zc+up),(*c,zc+up)],C)
    for i in range(6): lampdisc(b,1.45*math.cos(rad(i*60+30)),1.45*math.sin(rad(i*60+30)),zc+up)
    b.cyl(0,0,zc+up-.05,zc+up,.05,'Rail White',12)
def strips(b,z0,z1,fl,cl,zc):
    """walkways: floor finish and ceiling"""
    b.frame((0,0),(1,0),(0,1)); disc(b,RL-.01,z1+.002,fl)
    for s in(1,-1):
        b.box(s*2.1,s*5.44,-RAIL,RAIL,z0,z1,fl,skip='b'); b.box(-RAIL,RAIL,s*2.1,s*5.44,z0,z1,fl,skip='b')
        for x0,x1,y0,y1 in((2.2,5.44,-RAIL-.02,RAIL+.02),):
            for R4_ in(((s*x0,s*x1),(y0,y1)),((y0,y1),(s*x0,s*x1))): (p,q),(r,t)=sorted(R4_[0]),sorted(R4_[1]); b.poly([(p,r,zc+.003),(p,t,zc+.003),(q,t,zc+.003),(q,r,zc+.003)],cl)
def stairs_real(b,ground=False):
    """granite steps, black bar railing, fire door, extinguisher (stairs themselves are part of the floor)"""
    n=9; rz=FH/2/n; tr=2.3/n; K='Hall Black'; G_='Stair Granite'
    for f in('NE','SW'):
        O,S,D=NS['FACES'][f]; b.frame(O,S,D)
        for i in range(n):
            b.box(-1.46,-.06,1.9+(n-1-i)*tr-.02,1.9+(n-i)*tr+.0,(i+1)*rz-.004,(i+1)*rz+.018,G_); b.box(.06,1.46,1.9+i*tr,1.9+(i+1)*tr+.02,FH/2+(i+1)*rz-.004,FH/2+(i+1)*rz+.018,G_)
        b.box(-1.5,1.5,.55,1.9,FH/2,FH/2+.016,G_,skip='b'); b.box(-1.5,1.5,4.2,ENDY and 5.4,0,.016,G_,skip='b')
        for x,s0,s1 in((-.07,(4.2,0.),(1.9,FH/2)),(.07,(1.9,FH/2),(4.2,FH))):
            rod(b,(x,s0[0],s0[1]+.96),(x,s1[0],s1[1]+.96),.045,.04,K); m_=20
            for i in range(m_+1): t=i/m_; y=s0[0]+(s1[0]-s0[0])*t; z=s0[1]+(s1[1]-s0[1])*t; r=.016 if i in(0,m_) else .007; b.box(x-r,x+r,y-r,y+r,z-.02,z+.95,K,skip='tb')
        rod(b,(-1.12,.62,FH/2+1.0),(1.12,.62,FH/2+1.0),.045,.04,K); rod(b,(-1.12,.62,FH/2+.08),(1.12,.62,FH/2+.08),.03,.03,K)
        for i in range(21): x=-1.12+2.24*i/20; b.box(x-.007,x+.007,.613,.627,FH/2+.02,FH/2+1.,K,skip='tb')
        b.cyl(1.36,.86,FH/2+.62,FH/2+1.06,.065,'Fire Red',14); b.cyl(1.36,.86,FH/2+1.06,FH/2+1.12,.03,K,10); b.box(1.34,1.38,.76,.86,FH/2+1.08,FH/2+1.11,K)
        for s in(1,-1): b.box(s*1.488,s*1.5,.50,5.4,0,FH,'Lobby White')
        lampdisc(b,0,4.8,TOPZ,.10)
        # fire door between stairs and corridor
        y0=5.40; b.box(-1.5,-.80,y0,y0+.10,0,TOPZ,'Lobby White'); b.box(.80,1.5,y0,y0+.10,0,TOPZ,'Lobby White'); b.box(-.80,.80,y0,y0+.10,2.12,TOPZ,'Lobby White')
        for s in(1,-1):
            b.box(s*.74,s*.80,y0-.02,y0+.12,0,2.12,'Metal Cap'); D_='Metal Cap'; b.box(s*.005,s*.74,y0+.03,y0+.075,.01,.98,D_); b.box(s*.005,s*.22,y0+.03,y0+.075,.98,1.78,D_); b.box(s*.36,s*.74,y0+.03,y0+.075,.98,1.78,D_); b.box(s*.005,s*.74,y0+.03,y0+.075,1.78,2.06,D_); b.poly([(s*.22,y0+.05,.98),(s*.36,y0+.05,.98),(s*.36,y0+.05,1.78),(s*.22,y0+.05,1.78)],'Window Glass')
            for q_ in(-.0,.105): b.box(s*.08,s*.12,y0+q_-.01,y0+q_+.01,.95,1.25,'Steel')
        b.box(-.80,.80,y0-.02,y0+.12,2.06,2.12,'Metal Cap'); b.box(-.28,.28,y0+.10,y0+.13,2.24,2.42,'Exit Lamp'); b.box(-.30,.30,y0+.095,y0+.125,2.22,2.44,'Rail White')
def well_walls(b,ground=False):
    """outer walls of the light wells with the kitchen windows of the flats"""
    W='Well White' if not ground else 'Lobby White'; z0,z1=(-.15 if not ground else 0),TOPZ
    def win(s0,s1,a,c):
        b.box(s0-.05,s1+.05,-.03,.0,a-.05,a,'Rail White'); b.box(s0-.05,s1+.05,-.03,.0,c,c+.05,'Rail White'); b.box(s0-.05,s0,-.03,0,a,c,'Rail White'); b.box(s1,s1+.05,-.03,0,a,c,'Rail White'); m=(s0+s1)/2; b.box(m-.02,m+.02,-.022,0,a,c,'Rail White'); b.poly([(s0,-.006,a),(s1,-.006,a),(s1,-.006,c),(s0,-.006,c)],'Window Back'); b.poly([(s0,-.014,a),(s1,-.014,a),(s1,-.014,c),(s0,-.014,c)],'Window Glass')
    for q in QD:
        y00=2.0 if ground else CEW
        b.frame((q[0]*WX,0),(0,q[1]),(q[0],0)); b.box(y00,WY+.012,0,.012,z0,z1,W)
        if not ground: win(1.75,3.3,.95,2.3); win(4.3,5.9,1.05,2.3)
        b.frame((0,q[1]*WY),(q[0],0),(0,q[1])); b.box(WX2,WX,0,.012,z0,z1,W)
        if not ground: win(4.6,6.5,1.05,2.3)
        b.frame((q[0]*WX2,0),(0,q[1]),(q[0],0)); b.box(WY,WY2+.012,0,.012,z0,z1,W)
        b.frame((0,q[1]*WY2),(q[0],0),(0,q[1])); b.box(CNS,WX2,0,.012,z0,z1,W)
def typical_core():
    b=MB(); slab(b); core(b); W='Lobby White'; M='Marble Dark Brown'; strips(b,0,.012,M,'Lobby Ceiling',2.62); C='Lobby Ceiling'
    for s in(1,-1):
        b.frame((0,0),(1,0),(0,1)); b.box(s*5.44,s*ENDX,-CEW,CEW,0,.012,M,skip='b'); b.box(-CNS,CNS,s*5.44,s*ENDY,0,.012,M,skip='b'); x0,x1=sorted((s*5.40,s*ENDX)); b.poly([(x0,-CEW,2.62),(x0,CEW,2.62),(x1,CEW,2.62),(x1,-CEW,2.62)],C); y0,y1=sorted((s*5.40,s*ENDY)); b.poly([(-CNS,y0,2.62),(-CNS,y1,2.62),(CNS,y1,2.62),(CNS,y0,2.62)],C)
        for x in(3.9,7.0,9.9): lampdisc(b,s*x,0,2.62); lampdisc(b,0,s*(x if x<9 else 10.4),2.62)
        hexfloor(b,s*10.0,-.1,.42,[(0,0),(1,0),(0,1)],.042,.0145,'Inlay Cream',(3,8,11)); hexfloor(b,.1,s*9.9,.42,[(0,0),(1,-1),(0,1)],.042,.0145,'Inlay Cream',(2,7,12),.5)
        # end wall with two flat doors
        b.frame((s*ENDX,0),(0,s),(s,0)); b.box(-CEW-.09,CEW+.09,.05,.09,0,TOPZ,W)
        for a0,a1 in((-CEW-.09,-1.15),(-.19,.19),(1.15,CEW+.09)): b.box(a0,a1,0,.05,0,2.18,W)
        b.box(-CEW-.09,CEW+.09,0,.05,2.18,TOPZ,W)
        for k in(0,1): (flatdoor2(b,.25,.84) if k==0 else flatdoor2(b,-1.09,.84))
        for m in(1,-1):
            # side walls of the east-west corridor
            b.frame((0,m*CEW),(s,0),(0,m)); b.box(WX,ENDX+.02,0,.09,0,TOPZ,W); skirt(b,WX,ENDX); b.box(5.60,WX,0,.06,2.62,TOPZ,W); b.frame((0,0),(s,0),(0,m)); railing(b,(5.64,CEW+.03),(WX,CEW+.03))
            # side walls of the north-south corridor with the doors of the 2 bedroom flats
            b.frame((m*CNS,0),(0,s),(m,0)); b.wall(5.55,ENDY,0,.10,0,TOPZ,(9.66,10.62,0,2.18),W); b.box(9.66,10.62,.05,.10,0,2.18,W); flatdoor2(b,9.72,.84,side=1); skirt(b,5.55,9.66); skirt(b,10.62,ENDY)
        b.frame((CNS,0),(0,s),(1,0)); b.box(7.6,8.35,-.02,0,.75,1.75,'Rail White'); b.box(7.63,8.32,-.03,-.02,.78,1.72,'Fire Red'); b.poly([(7.72,-.031,1.0),(8.23,-.031,1.0),(8.23,-.031,1.6),(7.72,-.031,1.6)],'Window Glass'); b.box(8.26,8.29,-.05,-.03,1.2,1.32,'Steel')
    well_walls(b); stairs_real(b); b.frame((0,0),(1,0),(0,1)); hexfloor(b,0,0,.52,[(0,0),(1,0),(0,1),(1,-1),(-1,1)],.045,.0165,'Inlay Cream',(4,9,15)); return b.mesh('Lift Hall and Corridors')
def flatdoor2(b,s0,w,side=0):
    """door set in a white frame, wall lamp on the outer side"""
    b.box(s0-.06,s0+w+.06,.02,.05,2.12,2.18,'Rail White'); flatdoor(b,s0,w,2.08,lamp=1 if (side or s0>0) else -1)
def clean_stairs(bm,me):
    """inside the staircase: clean wall paint in place of the rain-stained outside paint"""
    ix={m.name:i for i,m in enumerate(me.materials)}
    if 'Lobby White' not in ix: me.materials.append(bpy.data.materials['Lobby White']); ix['Lobby White']=len(me.materials)-1
    for f in bm.faces:
        c=f.calc_center_median()
        if f.material_index==ix.get('Soffit') and abs(c.x)<1.51 and 11.9<abs(c.y)<17.: f.material_index=ix['Lobby White']
# ------------------------------------------------------------------ remove the old plain slabs and stair backs
TWF={}
for n in('Floor Typical','Floor Show Flats'):
    me=bpy.data.meshes.get(n); bm=bmesh.new(); bm.from_mesh(me); ix={m.name:i for i,m in enumerate(me.materials)}; dl=[f for f in bm.faces if (len(f.verts)==16 and f.calc_area()>400) or (f.material_index==ix['Core'] and len(f.verts)==4 and abs(abs(f.calc_center_median().y)-12.)<.02)]; clean_stairs(bm,me); bmesh.ops.delete(bm,geom=dl,context='FACES'); bm.to_mesh(me); bm.free(); print('   opened',n,len(dl),flush=True)
TYP=typical_core(); print('   corridor storey faces',len(TYP.polygons),flush=True)
exec(compile(open(os.path.join(HERE,'real_lobby_ground.py'),encoding='utf-8').read(),'real_lobby_ground.py','exec'),globals())
