# Real furnished flats on one floor of Tower A (brochure plan sizes). Local frame of each flat: x along the face, y into the building, z up.
print('>> flats',flush=True)
c19=newcol('A9 REAL FLATS INSIDE (floor %02d)'%SHOWF,root,'COLOR_03'); HZ=SHOWF*FH; CH_=FH-.16
def mat_flat():
    h=newmat('Vitrified Tile'); p=h.n('ShaderNodeTexCoord').outputs['Object']; br=h.n('ShaderNodeTexBrick',{'Vector':p,'Color1':srgb(226,220,208),'Color2':srgb(220,213,200),'Mortar':srgb(120,114,104),'Scale':1.,'Mortar Size':.0025,'Brick Width':.8,'Row Height':.8},offset=0.); c=mixc(h,rng(h,noise(h,p,1.4,7,.65),.45,.75,0,.18),br.outputs[0],srgb(188,176,158)); surf(h,bsdf(h,Base_Color=c,Roughness=.07,Coat_Weight=.4,Normal=bump(h,M_(h,'SUBTRACT',1,br.outputs[1]),.15,.0015)))
    h=newmat('Wallpaper Chevron'); p=h.n('ShaderNodeTexCoord').outputs['Object']; s=h.n('ShaderNodeSeparateXYZ',{0:p}).outputs; a=M_(h,'ADD',s[0],s[1]); z=M_(h,'ABSOLUTE',M_(h,'SUBTRACT',M_(h,'FRACT',M_(h,'MULTIPLY',a,3.)),.5)); k=M_(h,'FRACT',M_(h,'MULTIPLY',M_(h,'ADD',s[2],M_(h,'MULTIPLY',z,.42)),7.)); c=mixc(h,M_(h,'GREATER_THAN',k,.5),srgb(206,198,184),srgb(192,182,166)); surf(h,bsdf(h,Base_Color=c,Roughness=.55,Normal=bump(h,k,.3,.004)))
    h=newmat('Rug Pattern'); p=h.n('ShaderNodeTexCoord').outputs['Object']; c=mixc(h,rng(h,noise(h,p,2.6,8,.75),.42,.60),srgb(206,200,190),srgb(104,122,136)); c=mixc(h,rng(h,noise(h,p,5.5,6,.7),.55,.68,0,.7),c,srgb(56,66,84)); surf(h,bsdf(h,Base_Color=c,Roughness=1.,Normal=bump(h,noise(h,p,160.,2),.8,.006),Sheen_Weight=.4))
    h=newmat('Marble White'); p=h.n('ShaderNodeTexCoord').outputs['Object']; n=h.n('ShaderNodeTexNoise',{'Vector':p,'Scale':1.6,'Detail':9,'Roughness':.62,'Distortion':1.4}).outputs[0]; v=M_(h,'POWER',M_(h,'SUBTRACT',1.,M_(h,'MULTIPLY',M_(h,'ABSOLUTE',M_(h,'SUBTRACT',n,.5)),9.),True),3.); surf(h,bsdf(h,Base_Color=mixc(h,M_(h,'MULTIPLY',v,.75),srgb(234,232,228),srgb(120,120,124)),Roughness=.08))
    def wood(nm,c1,c2,r=.35,ax=(14.,14.,.9)):
        h=newmat(nm); p=h.n('ShaderNodeTexCoord').outputs['Object']; g=h.n('ShaderNodeTexNoise',{'Vector':h.n('ShaderNodeVectorMath',{0:p,1:ax},operation='MULTIPLY').outputs[0],'Scale':1.,'Detail':7,'Roughness':.68,'Distortion':.6}).outputs[0]; surf(h,bsdf(h,Base_Color=mixc(h,rng(h,g,.32,.68),c1,c2),Roughness=r,Normal=bump(h,g,.15,.002)))
    wood('Walnut',srgb(112,68,42),srgb(72,42,28)); wood('Oak',srgb(182,132,84),srgb(146,100,60)); wood('Walnut Flat',srgb(112,68,42),srgb(72,42,28),.35,(1.2,16.,16.)); wood('Wenge',srgb(52,36,30),srgb(34,24,20),.3)
    def fab(nm,c,b_=.35,sc_=220.,sh=.5): h=newmat(nm); p=h.n('ShaderNodeTexCoord').outputs['Object']; surf(h,bsdf(h,Base_Color=mixc(h,rng(h,noise(h,p,9.,4),.3,.7,0,.22),c,(c[0]*.6,c[1]*.6,c[2]*.6,1)),Roughness=.95,Sheen_Weight=sh,Normal=bump(h,noise(h,p,sc_,2),b_,.003)))
    fab('Sofa Beige',srgb(206,194,172)); fab('Teal Velvet',srgb(14,92,104),.15,300.,1.); fab('Bed Sheet Grey',srgb(112,108,106),.3,14.); fab('Bed Sheet White',srgb(226,220,210),.3,14.); fab('Bed Runner',srgb(86,74,72),.3,40.); fab('Pillow Pattern',srgb(186,106,78),.3,60.); fab('Pillow White',srgb(234,230,222),.2,40.); fab('Headboard Cream',srgb(222,214,198),.2,120.); fab('Headboard Tan',srgb(164,132,96),.2,120.)
    h=newmat('Sheer Curtain'); surf(h,h.n('ShaderNodeMixShader',{0:.42,1:h.n('ShaderNodeBsdfTranslucent',{'Color':srgb(244,240,232)}).outputs[0],2:h.n('ShaderNodeBsdfTransparent').outputs[0]}).outputs[0]); h=newmat('Drape Beige'); surf(h,h.n('ShaderNodeMixShader',{0:.4,1:h.n('ShaderNodeBsdfDiffuse',{'Color':srgb(198,178,146)}).outputs[0],2:h.n('ShaderNodeBsdfTranslucent',{'Color':srgb(204,184,150)}).outputs[0]}).outputs[0])
