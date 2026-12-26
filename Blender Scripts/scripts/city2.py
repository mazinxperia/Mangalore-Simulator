# Buildings, trees and street lights of the real map. Shares variables with build_city.py
print('>> city: buildings',flush=True)
random.seed(5); RB=random.Random(5)
HAND=[(-188,-12,24)]                                                       # places that get their own hand-made model
WALLC=[(236,228,206),(240,238,232),(232,214,170),(226,196,170),(206,214,196),(196,208,216),(222,216,204),(214,202,184),(238,222,190),(200,196,190),(226,184,160),(244,240,226)]
ROOFC=[(178,172,160),(196,192,184),(150,146,138),(206,200,186),(164,150,134)]
TILEC=[(158,74,48),(172,84,54),(142,62,42),(150,80,58),(180,98,68)]; SHEETC=[(156,64,50),(70,104,140),(120,140,120),(168,170,170),(146,70,56)]
def obb(P):
    best=None
    for i in range(len(P)):
        d=P[(i+1)%len(P)]-P[i]; L_=math.hypot(*d)
        if L_<.5: continue
        d=d/L_; n=np.array([-d[1],d[0]]); a=P@d;b_=P@n; A=(a.max()-a.min())*(b_.max()-b_.min())
        if best is None or A<best[0]: best=(A,d,n,a.min(),a.max(),b_.min(),b_.max())
    return best
class BM_:
    def __init__(s): s.V=[];s.F=[];s.mi=[];s.uv=[];s.col=[];s.sd=[]
    def face(s,pts,m,uv,c,sd): n=len(s.V); s.V+=pts; s.F.append(range(n,n+len(pts))); s.mi.append(m); s.uv+=uv; s.col.append(c); s.sd.append(sd)
