# Real map around NorthernSky City (3 km). Shares variables with build_city.py
import numpy as np
print('>> city: land',flush=True)
MD=os.path.join(ROOT,'mapdata'); LN=json.load(open(MD+'/lines.json')); BLD=json.load(open(MD+'/buildings.json')); NH=np.array(json.load(open(MD+'/nh66.json')))
_g=np.load(MD+'/ground.npz'); GRD_=_g['z'].astype(float); GE=float(_g['e'])
def Gz(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float); u=np.clip((x+GE)/20,0,GRD_.shape[1]-1.001); v=np.clip((y+GE)/20,0,GRD_.shape[0]-1.001); i=u.astype(int);j=v.astype(int); f=u-i;g=v-j
    return (GRD_[j,i]*(1-f)+GRD_[j,i+1]*f)*(1-g)+(GRD_[j+1,i]*(1-f)+GRD_[j+1,i+1]*f)*g
def pip(px,py,poly):
    """points in polygon (numpy)"""
    px=np.asarray(px);py=np.asarray(py); c=np.zeros(px.shape,bool); P=np.asarray(poly,float)
    for (x0,y0),(x1,y1) in zip(P,np.roll(P,-1,0)):
        if y0==y1: continue
        m=((y0>py)!=(y1>py)); c^=m&(px<(x1-x0)*(py-y0)/(y1-y0)+x0)
    return c
PLAN=lambda px,py:((px-981)*.2445,(436-py)*.2445)                                  # master plan picture -> tower A frame
CO,SI=math.cos(math.radians(-40)),math.sin(math.radians(-40)); P2W=lambda x,y:(x*CO-y*SI,x*SI+y*CO); W2P=lambda x,y:(x*CO+y*SI,-x*SI+y*CO)
SITE_PX=[(535,80),(592,150),(700,168),(800,215),(880,268),(1010,285),(1150,340),(1260,362),(1370,430),(1500,500),(1640,575),(1800,612),(1705,862),(1600,838),(1490,765),(1400,728),(1280,738),(1275,772),(1070,768),(1118,680),(1045,618),(935,580),(870,520),(780,482),(690,440),(560,368),(520,300),(462,288)]
SITE=np.array([P2W(*PLAN(*p)) for p in SITE_PX]); SITE_C=SITE.mean(0)
def _cat(P_,n=5):
    P_=[np.array(p,float) for p in P_]; o=[]; m=len(P_)
    for i in range(m-1):
        p0,p1,p2,p3=[P_[min(max(k,0),m-1)] for k in(i-1,i,i+1,i+2)]
        for k in range(n): t=k/n; o.append(tuple(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)))
    return o+[tuple(P_[-1])]
ENTRY=_cat([W2P(-243,66),W2P(-234,71),(-216,-56),(-207,-32),(-200,-22),(-188,-18.6),(-165,-18),(-150,-16.4),(-136,-17),(-125,-15.4),(-117.4,-8.4),(-113.6,1.6),(-113.4,10),(-116,18),(-119.4,24.6),(-122,29)]); ENTW=np.array([P2W(*p) for p in ENTRY])
def nearEntry(x,y,d):
    x=np.asarray(x,float);y=np.asarray(y,float); return np.min(np.hypot(x[...,None]-ENTW[:,0],y[...,None]-ENTW[:,1]),-1)<d
DECK0=[(-34,-4),(-45,4),(-45,31),(11,29),(29,25),(30,17),(74,12),(94,0),(104,-8),(146,-33),(195,-53),(177,-104),(130,-85.6),(117,-70),(68,-70),(55,-65),(39,-49),(39,-42),(15,-39),(15,-29),(-16,-29),(-31,-18),(-45,-11),(-45,-6)]
def fmesh(name,V,F,mats,mi=None,uv=None,col=None,seed=None,smooth=False):
    """fast mesh from numpy; F = list of index lists or (n,4) array"""
    me=bpy.data.meshes.new(name); V=np.asarray(V,np.float32)
    if isinstance(F,np.ndarray): L=F.ravel(); n=np.full(len(F),F.shape[1],np.int32)
    else: n=np.array([len(f) for f in F],np.int32); L=np.fromiter((i for f in F for i in f),np.int32,int(n.sum()))
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L.astype(np.int32)); me.polygons.add(len(n)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(n)[:-1]].astype(np.int32))
    try: me.polygons.foreach_set('loop_total',n)
    except Exception: pass
    for m in mats: me.materials.append(bpy.data.materials[m])
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    if uv is not None: u=me.uv_layers.new(name='UV'); u.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    if col is not None: a=me.attributes.new('col','FLOAT_COLOR','FACE'); a.data.foreach_set('color',np.asarray(col,np.float32).ravel())
    if seed is not None: a=me.attributes.new('seed','FLOAT','FACE'); a.data.foreach_set('value',np.asarray(seed,np.float32))
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(n),bool))
    me.update(calc_edges=True); me.validate(); return me
def put(me,c,name=None): o=bpy.data.objects.new(name or me.name,me); c.objects.link(o); return o
cMap=newcol('3 CITY AROUND (real map, 3 km)',city,'COLOR_06'); c31=newcol('3.1 Land and River',cMap,'COLOR_06'); c32=newcol('3.2 Roads',cMap,'COLOR_06'); c33=newcol('3.3 NH66 and Pumpwell Flyover',cMap,'COLOR_06'); c34=newcol('3.4 Buildings',cMap,'COLOR_06'); c35=newcol('3.5 Railway',cMap,'COLOR_06'); c36=newcol('3.6 Trees',cMap,'COLOR_04'); c37=newcol('3.7 Street Lights and Poles',cMap,'COLOR_06')
SEA=-14.0
river=[a for a in LN['areas'] if a['v']=='water' and len(a['p'])>300]; ponds=[a for a in LN['areas'] if a['v']=='water' and len(a['p'])<=300]
# ------------------------------------------------------------------ materials
def vattr(h,n,out='Color'): return h.n('ShaderNodeAttribute',attribute_type='GEOMETRY',attribute_name=n).outputs[out]
def M_(h,op,a,b=0.,clamp=False,c=None):
    i={0:a,1:b}; 
    if c is not None:i[2]=c
    return h.n('ShaderNodeMath',i,operation=op,use_clamp=clamp).outputs[0]
def mixc(h,f,a,b):
    m=h.n('ShaderNodeMix',data_type='RGBA')
    for i,v in((0,f),(6,a),(7,b)):
        if hasattr(v,'is_output'): h.t.links.new(v,m.inputs[i])
        else: m.inputs[i].default_value=v
    return m.outputs[2]
def noise(h,v,s,d=3,r=.5): return h.n('ShaderNodeTexNoise',{'Vector':v,'Scale':s,'Detail':d,'Roughness':r}).outputs[0]
def rng(h,v,a,b,c=0.,d=1.): return h.n('ShaderNodeMapRange',{'Value':v,'From Min':a,'From Max':b,'To Min':c,'To Max':d}).outputs[0]
def slider(h,n): return h.n('ShaderNodeAttribute',attribute_type='VIEW_LAYER',attribute_name=n).outputs['Fac']
def pos_(h): return h.n('ShaderNodeNewGeometry').outputs['Position']
def bsdf(h,**k): return h.n('ShaderNodeBsdfPrincipled',{a.replace('_',' '):b for a,b in k.items()}).outputs[0]
def bump(h,v,s,d,n=None):
    i={'Height':v,'Strength':s,'Distance':d}
    if n is not None:i['Normal']=n
    return h.n('ShaderNodeBump',i).outputs[0]