mat_flat(); plain('Home Wall',srgb(236,230,218),.8,bump=.05,bscale=90); plain('Home Ceiling',srgb(240,238,232),.9); plain('Gloss White',srgb(240,240,238),.08); plain('Gloss Grey',srgb(120,118,116),.25); plain('Counter Black',srgb(20,20,22),.08); plain('Appliance Black',srgb(12,12,14),.06); plain('Appliance Steel',srgb(176,178,180),.25,.95); plain('Panel Charcoal',srgb(40,42,48),.35); plain('Gold Line',srgb(212,172,92),.25,1.); plain('Door Dark',srgb(52,34,28),.35); plain('Ceramic',srgb(242,242,240),.05); plain('Bath Tile Beige',srgb(196,176,148),.18,var=.08); plain('Bath Tile White',srgb(232,230,224),.1); plain('Leather Tan',srgb(150,96,60),.4); plain('Book Red',srgb(150,50,44),.7); plain('Book Blue',srgb(46,78,120),.7); plain('Vase Teal',srgb(20,100,104),.15); plain('Art Orange',srgb(214,120,56),.7,var=.4); plain('Art Teal',srgb(48,122,122),.7,var=.4); glass('Shower Glass',srgb(226,238,236),boost=1.); glass('Cabinet Glass',srgb(214,226,226),boost=1.2)
light('Home Spot',(1,.87,.70,1),330,'inside_lights',base=srgb(236,230,216)); light('Home Cove',(1,.74,.40,1),9,'inside_lights',base=srgb(236,222,190)); light('Home LED',(1,.90,.74,1),14,'inside_lights',base=srgb(240,236,226)); light('Bulb Amber',(1,.70,.38,1),24,'inside_lights',base=srgb(240,214,170)); light('Screen On',(.20,.34,.5,1),.10,'inside_lights',base=srgb(10,12,16))
# ------------------------------------------------------------------ building blocks
class At:
    def __init__(s,b,x,y,a=0,z=0): s.b=b; s.m=b.M.copy(); s.t=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(a),4,'Z')
    def __enter__(s): s.b.M=s.m@s.t; return s.b
    def __exit__(s,*a): s.b.M=s.m
def puff(b,x0,x1,y0,y1,z0,z1,m,n=7,tilt=None,flatb=False):
    n=n+3 if n<11 else n
    """soft cushion"""
    cx,cy,cz=(x0+x1)/2,(y0+y1)/2,(z0+z1)/2; hx_1,hy_1,hz_1=(x1-x0)/2,(y1-y0)/2,(z1-z0)/2
    f=lambda u,v:max(0.,(1-abs(u)**2.6)*(1-abs(v)**2.6))**.5
    G_=[[(cx+hx_1*u*(1-.06*(abs(v)**2)),cy+hy_1*v*(1-.06*(abs(u)**2)),f(u,v)) for u in np.linspace(-1,1,n+1)] for v in np.linspace(-1,1,n+1)]
    for s in(1,-1):
        for j in range(n):
            for i in range(n):
                q=[G_[j][i],G_[j][i+1],G_[j+1][i+1],G_[j+1][i]]; P_=[(x,y,cz+s*hz_1*(k if not(flatb and s<0) else 1.)) for x,y,k in q]; b.poly(P_ if s>0 else P_[::-1],m)