grp={'near':BM_(),'mid':BM_(),'far':BM_()}; tanks=[]; nb=0; TILED=0
FLAT=lambda pts:[(p[0],p[1]) for p in pts]
SPECIAL={'Vishwas Heights':((70,74,82),1.0),'Indiana':((238,238,236),.6)}
VH=[(-482,694)]
CEN=np.array([np.mean(o['p'],0) for o in BLD]); BAD=pip(CEN[:,0],CEN[:,1],SITE)|nearEntry(CEN[:,0],CEN[:,1],7.)|onMain(CEN[:,0],CEN[:,1],-2.5)|pip(CEN[:,0],CEN[:,1],RIV)
for bi,o in enumerate(BLD):
    P=np.array(o['p'],float); c=CEN[bi]; R=math.hypot(*c)
    if BAD[bi] or any(math.hypot(c[0]-x,c[1]-y)<r for x,y,r in HAND): continue
    g='near' if R<900 else 'mid' if R<1900 else 'far'; B=grp[g]; h=o['h']; a=o['a']; r=RB.random(); zz=Gz(P[:,0],P[:,1]); zg=float(zz.mean()); zb=float(zz.min())-.8; nb+=1
    tile=(h<8.5 and a<330 and (r<.62 if o['r']>.60 else r<.30)); sheet=(not tile) and a>260 and h<9 and r>.55
    col=[v*(.9+.14*RB.random()) for v in RB.choice(WALLC)]; st=0. if h<12 else RB.choice((.1,.25,.45,.8)) if h<30 else RB.choice((.15,.3,.45))
    if math.hypot(c[0]+475,c[1]-690)<42 and a>700: col,st=(74,78,88),1.
    if h>40 and R>400: h=min(h,130)
    cw_=(*srgb(*[min(255,v) for v in col])[:3],st); sd=RB.random()*97; top=zg+h; flat=not(tile or sheet); par=.9 if flat and R<1900 else 0.
    nf=max(1,round(h/3.1)); vt=lambda z:(z-zg)/h*nf
    for p,q in zip(P,np.roll(P,-1,0)):
        l=math.dist(p,q); n=max(1,round(l/3.3)); u0,u1=(0,n) if l>1.7 else (0,0.)
        B.face([(p[0],p[1],zb),(q[0],q[1],zb),(q[0],q[1],top+par),(p[0],p[1],top+par)],0,[(u0,min(vt(zb),-.001) if 0 else vt(zb)),(u1,vt(zb)),(u1,vt(top)+(par and .12)),(u0,vt(top)+(par and .12))],cw_,sd)
        if par and R<900: B.face([(q[0],q[1],top),(p[0],p[1],top),(p[0],p[1],top+par),(q[0],q[1],top+par)],1,[(0,0)]*4,cw_,sd)
    if flat:
        rc=(*srgb(*RB.choice(ROOFC))[:3],1); B.face([(x,y,top) for x,y in P],1,[(0,0)]*len(P),rc,sd)
        if a>85 and R<1900:
            bx=obb(P)
            if bx:
                _,d,n,a0,a1,b0,b1=bx; am=a0+(a1-a0)*RB.choice((.28,.7)); bm=b0+(b1-b0)*RB.choice((.32,.66)); w=min(1.9,(a1-a0)*.18); e=min(1.6,(b1-b0)*.2); q=[d*(am+s*w)+n*(bm+t*e) for s,t in((-1,-1),(1,-1),(1,1),(-1,1))]
                for i in range(4): p1,p2=q[i],q[(i+1)%4]; B.face([(p1[0],p1[1],top),(p2[0],p2[1],top),(p2[0],p2[1],top+2.5),(p1[0],p1[1],top+2.5)],0,[(0,0)]*4,cw_,sd)
                B.face([(p[0],p[1],top+2.5) for p in q],1,[(0,0)]*4,rc,sd); 
                if R<1300 and RB.random()<.8: tk=d*(am)+n*(bm); tanks.append((tk[0],tk[1],top+2.5,RB.choice((0,0,1,2)),RB.uniform(.8,1.15)))
    else:
        bx=obb(P); _,d,n,a0,a1,b0,b1=bx; ov=.55 if tile else .4
        if (b1-b0)>(a1-a0): d,n,a0,a1,b0,b1=n,-d,b0,b1,-a1,-a0
        a0-=ov;a1+=ov;b0-=ov;b1+=ov; hb=(b1-b0)/2; pitch=.52 if tile else .22; rh=hb*pitch; hip=min(hb*.9,(a1-a0)*.42) if tile and RB.random()<.7 else 0.
        mp=lambda s,t,z:(float(d[0]*s+n[0]*t),float(d[1]*s+n[1]*t),z); bm=(b0+b1)/2; ze=top-ov*pitch; rc=(*srgb(*RB.choice(TILEC if tile else SHEETC))[:3],1); m=2; sl_=math.hypot(hb,rh)
        A,Bb,C,D=mp(a0,b0,ze),mp(a1,b0,ze),mp(a1,b1,ze),mp(a0,b1,ze); R0_,R1_=mp(a0+hip,bm,ze+rh),mp(a1-hip,bm,ze+rh); ln=a1-a0
        B.face([A,Bb,R1_,R0_],m,[(0,0),(ln,0),(ln-hip,sl_),(hip,sl_)],rc,sd); B.face([C,D,R0_,R1_],m,[(0,0),(ln,0),(ln-hip,sl_),(hip,sl_)],rc,sd)
        gm=(m,rc) if hip else (0,cw_)
        B.face([Bb,C,R1_],gm[0],[(0,0),(2*hb,0),(hb,sl_)] if hip else [(0,0)]*3,gm[1],sd); B.face([D,A,R0_],gm[0],[(0,0),(2*hb,0),(hb,sl_)] if hip else [(0,0)]*3,gm[1],sd); B.face([D,C,Bb,A],1,[(0,0)]*4,cw_,sd); TILED+=tile
for k,nm in(('near','Buildings within 900 m'),('mid','Buildings 900 m to 1.9 km'),('far','Buildings 1.9 to 3 km')):
    B=grp[k]; put(fmesh(nm,B.V,B.F,['Building Walls','Roof Flat','Roof Tiles'],B.mi,B.uv,B.col,B.sd),c34)
print('   buildings',nb,'tiled',TILED,'tanks',len(tanks),flush=True)
# ------------------------------------------------------------------ scatter tool (one object, thousands of light copies)
ASSET=newcol('9 PARTS LIBRARY (hidden, do not delete)',sc.collection,'COLOR_08')
def library(name,meshes,rot=None):
    c=bpy.data.collections.new(name); ASSET.children.link(c)
    for i,m in enumerate(meshes): o=bpy.data.objects.new(f'{name} {i:02d} {m.name}',m); c.objects.link(o)
    return c
