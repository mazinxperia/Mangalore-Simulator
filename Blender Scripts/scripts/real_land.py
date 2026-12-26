# Real land: hills from satellite heights, real photo ground, sea, river and the Western Ghats mountains
say('land')
RM_=MD+'real/'; TER=np.load(RM_+'terrain.npz')
def mat_land():
    g=mat('Land'); p=g.pos(); s=g.sep(p); uv=g.n('ShaderNodeCombineXYZ',{0:g.m('ADD',g.m('DIVIDE',s[0],13600.),.5),1:g.m('ADD',g.m('DIVIDE',s[1],13600.),.5)}).outputs[0]
    sat=g.v('SCALE',g.n('ShaderNodeTexImage',{'Vector':uv},image=pic(RM_+'land_col.png',True),interpolation='Cubic',extension='EXTEND').outputs[0],s=.36); sat=g.v('SCALE',g.v('MAXIMUM',g.v('SUBTRACT',sat,(.024,.016,.032)),(.004,.006,.003)),s=1.12); sc_=g.sep(sat); sat=g.mix(g.mul(g.rng(g.m('DIVIDE',sc_[1],g.m('ADD',sc_[0],.012)),1.35,2.1),.85),sat,g.v('SCALE',(.86,1.16,.40),s=g.v('DOT_PRODUCT',sat,(.35,.45,.2)))); mk=g.n('ShaderNodeSeparateColor',{0:g.n('ShaderNodeTexImage',{'Vector':uv},image=pic(RM_+'land_mask.png',True),interpolation='Cubic',extension='EXTEND').outputs[0]}).outputs
    f1=g.noise(.45,8,.62); f2=g.noise(.07,5,.6); f3=g.noise(3.2,6,.65); w=lambda m,k=.55:g.rng(g.m('ADD',m,g.m('MULTIPLY',g.m('SUBTRACT',f1,.5),1.5)),k-.14,k+.14,smooth=True)
    can,bare,yard=w(mk[0],.42),w(mk[1],.5),w(mk[2],.62)
    grass=g.mix(g.rng(f2,.42,.58),g.two('leafy_grass','Diffuse',2.4),g.two('sparse_grass','Diffuse',3.1)); grass=g.v('MULTIPLY',g.v('MULTIPLY',grass,tuple(1/tmean('leafy_grass'))),g.mix(g.mul(g.rng(g.noise(.13,6,.62),.50,.68),.55),g.mix(g.rng(g.noise(.5,5),.36,.64),(.046,.074,.018,1),(.070,.098,.026,1)),(.150,.118,.050,1))); lit=g.mix(g.rng(f1,.40,.60),g.two('forest_leaves_03','Diffuse',2.2),g.two('leafy_grass','Diffuse',2.4)); lit=g.mix(.45,g.hsv(lit,.515,1.05,.62),g.v('MULTIPLY',g.v('MULTIPLY',g.two('leafy_grass','Diffuse',2.4),tuple(1/tmean('leafy_grass'))),(.034,.050,.016)))
    soil=g.mix(g.rng(f2,.40,.62),g.two('red_laterite_soil_stones','Diffuse',2.6),g.two('red_dirt_mud_01','Diffuse',2.3)); soil=g.hsv(soil,.497,.74,.72); yd=g.mix(g.rng(f1,.42,.56),g.hsv(g.two('park_dirt','Diffuse',2.4),.5,.9,.80),g.hsv(g.two('dirty_concrete','Diffuse',3.),.5,1.,.62))
    c=g.mix(can,grass,lit); c=g.mix(yard,c,yd); c=g.mix(bare,c,soil); h=g.fmix(can,g.two('leafy_grass','Displacement',2.4),g.two('forest_leaves_03','Displacement',2.2)); h=g.fmix(bare,h,g.two('red_laterite_soil_stones','Displacement',2.6))
    lum=g.v('DOT_PRODUCT',sat,(.3,.5,.2)); c=g.v('SCALE',c,s=g.rng(lum,.03,.16,.80,1.18)); dt=g.mix(g.m('MAXIMUM',bare,yard),g.v('MULTIPLY',g.two('aerial_grass_rock','Diffuse',19.),tuple(1/tmean('aerial_grass_rock'))),g.v('MULTIPLY',g.two('dirt_aerial_02','Diffuse',23.),tuple(1/tmean('dirt_aerial_02')))); far=g.v('SCALE',g.v('MULTIPLY',g.hsv(sat,.497,1.10,1.0),g.mix(.85,(1,1,1,1),dt)),s=g.m('MULTIPLY',g.rng(g.noise(.22,7,.7),.3,.7,.62,1.32),g.rng(g.noise(.045,6,.66),.32,.68,.74,1.24))); tuft=g.mul(g.rng(g.n('ShaderNodeTexVoronoi',{'Vector':g.v('ADD',g.pos(),g.v('SCALE',g.noise(.6,3,.5,0.,None,True),s=1.6)),'Scale':.30}).outputs[0],.42,.16),g.rng(g.noise(.09,4,.6),.46,.60)); far=g.mix(g.mul(tuft,g.mul(g.m('SUBTRACT',1.,bare),.62)),far,(.030,.048,.015,1)); far=g.mix(g.mul(can,.45),far,(.022,.036,.012,1))
    nf=g.rng(g.n('ShaderNodeCameraData').outputs['View Distance'],70.,520.,1.,.0,True); c=g.mix(nf,far,c); c=g.v('SCALE',c,s=g.rng(g.noise(.016,4),.3,.7,.88,1.10))
    return g.surf(g.bsdf(Base_Color=c,Roughness=.92,Specular_IOR_Level=.18,Normal=g.bump(g.add(g.mul(h,.8),g.mul(f3,.5)),g.m('ADD',g.mul(nf,.55),.35),.07)),avg=sat)