def rwall(b,x0,x1,y0,y1,z1=CH_,m='Home Wall',door=None,sk=True):
    """thin wall; door=(position along wall, width)"""
    lx=(x1-x0)>(y1-y0); 
    def seg(a,c,z0,zt):
        if c-a<.01: return
        if lx: b.box(a,c,y0,y1,z0,zt,m); sk and z0==0 and b.box(a,c,y0-.012,y1+.012,0,.09,'Vitrified Tile')
        else: b.box(x0,x1,a,c,z0,zt,m); sk and z0==0 and b.box(x0-.012,x1+.012,a,c,0,.09,'Vitrified Tile')
    a0,a1=(x0,x1) if lx else (y0,y1)
    if not door: seg(a0,a1,0,z1); return
    p,w,leaf=door[0],door[1],door[2] if len(door)>2 else 0; seg(a0,p,0,z1); seg(p+w,a1,0,z1); seg(p,p+w,2.15,z1)
    e=.02
    for q in((p-.06,p+.0),(p+w,p+w+.06)): 
        if lx: b.box(q[0],q[1],y0-e,y1+e,0,2.21,'Door Dark')
        else: b.box(x0-e,x1+e,q[0],q[1],0,2.21,'Door Dark')
    if lx: b.box(p-.06,p+w+.06,y0-e,y1+e,2.15,2.21,'Door Dark')
    else: b.box(x0-e,x1+e,p-.06,p+w+.06,2.15,2.21,'Door Dark')
    if leaf:
        cx,cy=(p,(y0+y1)/2) if lx else ((x0+x1)/2,p)
        with At(b,cx,cy,leaf if lx else leaf+90): b.box(0,w-.01,-.02,.02,.005,2.14,'Door Dark'); b.box(w-.14,w-.05,-.05,.05,1.0,1.03,'Appliance Steel')
def cove(b,x0,x1,y0,y1,w=.55,dz=.14):
    """false ceiling frame with hidden warm light"""
    z=CH_-dz
    for q in((x0,x1,y0,y0+w),(x0,x1,y1-w,y1),(x0,x0+w,y0+w,y1-w),(x1-w,x1,y0+w,y1-w)): b.box(*q,z,z+.05,'Home Ceiling')
    e=.03
    for q in((x0+w-.10,x1-w+.10,y0+w-.12,y0+w-.10),(x0+w-.10,x1-w+.10,y1-w+.10,y1-w+.12),(x0+w-.12,x0+w-.10,y0+w-.10,y1-w+.10),(x1-w+.10,x1-w+.12,y0+w-.10,y1-w+.10)): b.box(*q,z+.055,z+.085,'Home Cove')
    for x in np.arange(x0+w/2+.3,x1-.3,1.35):
        for y in(y0+w/2,y1-w/2): b.cyl(float(x),y,z-.006,z-.001,.045,'Home Spot',12)
def spots(b,L_): 
    for x,y in L_: b.cyl(x,y,CH_-.012,CH_-.002,.05,'Home Spot',12)
def drape(b,x0,x1,y,z0,z1,m,n,amp=.035,al='x'):
    N1=n*8; f=lambda t:amp*(math.sin(t*n*6.283)+.3*math.sin(t*n*2.3*6.283+1))
    for i in range(N1):
        a,c=i/N1,(i+1)/N1; P_=[(x0+(x1-x0)*a,y+f(a),z0),(x0+(x1-x0)*c,y+f(c),z0),(x0+(x1-x0)*c,y+f(c)*.8,z1),(x0+(x1-x0)*a,y+f(a)*.8,z1)]; b.poly(P_,m)
def curtains(b,x0,x1,y,open_=True):
    drape(b,x0-.05,x1+.05,y+.03,.02,2.62,'Sheer Curtain',int((x1-x0)*5)); w=(x1-x0)*.2; drape(b,x0-.12,x0+w,y+.13,.02,2.62,'Drape Beige',4,.045); drape(b,x1-w,x1+.12,y+.13,.02,2.62,'Drape Beige',4,.045); b.box(x0-.2,x1+.2,y-.02,y+.24,2.60,CH_-.0,'Home Ceiling')
def art(b,x,y,a,z,w,h_,m='Art Orange',m2='Art Teal'):
    with At(b,x,y,a,z):
        b.box(-w/2,w/2,-.03,0,-h_/2,h_/2,'Pillow White'); r=random.Random(int(x*91+y*17)); 
        for i in range(9): u,v=r.uniform(-w/2,w/2*.6),r.uniform(-h_/2,h_/2*.6); q=[(u,-.032-.0005*i,v),(min(w/2,u+r.uniform(.1,.5)*w),-.032-.0005*i,v+r.uniform(-.1,.1)*h_),(min(w/2,u+r.uniform(.1,.4)*w),-.032-.0005*i,min(h_/2,v+r.uniform(.2,.6)*h_))]; b.poly(q,r.choice((m,m2,'Panel Charcoal','Gold Line','Book Red')))
