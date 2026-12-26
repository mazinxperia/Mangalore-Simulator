# The NorthernSky City compound: podium, parking, ramps, gate, courts, gardens. Traced from the official master plan (metres, Tower A frame).
print('>> compound',flush=True)
cC=newcol('2 COMPOUND (inside the gate)',city,'COLOR_03'); c21=newcol('2.1 Podium and Paths',cC,'COLOR_03'); c22=newcol('2.2 Parking (two levels below)',cC,'COLOR_03'); c23=newcol('2.3 Main Gate and Entrance Road',cC,'COLOR_03'); c24=newcol('2.4 Ramps',cC,'COLOR_03'); c25=newcol('2.5 Courts, Skating, Play Area',cC,'COLOR_03'); c26=newcol('2.6 Garden Walls, Pergolas, Benches, Lamps',cC,'COLOR_03'); c27=newcol('2.7 Plants and Trees',cC,'COLOR_04')
def PB(): b=MB(); b.frame((0,0),(CO,SI),(-SI,CO)); return b
def W3(x,y,z=0.): X,Y=P2W(x,y); return (X,Y,z)
if 'Path Cream' not in bpy.data.materials: i=_LK.index('def mat_ground()') if '_LK' in globals() else 0; _LK=open(os.path.join(HERE,'looks.py'),encoding='utf-8').read(); i=_LK.index('def mat_ground()'); exec(_LK[i:_LK.index('def edge(')])
paint('Sage Wall',srgb(112,120,104),srgb(66,68,58),.4,bumps=.55,bevel=False,streak=1.5); paint('Sage Canopy',srgb(134,142,128),srgb(84,88,78),.3,bumps=.1,bevel=False); paint('Clubhouse White',srgb(232,228,218),srgb(120,112,98),.5,bumps=.45,streak=1.4); plain('Coping Stone',srgb(196,182,150),.7,bump=.15,var=.1); plain('Slate Strip',srgb(104,108,112),.55,bump=.12,var=.18); plain('Pergola Steel',srgb(74,88,98),.42,.5); plain('Bench Timber',srgb(122,58,42),.55,var=.2); plain('Bench Stone',srgb(206,204,194),.7,bump=.1); plain('Yellow Paint',srgb(212,164,50),.7); plain('White Paint Line',srgb(232,230,222),.7); plain('Pipe Red',srgb(196,34,26),.4); plain('Gate Blue',srgb(176,200,208),.45); plain('Slate Mortar',srgb(90,96,100),.8); plain('Boom Orange',srgb(214,82,36),.5); plain('Fence Green',srgb(98,116,96),.5,.3); plain('Goal White',srgb(236,236,232),.4); plain('Kerb Pink',srgb(178,120,108),.8,bump=.15,var=.15)
def mat_comp():
    def quick(n,c1,c2,s=.6,r=.85,bs=20,bd=.02,b_=.3):
        h=newmat(n); p=pos_(h); c=mixc(h,rng(h,noise(h,p,s,7,.65),.32,.68),c1,c2); surf(h,bsdf(h,Base_Color=c,Roughness=r,Normal=bump(h,noise(h,p,bs,3),b_,bd)))
    quick('Lawn',srgb(62,92,30),srgb(112,134,52),1.1,.95,30,.05,.8); quick('Planter Soil',srgb(120,62,36),srgb(156,88,54),2.,.95,14,.05,.8); quick('Ramp Concrete',srgb(146,124,116),srgb(176,152,142),.45,.8,12,.01); quick('Parking Floor',srgb(128,126,120),srgb(162,158,150),.3,.45,20,.004,.1); quick('Turf',srgb(38,98,44),srgb(58,122,52),2.5,.95,60,.03,.8); quick('Skating Concrete',srgb(206,190,164),srgb(190,174,150),.4,.5,20,.003,.1); quick('Acrylic Terracotta',srgb(176,92,72),srgb(188,104,82),.8,.7,60,.002,.1); quick('Acrylic Green',srgb(48,104,78),srgb(56,114,86),.8,.7,60,.002,.1); quick('Parking Ceiling',srgb(214,210,200),srgb(188,182,170),.3,.9,20,.01,.1)
    h=newmat('Entrance Pavers'); p=pos_(h); rot=h.n('ShaderNodeMapping',{'Vector':p,'Rotation':(0,0,math.radians(45))}).outputs[0]; br=h.n('ShaderNodeTexBrick',{'Vector':rot,'Color1':srgb(196,184,160),'Color2':srgb(172,160,140),'Mortar':srgb(110,100,86),'Scale':1.,'Mortar Size':.006,'Brick Width':.24,'Row Height':.12}); c=mixc(h,rng(h,noise(h,p,.25,6),.4,.7,0,.35),br.outputs[0],srgb(120,96,78)); surf(h,bsdf(h,Base_Color=c,Roughness=.85,Normal=bump(h,M_(h,'SUBTRACT',1,br.outputs[1]),.35,.008)))
    h=newmat('Slate Tiles'); uv=h.n('ShaderNodeUVMap').outputs[0]; p=pos_(h); br=h.n('ShaderNodeTexBrick',{'Vector':uv,'Color1':srgb(62,72,84),'Color2':srgb(96,106,114),'Mortar':srgb(36,40,44),'Scale':1.,'Mortar Size':.008,'Brick Width':.6,'Row Height':.4,'Bias':-.2},offset=0.); c=mixc(h,rng(h,noise(h,p,3.,6,.7),.4,.7,0,.5),br.outputs[0],srgb(120,108,90)); surf(h,bsdf(h,Base_Color=c,Roughness=.42,Normal=bump(h,M_(h,'ADD',M_(h,'SUBTRACT',1,br.outputs[1]),M_(h,'MULTIPLY',noise(h,p,9.,5),.6)),.5,.012)))
    h=newmat('Rubber Waves'); p=pos_(h); s=h.n('ShaderNodeSeparateXYZ',{0:h.n('ShaderNodeMapping',{'Vector':p,'Rotation':(0,0,math.radians(58))}).outputs[0]}).outputs; w=M_(h,'ADD',s[0],M_(h,'MULTIPLY',M_(h,'SINE',M_(h,'MULTIPLY',s[1],.62)),1.5)); k=M_(h,'FRACT',M_(h,'DIVIDE',w,15.)); cr=h.n('ShaderNodeValToRGB',{'Fac':k}); e=cr.color_ramp; e.interpolation='CONSTANT'
    cols=[(0,(66,74,72)),(.24,(196,88,80)),(.54,(128,48,48)),(.68,(54,142,168)),(.82,(44,62,110)),(.92,(66,74,72))]
    while len(e.elements)<len(cols): e.elements.new(.5)
    for i,(q,c) in enumerate(cols): e.elements[i].position=q; e.elements[i].color=srgb(*c)
    surf(h,bsdf(h,Base_Color=cr.outputs[0],Roughness=.9,Normal=bump(h,noise(h,p,120.,2),.4,.004)))
    h=newmat('Fence Mesh'); p=pos_(h); sx=h.n('ShaderNodeSeparateXYZ',{0:p}).outputs; a=M_(h,'ADD',M_(h,'ADD',sx[0],sx[1]),sx[2]); d=M_(h,'SUBTRACT',M_(h,'ADD',sx[0],sx[1]),sx[2]); g=lambda v:M_(h,'LESS_THAN',M_(h,'ABSOLUTE',M_(h,'SUBTRACT',M_(h,'FRACT',M_(h,'MULTIPLY',v,9.)),.5)),.06); m=M_(h,'MAXIMUM',g(a),g(d)); surf(h,h.n('ShaderNodeMixShader',{0:m,1:h.n('ShaderNodeBsdfTransparent').outputs[0],2:bsdf(h,Base_Color=srgb(120,132,118),Metallic=.5,Roughness=.5)}).outputs[0])