def mat_city():
    h=newmat('Land'); p=pos_(h); im=bpy.data.images.load(MD+'/satellite_colour.png',check_existing=True); im.pack()
    sp=h.n('ShaderNodeSeparateXYZ',{0:p}).outputs; uv=h.n('ShaderNodeCombineXYZ',{0:rng(h,sp[0],-GE,GE),1:rng(h,sp[1],-GE,GE)}).outputs[0]
    sat=h.n('ShaderNodeTexImage',{'Vector':uv},image=im,interpolation='Cubic',extension='EXTEND').outputs[0]
    f=noise(h,p,.9,8,.62); big=noise(h,p,.06,4)
    grass=mixc(h,rng(h,f,.32,.68),srgb(48,68,26),srgb(118,128,62)); soil=mixc(h,rng(h,f,.3,.7),srgb(116,70,44),srgb(160,112,80))
    red=h.n('ShaderNodeSeparateColor',{0:sat}).outputs; isred=rng(h,M_(h,'SUBTRACT',red[0],red[1]),.012,.075); 
    base=mixc(h,M_(h,'MULTIPLY',M_(h,'ADD',isred,rng(h,big,.52,.66,0,.45),True),rng(h,f,.35,.6,.35,1)),grass,soil)
    c=mixc(h,.30,base,h.n('ShaderNodeHueSaturation',{'Color':sat,'Value':1.25,'Saturation':1.05}).outputs[0])
    surf(h,bsdf(h,Base_Color=c,Roughness=.95,Normal=bump(h,M_(h,'ADD',noise(h,p,3.,6,.7),noise(h,p,.35,4)),.7,.28),Specular_IOR_Level=.15))
    h=newmat('Far Forest'); p=pos_(h); a=noise(h,p,.004,8); v=h.n('ShaderNodeTexVoronoi',{'Vector':p,'Scale':.05}).outputs[0]
    c=mixc(h,rng(h,a,.38,.66),srgb(28,46,20),srgb(78,92,48)); c=mixc(h,rng(h,noise(h,p,.02,6,.7),.60,.68),c,srgb(170,120,96)); surf(h,bsdf(h,Base_Color=c,Roughness=1.,Normal=bump(h,v,.8,5.)))
    h=newmat('River Water'); p=pos_(h); n=M_(h,'ADD',noise(h,p,.35,4,.6),M_(h,'MULTIPLY',noise(h,p,.03,3),1.5)); surf(h,bsdf(h,Base_Color=srgb(38,62,60),Roughness=M_(h,'ADD',M_(h,'MULTIPLY',rng(h,h.n('ShaderNodeVectorMath',{0:p},operation='LENGTH').outputs['Value'],3400.,5200.),.5),.10),Normal=bump(h,n,.22,.6),Specular_IOR_Level=.6))
    def road(name,c1,c2,marks,cracks=.5):
        h=newmat(name); p=pos_(h); uv=h.n('ShaderNodeUVMap').outputs[0]; s=h.n('ShaderNodeSeparateXYZ',{0:uv}).outputs; U,V=s[0],s[1]   # U metres from left edge, V metres along
        c=mixc(h,rng(h,noise(h,p,.22,7,.65),.33,.68),c1,c2); c=mixc(h,rng(h,noise(h,h.n('ShaderNodeVectorMath',{0:p,1:(1,1,1)},operation='MULTIPLY').outputs[0],14.,3),.62,.75,0,.4),c,srgb(24,24,24))
        crk=h.n('ShaderNodeTexVoronoi',{'Vector':h.n('ShaderNodeVectorMath',{0:p,1:h.n('ShaderNodeTexNoise',{'Vector':p,'Scale':.8}).outputs[1]},operation='ADD').outputs[0],'Scale':.45},feature='DISTANCE_TO_EDGE').outputs[0]
        c=mixc(h,M_(h,'MULTIPLY',M_(h,'LESS_THAN',crk,.012),M_(h,'MULTIPLY',rng(h,noise(h,p,.08,2),.5,.62),cracks)),c,srgb(20,19,18))
        if marks:
            w=marks['w']; wear=rng(h,noise(h,p,2.5,5,.75),.30,.52,.15,1.)
            def line(x,half): return M_(h,'LESS_THAN',M_(h,'ABSOLUTE',M_(h,'SUBTRACT',U,x)),half)
            m=0.
            if marks.get('edge'): m=M_(h,'MAXIMUM',line(marks['edge'],.075),line(w-marks['edge'],.075))
            if marks.get('mid'):
                dash=M_(h,'LESS_THAN',M_(h,'FRACT',M_(h,'DIVIDE',V,marks.get('gap',9.))),.34); ln=M_(h,'MULTIPLY',line(w/2,.065),dash); m=M_(h,'MAXIMUM',m,ln)
            c=mixc(h,M_(h,'MULTIPLY',m,wear),c,marks.get('col',srgb(226,222,210)))
        surf(h,bsdf(h,Base_Color=c,Roughness=rng(h,noise(h,p,.5,3),.3,.7,.72,.92),Normal=bump(h,noise(h,p,55.,2),.25,.006)))
    A1,A2=srgb(74,72,70),srgb(104,101,97)
    road('Road Highway',srgb(62,61,61),srgb(84,83,82),dict(w=8.,edge=.35,mid=1)); road('Road Main 8.4',A1,A2,dict(w=8.4,edge=.3,mid=1)); road('Road Main 9',A1,A2,dict(w=9.,edge=.3,mid=1)); road('Road Main 8',A1,A2,dict(w=8.,edge=.3,mid=1)); road('Road Service',A1,A2,dict(w=6.5,edge=.25),.9); road('Road Lane',srgb(86,82,78),srgb(124,117,107),None,1.); road('Road Concrete',srgb(150,142,130),srgb(186,176,160),None,.8)
    h=newmat('Road Shoulder'); p=pos_(h); c=mixc(h,rng(h,noise(h,p,.7,6,.65),.35,.65),srgb(150,88,58),srgb(96,98,52)); surf(h,bsdf(h,Base_Color=c,Roughness=.95,Normal=bump(h,noise(h,p,4.,5),.6,.05)))
    # ---- houses: window pattern from UV cells
    h=newmat('Building Walls'); uv=h.n('ShaderNodeUVMap').outputs[0]; s=h.n('ShaderNodeSeparateXYZ',{0:uv}).outputs; col=vattr(h,'col'); style=vattr(h,'col','Alpha'); seed=vattr(h,'seed','Fac'); p=pos_(h)
    fu,fv=M_(h,'FRACT',s[0]),M_(h,'FRACT',s[1]); cu,cv=M_(h,'FLOOR',s[0]),M_(h,'FLOOR',s[1])
    rnd=h.n('ShaderNodeTexWhiteNoise',{'Vector':h.n('ShaderNodeCombineXYZ',{0:cu,1:cv,2:seed}).outputs[0]},noise_dimensions='3D').outputs[0]; rn2=h.n('ShaderNodeTexWhiteNoise',{'Vector':h.n('ShaderNodeCombineXYZ',{0:cv,1:seed,2:cu}).outputs[0]},noise_dimensions='3D').outputs[0]
    hw=M_(h,'ADD',.20,M_(h,'MULTIPLY',style,.24)); hh=M_(h,'ADD',.20,M_(h,'MULTIPLY',style,.10))
    au,av=M_(h,'ABSOLUTE',M_(h,'SUBTRACT',fu,.5)),M_(h,'ABSOLUTE',M_(h,'SUBTRACT',fv,.54)); has=M_(h,'GREATER_THAN',rnd,.10)
    win=M_(h,'MULTIPLY',M_(h,'MULTIPLY',M_(h,'LESS_THAN',au,hw),M_(h,'LESS_THAN',av,hh)),has); fr=M_(h,'MULTIPLY',M_(h,'MULTIPLY',M_(h,'LESS_THAN',au,M_(h,'ADD',hw,.028)),M_(h,'LESS_THAN',av,M_(h,'ADD',hh,.03))),has)
    mull=M_(h,'LESS_THAN',M_(h,'ABSOLUTE',M_(h,'SUBTRACT',M_(h,'FRACT',M_(h,'MULTIPLY',M_(h,'DIVIDE',M_(h,'SUBTRACT',fu,.5),hw),1.)),.5)),.045); glassm=M_(h,'MULTIPLY',win,M_(h,'SUBTRACT',1.,mull))
    shade=M_(h,'MULTIPLY',M_(h,'LESS_THAN',M_(h,'ABSOLUTE',M_(h,'SUBTRACT',fv,M_(h,'ADD',.60,hh))),.022),M_(h,'LESS_THAN',au,M_(h,'ADD',hw,.07)))
    st=h.n('ShaderNodeVectorMath',{0:p,1:(1.6,1.6,.12)},operation='MULTIPLY').outputs[0]; dirt=M_(h,'MULTIPLY',rng(h,noise(h,st,1.,5,.7),.48,.75),rng(h,noise(h,p,.05,2),.35,.65,.25,.9))
    band=M_(h,'LESS_THAN',fv,.05); wall=mixc(h,M_(h,'MULTIPLY',dirt,.55),col,srgb(74,70,62)); wall=mixc(h,M_(h,'MULTIPLY',M_(h,'MAXIMUM',band,shade),.35),wall,srgb(60,56,50))
    c=mixc(h,fr,wall,mixc(h,M_(h,'GREATER_THAN',rn2,.45),srgb(226,224,216),srgb(92,58,38))); c=mixc(h,glassm,c,srgb(26,34,40))
    lit=M_(h,'MULTIPLY',M_(h,'MULTIPLY',glassm,M_(h,'LESS_THAN',rn2,.30)),slider(h,'city_lights'))
    surf(h,bsdf(h,Base_Color=c,Roughness=M_(h,'SUBTRACT',.85,M_(h,'MULTIPLY',glassm,.75)),Emission_Color=mixc(h,rnd,srgb(255,190,110),srgb(255,232,190)),Emission_Strength=M_(h,'MULTIPLY',lit,3.2),Normal=bump(h,M_(h,'SUBTRACT',shade,M_(h,'MULTIPLY',win,.8)),.9,.12)))
    h=newmat('Roof Flat'); p=pos_(h); col=vattr(h,'col'); c=mixc(h,rng(h,noise(h,p,.35,7,.7),.35,.7),col,srgb(84,80,74)); surf(h,bsdf(h,Base_Color=c,Roughness=.9,Normal=bump(h,noise(h,p,5.,3),.2,.02)))
    h=newmat('Roof Tiles'); p=pos_(h); col=vattr(h,'col'); uv=h.n('ShaderNodeUVMap').outputs[0]; s=h.n('ShaderNodeSeparateXYZ',{0:uv}).outputs
    wv=M_(h,'ABSOLUTE',M_(h,'SINE',M_(h,'MULTIPLY',s[0],math.pi/.24))); rw=M_(h,'FRACT',M_(h,'DIVIDE',s[1],.34)); c=mixc(h,rng(h,noise(h,p,1.1,6,.7),.35,.72),col,srgb(70,44,34)); c=mixc(h,M_(h,'MULTIPLY',M_(h,'LESS_THAN',rw,.12),.5),c,srgb(44,26,20))
    surf(h,bsdf(h,Base_Color=c,Roughness=.8,Normal=bump(h,M_(h,'ADD',wv,M_(h,'MULTIPLY',rw,.7)),.7,.05)))
    # ---- flyover paint
    h=newmat('Flyover Purple Wall'); uv=h.n('ShaderNodeUVMap').outputs[0]; p=pos_(h); br=h.n('ShaderNodeTexBrick',{'Vector':uv,'Color1':srgb(108,58,124),'Color2':srgb(94,52,116),'Mortar':srgb(44,24,52),'Scale':1.,'Mortar Size':.022,'Brick Width':1.62,'Row Height':.86,'Bias':0.})
    s=h.n('ShaderNodeSeparateXYZ',{0:uv}).outputs; g=M_(h,'MULTIPLY',M_(h,'LESS_THAN',M_(h,'ABSOLUTE',M_(h,'SUBTRACT',M_(h,'FRACT',M_(h,'DIVIDE',s[0],.54)),.5)),.05),M_(h,'LESS_THAN',M_(h,'ABSOLUTE',M_(h,'SUBTRACT',M_(h,'FRACT',M_(h,'DIVIDE',s[1],.86)),.5)),.32))
    c=mixc(h,M_(h,'MULTIPLY',g,.6),br.outputs[0],srgb(50,28,60)); c=mixc(h,M_(h,'MULTIPLY',rng(h,noise(h,h.n('ShaderNodeVectorMath',{0:p,1:(1,1,.15)},operation='MULTIPLY').outputs[0],1.3,6,.7),.52,.75),.5),c,srgb(120,96,120)); surf(h,bsdf(h,Base_Color=c,Roughness=.7,Normal=bump(h,M_(h,'SUBTRACT',1.,M_(h,'MAXIMUM',g,br.outputs[1])),.6,.04)))
    h=newmat('Flyover Stripes'); s=h.n('ShaderNodeSeparateXYZ',{0:h.n('ShaderNodeUVMap').outputs[0]}).outputs; k=M_(h,'FRACT',M_(h,'DIVIDE',s[0],9.6)); p=pos_(h)
    c=mixc(h,M_(h,'GREATER_THAN',k,.25),srgb(104,72,140),srgb(150,150,142)); c=mixc(h,M_(h,'GREATER_THAN',k,.5),c,srgb(86,150,212)); c=mixc(h,M_(h,'GREATER_THAN',k,.75),c,srgb(150,150,142)); c=mixc(h,M_(h,'MULTIPLY',rng(h,noise(h,p,1.2,6,.7),.5,.72),.55),c,srgb(96,92,88)); surf(h,bsdf(h,Base_Color=c,Roughness=.75))
    for nm,c1 in(('Barrier Yellow Black',srgb(222,172,60)),('Barrier White Black',srgb(226,226,222))):
        h=newmat(nm); s=h.n('ShaderNodeSeparateXYZ',{0:h.n('ShaderNodeUVMap').outputs[0]}).outputs; k=M_(h,'FRACT',M_(h,'DIVIDE',M_(h,'ADD',s[0],M_(h,'MULTIPLY',M_(h,'ABSOLUTE',M_(h,'SUBTRACT',s[1],.5)),.7)),2.)); c=mixc(h,M_(h,'GREATER_THAN',k,.5),c1,srgb(28,28,28)); surf(h,bsdf(h,Base_Color=mixc(h,M_(h,'MULTIPLY',rng(h,noise(h,pos_(h),1.5,6,.7),.5,.72),.5),c,srgb(110,104,96)),Roughness=.75))
    h=newmat('Warli Circle'); s=h.n('ShaderNodeSeparateXYZ',{0:h.n('ShaderNodeUVMap').outputs[0]}).outputs; R=M_(h,'SQRT',M_(h,'ADD',M_(h,'MULTIPLY',s[0],s[0]),M_(h,'MULTIPLY',s[1],s[1]))); T=M_(h,'ARCTAN2',s[1],s[0]); base=mixc(h,M_(h,'GREATER_THAN',h.n('ShaderNodeObjectInfo').outputs['Random'],.5),srgb(226,208,140),srgb(176,166,206)); ink=srgb(60,40,40)
    def ring_(r0,r1,n,duty): return M_(h,'MULTIPLY',M_(h,'MULTIPLY',M_(h,'GREATER_THAN',R,r0),M_(h,'LESS_THAN',R,r1)),M_(h,'LESS_THAN',M_(h,'FRACT',M_(h,'MULTIPLY',T,n/6.2832)),duty))
    m=0.
    for a in((.93,.99,60,.5),(.50,.60,34,.45),(.44,.45,1,2),(.36,.41,40,.5),(.30,.31,1,2),(.12,.24,3,.35),(.70,.80,11,.28),(.74,.86,17,.16)): m=M_(h,'MAXIMUM',m,ring_(*a))
    surf(h,bsdf(h,Base_Color=mixc(h,M_(h,'MULTIPLY',m,.9),base,ink),Roughness=.7))
    h=newmat('Embankment Grass'); p=pos_(h); f=noise(h,p,1.5,7,.68); c=mixc(h,rng(h,f,.35,.65),srgb(122,96,54),srgb(86,102,42)); surf(h,bsdf(h,Base_Color=c,Roughness=.95,Normal=bump(h,noise(h,p,9.,5,.7),1.,.12)))
    paint('Old Concrete',srgb(158,150,138),srgb(52,48,42),.8,bumps=.2,bevel=False,streak=1.2); plain('Concrete Plain',srgb(170,164,152),.85,bump=.15,var=.12); plain('Ballast',srgb(120,108,98),.95,bump=.9,bscale=9,var=.2); plain('Rail Steel',srgb(120,96,80),.35,.9); plain('Truss Grey',srgb(150,156,160),.5,.6); plain('Galvanised',srgb(168,172,174),.38,.85); plain('Pole Concrete',srgb(150,144,134),.9,bump=.2); plain('Cable Black',srgb(16,16,18),.6); plain('Letter White',srgb(236,234,228),.6)
    light('Street Lamp',(1,.82,.58,1),30,'street_lights',base=srgb(230,230,226))