def sofaH(b,L_,m='Sofa Beige',n=3,legs='Walnut'):
    b.box(-L_/2,L_/2,-.40,.42,.14,.30,m); sw=(L_-.28)/n
    for i in range(n): x0=-L_/2+.14+i*sw; puff(b,x0+.005,x0+sw-.005,-.44,.22,.27,.48,m,8); 
    for i in range(n):
        x0=-L_/2+.14+i*sw; M0=b.M.copy(); b.M=M0@Matrix.Translation((0,.26,.62))@Matrix.Rotation(math.radians(-76),4,'X'); puff(b,x0+.005,x0+sw-.005,-.26,.24,-.10,.10,m,8); b.M=M0
    b.box(-L_/2,L_/2,.32,.45,.14,.80,m)
    for s in(-1,1): b.box(s*(L_/2-.07)-.075,s*(L_/2-.07)+.075,-.42,.44,.14,.60,m); [b.box(s*(L_/2-.08)-.025,s*(L_/2-.08)+.025,y-.025,y+.025,0,.15,legs) for y in(-.34,.36)]
    for s,k in((-1,'Pillow Pattern'),(1,'Pillow Pattern')): M0=b.M.copy(); b.M=M0@Matrix.Translation((s*(L_/2-.38),.05,.64))@Matrix.Rotation(math.radians(-66),4,'X')@Matrix.Rotation(math.radians(s*14),4,'Z'); puff(b,-.2,.2,-.2,.2,-.07,.07,k,7); b.M=M0
def armchair(b,m='Sofa Beige'):
    b.box(-.34,.34,-.32,.34,.16,.32,m); puff(b,-.33,.33,-.36,.22,.29,.48,m,8); M0=b.M.copy(); b.M=M0@Matrix.Translation((0,.28,.70))@Matrix.Rotation(math.radians(-74),4,'X'); puff(b,-.33,.33,-.34,.32,-.09,.09,m,8); b.M=M0
    for s in(-1,1): b.box(s*.37-.05,s*.37+.05,-.32,.38,.16,.62,m); [beam(b,(s*.30,y,.17),(s*.36,y*1.1,0),.035,.035,'Walnut') for y in(-.28,.30)]
def octtable(b):
    n=8; O_=[(math.cos(i*math.pi/4+.39)*.44,math.sin(i*math.pi/4+.39)*.44) for i in range(n)]; b.prism(O_,.40,.43,'Walnut Flat'); I_=[(x*.62,y*.62) for x,y in O_]
    for i in range(n): j=(i+1)%n; beam(b,(*O_[i],.40),(*I_[i],.02),.012,.012,'Black Trim'); beam(b,(*I_[i],.012),(*I_[j],.012),.012,.012,'Black Trim'); beam(b,(*O_[i],.39),(*O_[j],.39),.012,.012,'Black Trim'); beam(b,(*O_[j],.40),(*I_[i],.02),.010,.010,'Black Trim')
    b.box(-.17,.07,-.12,.05,.43,.445,'Art Paper'); b.box(-.1,.14,-.05,.12,.445,.458,'Art Orange')
def dchair(b,m='Teal Velvet',tall=.98):
    for x in(-.19,.19): beam(b,(x,-.19,.44),(x,-.20,0),.04,.04,'Wenge'); beam(b,(x,.20,.46),(x*1.05,.26,0),.04,.04,'Wenge')
    b.box(-.23,.23,-.22,.23,.38,.44,'Wenge'); puff(b,-.24,.24,-.24,.22,.42,.52,m,7,flatb=True); M0=b.M.copy(); b.M=M0@Matrix.Translation((0,.25,.74))@Matrix.Rotation(math.radians(-81),4,'X'); puff(b,-.245,.245,-.27,.27,-.05,.055,m,9); b.M=M0
    for i in(-.12,0,.12):
        for z in(.68,.86): b.cyl(i,.185+(z-.6)*.12,z-.008,z+.008,.011,m,6)