mat_comp(); [n_.inputs['Specular IOR Level'].__setattr__('default_value',.04) for n_ in bpy.data.materials['Parking Ceiling'].node_tree.nodes if n_.type=='BSDF_PRINCIPLED']; light('Parking Lamp',(.92,.97,1,1),450,'inside_lights',base=srgb(236,236,232)); light('Garden Lamp',(1,.80,.55,1),30,'street_lights',base=srgb(206,196,170))
# ------------------------------------------------------------------ helpers
def offset(P_,d):
    """move polygon outline inwards by d (counter clockwise polygon)"""
    o=[]; n=len(P_)
    for i in range(n):
        a,b_,c=np.array(P_[i-1],float),np.array(P_[i],float),np.array(P_[(i+1)%n],float); u=(b_-a)/np.hypot(*(b_-a)); v=(c-b_)/np.hypot(*(c-b_)); n1=np.array([-u[1],u[0]]);n2=np.array([-v[1],v[0]]); m=n1+n2; m=m/max(np.hypot(*m),1e-6); k=d/max(float(m@n1),.45); o.append(tuple(b_+m*k))
    return o
def ccw(P_): return P_ if sum(P_[i-1][0]*P_[i][1]-P_[i][0]*P_[i-1][1] for i in range(len(P_)))>0 else P_[::-1]
def catmull(P_,n=7,closed=False):
    P_=[np.array(p,float) for p in P_]; o=[]; m=len(P_); rng_=range(m if closed else m-1)
    for i in rng_:
        g=(lambda k:P_[k%m]) if closed else (lambda k:P_[min(max(k,0),m-1)]); p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        for k in range(n): t=k/n; o.append(tuple(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)))
    if not closed:o.append(tuple(P_[-1]))
    return o
def pstrip(P_,w,z,mat,c,name,zf=None,sk=None):
    q=np.array([P2W(*p) for p in P_]); zz=np.array(zf) if zf is not None else np.full(len(q),float(z)); V,F,uv=strip(q,w,zz)
    if sk:
        n0_=len(V); m_=len(q); V=np.vstack([V,V-np.array([0,0,sk])]); i=np.arange(m_-1); F=np.vstack([F,np.stack([i,i+1,i+1+n0_,i+n0_],1),np.stack([i+m_+1,i+m_,i+m_+n0_,i+m_+1+n0_],1)]); uv=np.vstack([uv,np.zeros((8*(m_-1),2))])
    return put(fmesh(name,V,F,[mat],uv=uv),c)