mat_city()
# ------------------------------------------------------------------ land mesh (fine near home, coarse far away)
def axis(lo,hi,marks):
    o=[lo];x=lo
    while x<hi:
        d=min(max(0,abs(x-c)-w) for c,w in marks); x+=min(32.,4.+d*.034); o.append(min(x,hi))
    return np.array(sorted(set(o)))
gxs=axis(-3400,3400,[(-90,230),(-500,40)]); gys=axis(-3400,3400,[(-20,250),(615,60)]); _f=lambda g,a,b_:np.array(sorted(set(np.round(np.r_[g[(g<a)|(g>b_)],np.arange(a,b_+.1,2.)],2)))); gxs=_f(gxs,-110,160); gys=_f(gys,-210,150); XX,YY=np.meshgrid(gxs,gys); ZZ=Gz(XX,YY)
sx=np.gradient(gxs)[None,:]*np.ones_like(ZZ); sy=np.gradient(gys)[:,None]*np.ones_like(ZZ); SP=np.maximum(sx,sy)
def poly_len(p): return [math.dist(a,b) for a,b in zip(p,p[1:])]
def resample(p,st):
    o=[tuple(p[0])]
    for a,b in zip(p,p[1:]):
        d=math.dist(a,b); n=max(1,int(math.ceil(d/st))); o+=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(1,n+1)]
    return o