def dining(b,L_=1.6,W_=.9,mc='Teal Velvet',top='Marble White',n=2):
    b.box(-L_/2,L_/2,-W_/2,W_/2,.72,.76,'Walnut Flat'); b.box(-L_/2+.10,L_/2-.10,-W_/2+.10,W_/2-.10,.755,.763,top)
    for x in(-1,1):
        for y in(-1,1): b.box(x*(L_/2-.07)-.04,x*(L_/2-.07)+.04,y*(W_/2-.07)-.04,y*(W_/2-.07)+.04,0,.72,'Walnut')
    b.box(-L_/2+.08,L_/2-.08,-W_/2+.05,-W_/2+.08,.62,.72,'Walnut Flat'); b.box(-L_/2+.08,L_/2-.08,W_/2-.08,W_/2-.05,.62,.72,'Walnut Flat')
    for i in range(n):
        x=(-L_/2+L_*(i+.5)/n)
        for s in(1,-1):
            with At(b,x,s*(W_/2+.18),0 if s>0 else 180): dchair(b,mc)
            b.box(x-.2,x+.2,s*(W_/2-.22)-.13,s*(W_/2-.22)+.13,.763,.768,'Leather Tan'); b.cyl(x,s*(W_/2-.22),.768,.778,.10,'Counter Black',20,r2=.115); b.cyl(x,s*(W_/2-.22),.778,.80,.045,'Ceramic',14,r2=.06); b.cyl(x+.17,s*(W_/2-.34),.763,.86,.022,'Cabinet Glass',10,r2=.03)
    b.cyl(0,0,.763,.80,.05,'Vase Teal',16,r2=.10); b.cyl(0,0,.80,.92,.10,'Vase Teal',16,r2=.035)
    for k in range(9): a=k*.7; leafq(b,Vector((0,0,.92)),Vector((math.cos(a)*.5,math.sin(a)*.5,1.1)),Vector((0,0,1)),.24,.05,'Leaf Light' if k%2 else 'Flower White')
def pendant(b,n=3,drop=.75,ln_=.5):
    b.box(-ln_/2,ln_/2,-.04,.04,CH_-.19,CH_-.16,'Black Trim')
    for i in range(n): x=-ln_/2+ln_*(i+.5)/n; z=CH_-.18-drop*(.72+.28*((i*2)%3)/2); beam(b,(x,0,CH_-.18),(x,0,z+.16),.008,.008,'Black Trim'); b.cyl(x,0,z+.12,z+.17,.02,'Gold Line',8); b.cyl(x,0,z,z+.12,.055,'Cabinet Glass',14,False,r2=.03); b.cyl(x,0,z+.02,z+.09,.022,'Bulb Amber',8)
def chandelier(b):
    b.cyl(0,0,CH_-.03,CH_-.0,.10,'Black Trim',14)
    for i in range(7): a=i*.9; r=.14+.05*(i%3); x,y=math.cos(a)*r,math.sin(a)*r; z=CH_-.42-.10*(i%4); beam(b,(x*.3,y*.3,CH_-.03),(x,y,z+.14),.008,.008,'Black Trim'); b.cyl(x,y,z+.08,z+.14,.022,'Gold Line',8); b.cyl(x,y,z-.05,z+.03,.03,'Cabinet Glass',12,False,r2=.068); b.cyl(x,y,z+.03,z+.08,.068,'Cabinet Glass',12,False,r2=.025); b.cyl(x,y,z-.02,z+.05,.026,'Bulb Amber',8)
def tvwall(b,L_=3.0,slat=True):
    """panel against y=0, room towards -y"""
    b.box(-L_/2,L_/2,-.06,0,.0,CH_-.14,'Panel Charcoal'); 
    for p,q in(((-.9,.55),(.1,1.6)),((.1,1.6),(1.0,.9)),((.1,1.6),(-.1,CH_-.16)),((-L_/2+.6,1.9),(-.9,.55)),((1.0,.9),(1.2,CH_-.16)),((1.0,.9),(.8,.45))): beam(b,(p[0],-.062,p[1]),(q[0],-.062,q[1]),.012,.008,'Gold Line')
    if slat:
        for i in range(9): b.box(-L_/2+i*.075,-L_/2+.045+i*.075,-.13,-.06,0,CH_-.14,'Walnut'); b.box(L_/2-.045-i*.075,L_/2-i*.075,-.13,-.06,0,CH_-.14,'Walnut')
        for s in(-1,1): b.box(s*(L_/2+.02)-.008,s*(L_/2+.02)+.008,-.05,-.03,.05,CH_-.2,'Home LED')
    b.box(-.62,.62,-.115,-.065,.98,1.70,'Appliance Black'); b.poly([(-.60,-.117,1.0),(.60,-.117,1.0),(.60,-.117,1.68),(-.60,-.117,1.68)],'Screen On')
    b.box(-L_/2-.1,L_/2+.1,-.46,-.02,.30,.36,'Gloss White'); b.box(-L_/2-.1,L_/2+.1,-.43,-.02,.10,.30,'Walnut Flat'); [b.box(-L_/2-.1+i*(L_+.2)/4-.004,-L_/2-.1+i*(L_+.2)/4+.004,-.435,-.42,.10,.30,'Black Trim') for i in range(1,4)]; b.box(-.4,.4,-.36,-.26,.36,.42,'Black Trim')