def flat(b,P_,z,mat): b.poly([(x,y,z) for x,y in ccw(P_)],mat)
# ------------------------------------------------------------------ podium outline
DECK=ccw([(-34,-4.6),(-34,3.6),(-45,3.9),(-45,30.8),(-38,30.8),(-38,33.2),(-15,33.2),(-15,29.2),(11.5,29.2),(11.5,25.6),(28.5,25.6),(29.3,16.8),(35,17.4),(59,17.4),(59,14.3),(69.3,14.3),(69.3,12.),(74.5,12.),(74.5,3.),(88,2.8),(94,.2),(101,-3.6),(104,-8),(125,-19.5),(146,-33),(163,-40.5),(178,-46.5),(195,-53.3),(191,-63),(177.2,-104.3),(150,-94.4),(130.5,-85.6),(121,-79),(117.5,-70.3),(107,-70.3),(107,-67.2),(95.2,-67.2),(95.2,-70.3),(68.3,-70.3),(68.3,-65.3),(54.8,-65.3),(54.8,-55),(44,-55),(38.8,-49),(38.8,-42),(20,-42),(20,-39.2),(15.4,-39.2),(15.4,-29),(-16,-29),(-20,-24.4),(-25.6,-23.8),(-25.6,-20.2),(-31,-18.4),(-31,-14.2),(-40,-14.2),(-40,-11.6),(-45,-11.6),(-45,-6.2),(-34,-6.2)])
OPENE={((-34,-4.6),(-34,3.6)),((-45,30.8),(-38,30.8))}                       # no wall where the ramp and clubhouse bridge arrive
b=PB(); flat(b,DECK,0.,'Grass Block Paving'); put(b.mesh('Podium Deck'),c21,'Podium Deck (grass paving)')
b=PB(); D2=offset(DECK,.02); b.poly([(x,y,-.55) for x,y in DECK[::-1]],'Parking Ceiling')
L1,L2=-3.55,-7.05
for p,q in zip(DECK,DECK[1:]+DECK[:1]):
    b.poly([(p[0],p[1],-1.15),(q[0],q[1],-1.15),(q[0],q[1],0),(p[0],p[1],0)],'Old Concrete')
    for z in(L1,): b.poly([(p[0],p[1],z-.45),(q[0],q[1],z-.45),(q[0],q[1],z+.85),(p[0],p[1],z+.85)],'Old Concrete'); b.poly([(q[0],q[1],z-.0),(p[0],p[1],z-.0),(p[0],p[1],z+.85),(q[0],q[1],z+.85)],'Parking Ceiling')
    b.poly([(p[0],p[1],-9.2),(q[0],q[1],-9.2),(q[0],q[1],L2+.5),(p[0],p[1],L2+.5)],'Old Concrete')
b.poly([(x,y,-1.15) for x,y in DECK[::-1]],'Parking Ceiling') if 0 else None
put(b.mesh('Podium Edge'),c21,'Podium Edge and Ceiling')
# parapet planter wall with rail
b=PB(); IN=offset(DECK,.28); IN2=offset(DECK,.14)
for i,(p,q) in enumerate(zip(DECK,DECK[1:]+DECK[:1])):
    if (p,q) in OPENE or (q,p) in OPENE: continue
    j=(i+1)%len(DECK); a,c=IN[i],IN[j]; h_=.52
    b.poly([(p[0],p[1],0),(q[0],q[1],0),(q[0],q[1],h_),(p[0],p[1],h_)],'Sage Wall'); b.poly([(c[0],c[1],0),(a[0],a[1],0),(a[0],a[1],h_),(c[0],c[1],h_)],'Sage Wall'); b.poly([(p[0],p[1],h_),(q[0],q[1],h_),(c[0],c[1],h_),(a[0],a[1],h_)],'Coping Stone')
    l=math.dist(p,q); m=max(1,round(l/1.9)); u,v=np.array(IN2[i]),np.array(IN2[j])
    for k in range(m): r_=u+(v-u)*k/m; b.box(r_[0]-.025,r_[0]+.025,r_[1]-.025,r_[1]+.025,h_,1.22,'Pergola Steel')
    for z in(.86,1.22): beam(b,(*u,z),(*v,z),.05,.045,'Pergola Steel')