def scatter(name,pts,rot,scale,kind,lib,coll,view=True,sxy=None):
    """pts (n,3); rot, scale, kind arrays; lib = library collection"""
    n=len(pts); me=bpy.data.meshes.new(name+' points'); me.vertices.add(n); me.vertices.foreach_set('co',np.asarray(pts,np.float32).ravel())
    for nm,t,v in(('rot','FLOAT',rot),('scl','FLOAT',scale),('kind','INT',kind)): a=me.attributes.new(nm,t,'POINT'); a.data.foreach_set('value',np.asarray(v,np.float32 if t=='FLOAT' else np.int32))
    me.update(); o=put(me,coll,name)
    ng=bpy.data.node_groups.new('Place '+name,'GeometryNodeTree'); ng.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N_=ng.nodes; L_=ng.links
    gi=N_.new('NodeGroupInput'); go=N_.new('NodeGroupOutput'); ip=N_.new('GeometryNodeInstanceOnPoints'); ci=N_.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=lib; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
    def at_(nm,t): a=N_.new('GeometryNodeInputNamedAttribute'); a.data_type=t; a.inputs['Name'].default_value=nm; return next(s for s in a.outputs if s.enabled and s.name=='Attribute')
    cb=N_.new('ShaderNodeCombineXYZ'); L_.new(at_('rot','FLOAT'),cb.inputs[2]); e2=N_.new('FunctionNodeEulerToRotation'); L_.new(cb.outputs[0],e2.inputs[0]); L_.new(gi.outputs[0],ip.inputs['Points']); L_.new(ci.outputs[0],ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value=True; L_.new(at_('kind','INT'),ip.inputs['Instance Index']); L_.new(e2.outputs[0],ip.inputs['Rotation']); L_.new(at_('scl','FLOAT'),ip.inputs['Scale']); L_.new(ip.outputs[0],go.inputs[0])
    md=o.modifiers.new('Place copies','NODES'); md.node_group=ng; md.show_viewport=view; return o
plain('Tank Black',srgb(26,26,28),.5); plain('Tank Yellow',srgb(214,150,40),.5); plain('Tank Blue',srgb(40,92,150),.5); plain('Tank White',srgb(222,222,216),.5)
def tank(m):
    b=MB()
    for a in(-.6,.6):
        for c in(-.6,.6): b.box(a-.05,a+.05,c-.05,c+.05,0,.5,'Dark Metal')
    b.cyl(0,0,.5,1.55,.68,m,14); b.cyl(0,0,1.55,1.75,.68,m,14,r2=.25); return b.mesh('Water '+m)
LT=library('Water Tanks',[tank('Tank Black'),tank('Tank Yellow'),tank('Tank White')]); t=np.array(tanks); scatter('Roof Water Tanks',t[:,:3],t[:,0]*7%6.28,t[:,4],t[:,3].astype(int),LT,c34)
# ------------------------------------------------------------------ trees
print('>> city: trees',flush=True)
def palm_light(name,h,seed,fr=13):
    b=MB(); rr=random.Random(seed); ph=rr.uniform(0,6.28); lean=h*rr.uniform(.06,.2); T_=[(Vector((math.cos(ph)*lean*(i/4)**1.8,math.sin(ph)*lean*(i/4)**1.8,h*i/4)),.2-.10*i/4) for i in range(5)]
    for (p,r),(q,s) in zip(T_,T_[1:]):
        for k in range(5): a,c=k*1.2566,(k+1)*1.2566; b.poly([tuple(p+Vector((math.cos(a)*r,math.sin(a)*r,0))),tuple(p+Vector((math.cos(c)*r,math.sin(c)*r,0))),tuple(q+Vector((math.cos(c)*s,math.sin(c)*s,0))),tuple(q+Vector((math.cos(a)*s,math.sin(a)*s,0)))],'Palm Trunk')
    top=T_[-1][0]
    for i in range(fr):
        a=i*2.399; el=1.1-1.7*(i/fr)**.9; ln=rr.uniform(3.9,4.8); P=[top]; d=Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el))); m='Palm Old' if i>fr-2 else 'Palm Leaf'; sd=Vector((-math.sin(a),math.cos(a),0))
        for k in range(5): d=(d+Vector((0,0,-.27))).normalized(); P.append(P[-1]+d*ln/5)
        for k in range(5):
            f=(P[k+1]-P[k])
            for s in(1,-1):
                for j in(0,.5):
                    p=P[k]+f*j; w=(.95 if 0<k<4 else .55)*rr.uniform(.85,1.15); b.poly([tuple(p),tuple(p+f*.36),tuple(p+f*.62+sd*s*w+Vector((0,0,-.42*w))),tuple(p+f*.34+sd*s*w*.9+Vector((0,0,-.45*w)))],m)
    return b.mesh(name)