# main highway: position and level
from numpy import interp
def gsm(a,s):
    k=np.exp(-.5*(np.arange(-3*s,3*s+1)/s)**2);k/=k.sum(); return np.convolve(np.pad(a,3*s,'edge'),k,'valid')
hy=NH[:,0]; hw_=gsm(NH[:,1],2); he=gsm(NH[:,2],2); hc=(hw_+he)/2; hs=np.clip((he-hw_)/2,4.9,7.5); hs=gsm(hs,4); g_=Gz(hc,hy); gs_=gsm(g_,6)
zex=interp(hy,[-2100,-950,-790,-640,-470,-250,-110],[.8,.8,6.6,6.6,1.2,1.0,1.6]); hz=gs_+zex
ab=interp(hy,[-110,-36,17,120,270,424,560,650,757,880,1010],[8.9,6.2,4.6,3.7,2.3,1.6,3.5,3.8,3.5,.6,Gz(interp(1010,hy,hc),1010.)+.5]); hz=np.where((hy>=-110)&(hy<=1010),ab,np.where(hy>1010,gs_+.5,hz)); hz=np.where(hy<-2380,-4.6,hz); hz=gsm(hz,5)
def onMain(x,y,m=0): return np.abs(np.asarray(x)-interp(y,hy,hc))<interp(y,hy,hs)+5.6+m
RW=[]
for r in LN['roads']:
    _p=np.array(r['p']); _e=nearEntry(_p[:,0],_p[:,1],15.)
    if r['c'] in('residential','service') and _e.mean()>.55 and len(_p)>4: continue                    # our own entrance road
    if r['c'] in('trunk','trunk_link'):
        q=[p for p in r['p'] if -3190<p[1]<2070 and abs(p[0]-interp(p[1],hy,hc))<interp(p[1],hy,hs)+4.5]
        if len(q)==len(r['p']) : continue                                            # built separately as NH66
    RW.append(r)
K=[]
for r in RW:
    if r['w']<3: continue
    for q in resample(r['p'],9.): K.append(r['w']/2)