put(b.mesh('Podium Wall'),c21,'Podium Boundary Wall and Rail')
# ------------------------------------------------------------------ paths
JA=catmull([(-32,0),(-31,8),(-27,15),(-20,20.3),(-12,22),(-4,22),(4,20.4),(12,20.6),(18,21.4),(24,19),(27.6,13),(28.6,6),(29.4,1),(33,-1.6),(40,-2),(50,-1.6),(60,-2),(68,-3.4),(76,-6),(84,-7.2),(92,-7),(98,-7.4),(104,-11),(114,-17.5),(124,-23.5),(134,-30),(143,-36),(152,-42),(161,-45.6),(170,-47.8),(177,-50.6),(181,-55.4),(182,-61),(179.6,-67),(177,-73),(174,-82),(170,-89.6),(163,-92.4),(155,-90.6),(145,-85),(136,-80),(129,-76.5),(124,-70.5),(118,-65),(109,-63),(102.6,-61.6),(99.4,-56),(98.6,-49),(97.6,-41),(95.6,-32),(94,-23),(94.4,-14),(97.6,-8.4)])
JB=catmull([(-32,0),(-31,-8),(-27,-15),(-20,-20.6),(-11,-23.4),(0,-23.8),(8,-22),(15,-21),(20.5,-22),(23.6,-26),(25,-31),(28.4,-36.4),(34,-38.4),(41,-37.6),(45.4,-33),(47,-26),(46,-18),(45.6,-11),(47.6,-6),(52,-2.6)]); JC=catmull([(41,-37.6),(48,-41),(54,-46),(62,-49),(72,-49.4),(82,-48.8),(91,-49.4),(96.4,-46.6)]); JD=catmull([(120,-66),(128,-60),(133,-52),(135.4,-44),(138,-34)])
for i,(q,w) in enumerate(((JA,5.4),(JB,5.0),(JC,4.6),(JD,4.4))): pstrip(q,w,.010+.002*i,'Path Cream',c21,f'Jogging Path {i+1} (cream concrete)')
TA=catmull([(-29.6,0),(-28.4,9),(-23.6,15.4),(-17,20.4),(-10,21.6),(-3,20.4),(4,21.6),(12,22),(19,20),(23.4,14),(26,7),(28,0),(33,-3.6),(41,-3.4),(50,-2.4),(58,-3.6),(66,-3.),(74,-3.4),(84,-5.6),(92,-6),(99,-10),(108,-15.4),(118,-19),(128,-25.6),(136,-33),(143,-38),(152,-40.8),(162,-44),(172,-47),(178.4,-52),(180.6,-58.6),(178,-67)]); TB=catmull([(-29.6,0),(-28,-10),(-22.4,-17),(-12.6,-21.8),(-2,-22.6),(8,-20.8),(14.6,-20.4),(21,-22.6),(25.4,-27.6),(28.4,-33.6),(33.6,-37),(40,-36.8),(44.6,-32),(45.8,-24),(44.4,-16),(46,-8),(50,-3.6)]); TC=catmull([(41,-37),(50,-43.4),(58,-48.6),(70,-50.4),(84,-49.8),(94,-48.6),(97.6,-43),(97.2,-35),(94.8,-27),(94.2,-19),(97,-11)]); TD=catmull([(94,-48.6),(99.8,-56),(102.4,-62),(110,-64),(117,-66.6),(123.6,-74),(131,-79.4),(140,-83),(150,-88.4)])
for i,q in enumerate((TA,TB,TC,TD)): pstrip(q,1.75,.022+.002*i,'Path Terracotta',c21,f'Cycling Path {i+1} (terracotta)')
b=PB()
for x0,x1,y0,y1 in [(-32.5,-20.9,y,y+1.25) for y in(-5.4,-2.4,.6,3.6)]+[(20.9,29.5,y,y+1.) for y in(-11,-6,4,10)]+[(41,49,y,y+1.) for y in(-31,-26,-21,-15,-9)]+[(91,103,-29.6,-28.2),(91,103,-32,-30.8)]+[(24,40,-29.4,-28.2),(24,41,-17,-15.8)]: b.box(x0,x1,y0,y1,0,.007,'Slate Strip',skip='b')
b.box(-34,-20.7,-4.6,3.6,0,.005,'Slate Strip',skip='b'); put(b.mesh('Slate Strips'),c21,'Slate Paving Strips')
# ------------------------------------------------------------------ parking levels
print('   parking',flush=True)
def inD(x,y,m=0.): return pip(np.asarray(x),np.asarray(y),offset(DECK,m) if m else DECK)
b=PB()
for z in(L1,L2): flat(b,offset(DECK,.12),z,'Parking Floor')
b.poly([(x,y,L1-.35) for x,y in offset(DECK,.12)[::-1]],'Parking Ceiling'); put(b.mesh('Parking Floors'),c22,'Parking Floors (upper and lower)')
gx_=np.arange(-41,196,8.2); gy_=np.arange(-101,34,8.2); CX_,CY_=np.meshgrid(gx_,gy_); ok=inD(CX_,CY_,1.1); b=PB(); COLS=[]
for x,y in zip(CX_[ok],CY_[ok]):
    COLS.append((x,y))
    for z0,z1 in((L2,L1-.35),(L1,-.55)): b.box(x-.25,x+.25,y-.45,y+.45,z0,z1,'White Paint',skip='tb'); b.box(x-.255,x+.255,y-.455,y+.455,z0+.0,z0+1.0,'Barrier Yellow Black' if 0 else 'Yellow Paint',skip='tb') if (x+y)%3<.9 else None