def canopy2(name,h,rad,n,seed,lf=.75,flat=.72,mats=('Leaf Dark','Leaf Light')):
    b=MB(); rr=random.Random(seed); b.cyl(0,0,0,h*.6,.24,'Bark',6,r2=.13); bl=[]
    for i in range(8): a=i*2.4; r=rad*rr.uniform(.3,.72) if i else 0; bl.append((Vector((math.cos(a)*r,math.sin(a)*r,h*rr.uniform(.6,.84))),rad*rr.uniform(.38,.54)))
    for i in range(n):
        c,r=rr.choice(bl); u=rr.uniform(-.5,1); a=rr.uniform(0,6.283); s=math.sqrt(1-u*u); v=Vector((s*math.cos(a),s*math.sin(a),u*flat)); leafq(b,c+v*r*rr.uniform(.72,1),v+Vector((rr.uniform(-.8,.8),rr.uniform(-.8,.8),rr.uniform(-.5,.4))),Vector((rr.uniform(-.4,.4),rr.uniform(-.4,.4),1)),lf*rr.uniform(.7,1.3),lf*.62,mats[rr.random()<.33])
    return b.mesh(name)
exec(open(os.path.join(HERE,'plants.py'),encoding='utf-8').read())
HI=[coconut(f'Coconut Palm {c}',h,i,20) for i,(c,h) in enumerate(zip('ABC',(11,13.5,16)))]
LO=[palm_light(f'Light Palm {c}',h,20+i) for i,(c,h) in enumerate(zip('ABC',(11,13.5,16)))]
MT=[canopy2('Mango Tree',9,4.2,900,1),canopy2('Jackfruit Tree',11,4.0,900,2,flat=.95),canopy2('Rain Tree',11,7.4,1300,3,.8,.42),canopy2('Small Tree',6,2.6,520,4,.6)]
HOLD=0; LTREE=library('Trees',HI+LO+MT)                                             # 0-2 palms, 3-5 light palms, 6-9 leafy
_t=np.load(MD+'/trees2.npz'); tx,ty,th,tf_=[_t[k].astype(float) for k in('x','y','h','fill')]; r_=np.random.default_rng(9); R=np.hypot(tx,ty)
k=~pip(tx,ty,SITE)&~onMain(tx,ty,5.5)&(R<3080)&~nearEntry(tx,ty,5.6)
for x,y,q in HAND+NOTREE: k&=np.hypot(tx-x,ty-y)>q
if river: k&=~pip(tx,ty,RIV)
tx,ty,th,tf_,R=[a[k] for a in(tx,ty,th,tf_,R)]; n=len(tx); u=r_.random(n); pal=np.where(tf_>0,u<.74,(th>8.5)&(u<.55))
ph=np.where(pal,r_.integers(0,3,n),0); near=R<330; kind=np.where(pal,ph+np.where(near,0,3),np.where(th>15,8,np.where(th>10,np.where(u*7%1<.5,7,8),np.where(th>6.5,6,9)))); base=np.array([11,13.5,16,11,13.5,16,9,11,11,6.])[kind]; scl=np.clip(th/base,.55,1.45)*r_.uniform(.92,1.1,n); scl=np.where((kind==8),np.clip(scl,.6,1.15),scl)
z=Tz(tx,ty)-.08; pts=np.stack([tx,ty,z],1); ro=r_.uniform(0,6.283,n)
for nm,m,vw in(('Trees near home (0 to 330 m)',R<330,False),('Trees 330 m to 1.2 km',(R>=330)&(R<1200),False),('Trees 1.2 to 3 km',R>=1200,False)): scatter(nm,pts[m],ro[m],scl[m],kind[m],LTREE,c36,vw)
print('   trees',n,'near',int(near.sum()),flush=True)
# ------------------------------------------------------------------ highway lights, street lights, power poles
def streetlight(two,LS=1):
    b=MB(); b.cyl(0,0,0,9.4,.10,'Galvanised',8,r2=.055)
    for s in((1,-1) if two else (1,)): beam(b,(0,0,9.2),(s*2.1,0,9.75),.07,.07,'Galvanised'); b.box(s*2.0 if s>0 else -2.7,2.7 if s>0 else -2.0,-.14,.14,9.70,9.80,'Dark Metal'); b.poly([(s*2.05,-.11,9.69),(s*2.05,.11,9.69),(s*2.65,.11,9.69),(s*2.65,-.11,9.69)][::s],'Street Lamp')
    return b.mesh('Highway Light' if two else 'Street Light')
def pole():
    b=MB(); b.box(-.10,.10,-.08,.08,0,8.6,'Pole Concrete')
    for z,w in((8.3,1.0),(7.6,.8)):
        b.box(-w,w,-.05,.05,z,z+.09,'Dark Metal')
        for x in(-w+.08,-w/2.2,w/2.2,w-.08): b.cyl(x,0,z+.09,z+.27,.045,'Pot White',6)
    b.cyl(.16,.0,2.2,2.6,.16,'Cable Black',10); return b.mesh('Power Pole')
