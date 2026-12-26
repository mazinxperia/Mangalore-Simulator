# Rooms: real cloth, wood and leather, clean inside walls, proper parking concrete, soft daylight through the windows
say('rooms')
def room(name,t,size,tint=None,amount=.85,rough=.6,rv=.35,bump=.5,dist=.002,sheen=0.,coat=0.,spec=.4,world=False,var=.06,wrinkle=0.,trans=0.):
    """photo texture for things inside; tint keeps the old colour and takes only the weave or the grain"""
    m=bpy.data.materials.get(name)
    if not m: print('   no',name); return
    g=G(m,True)
    if not world: g._p=g.n('ShaderNodeTexCoord').outputs['Object']
    tx=lambda k:g.tex(t,k,g.sc(1/size)); d=tx('Diffuse')
    if tint is not None: c=g.v('MULTIPLY',tuple(tint[:3]),g.mix(amount,(1,1,1,1),g.v('MULTIPLY',d,tuple(1/np.maximum(tmean(t),.01)))))
    else: c=d
    if var: c=g.v('SCALE',c,s=g.rng(g.noise(1.7,4),.3,.7,1-var,1+var))
    h=tx('Displacement'); nr=g.bump(h,bump,dist)
    if wrinkle: nr=g.bump(g.noise(5.,4,.5,.8),wrinkle,.02,nr)
    s=g.bsdf(Base_Color=c,Roughness=g.m('ADD',g.mul(g.m('SUBTRACT',tx('Rough'),.5),rv),rough,True),Specular_IOR_Level=spec,Normal=nr,Sheen_Weight=sheen,Coat_Weight=coat,Coat_Roughness=.12)
    if trans: s=g.n('ShaderNodeMixShader',{0:trans,1:s,2:g.n('ShaderNodeBsdfTranslucent',{'Color':c}).outputs[0]}).outputs[0]
    return g.surf(s,avg=tuple(tint[:3]) if tint is not None else tuple(tmean(t)))
S_=lambda r,g_,b:srgb(r,g_,b)[:3]
room('Walnut','walnut_veneer_02',1.1,rough=.42,coat=.15); room('Walnut Flat','walnut_veneer_02',1.1,rough=.42,coat=.15); room('Oak','oak_veneer_01',1.1,rough=.45,coat=.1); room('Wenge','dark_wood',1.1,S_(56,40,32),.8,rough=.45); room('Door Dark','walnut_veneer_02',1.2,S_(74,48,36),.9,rough=.45,coat=.1); room('Mahogany','walnut_veneer_02',.9,S_(92,36,24),.8,rough=.3,coat=.4)
room('Sofa Beige','rough_linen',.42,S_(200,188,166),.9,.92,.1,.9,.0025,.35,wrinkle=.10); room('Teal Velvet','velour_velvet',.5,S_(18,92,104),.8,.75,.2,.6,.002,1.); room('Headboard Cream','rough_linen',.4,S_(218,208,190),.8,.9,.1,.8,.002,.3); room('Headboard Tan','brown_leather',.7,S_(160,122,84),.7,.5,.3,.6,.003); room('Leather Tan','brown_leather',.6,S_(150,96,60),.8,.45,.3,.6,.003)
room('Bed Sheet Grey','cotton_jersey',.5,S_(120,116,114),.7,.95,.1,.4,.001,.2,wrinkle=.35); room('Bed Sheet White','cotton_jersey',.5,S_(226,221,212),.6,.95,.1,.4,.001,.2,wrinkle=.35); room('Bed Runner','poly_wool_herringbone',.45,S_(92,80,78),.9,.95,.1,.8,.002,.3,wrinkle=.15); room('Pillow Pattern','rough_linen',.35,S_(182,100,72),.9,.92,.1,.8,.002,.3,wrinkle=.2); room('Pillow White','cotton_jersey',.45,S_(232,228,220),.6,.95,.1,.4,.001,.2,wrinkle=.25)
room('Drape Beige','rough_linen',.6,S_(198,178,146),.8,.95,.1,.6,.002,.2,trans=.35); room('Umbrella Cloth','cotton_jersey',.6,S_(232,228,218),.5,.9,.1,.4,.001,trans=.3) if 0 else None
over('Rug Pattern','dirty_carpet',.9,.55,1.,.010,.0,.3,rough=1.,obj=True); 
def painted(name,col,rough=.72,obj=False):
    """smooth new wall: fine paint-roller grain and very soft shade changes"""
    g=mat(name)
    if obj: g._p=g.n('ShaderNodeTexCoord').outputs['Object']
    c=g.v('SCALE',tuple(col[:3]),s=g.rng(g.noise(.8,3),.3,.7,.965,1.03)); h=g.add(g.mul(g.noise(170.,3,.6),1.),g.mul(g.noise(14.,3,.5),1.6)); return g.surf(g.bsdf(Base_Color=c,Roughness=g.rng(g.noise(2.2,4),.3,.7,rough-.05,rough+.05),Specular_IOR_Level=.35,Normal=g.bump(h,.10,.0022)),avg=tuple(col[:3]))