def mat_far():
    g=mat('Far Hills'); s=g.sep(g.pos()); uv=g.n('ShaderNodeCombineXYZ',{0:g.m('ADD',g.m('DIVIDE',s[0],132000.),.5),1:g.m('ADD',g.m('DIVIDE',s[1],132000.),.5)}).outputs[0]
    c=g.v('SCALE',g.n('ShaderNodeTexImage',{'Vector':uv},image=pic(RM_+'far_col.png',True),interpolation='Cubic',extension='EXTEND').outputs[0],s=.40); c=g.hsv(c,.505,1.25,.80); n=g.noise(.012,9,.68); c=g.v('SCALE',c,s=g.rng(n,.3,.7,.62,1.3)); v=g.n('ShaderNodeTexVoronoi',{'Vector':g.pos(),'Scale':.055}).outputs[0]
    s0=g.bsdf(Base_Color=c,Roughness=1.,Specular_IOR_Level=.05,Normal=g.bump(g.add(v,g.mul(n,1.4)),.9,9.)); va=lambda k,o:g.n('ShaderNodeAttribute',attribute_type='VIEW_LAYER',attribute_name=k).outputs[o]
    hs=g.sep(va('haze_set','Vector')); f=g.mul(g.m('POWER',g.m('MULTIPLY',g.n('ShaderNodeCameraData').outputs['View Distance'],hs[2],True),hs[1]),hs[0]); f=g.mul(f,g.n('ShaderNodeLightPath').outputs['Is Camera Ray'])      # air between you and the mountains
    g.mat.pass_index=7; return g.surf(g.n('ShaderNodeMixShader',{0:f,1:s0,2:g.n('ShaderNodeEmission',{'Color':va('haze_color','Color'),'Strength':1.}).outputs[0]}).outputs[0])
def mat_water():
    g=mat('River Water'); s=g.sep(g.pos()); uv=g.n('ShaderNodeCombineXYZ',{0:g.m('ADD',g.m('DIVIDE',s[0],13600.),.5),1:g.m('ADD',g.m('DIVIDE',s[1],13600.),.5)}).outputs[0]; d=g.n('ShaderNodeCameraData').outputs['View Distance']; r0=g.v('LENGTH',g.pos())
    sat=g.v('SCALE',g.n('ShaderNodeTexImage',{'Vector':uv},image=pic(RM_+'land_col.png',True),interpolation='Cubic',extension='EXTEND').outputs[0],s=.40); c=g.mix(g.rng(r0,5200.,7600.),g.v('MULTIPLY',sat,(.55,.75,.78)),(.010,.034,.050,1)); c=g.mix(g.mul(g.rng(g.noise(.004,6,.6,1.2),.46,.62),.35),c,g.v('SCALE',c,s=1.7))
    big=g.noise((1.),5,.62,vec=g.v('MULTIPLY',g.pos(),(.10,.17,.1))); mid=g.noise(1.,5,.6,vec=g.v('MULTIPLY',g.pos(),(.55,.85,.5))); sm=g.noise(3.6,4,.6); h=g.add(g.mul(big,1.6),g.add(g.mul(mid,.42),g.mul(sm,.07)))
    return g.surf(g.bsdf(Base_Color=c,Roughness=g.rng(d,80.,3500.,.035,.20),IOR=1.33,Specular_IOR_Level=.5,Normal=g.bump(h,g.rng(d,60.,4000.,.40,.16),.55)))
mat_land(); mat_far(); mat_water()
LAND=next(o for o in bpy.data.objects if o.name.startswith('Land (real')); LCOL=LAND.users_collection[0]
def ring(Z,ax,hole,name,m,dz=0.,cut=None):
    n=len(ax); X,Y=np.meshgrid(ax,ax); i=np.arange(n*n).reshape(n,n); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); cx=((X[:-1,:-1]+X[1:,1:])/2).ravel(); cy=((Y[:-1,:-1]+Y[1:,1:])/2).ravel(); k=~((np.abs(cx)<hole)&(np.abs(cy)<hole)); q=q[k]; u,inv=np.unique(q,return_inverse=True); V=np.stack([X,Y,Z+dz],-1).reshape(-1,3)[u]
    for o in find('^'+re.escape(name)+'$'): drop(o)
    return put(fmesh(name,V,inv.reshape(-1,4),[m],smooth=True),LCOL,name)
for o in find('^Far Land to the Horizon'): drop(o)
ax=np.arange(-7000,7001,40.); mz=TER['mid'][::2,::2].astype(float); ring(mz,ax,3400,'Land around the city (13 km)','Land')
ax=np.arange(-66000,66001,300.); fz=TER['far'][::2,::2].astype(float); X,Y=np.meshgrid(ax,ax); e=np.maximum(np.abs(X),np.abs(Y)); fz=np.where(e<7800,fz-6.,fz); ring(fz,ax,6900,'Western Ghats and Coast (NASA heights)','Far Hills')
w=next(o for o in bpy.data.objects if o.name.startswith('Netravati River and')); me=w.data; w.data=fmesh('Water',[(-90000,-90000,-14.),(70000,-90000,-14.),(70000,90000,-14.),(-90000,90000,-14.)],np.array([[0,1,2,3]]),['River Water'])