near=np.zeros_like(ZZ)
_q=np.array([q for r in RW if r['w']>=3 for q in resample(r['p'],9.)]); _k=np.array(K)          # mark land points close to a road (grid buckets, fast)
_cs=40.; _b={}
for n_,(x_,y_) in enumerate(_q): _b.setdefault((int(x_//_cs),int(y_//_cs)),[]).append(n_)
_ci=(XX//_cs).astype(int);_cj=(YY//_cs).astype(int)
from collections import defaultdict
_g=defaultdict(list)
for n_,(a_,c_) in enumerate(zip(_ci.ravel(),_cj.ravel())): _g[(int(a_),int(c_))].append(n_)
_nr=near.ravel(); _xx,_yy,_ss=XX.ravel(),YY.ravel(),SP.ravel()
for (a_,c_),vs in _g.items():
    ix=[m for da in(-1,0,1,2) for dc in(-1,0,1,2) for m in _b.get((a_+da-(da>1),c_+dc-(dc>1)),())] if 0 else [m for da in(-1,0,1) for dc in(-1,0,1) for m in _b.get((a_+da,c_+dc),())]
    if not ix: continue
    vs=np.array(vs); d_=np.hypot(_xx[vs][:,None]-_q[ix][None,:,0],_yy[vs][:,None]-_q[ix][None,:,1])-_k[ix][None]; _nr[vs[(d_.min(1)<_ss[vs]*1.5+4.5)]]=1
ZT=ZZ-near*np.clip(.10+SP*.018,.14,.6)-.02
mm=onMain(XX,YY,SP*1.0); ZT=np.where(mm&(YY>-2380),np.minimum(ZT,interp(YY,hy,hz)-.5),ZT)
for a in river: ZT=np.where(pip(XX,YY,a['p']),-17.5,ZT)
_X,_Y=W2P(XX,YY); ins=pip(_X,_Y,DECK0); ZT=np.where(ins,np.minimum(ZT,-7.6),ZT); fr=pip(XX,YY,SITE)&(_X<-33); ZT=np.where(fr,-6.56,ZT); ne=nearEntry(XX,YY,6.5); ZT=np.where(ne,ZT-.12,ZT)
for s in LN['stream']:
    if s['c']=='river': continue
    k2=resample(s['p'],3.)
    for q in k2:
        i=int(np.searchsorted(gxs,q[0]));j=int(np.searchsorted(gys,q[1])); 
        for a in(i-1,i):
            for b_ in(j-1,j):
                if 0<=a<len(gxs) and 0<=b_<len(gys) and SP[b_,a]<9: ZT[b_,a]=min(ZT[b_,a],Gz(q[0],q[1])-1.5)
def Tz(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float); i=np.clip(np.searchsorted(gxs,x)-1,0,len(gxs)-2); j=np.clip(np.searchsorted(gys,y)-1,0,len(gys)-2); f=(x-gxs[i])/(gxs[i+1]-gxs[i]); g=(y-gys[j])/(gys[j+1]-gys[j]); return (ZT[j,i]*(1-f)+ZT[j,i+1]*f)*(1-g)+(ZT[j+1,i]*(1-f)+ZT[j+1,i+1]*f)*g
nx_,ny_=len(gxs),len(gys); idx=np.arange(nx_*ny_).reshape(ny_,nx_); q=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4)
put(fmesh('Land',np.stack([XX,YY,ZT],-1).reshape(-1,3),q,['Land'],smooth=True),c31,'Land (real hills and valleys)')
b=MB(); W_=9500
for x0,x1,y0,y1 in((-5200,-3390,-W_,W_),(3390,W_,-W_,W_),(-3390,3390,3390,W_),(-3390,3390,-W_,-3390)): b.poly([(x0,y0,-9.5),(x1,y0,-9.5),(x1,y1,-9.5),(x0,y1,-9.5)],'Far Forest')
put(b.mesh('Far Land'),c31,'Far Land to the Horizon'); b=MB(); b.poly([(-26000,-26000,SEA),(9000,-26000,SEA),(9000,26000,SEA),(-26000,26000,SEA)],'River Water'); put(b.mesh('Water'),c31,'Netravati River and Arabian Sea')
b=MB()
for a in ponds:
    p=[tuple(q) for q in (a['p'][:-1] if a['p'][0]==a['p'][-1] else a['p'])]
    if len(p)>2:
        ar=sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p))); p=p if ar>0 else p[::-1]; z=float(min(Tz([q[0] for q in p],[q[1] for q in p])))+.35; b.poly([(x,y,z) for x,y in p],'River Water')
b.v and put(b.mesh('Ponds'),c31)
# ------------------------------------------------------------------ roads
print('>> city: roads',flush=True)
def strip(P,w,z,u0=0):
    """ribbon along polyline P (n,2) with half-width array/scalar, returns verts, quads, uvs"""
    P=np.asarray(P,float); d=np.diff(P,axis=0); L=np.hypot(*d.T); d=d/np.maximum(L,1e-6)[:,None]; t=np.vstack([d[:1],(d[:-1]+d[1:]),d[-1:]]); t/=np.maximum(np.hypot(*t.T),1e-6)[:,None]; n=np.stack([-t[:,1],t[:,0]],1)
    c=np.ones(len(P)); c[1:-1]=1/np.clip(np.sum(t[1:-1]*d[:-1],1),.55,1); hw=np.asarray(w)/2*c; A=P+n*hw[:,None]; B=P-n*hw[:,None]; s=np.r_[0,np.cumsum(L)]; m=len(P)
    V=np.zeros((2*m,3)); V[:m,:2]=A; V[m:,:2]=B; V[:,2]=np.r_[z,z] if np.ndim(z) else z; i=np.arange(m-1); F=np.stack([i+m,i+m+1,i+1,i],1); W=np.broadcast_to(np.asarray(w,float),(m,)); uv=np.stack([np.stack([W[i],s[i]],1),np.stack([W[i+1],s[i+1]],1),np.stack([0*s[i],s[i+1]],1),np.stack([0*s[i],s[i]],1)],1).reshape(-1,2); return V,F,uv
RM={'trunk':('Road Main 8.4',8.4,6),'trunk_link':('Road Service',6.5,4),'primary':('Road Main 9',9,5),'primary_link':('Road Service',6.5,4),'secondary':('Road Main 8',8,4),'secondary_link':('Road Service',6.5,3),'tertiary':('Road Service',6.5,3),'tertiary_link':('Road Service',6.5,3)}
G_={}
random.seed(11)
def addstrip(key,V,F,uv):
    e=G_.setdefault(key,[[],[],[],0]); e[0].append(V); e[1].append(F+e[3]); e[2].append(uv); e[3]+=len(V)
DECK0B=0; SITEBIG=SITE_C+(SITE-SITE_C)*.985
def skirt(pp,w,z,out=1.6):
    """soil edge falling from both sides of a road down to the land"""
    A,_,_=strip(pp,w,z); B,_,_=strip(pp,w+2*out,z); m=len(pp); B[:,2]=np.minimum(Tz(B[:,0],B[:,1])+.012,A[:,2]-.01); A[:,2]-=.004; V=np.vstack([A,B]); i=np.arange(m-1); a=2*m
    F=np.vstack([np.stack([i,i+1,i+1+a,i+a],1),np.stack([i+m+1,i+m,i+m+a,i+m+1+a],1)]); return V,F,np.zeros((len(F)*4,2))
RW2=[]
for r in RW:                                                                             # cut away pieces that lie on the highway where both are at the same level
    q=np.array(resample(r['p'],5.)); lv=(np.abs(q[:,0]-interp(q[:,1],hy,hc))<interp(q[:,1],hy,hs)+4.9)&(np.abs(interp(q[:,1],hy,hz)-Gz(q[:,0],q[:,1]))<3.4)&(np.abs(q[:,1]-612)>95)&(q[:,1]>-3150)&(q[:,1]<2060)
    if not lv.any(): RW2.append(r); continue
    s0=None
    for i in range(len(q)+1):
        on=i<len(q) and not lv[i]
        if on and s0 is None: s0=i
        if not on and s0 is not None:
            if i-s0>1: RW2.append(dict(r,p=[tuple(v) for v in q[s0:i]]))
            s0=None