def bed(b,W_=1.8,L_=2.05,sheet='Bed Sheet Grey',hb='wood',pil='Pillow Pattern'):
    """head at +y"""
    b.box(-W_/2-.03,W_/2+.03,-L_/2,L_/2,.08,.30,'Walnut Flat'); b.box(-W_/2,W_/2,-L_/2+.02,L_/2-.02,.30,.50,'Pillow White'); puff(b,-W_/2-.05,W_/2+.05,-L_/2-.04,L_/2-.5,.40,.60,sheet,12); 
    for s in(-1,1): b.box(s*(W_/2+.012)-.012,s*(W_/2+.012)+.012,-L_/2,L_/2-.55,.22,.50,sheet)
    b.box(-W_/2,W_/2,-L_/2-.024,-L_/2,.22,.50,sheet); puff(b,-W_/2-.06,W_/2+.06,-L_/2+.12,-L_/2+.72,.44,.625,'Bed Runner',8)
    for s in(-1,1):
        for k,(y,z,t,m,w) in enumerate(((L_/2-.18,.72,-62,'Pillow White',.34),(L_/2-.40,.70,-52,pil,.24))): M0=b.M.copy(); b.M=M0@Matrix.Translation((s*W_*.25,y,z))@Matrix.Rotation(math.radians(t),4,'X'); puff(b,-w,w,-.21,.21,-.09,.09,m,8); b.M=M0
    if hb=='wood': b.box(-W_/2-.75,W_/2+.75,L_/2,L_/2+.05,0,1.10,'Walnut Flat'); b.box(-W_/2-.75,W_/2+.75,L_/2+.01,L_/2+.05,1.10,1.115,'Home LED')
    else:
        n=8; m='Headboard Cream' if hb=='cream' else 'Headboard Tan'; b.box(-W_/2-.1,W_/2+.1,L_/2+.0,L_/2+.05,.1,1.35,m)
        for i in range(n):
            for j in range(4): w=(W_+.2)/n; M0=b.M.copy(); b.M=M0@Matrix.Translation((-W_/2-.1+w*(i+.5),L_/2-.005,.42+j*.25))@Matrix.Rotation(math.radians(-90),4,'X'); puff(b,-w/2,w/2,-.125,.125,-.03,.035,m,4); b.M=M0
    for s in(-1,1):
        x=s*(W_/2+.32); b.box(x-.22,x+.22,L_/2-.42,L_/2-.02,.10,.50,'Gloss White' if hb!='wood' else 'Walnut Flat'); b.box(x-.2,x+.2,L_/2-.43,L_/2-.42,.31,.32,'Black Trim'); b.cyl(x,L_/2-.22,.50,.53,.07,'Ceramic',14); b.cyl(x,L_/2-.22,.53,.72,.05,'Ceramic',14,r2=.025); b.cyl(x,L_/2-.22,.74,.94,.13,'Bulb Amber' if 0 else 'Umbrella Cloth',18,False,r2=.09); b.cyl(x,L_/2-.22,.78,.84,.03,'Bulb Amber',8)
def wardrobe(b,L_,H_=2.5,m='Gloss Grey',D_=.58):
    n=max(2,round(L_/.55)); b.box(-L_/2,L_/2,-D_,0,0,H_,m)
    for i in range(n): x=-L_/2+L_*i/n; b.box(x+.004,x+L_/n-.004,-D_-.018,-D_,.08,H_-.02,m); (b.box(x+L_/n-.07,x+L_/n-.03,-D_-.045,-D_-.018,.7,1.7,'Walnut') if i%2==0 else b.box(x+.03,x+.07,-D_-.045,-D_-.018,.7,1.7,'Walnut'))
def shelf(b,L_=1.3):
    for z in(0,.30): b.box(-L_/2,L_/2,-.24,0,z,z+.03,'Walnut Flat')
    for x in(-L_/2,L_/2-.03): b.box(x,x+.03,-.24,0,0,.33,'Walnut')
    b.box(-L_/2+.03,L_/2-.03,-.02,-.005,.29,.298,'Home LED'); r=random.Random(3); x=-L_/2+.06
    for i in range(9): w=r.uniform(.02,.045); h_=r.uniform(.17,.24); b.box(x,x+w,-.2,-.05,.03,.03+h_,r.choice(('Book Red','Book Blue','Art Orange','Pillow White','Art Teal'))); x+=w+.004
    b.cyl(L_/2-.25,-.12,.03,.17,.05,'Vase Teal',12,r2=.03)