put(b.mesh('Parking Columns'),c22,'Parking Columns'); b=PB(); CARS=[]; rc=random.Random(12)
for z in(L1,L2):
    for x in gx_:
        yy=[y for y in gy_ if inD([x+4.1],[y+4.1],2.6)[0] and inD([x+4.1],[y],2.)[0]]
        for y in yy:
            row=int(round((y+101)/8.2))%3
            if row==1: continue                                                 # driving lane
            for k in range(3):
                cx=x+1.37+k*2.73; b.box(cx-1.37-.05,cx-1.37+.05,y+1.4,y+6.6,z,z+.006,'Yellow Paint',skip='b')
                if rc.random()<.46: CARS.append((cx,y+4.0,z+.01,rc.choice((90,90,-90))+rc.uniform(-2,2)))
            b.box(x+3.6,x+4.6,y+3.7,y+3.85,(z+3.0-.12),(z+3.0-.06),'Parking Lamp')
    for y in gy_[1::3]:
        xs=[x for x in np.arange(-44,196,2.) if inD([x],[y+2.],1.)[0]]
        s0=None
        for x in list(xs)+[1e9]:
            if s0 is None: s0=x;pv=x;continue
            if x-pv>2.1: beam(b,(s0,y+2.,z+2.78),(pv,y+2.,z+2.78),.11,.11,'Pipe Red'); s0=x
            pv=x
put(b.mesh('Parking Marks, Pipes, Lamps'),c22)
CARK=[VI[k] for k in('hatch','hatch','sedan','suv','suv','mpv')]
def carscatter(name,L_,c,view=True): 
    A=np.array(L_); return scatter(name,[W3(x,y,z) for x,y,z,_ in L_],np.radians(A[:,3]-40),np.ones(len(L_)),[CARK[int(abs(x*7+y*3))%6] for x,y,_,_ in L_],LV,c,view)
carscatter('Parked Cars (basement)',CARS,c22); print('   parked cars',len(CARS),flush=True)
# ------------------------------------------------------------------ ramps and drop-off
GZ=-6.45; RL_=np.array(catmull([(-103,24.4),(-96,20.2),(-88,16.4),(-80,13),(-73,9.6),(-67,6),(-61,2.6),(-54,.4),(-46,-.4),(-34,-.5)],6)); s_=np.r_[0,np.cumsum(np.hypot(*np.diff(RL_,axis=0).T))]; t_=np.clip((s_-6)/(s_[-1]-9),0,1); rz=GZ+(0.004-GZ)*(t_*t_*(3-2*t_)*.35+t_*.65)
pstrip(RL_,8.0,0,'Ramp Concrete',c24,'Ramp 1 - Up to Podium',rz,.5)
def wallstrip(P_,z0,z1,th,mat,cap,c,name,rail=True,lights=False):
    """wall following a line; z0,z1 arrays"""
    P_=np.array(P_); d=np.gradient(P_,axis=0); d/=np.hypot(*d.T)[:,None]; n=np.stack([-d[:,1],d[:,0]],1)*th/2; A,B=P_+n,P_-n; b=PB(); m=len(P_)
    for i in range(m-1):
        for Q,rv in((A,True),(B,False)):
            q=[(*Q[i],z0[i]),(*Q[i+1],z0[i+1]),(*Q[i+1],z1[i+1]),(*Q[i],z1[i])]; b.poly(q[::-1] if rv else q,mat)
        b.poly([(*B[i],z1[i]),(*B[i+1],z1[i+1]),(*A[i+1],z1[i+1]),(*A[i],z1[i])],cap)
        if rail:
            for h_ in(.45,.85): beam(b,(*P_[i],z1[i]+h_),(*P_[i+1],z1[i+1]+h_),.05,.05,'Pergola Steel')
            if i%2==0: b.box(P_[i][0]-.03,P_[i][0]+.03,P_[i][1]-.03,P_[i][1]+.03,z1[i],z1[i]+.87,'Pergola Steel')
    for i,q in((0,1),(m-1,0)): 
        p=[(*A[i],z0[i]),(*B[i],z0[i]),(*B[i],z1[i]),(*A[i],z1[i])]; b.poly(p[::-1] if q else p,mat)
    return put(b.mesh(name),c)
def side_of(P_,o): P_=np.array(P_); d=np.gradient(P_,axis=0); d/=np.hypot(*d.T)[:,None]; return P_+np.stack([-d[:,1],d[:,0]],1)*o
k=len(RL_); wallstrip(side_of(RL_,-4.15),np.full(k,-9.),rz+.55,.3,'Sage Wall','Coping Stone',c24,'Ramp 1 - Outer Wall',True)
def rampat(P_):
    """for points in plan metres: (distance to the left of ramp 1's middle line, ramp height there)"""
    P_=np.atleast_2d(P_); A,B=RL_[:-1],RL_[1:]; d=B-A; L2_=(d**2).sum(1); t=np.clip(((P_[:,None]-A)*d).sum(2)/L2_,0,1); q=A+t[...,None]*d; r=P_[:,None]-q; k=np.hypot(r[...,0],r[...,1]).argmin(1); n=np.arange(len(P_)); return (d[k,0]*r[n,k,1]-d[k,1]*r[n,k,0])/np.sqrt(L2_[k]),rz[k]+(rz[k+1]-rz[k])*t[n,k]