for r in RW2:
    p=r['p']; R0=min(math.hypot(*q) for q in p); pp=np.array(resample(p,6. if R0<700 else 12. if R0<1500 else 20.)); 
    if r['c'] in('service','footway','path') and pip(pp[:,0],pp[:,1],SITE).mean()>.3: continue
    if r['c'] in('steps',): continue
    m=RM.get(r['c'],('Road Concrete' if random.random()<.42 else 'Road Lane',max(r['w'],2.2),1)); z=np.maximum(Gz(pp[:,0],pp[:,1]),Tz(pp[:,0],pp[:,1]))+.05+m[2]*.018
    if r['b'] and r['c'] in('trunk','primary','secondary'): z=z+.6
    inr=np.zeros(len(pp),bool)
    for a in river: inr|=pip(pp[:,0],pp[:,1],a['p'])
    z=np.where(inr,np.maximum(z,-6.),z); V,F,uv=strip(pp,m[1],z); addstrip(m[0],V,F,uv)
    if R0<950 and r['w']>=3: V,F,uv=skirt(pp,m[1],z); addstrip('Road Shoulder',V,F,uv)
NM={'Road Main 8.4':'NH75 (Bengaluru road)','Road Main 9':'City Main Roads','Road Main 8':'City Second Roads','Road Service':'Service Roads and Links','Road Lane':'Small Lanes (tar)','Road Concrete':'Small Lanes (concrete)','Road Shoulder':'Road Edges (soil)'}
for k,(v,f,u,_) in G_.items(): put(fmesh(NM[k],np.concatenate(v),np.concatenate(f),[k],uv=np.concatenate(u)),c32)
# ------------------------------------------------------------------ NH66
print('>> city: highway and flyover',flush=True)
hx=np.gradient(hc,hy); tl=np.sqrt(1+hx**2); nx,ny=-1/tl*-1,-hx/tl                    # unit normal pointing east
sl=np.r_[0,np.cumsum(np.hypot(np.diff(hc),np.diff(hy)))]
def side(off,dz=0.): return np.stack([hc+nx*off,hy+ny*off,hz+dz],1)
def ribbon(A,B,sel,mat,c,name,u0=0.,u1=1.,flip=False):
    """surface between two edge lines"""
    A,B=A[sel],B[sel]; m=len(A)
    if m<2:return
    V=np.vstack([A,B]); i=np.arange(m-1); F=np.stack([i,i+m,i+m+1,i+1],1); s=sl[sel]; 
    if flip: F=F[:,::-1]; uv=np.stack([np.stack([s[i+1],0*s[i]+u0],1),np.stack([s[i+1],0*s[i]+u1],1),np.stack([s[i],0*s[i]+u1],1),np.stack([s[i],0*s[i]+u0],1)],1)
    else: uv=np.stack([np.stack([s[i],0*s[i]+u0],1),np.stack([s[i],0*s[i]+u1],1),np.stack([s[i+1],0*s[i]+u1],1),np.stack([s[i+1],0*s[i]+u0],1)],1)
    return put(fmesh(name,V,F,[mat],uv=uv.reshape(-1,2)),c)
ALL=np.ones(len(hy),bool); cw=8.0
for s,nm in((-1,'NH66 West Side (to Udupi)'),(1,'NH66 East Side (to Kerala)')):
    c=np.stack([hc+nx*hs*s,hy+ny*hs*s],1); V,F,uv=strip(c,cw,hz+.05); put(fmesh(nm,V,F,['Road Highway'],uv=uv),c33)
E_=hs+cw/2+1.1                                                                          # outer edge of deck
base=side(-E_); base2=side(E_); ribbon(base,base2,ALL,'Concrete Plain',c33,'NH66 Deck')
med=hs-cw/2-.05; ribbon(side(-med,.22),side(med,.22),ALL,'Embankment Grass',c33,'NH66 Median (grass)')
for s in(-1,1): ribbon(side(s*med,.0),side(s*med,.24),ALL,'Barrier White Black',c33,'NH66 Median Kerb '+('West' if s<0 else 'East'),0,1,flip=s>0)
OP0,OP1=574.,656.                                                                        # open spans at Mahaveera Circle
openb=((hy>OP0-1)&(hy<OP1+1))|(hy<-2380)|((hy>-735)&(hy<-684)); slope=(hy<330)&(hy>-2380)&~openb; wall=(hy>=320)&~openb
gw=[Tz(hc+nx*s*(E_+o),hy+ny*s*(E_+o)) for s in(-1,1) for o in(0,7.)]
for s,nm in((-1,'West'),(1,'East')):
    e0=side(s*E_); g7=np.stack([hc+nx*s*(E_+6.),hy+ny*s*(E_+6.),Gz(hc+nx*s*(E_+6.),hy+ny*s*(E_+6.))],1); low=np.minimum(g7[:,2],hz-.3)
    # grass bank with short retaining wall
    rn_=np.clip((hz-low)*1.15,.6,5.4); foot=np.stack([hc+nx*s*(E_+rn_),hy+ny*s*(E_+rn_),np.where(hz-low>2.2,low+1.15,low)],1); f2=foot.copy(); f2[:,2]=low-.8
    for seg_,pt in((slope&(hy<-735),'South'),(slope&(hy>-735),'North')): 
        if seg_.sum()>2: ribbon(e0,foot,seg_,'Embankment Grass',c33,f'NH66 Grass Bank {nm} ({pt} part)',flip=s>0); ribbon(foot,f2,seg_,'Old Concrete',c33,f'NH66 Bank Wall {nm} ({pt} part)',flip=s>0)
    lo=e0.copy(); lo[:,2]=Gz(e0[:,0],e0[:,1])-1.0
    for a,b_,m in((320,478,'Old Concrete'),(468,OP0+4,'Flyover Purple Wall'),(OP1-4,980,'Flyover Purple Wall'),(970,2071,'Old Concrete')):
        pt='South part' if a<OP0 else 'North part'; k=(hy>=a)&(hy<=b_); H=e0[:,2]-lo[:,2]; i=ribbon(e0,lo,k,m,c33,f'Flyover Side Wall {nm} ({pt})' if 'Purple' in m else f'NH66 Side Wall {nm} ({pt})',flip=s>0)
        if i:                                                                             # wall UV in metres
            u=i.data.uv_layers[0].data; A=np.zeros(len(u)*2,np.float32); u.foreach_get('uv',A); A=A.reshape(-1,2); co=np.zeros(len(i.data.vertices)*3,np.float32); i.data.vertices.foreach_get('co',co); lv=np.zeros(len(i.data.loops),np.int32); i.data.loops.foreach_get('vertex_index',lv); A[:,1]=co.reshape(-1,3)[lv,2]; u.foreach_set('uv',A.ravel())
    # parapets
    def para(sel,mat,h,nm2):
        o1=side(s*E_,h); o0=side(s*E_,-.55 if 'Stripes' in mat else 0.); i1=side(s*(E_-.32),h); i0=side(s*(E_-.45),0.); ribbon(o0,o1,sel,mat,c33,f'{nm2} {nm} outside',0,1,flip=s<0); ribbon(i0,i1,sel,mat,c33,f'{nm2} {nm} inside',0,1,flip=s>0); ribbon(o1,i1,sel,'Concrete Plain',c33,f'{nm2} {nm} top',flip=s>0)
    para((hy>=468)&(hy<=980),'Flyover Stripes',1.0,'Flyover Striped Parapet'); para((hy>=320)&(hy<=472),'Barrier Yellow Black' if s<0 else 'Barrier White Black',.95,'NH66 Barrier'); para(((hy>-800)&(hy<-620)),'Barrier Yellow Black',.95,'Rail Bridge Barrier'); para(hy<-2370,'Concrete Plain',.95,'River Bridge Parapet')
    # crash barrier along the grass bank
    k=(hy>=-520)&(hy<325); ribbon(side(s*(E_-.35),.48),side(s*(E_-.35),.80),k,'Galvanised',c33,f'NH66 Crash Barrier {nm}',flip=s>0); ribbon(side(s*(E_-.37),.48),side(s*(E_-.37),.80),k,'Galvanised',c33,f'NH66 Crash Barrier Back {nm}',flip=s<0)