def basin(b,L_=.95,led=True,h_=.80):
    """counter against y=0, room -y"""
    b.box(-L_/2,L_/2,-.52,0,h_-.03,h_,'Counter Black'); b.box(-L_/2+.02,L_/2-.02,-.48,0,.28,h_-.03,'Walnut Flat'); n=22; O_=[(math.cos(i*2*math.pi/n)*.25,-.27+math.sin(i*2*math.pi/n)*.17) for i in range(n)]; I_=[(x*.88,-.27+(y+.27)*.86) for x,y in O_]; J_=[(x*.4,-.27+(y+.27)*.4) for x,y in O_]
    for i in range(n): j=(i+1)%n; b.poly([(*O_[i],h_),(*O_[j],h_),(O_[j][0]*1.04,-.27+(O_[j][1]+.27)*1.04,h_+.12),(O_[i][0]*1.04,-.27+(O_[i][1]+.27)*1.04,h_+.12)],'Ceramic'); b.poly([(O_[i][0]*1.04,-.27+(O_[i][1]+.27)*1.04,h_+.12),(O_[j][0]*1.04,-.27+(O_[j][1]+.27)*1.04,h_+.12),(*I_[j],h_+.115),(*I_[i],h_+.115)],'Ceramic'); b.poly([(*I_[i],h_+.115),(*I_[j],h_+.115),(*J_[j],h_+.03),(*J_[i],h_+.03)],'Ceramic')
    b.poly([(*p,h_+.03) for p in J_],'Ceramic'); b.cyl(0,-.07,h_,h_+.24,.018,'Appliance Steel',10); beam(b,(0,-.07,h_+.23),(0,-.22,h_+.22),.025,.02,'Appliance Steel'); b.cyl(-L_/2+.12,-.10,h_,h_+.14,.03,'Leather Tan',12); b.cyl(-L_/2+.21,-.10,h_,h_+.10,.028,'Leather Tan',12)
    b.box(-.34,.34,-.03,-.004,h_+.32,h_+1.42,'Home LED') if led else None; b.box(-.31,.31,-.036,-.03,h_+.35,h_+1.39,'Mirror')
def wc(b): b.box(-.18,.18,-.52,-.12,.12,.38,'Ceramic'); b.cyl(0,-.42,.12,.40,.19,'Ceramic',20); b.cyl(0,-.42,.40,.43,.20,'Ceramic',20); b.box(-.19,.19,-.42,-.08,.40,.43,'Ceramic'); b.box(-.12,.12,-.02,-.005,.95,1.12,'Appliance Steel'); b.box(-.2,.2,-.12,0,.0,1.2,'Bath Tile White')
def bath(b,x0,x1,y0,y1,plan):
    b.box(x0,x1,y0,y1,.004,.012,'Bath Tile Beige',skip='b'); e=.012; 
    for q in((x0,x1,y0,y0+e),(x0,x1,y1-e,y1),(x0,x0+e,y0,y1),(x1-e,x1,y0,y1)): 
        if plan.get('skip') and plan['skip'](q): continue
        b.box(*q,0,2.45,'Bath Tile White')
    b.box(x0,x1,y0,y1,2.45,2.47,'Home Ceiling',skip='t'); b.cyl((x0+x1)/2,(y0+y1)/2,2.44,2.449,.06,'Home Spot',12)
    for f,x,y,a in plan['fit']:
        with At(b,x,y,a): f(b)
    if plan.get('shower'): X0,X1,Y0,Y1=plan['shower']; b.box(X0,X1,Y0,Y0+.012,.02,2.0,'Shower Glass') if X1-X0>Y1-Y0 else b.box(X0,X0+.012,Y0,Y1,.02,2.0,'Shower Glass')
    if plan.get('head'): x,y,a=plan['head']; M0=b.M.copy(); b.M=M0@Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(a),4,'Z'); b.box(-.45,.45,-.006,.0,0,2.45,'Bath Tile Beige'); b.cyl(0,-.03,1.0,2.1,.012,'Appliance Steel',8); beam(b,(0,-.03,2.1),(0,-.36,2.1),.02,.02,'Appliance Steel'); b.cyl(0,-.36,2.06,2.09,.11,'Appliance Steel',18); b.box(-.09,.09,-.05,-.006,.98,1.06,'Appliance Steel'); b.M=M0