LL=library('Lights and Poles',[streetlight(True),streetlight(False),pole()])
P_=[];Ro=[];Kd=[]
for y in np.arange(-2360,2050,32.):
    x=float(interp(y,hy,hc)); P_.append((x,y,float(interp(y,hy,hz))+.2)); Ro.append(math.atan2(float(interp(y,hy,ny)),float(interp(y,hy,nx)))); Kd.append(0)
scatter('Highway Lights',P_,Ro,np.ones(len(P_)),Kd,LL,c37)
P2=[];R2=[];K2=[];WIRE=MB(); 
def wires(a,c,rot_a,rot_c):
    for dx,z in((-.92,8.57),(0-.45,8.57),(.45,8.57),(.92,8.57),(-.7,7.87),(.7,7.87)):
        A=Vector((a[0]+math.cos(rot_a)*dx,a[1]+math.sin(rot_a)*dx,a[2]+z)); C=Vector((c[0]+math.cos(rot_c)*dx,c[1]+math.sin(rot_c)*dx,c[2]+z)); L_=(C-A).length; q=[A.lerp(C,t/6)-Vector((0,0,4*L_*.018*(t/6)*(1-t/6))) for t in range(7)]
        for p,q_ in zip(q,q[1:]): w=Vector((0,0,.022)); WIRE.poly([tuple(p-w),tuple(q_-w),tuple(q_+w),tuple(p+w)],'Cable Black')
RL=random.Random(3)
for r in LN['roads']:
    if r['c'] not in('residential','unclassified','tertiary','secondary','primary','living_street','service') or r['w']<3: continue
    p=resample(r['p'],1e9 if 0 else 34.); L_=sum(poly_len(r['p'])); 
    if L_<40 or min(math.hypot(*q) for q in p)>1300: continue
    prev=None; 
    for i,(a,c) in enumerate(zip(p,p[1:])):
        dx,dy=c[0]-a[0],c[1]-a[1]; D_=math.hypot(dx,dy)
        if D_<14: continue
        nx_1,ny_1=dy/D_,-dx/D_; o=r['w']/2+1.1; q=(a[0]+nx_1*o,a[1]+ny_1*o)
        if pip([q[0]],[q[1]],SITE)[0] or onMain(q[0],q[1],0) or nearEntry(q[0],q[1],16.): prev=None; continue
        q=(*q,float(Tz(*q))-.1); ro_=math.atan2(ny_1,nx_1); lamp=(i%2==0) and math.hypot(*q[:2])<1300; P2.append(q);R2.append(ro_);K2.append(2)
        if lamp: P2.append((q[0]-nx_1*.02,q[1]-ny_1*.02,q[2]));R2.append(ro_+math.pi);K2.append(1)
        if prev and math.hypot(q[0],q[1])<750 and math.dist(prev[0],q)<48: wires(prev[0],q,prev[1],ro_)
        prev=(q,ro_)
scatter('Street Lights and Power Poles',P2,R2,np.where(np.array(K2)==1,.78,1.),K2,LL,c37); WIRE.v and put(WIRE.mesh('Power Cables'),c37)
# ------------------------------------------------------------------ place names (only visible while working, never in pictures)
cN_=newcol('3.8 Place Names (not in pictures)',cMap,'COLOR_08'); plain('Label Yellow',(1,.75,.05,1),.6)
LBL=[('Pumpwell Flyover / Mahaveera Circle',(-490,612)),('Indiana Hospital',(-240,438)),('Father Muller Hospital',(-764,371)),('Mangaluru Junction Station',(1149,321)),('Netravati Bridge',(-930,-2700)),('Netravati Railway Bridge',(-1290,-2700)),('Nanthoor Circle',(-480,2230)),('NH75 to Bengaluru',(600,640)),('Vishwas Heights',(-475,690)),('Highland Hospital',(-1516,296)),('Mangaluru Central',(-2740,-60))]
for t_,(x,y) in LBL:
    me=text_mesh(t_,26 if math.hypot(x,y)<1000 else 60,0,'Label Yellow',BOLD); o=put(me,cN_,'Name - '+t_); o.matrix_world=Matrix.Translation((x,y,float(Gz(x,y))+(55 if math.hypot(x,y)<1000 else 90)))@Matrix.Rotation(math.radians(90),4,'X'); o.hide_render=True