def HP(y,off=0.,dz=0.):
    x=interp(y,hy,hc); a=interp(y,hy,nx);b_=interp(y,hy,ny); return Vector((x+a*off,y+b_*off,interp(y,hy,hz)+dz)),Vector((a,b_,0))
b=MB()
def beam(b,P,Q,w,h,mat):
    P,Q=Vector(P),Vector(Q); d=(Q-P); L_=d.length
    if L_<1e-4:return
    d/=L_; up=Vector((0,0,1)) if abs(d.z)<.95 else Vector((1,0,0)); s=d.cross(up).normalized()*w/2; u=s.normalized().cross(d)*h/2; c=[P-s-u,P+s-u,P+s+u,P-s+u]; e=[p+d*L_ for p in c]
    b.poly([tuple(p) for p in c[::-1]],mat); b.poly([tuple(p) for p in e],mat)
    for i in range(4): j=(i+1)%4; b.poly([tuple(c[i]),tuple(c[j]),tuple(e[j]),tuple(e[i])],mat)
plain('Flyover Purple Paint',srgb(104,58,122),.6,bump=.1,var=.16)
piers=[OP0,601.,628.5,OP1]
for y0,y1 in zip(piers,piers[1:]):
    W1=interp((y0+y1)/2,hy,E_)
    for o in np.linspace(-W1+.7,W1-.7,7):
        p,_=HP(y0+.35,o,-1.15);q,_=HP(y1-.35,o,-1.15); beam(b,p,q,.55,1.75,'Flyover Purple Paint' if abs(o)>W1-1 else 'Concrete Plain')
for y in piers[1:3]:
    W1=interp(y,hy,E_); p,n=HP(y,0,0); g=float(Gz(p.x,p.y))
    for s in(-1,1):
        c=HP(y,s*W1*.5,0)[0]; b.cyl(c.x,c.y,g-1,interp(y,hy,hz)-3.2,.85,'Flyover Purple Paint',20); a=HP(y,s*.6,-2.55)[0]; e=HP(y,s*(W1-.4),-2.45)[0]; beam(b,a,e,2.4,1.1,'Flyover Purple Paint')
for y in(OP0,OP1):                                                        # end walls that close the bridge ramps
    W1=float(interp(y,hy,E_)); a_,c_=HP(y,-W1,-.9)[0],HP(y,W1,-.9)[0]; g=float(Gz(a_.x,a_.y))-1.; q=[(a_.x,a_.y,g),(c_.x,c_.y,g),tuple(c_),tuple(a_)]; b.poly(q,'Concrete Plain'); b.poly(q[::-1],'Concrete Plain')
put(b.mesh('Flyover Spans'),c33,'Pumpwell Flyover - Beams and Pillars')
# lettering + painted circles
def text_mesh(txt,size,ext,mat,font=None,name=None):
    cu=bpy.data.curves.new('t','FONT'); cu.body=txt; cu.size=size; cu.extrude=ext; cu.align_x='CENTER'; cu.align_y='CENTER'
    if font and os.path.exists(font): cu.font=bpy.data.fonts.load(font,check_existing=True)
    o=bpy.data.objects.new('t',cu); sc.collection.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.curves.remove(cu); me.materials.clear(); me.materials.append(bpy.data.materials[mat]); me.name=name or txt; return me
BOLD='C:/Windows/Fonts/arialbd.ttf'; KAN='C:/Windows/Fonts/NirmalaB.ttf' if os.path.exists('C:/Windows/Fonts/NirmalaB.ttf') else 'C:/Windows/Fonts/Nirmala.ttc'
def face_mat(p,n,up=Vector((0,0,1))):
    """matrix that puts flat text at p facing direction n"""
    n=n.normalized(); x=up.cross(n).normalized(); y=n.cross(x); return Matrix(((x.x,y.x,n.x,p.x),(x.y,y.y,n.y,p.y),(x.z,y.z,n.z,p.z),(0,0,0,1)))
def kan_sign(file,H_,name,col=(236,234,228)):
    """Kannada lettering as a cut-out picture, so the joined letters are correct"""
    im=bpy.data.images.load(MD+'/'+file,check_existing=True); im.pack(); im.colorspace_settings.name='Non-Color'; W1_=H_*im.size[0]/im.size[1]; h=newmat('Kannada '+name); t=h.n('ShaderNodeTexImage',{'Vector':h.n('ShaderNodeUVMap').outputs[0]},image=im,extension='CLIP').outputs[0]; surf(h,h.n('ShaderNodeMixShader',{0:rng(h,t,.35,.65),1:h.n('ShaderNodeBsdfTransparent').outputs[0],2:bsdf(h,Base_Color=srgb(*col),Roughness=.6)}).outputs[0])
    b=MB(); b.poly([(-W1_/2,-H_/2,.03),(W1_/2,-H_/2,.03),(W1_/2,H_/2,.03),(-W1_/2,H_/2,.03)],'Kannada '+name); m_=b.mesh(name); u=m_.uv_layers.new(name='UV')
    for i,v in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=v
    return m_
me=text_mesh('MAHAVEERA CIRCLE',1.55,.02,'Letter White',BOLD); mk=kan_sign('kannada_mahaveera.png',2.0,'Mahaveera Circle (Kannada)')
for s,nm in((1,'East'),(-1,'West')):
    for m_,y in((me,614.8+s*6.2),(mk,614.8-s*6.8)): 
        W1=interp(y,hy,E_); p,n=HP(y,s*(W1-.36),-1.2); put(m_,c33,f'Flyover Sign {m_.name} {nm}').matrix_world=face_mat(p,n*s)
b=MB(); n=48; b.poly([(math.cos(i*2*math.pi/n)*1.9,math.sin(i*2*math.pi/n)*1.9,0) for i in range(n)],'Warli Circle'); WC=b.mesh('Warli Circle'); u=WC.uv_layers.new(name='UV'); 
for l in WC.loops: v=WC.vertices[l.vertex_index].co; u.data[l.index].uv=(v.x/1.9,v.y/1.9)
k=0
for s in(1,-1):
    for y in list(np.arange(500,566,14.))+list(np.arange(668,860,15.)):
        W1=interp(y,hy,E_); p,n=HP(y,s*(W1+.03),0); g=float(Gz(p.x,p.y)); zt=interp(y,hy,hz)-.9
        if zt-g<3.6: continue
        k+=1; p.z=g+max(2.1,(zt-g)*.48); o=put(WC,c33,f'Painted Warli Circle {k}'); o.matrix_world=face_mat(p,n*s)@Matrix.Scale(min(1,(zt-g)/4.6),4)