R4=np.array(catmull([(-73.5,9.9),(-69,13.4),(-64.4,17),(-59,18.8),(-52,19),(-45,19),(-40,19)],10)); s4=np.r_[0,np.cumsum(np.hypot(*np.diff(R4,axis=0).T))]; za=float(rampat(R4)[1][np.argmax(rampat(R4)[0]>4.)]); r4=za+(L1-za)*np.clip((s4-5)/(s4[-1]-11),0,1)+.012
def r4z(P_):
    """height of ramp 2: starts as part of ramp 1, then slowly becomes its own level"""
    o_,z=rampat(P_); w=np.clip((o_-3.9)/6.,0,1); w=w*w*(3-2*w); return z*(1-w)+r4*w
LT4,RT4=side_of(R4,3.3),side_of(R4,-3.3); iL,iR=int(np.argmax(rampat(LT4)[0]>4.15)),int(np.argmax(rampat(RT4)[0]>4.15)); LS=side_of(RL_,4.15)
NX_=12; G4=np.stack([side_of(R4,-3.3+6.6*k/NX_) for k in range(NX_+1)],1); Z4=np.stack([r4z(G4[:,k]) for k in range(NX_+1)],1); O4=np.stack([rampat(G4[:,k])[0] for k in range(NX_+1)],1)
Z4=Z4-np.where(O4<3.9,.012,0.); b=PB()
for i in range(len(R4)-1):
    for k in range(NX_):
        if O4[i:i+2,k:k+2].max()<3.4: continue
        q=[(*G4[i+a,k+c_],Z4[i+a,k+c_]) for a,c_ in((0,0),(1,0),(1,1),(0,1))]; b.poly(q[:3],'Ramp Concrete'); b.poly([q[0],q[2],q[3]],'Ramp Concrete')
put(b.mesh('Ramp 2'),c24,'Ramp 2 - To Upper Parking')
iA,iB=[int(np.argmin(np.hypot(*(LS-p).T))) for p in(LT4[iL],RT4[iR])]; PA_=np.vstack([LS[:iA],LT4[iL]]); PB_=np.vstack([RT4[iR],LS[iB+1:]])
wallstrip(PA_,np.full(len(PA_),-9.),np.r_[rz[:iA],rampat(LT4[iL])[1]]+.55,.3,'Sage Wall','Coping Stone',c24,'Ramp 1 - Inner Wall (lower)'); wallstrip(PB_,np.full(len(PB_),-9.),np.r_[rampat(RT4[iR])[1],rz[iB+1:]]+.55,.3,'Sage Wall','Coping Stone',c24,'Ramp 1 - Inner Wall (upper)')
for P_,i0,nm in((LT4,iL,'Left'),(RT4,iR,'Right')): e=(np.arange(len(R4))>=i0)&(R4[:,0]<-44.8); wallstrip(P_[e],np.full(e.sum(),-9.),(r4z(P_)+.57)[e],.28,'Sage Wall','Coping Stone',c24,f'Ramp 2 - {nm} Wall')
R3=np.array(catmull([(-100,29),(-93,26.4),(-86,23.6),(-79,21.6),(-72,22),(-64,24.4)],6)); pstrip(R3,8.4,GZ+.03,'Ramp Concrete',c24,'Clubhouse Drop-off Road',None,.5)
b=PB(); flat(b,[(-76,17.6),(-61,20.4),(-61,29.6),(-77,29.6)],GZ+.045,'Path Cream'); flat(b,[(-61,22.6),(-46,22.6),(-46,29.6),(-61,29.6)],GZ+.1,'Lawn')
flat(b,[(-62,14.8),(-46,15.4),(-46,4.4),(-54,4.6),(-60,7.),(-63.4,10.4)],-6.5,'Lawn'); put(b.mesh('Ramp Garden'),c24,'Clubhouse Forecourt and Sunken Garden')
b=PB(); 
for x,y in [(-71.5,3.2),(-70.4,5.2),(-69.2,7.4),(-68.2,9.4)][:0]: pass
def cone(b,x,y,z): b.box(x-.17,x+.17,y-.17,y+.17,z,z+.03,'Black Trim'); b.cyl(x,y,z+.03,z+.62,.13,'Boom Orange',10,r2=.03); b.cyl(x,y,z+.26,z+.38,.093,'Goal White',10,r2=.072)
for i in(26,28): 
    for o in(-1.5,.2,1.9): p=side_of(RL_,o)[i]; cone(b,p[0],p[1],rz[i])
put(b.mesh('Traffic Cones'),c24)
# ------------------------------------------------------------------ gate plaza, canopy, name wall
print('   gate',flush=True)
b=PB(); PZ=[(-138.6,26.6),(-130.6,38.),(-125.6,43.),(-117,47.6),(-104,38.6),(-95,32.4),(-97.6,18.6),(-104.4,18.4),(-108.4,23.6),(-109.8,13.),(-117.4,9.),(-123.,17.)]; b.prism(ccw(PZ),GZ-.6,GZ+.02,'Coping Stone',top='Entrance Pavers')
for t in np.linspace(.1,.9,7): 
    a=np.array((-124.8+17.6*t,38.8-11.9*t)); e=a+np.array((.555,.832))*7.5; q=np.array((.832,-.555))*.45; b.poly([(*(a-q),GZ+.03),(*(a+q),GZ+.03),(*(e+q),GZ+.03),(*(e-q),GZ+.03)],'Slate Strip')