painted('Home Wall',S_(238,232,221),.7,True); painted('Home Ceiling',S_(243,241,236),.85,True); over('Wallpaper Chevron','rough_linen',.5,.25,.3,.001,.0,.3,obj=True)
room('Leather Green','leather_white',.7,S_(70,92,48),.8,.45,.3,.7,.003,world=True); room('Leather Yellow','leather_white',.7,S_(206,152,42),.8,.45,.3,.7,.003,world=True); room('Velvet Blue','velour_velvet',.5,S_(30,72,146),.8,.75,.2,.6,.002,1.,world=True); room('Baize Green','poly_wool_herringbone',.3,S_(20,104,54),.35,.98,.05,.35,.0008,.5,world=True); room('Seat Black','brown_leather',.6,S_(34,34,36),.7,.5,.3,.6,.002,world=True)
room('Club Wood Floor','laminate_floor_02',2.2,None,rough=.34,rv=.4,bump=.25,dist=.001,coat=.25,world=True); room('Squash Floor','oak_veneer_01',1.6,S_(206,168,122),.8,rough=.38,rv=.3,bump=.2,dist=.001,coat=.25,world=True) if 0 else None
over('Club Tile Grey','granite_tile',1.6,.35,.12,.0015,.25,.3); painted('Club Wall',S_(238,236,230)); painted('Ceiling White',S_(238,237,232),.85)
# clear glass: lets the daylight in
for n in('Window Glass','Cabinet Glass','Shower Glass'):
    m=bpy.data.materials.get(n)
    for q in (m.node_tree.nodes if m else []):
        if q.type=='BSDF_TRANSPARENT': q.inputs[0].default_value=(.80,.86,.85,1)
# parking: bare grey concrete with form marks, worn floor with tyre marks and oil spots
g=mat('Parking Ceiling'); c=g.v('MULTIPLY',(.62,.615,.59),g.v('MULTIPLY',g.two('concrete_wall_008','Diffuse',3.4),tuple(1/tmean('concrete_wall_008')))); c=g.v('SCALE',c,s=g.rng(g.noise(.35,5),.3,.7,.80,1.1)); g.surf(g.n('ShaderNodeBsdfDiffuse',{'Color':c,'Normal':g.bump(g.two('concrete_wall_008','Displacement',3.4),.6,.01)}).outputs[0],avg=(.56,.555,.53))
g=mat('Parking Floor'); c=g.v('MULTIPLY',(.34,.336,.322),g.mix(.7,(1,1,1,1),g.v('MULTIPLY',g.two('dirty_concrete','Diffuse',3.2),tuple(1/tmean('dirty_concrete'))))); w1=g.n('ShaderNodeTexWave',{'Vector':g.sc(1.,math.radians(40)),'Scale':.17,'Distortion':2.2,'Detail':3,'Detail Scale':.6}).outputs[1]; ty=g.mul(g.rng(w1,.80,.96),g.rng(g.noise(.35,4),.42,.62)); c=g.mix(g.mul(ty,.55),c,(.045,.044,.043,1)); oil=g.rng(g.noise(.9,3,.5),.70,.76); c=g.mix(g.mul(oil,.7),c,(.03,.028,.026,1)); ro=g.fmix(oil,g.rng(g.noise(.5,6,.6),.3,.7,.34,.62),.22); g.surf(g.bsdf(Base_Color=c,Roughness=ro,Specular_IOR_Level=.4,Normal=g.bump(g.two('dirty_concrete','Displacement',3.2),.18,.004)),avg=(.30,.296,.284))
# inside faces of the clubhouse get clean plaster; rain and dust stains stay outside
from mathutils.bvhtree import BVHTree
INW=painted('Clubhouse Inside White',S_(236,233,224))
def walkc(c,o=None):
    o=[] if o is None else o
    for q in c.objects: o.append(q)
    for k in c.children: walkc(k,o)
    return o
CLB=[o for o in walkc(col_('2.8 CLUBHOUSE')) if o.type=='MESH' and not any(m.type=='NODES' for m in o.modifiers)]; V=[];F=[]; nv=0
for o in CLB:
    M=np.array(o.matrix_world,np.float32); P=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',P); P=P.reshape(-1,3)@M[:3,:3].T+M[:3,3]; V.append(P); F+=[[nv+i for i in p.vertices] for p in o.data.polygons]; nv+=len(P)
BT=BVHTree.FromPolygons(np.vstack(V).tolist(),F); nin=0
for o in CLB:
    k=[i for i,m in enumerate(o.data.materials) if m and m.name=='Clubhouse White']
    if not k: continue
    o.data.materials.append(INW); ni=len(o.data.materials)-1; R=o.matrix_world.to_3x3()
    for p in o.data.polygons:
        if p.material_index not in k: continue
        n=(R@p.normal).normalized(); c=o.matrix_world@p.center+n*.10
        if BT.ray_cast(c,Vector((0,0,1)),7.)[0] is None and n.z>-.5: continue
        t=n.orthogonal().normalized(); b=n.cross(t); hit=sum(BT.ray_cast(c,(n*.55+(t*math.cos(a*.7854)+b*math.sin(a*.7854))).normalized(),16.)[0] is not None for a in range(8))
        if hit>=6: p.material_index=ni; nin+=1
print('   inside faces cleaned',nin,flush=True)