# island under the flyover
b=MB(); p0,_=HP(602);p1,_=HP(627)
c=(p0+p1)/2; g=float(Gz(c.x,c.y)); ax=(p1-p0); ax.z=0; ax.normalize(); sd=Vector((ax.y,-ax.x,0)); O_=lambda a,d,z:tuple(c+ax*a+sd*d+Vector((0,0,z-c.z)))
def slab(b,a0,a1,d0,d1,z0,z1,mat):
    q=[(a0,d0),(a1,d0),(a1,d1),(a0,d1)]; T_=[O_(a,d,z1) for a,d in q]; B_=[O_(a,d,z0) for a,d in q]
    if (Vector(T_[1])-Vector(T_[0])).cross(Vector(T_[3])-Vector(T_[0])).z<0: T_.reverse();B_.reverse()
    b.poly(T_,mat)
    for i in range(4): j=(i+1)%4; b.poly([B_[i],B_[j],T_[j],T_[i]],mat)
slab(b,-19,19,-10.5,10.5,g-.3,g+.24,'Barrier Yellow Black'); slab(b,-17.5,17.5,-9,9,g,g+1.05,'Flyover Purple Paint')
for a in np.arange(-17,17.1,2.): 
    for d in(-8.8,8.8): beam(b,O_(a,d,g+1.05),O_(a,d*1.01,g+1.95),.05,.05,'Galvanised')
for d in(-8.8,8.8):
    for z in(1.4,1.7,1.95): beam(b,O_(-17,d,g+z),O_(17,d,g+z),.045,.045,'Galvanised')
put(b.mesh('Circle Island'),c33,'Mahaveera Circle Island')
# river bridges
b=MB()
for y in np.arange(-3180,-2380,32.):
    p,n=HP(y); W1=interp(y,hy,E_)
    for s in(-1,1): c=HP(y,s*W1*.55)[0]; b.cyl(c.x,c.y,-20,interp(y,hy,hz)-2.0,1.3,'Concrete Plain',12)
    beam(b,HP(y,-W1+.5,-1.5)[0],HP(y,W1-.5,-1.5)[0],2.2,1.3,'Concrete Plain')
sel=hy<-2370
for s in(-1,1): ribbon(side(s*E_,0),side(s*(E_-1.2),-1.6),sel,'Concrete Plain',c33,'River Bridge Side '+('West' if s<0 else 'East'),flip=s>0)
ribbon(side(E_-1.2,-1.6),side(-(E_-1.2),-1.6),sel,'Concrete Plain',c33,'River Bridge Underside')
sel=(hy>-745)&(hy<-674); ribbon(side(E_,-.9),side(-E_,-.9),sel,'Concrete Plain',c33,'Rail Overbridge Underside')
for s in(-1,1): ribbon(side(s*E_,0),side(s*E_,-.9),sel,'Concrete Plain',c33,'Rail Overbridge Side '+('West' if s<0 else 'East'),flip=s>0)
put(b.mesh('Netravati Road Bridge Piers'),c33)
# ------------------------------------------------------------------ railway
print('>> city: railway',flush=True)
rv,rf,ru,o1=[],[],[],0; b=MB(); tv,tf,o2=[],[],0
RIV=river[0]['p'] if river else [(9e9,9e9)]*3
for r in LN['rail']:
    pp=np.array(resample(r['p'],14.)); inr=pip(pp[:,0],pp[:,1],RIV); z=np.maximum(Gz(pp[:,0],pp[:,1]),Tz(pp[:,0],pp[:,1]))+.45
    nb=np.abs(pp[:,1]+709)<40; z=np.where(nb&(np.abs(pp[:,0]+125)<60),np.minimum(z,interp(-709.,hy,hz)-7.),z)
    dr=np.min(np.hypot(pp[:,None,0]-np.array(RIV)[None,::4,0],pp[:,None,1]-np.array(RIV)[None,::4,1]),1) if river else 9e9*np.ones(len(pp)); z=np.where(inr,-6.3,np.maximum(z,np.where(dr<160,-6.3-dr*.02,-99))); 
    V,F,uv=strip(pp,3.6,z); rv.append(V);rf.append(F+o1);ru.append(uv);o1+=len(V)
    d=np.gradient(pp,axis=0) if len(pp)>2 else np.repeat(pp[1:]-pp[:1],len(pp),0); d/=np.maximum(np.hypot(*d.T),1e-6)[:,None]; n=np.stack([-d[:,1],d[:,0]],1)
    for s in(-1,1): V,F,uv=strip(pp+n*s*.84,.14,z+.16); tv.append(V);tf.append(F+o2);o2+=len(V)
put(fmesh('Track Bed',np.concatenate(rv),np.concatenate(rf),['Ballast'],uv=np.concatenate(ru)),c35,'Railway Stone Bed'); put(fmesh('Rails',np.concatenate(tv),np.concatenate(tf),['Rail Steel']),c35,'Railway Rails')
def truss(b,P,Q,w=5.2,h=6.4,n=7):
    P,Q=Vector(P),Vector(Q); d=(Q-P)/n; s=Vector((-(Q-P).y,(Q-P).x,0)).normalized()*w/2; H=Vector((0,0,h))
    for sg in(-1,1):
        o=s*sg; beam(b,P+o,Q+o,.35,.5,'Truss Grey'); beam(b,P+o+d+H,Q+o-d+H,.35,.4,'Truss Grey'); beam(b,P+o,P+o+d+H,.35,.35,'Truss Grey'); beam(b,Q+o,Q+o-d+H,.35,.35,'Truss Grey')
        for i in range(1,n): beam(b,P+o+d*i,P+o+d*i+H,.22,.22,'Truss Grey'); i<n-1 and beam(b,P+o+d*(i+(i%2)),P+o+d*(i+1-(i%2))+H,.2,.2,'Truss Grey')
    for i in range(1,n): beam(b,P-s+d*i+H,P+s+d*i+H,.2,.2,'Truss Grey')
    beam(b,P,Q,w,.3,'Truss Grey')
rb=[r for r in LN['rail'] if pip([q[0] for q in r['p']],[q[1] for q in r['p']],RIV).any() or (r['b'] and min(q[1] for q in r['p'])<-2300)]
b=MB(); done=[]
for r in rb:
    p=np.array(r['p']); a,c=p[np.argmax(p[:,1])],p[np.argmin(p[:,1])]
    if math.dist(a,c)<150 or any(abs(a[0]-q)<3 for q in done): continue
    done.append(a[0]); y0=min(a[1],-2290.); y1=max(c[1],-3390.); X=lambda y:a[0]+(c[0]-a[0])*(y-a[1])/(c[1]-a[1]); ns=max(1,int((y0-y1)/46))
    for i in range(ns):
        ya=y0-(y0-y1)*i/ns; yb=y0-(y0-y1)*(i+1)/ns; truss(b,(X(ya),ya-.6,-6.5),(X(yb),yb+.6,-6.5)); b.box(X(ya)-3.6,X(ya)+3.6,ya-1.3,ya+1.3,-20,-7,'Concrete Plain')
b.v and put(b.mesh('Netravati Rail Bridge'),c35,'Netravati Railway Bridge (steel truss)')