put(b.mesh('Gate Plaza'),c23,'Gate Plaza Paving')
GU=np.array((.832,-.555)); GN=np.array((.555,.832)); GO=np.array((-127.6,36.7))                     # along canopy, inwards, left end
def GB(): b=PB(); M0=b.M.copy(); b.M=M0@Matrix(((GU[0],GN[0],0,GO[0]),(GU[1],GN[1],0,GO[1]),(0,0,1,GZ),(0,0,0,1))); return b
b=GB(); CW='Sage Canopy'
b.box(.6,22.6,-1.2,3.2,5.35,6.15,CW); b.box(.9,22.3,-.9,2.9,5.32,5.35,'Soffit'); b.box(19.2,20.6,-.6,2.4,0,5.35,CW); b.box(11.4,11.9,.6,1.2,0,5.35,CW); b.box(1.2,3.6,-.6,2.6,0,5.35,CW)
for s in(-1,1): 
    for d in(-1,1): beam(b,(11.65,.9,3.9),(11.65+s*1.15,.9+d*.9,5.35),.12,.12,CW)
for x in(5,8,14.5,17): b.cyl(x,1.,5.27,5.34,.12,'Garden Lamp',12)
b.box(3.6,5.2,-.2,2.2,0,2.7,CW); b.box(3.75,5.05,-.24,-.18,1.1,2.1,'Frame White'); b.poly([(3.85,-.25,1.2),(4.95,-.25,1.2),(4.95,-.25,2.),(3.85,-.25,2.)],'Window Glass')          # security cabin
b.box(5.21,5.25,.2,1.9,1.1,2.1,'Frame White'); b.poly([(5.26,.3,1.2),(5.26,1.8,1.2),(5.26,1.8,2.),(5.26,.3,2.)],'Window Glass')
for x0,x1,op in((5.6,8.3,0),(8.4,11.2,1),(12.2,15.4,1),(15.6,19.,0)):                       # blue sheet gates, partly open
    y=.9
    if op: M1=b.M.copy(); hx_=x0 if x0<12 else x1; b.M=b.M@Matrix.Translation((hx_,y,0))@Matrix.Rotation(math.radians(82 if x0<12 else -82),4,'Z')@Matrix.Translation((-hx_,-y,0))
    b.box(x0,x1,y-.03,y+.03,.16,1.95,'Gate Blue'); 
    for z in(.16,1.0,1.95): b.box(x0,x1,y-.05,y+.05,z-.03,z+.03,'Pergola Steel')
    for r_ in range(2):
        for i in range(int((x1-x0)/.42)): X=x0+.25+i*.42+(r_%2)*.21; b.cyl(X,y-.036,0,0,0,'Gate Blue',3,False) if 0 else b.poly([(X+math.cos(a*math.pi/3)*.13,y-.034,.38+r_*.24+math.sin(a*math.pi/3)*.13) for a in range(6)],'Pergola Steel'); b.poly([(X+math.cos(a*math.pi/3)*.13,y+.034,.38+r_*.24+math.sin(a*math.pi/3)*.13) for a in range(6)][::-1],'Pergola Steel')
    if op: b.M=M1
for x,dx in((6.1,4.6),(12.4,5.2)): b.box(x-.2,x+.2,3.6,3.95,0,1.05,'Boom Orange'); beam(b,(x,3.78,.95),(x+dx,3.78,.98),.09,.09,'Goal White'); [b.box(x+.5+i*.9,x+.95+i*.9,3.73,3.83,.905,1.03,'Pipe Red') for i in range(int(dx/.9)-0)]
put(b.mesh('Main Gate'),c23,'Main Gate - Canopy, Cabin and Gates')
b=GB(); fx0,fx1,fy0,fy1,fh=-.6,.3,-2.6,4.2,8.9                                            # tall perforated frame
def mesh_panel(b,o,u,v,W_,H_,s=.36):
    o,u,v=Vector(o),Vector(u),Vector(v); r_=s/math.sqrt(3); nx_1=int(W_/(1.5*r_)); ny_1=int(H_/s)
    for i in range(nx_1+1):
        for j in range(ny_1+1):
            c=o+u*(i*1.5*r_)+v*(j*s+(s/2 if i%2 else 0))
            for k in range(3): a0,a1=k*math.pi/3,(k+1)*math.pi/3; beam(b,c+u*math.cos(a0)*r_+v*math.sin(a0)*r_,c+u*math.cos(a1)*r_+v*math.sin(a1)*r_,.05,.05,'Screen White')
for y in(fy0,fy1): mesh_panel(b,(fx0-1.2,y,.1),(1,0,0),(0,0,1),2.2,fh-.2)
mesh_panel(b,(fx0-1.2,fy0,fh),(1,0,0),(0,1,0),2.2,fy1-fy0)
for y in(fy0,fy1):
    for x in(fx0-1.3,fx0+1.15): b.box(x-.07,x+.07,y-.07,y+.07,0,fh,'Screen White')