def kitchen_run(b,L_,items,upper=True,m='Gloss White',back='Oak',top='Counter Black',led=True,H_=.86):
    """base units along x against y=0, room -y ; items: dict of position -> kind"""
    b.box(-L_/2,L_/2,-.58,0,.10,H_-.04,m); b.box(-L_/2,L_/2,-.53,0,0,.10,'Panel Charcoal'); b.box(-L_/2,L_/2,-.61,0,H_-.04,H_,top); b.box(-L_/2,L_/2,-.012,0,H_,1.46,back)
    n=max(2,round(L_/.6))
    for i in range(n): x=-L_/2+L_*i/n; b.box(x+.003,x+L_/n-.003,-.598,-.58,.12,H_-.10,m); b.box(x+.003,x+L_/n-.003,-.60,-.585,H_-.085,H_-.075,'Appliance Steel')
    if led: b.box(-L_/2,L_/2,-.55,-.54,.085,.098,'Home LED')
    for x,k in items:
        if k=='hob':
            b.box(x-.38,x+.38,-.54,-.08,H_,H_+.012,'Appliance Black')
            for dx in(-.22,.0,.22): b.cyl(x+dx,-.30+(.1 if dx==0 else 0),H_+.012,H_+.03,.055,'Black Trim',16); [beam(b,(x+dx-.08*math.cos(t),-.30+(.1 if dx==0 else 0)-.08*math.sin(t),H_+.045),(x+dx+.08*math.cos(t),-.30+(.1 if dx==0 else 0)+.08*math.sin(t),H_+.045),.01,.01,'Black Trim') for t in(.78,2.35)]
            b.poly([(x-.38,-.02,1.58),(x+.38,-.02,1.58),(x+.38,-.42,1.86),(x-.38,-.42,1.86)][::-1],'Appliance Black'); b.box(x-.38,x+.38,-.42,0,1.86,1.96,'Appliance Black'); b.box(x-.14,x+.14,-.24,0,1.96,CH_-.02,'Appliance Black')
        if k=='sink': b.box(x-.36,x+.36,-.50,-.12,H_-.0,H_+.006,'Appliance Steel'); b.box(x-.16,x+.32,-.46,-.15,H_-.16,H_+.0065,'Appliance Steel',skip='t') ; b.box(x-.15,x+.31,-.45,-.16,H_-.155,H_-.15,'Panel Charcoal'); b.cyl(x+.08,-.08,H_,H_+.30,.014,'Appliance Steel',8); beam(b,(x+.08,-.08,H_+.30),(x+.08,-.24,H_+.27),.025,.025,'Appliance Steel')
    if upper:
        gaps=[(x-.42,x+.42) for x,k in items if k=='hob']; x=-L_/2; segs=[]
        for g0,g1 in sorted(gaps): segs.append((x,g0)); x=g1
        segs.append((x,L_/2))
        for a,c in segs:
            if c-a<.2: continue
            b.box(a,c,-.34,0,1.46,2.16,m); k=max(1,round((c-a)/.5)); [b.box(a+(c-a)*i/k+.003,a+(c-a)*(i+1)/k-.003,-.355,-.34,1.47,2.15,'Cabinet Glass' if (i+k)%3==0 else m) for i in range(k)]; b.box(a,c,-.10,-.07,1.445,1.458,'Home LED')
def fridge(b): b.box(-.45,.45,-.70,0,.03,1.80,'Appliance Black'); b.box(-.45,.45,-.715,-.70,.03,.78,'Appliance Black'); b.box(-.45,.45,-.715,-.70,.80,1.80,'Appliance Black'); b.box(-.004,.004,-.72,-.70,.03,1.8,'Panel Charcoal'); [b.box(s*.05-.012,s*.05+.012,-.75,-.72,1.0,1.6,'Appliance Steel') for s in(-1,1)]
def ovent(b): b.box(-.31,.31,-.60,0,0,2.16,'Gloss White'); b.box(-.29,.29,-.615,-.60,.72,1.28,'Appliance Steel'); b.box(-.24,.24,-.62,-.612,.78,1.12,'Appliance Black'); b.box(-.29,.29,-.615,-.60,1.32,1.68,'Appliance Steel'); b.box(-.25,.12,-.62,-.612,1.36,1.64,'Appliance Black')
def crockery(b,L_=1.7):
    b.box(-L_/2,L_/2,-.42,0,0,.86,'Gloss White'); b.box(-L_/2-.01,L_/2+.01,-.44,0,.86,.89,'Oak'); [b.box(-L_/2+L_*i/3+.004,-L_/2+L_*(i+1)/3-.004,-.435,-.42,.06,.84,'Gloss White') for i in range(3)]
    b.box(-L_/2,-L_/2+.03,-.34,0,.89,2.2,'Oak'); b.box(L_/2-.03,L_/2,-.34,0,.89,2.2,'Oak'); b.box(-L_/2,L_/2,-.34,0,2.17,2.2,'Oak'); b.box(-L_/2,L_/2,-.012,0,.89,2.2,'Mirror'); r=random.Random(5)
    for z in(1.28,1.62,1.92): b.box(-L_/2+.03,L_/2-.03,-.30,-.02,z,z+.012,'Cabinet Glass'); [b.cyl(x,-.16,z+.012,z+r.uniform(.09,.18),.022,'Cabinet Glass' if r.random()<.6 else 'Ceramic',10,r2=.034) for x in np.arange(-L_/2+.12,L_/2-.1,.13)]
    b.box(-L_/2+.04,L_/2-.04,-.30,-.28,2.15,2.165,'Home LED'); [b.cyl(x,-.2,.89,.89+.2,.036,'Leather Tan',12,r2=.02) for x in(-.4,-.25)]
exec(open(os.path.join(HERE,'flats2.py'),encoding='utf-8').read())