for x in(fx0-1.3,fx0+1.15): b.box(x-.07,x+.07,fy0,fy1,fh-.07,fh+.07,'Screen White')
put(b.mesh('Gate Mesh Frame'),c23,'Gate - Tall Honeycomb Frame')
b=GB(); b.box(20.6,31.5,-1.0,-.55,0,3.75,'Slate Tiles'); nw=b.mesh('Name Wall'); u=nw.uv_layers.new(name='UV'); Mi=b.M.inverted()
for l in nw.loops: v=Mi@nw.vertices[l.vertex_index].co; u.data[l.index].uv=(v.x+v.y,v.z)
put(nw,c23,'Name Wall (slate tiles)'); b=GB(); b.box(31.5,41,-.9,-.6,0,2.35,'Old Concrete'); b.box(20.2,33.,-3.0,-1.0,-.3,.22,'Planter Soil'); b.box(20.1,33.1,-3.1,-3.0,-.3,.28,'Coping Stone'); put(b.mesh('Wall beside Name'),c23,'Wall and Flower Bed beside the Name')
plain('Letter Silver',srgb(236,238,240),.3,.25); light('Letter Blue',(.12,.30,1,1),2.2,'facade_lights',base=srgb(26,64,176))
GM=lambda x,y,z:b.M@Vector((x,y,z)); nrm=(b.M.to_3x3()@Vector((0,-1,0)))
b=GB(); FB='C:/Windows/Fonts/bahnschrift.ttf'
for txt,sz,x,z,m in(('NORTHERN',1.02,24.75,2.30,'Letter Silver'),('SKY',1.02,28.75,2.30,'Letter Blue'),('CITY',.92,28.7,1.18,'Letter Blue')):
    me=text_mesh(txt,sz,.05,m,FB,f'Name {txt}'); put(me,c23,f'Name Sign - {txt}').matrix_world=face_mat(GM(x,-1.10,z),nrm)
b=GB()
for i in range(3): 
    for s in(1,-1): z=1.75+i*.26; b.box(21.75-.45 if s<0 else 21.75,21.75 if s<0 else 21.75+.45,-1.12,-1.02,z,z+.001,'Letter Blue') if 0 else b.poly([(21.75,-1.1,z+.42),(21.75+s*.5,-1.1,z+.12),(21.75+s*.5,-1.1,z),(21.75,-1.1,z+.28)][::s],'Letter Blue')
put(b.mesh('Name Logo'),c23,'Name Sign - Logo')
# entrance road from the highway
ER=np.array(ENTRY)[4:]; ERZ=np.maximum(Gz(*np.array([P2W(*p) for p in ER]).T),Tz(*np.array([P2W(*p) for p in ER]).T))+.12; ERZ=np.where(ER[:,0]>-119,np.maximum(ERZ,GZ+.0),ERZ); ERZ[-4:]=GZ+.02
pstrip(ER,7.0,0,'Entrance Pavers',c23,'Entrance Road (cream pavers)',ERZ,.6); EL=side_of(ER,-4.35); pstrip(EL,1.7,0,'Kerb Pink',c23,'Entrance Footpath (pink)',ERZ+.16,.8); pstrip(side_of(ER,-3.52),.16,0,'Bench Stone',c23,'Entrance Kerb Right',ERZ+.17); pstrip(side_of(ER,3.55),.16,0,'Bench Stone',c23,'Entrance Kerb Left',ERZ+.14); pstrip(ER,.12,0,'Yellow Paint',c23,'Entrance Centre Line',ERZ+.012)
h=newmat('Corrugated Sheet'); s=h.n('ShaderNodeSeparateXYZ',{0:h.n('ShaderNodeUVMap').outputs[0]}).outputs; surf(h,bsdf(h,Base_Color=mixc(h,rng(h,noise(h,pos_(h),1.2,6,.7),.45,.72),srgb(168,172,172),srgb(120,96,78)),Metallic=.6,Roughness=.5,Normal=bump(h,M_(h,'SINE',M_(h,'MULTIPLY',s[0],52.)),.8,.02)))
def sheetfence(P_,z,H_,c,name,mat='Corrugated Sheet'):
    q=np.array([P2W(*p) for p in P_]); L_=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; m=len(q); V=np.vstack([np.c_[q,z],np.c_[q,z+H_]]); i=np.arange(m-1); F=np.stack([i,i+1,i+1+m,i+m],1); uv=np.stack([np.stack([L_[i],0*L_[i]],1),np.stack([L_[i+1],0*L_[i]],1),np.stack([L_[i+1],0*L_[i]+H_],1),np.stack([L_[i],0*L_[i]+H_],1)],1).reshape(-1,2); return put(fmesh(name,V,F,[mat],uv=uv),c)
n0=len(ER); sheetfence(side_of(ER,8.2)[6:-24],ERZ[6:-24]-.3,2.2,c23,'Sheet Fence along Entrance Road')
exec(open(os.path.join(HERE,'compound2.py'),encoding='utf-8').read())
