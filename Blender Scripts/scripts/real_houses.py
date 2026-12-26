# Real houses: true footprints and heights, 3D windows, sunshades, balconies, shops, tiled and sheet roofs, tanks, stains, boundary walls
say('houses')
from mathutils.kdtree import KDTree
SG=AST+'signs/'
def mats_house():
    # walls: own colour x real plaster, rain streaks from the top, mud splash at the bottom
    g=mat('R Wall'); c0=g.attr('col','Color'); sd=g.attr('seed'); top=g.attr('hgt'); uv=g.sep(g.n('ShaderNodeUVMap').outputs[0]); v=uv[1]; p=g.pos()
    d1=g.v('MULTIPLY',g.two('plastered_wall_04','Diffuse',2.6),tuple(1/tmean('plastered_wall_04'))); d2=g.v('MULTIPLY',g.two('worn_mossy_plasterwall','Diffuse',4.2),tuple(1/tmean('worn_mossy_plasterwall'))); old=g.rng(g.m('FRACT',g.mul(sd,3.17)),.35,.95); f=g.mul(g.rng(g.noise(.35,6,.62),.42,.62),g.mul(old,.85)); c=g.v('MULTIPLY',c0,g.mix(f,g.mix(.7,(1,1,1,1),d1),d2))
    st=g.rng(g.noise(1.,6,.68,vec=g.v('MULTIPLY',p,(1.9,1.9,.10))),.44,.74); dt=g.m('SUBTRACT',top,v); up=g.rng(dt,.0,g.fmix(old,1.2,4.2),1.,.12); c=g.mix(g.m('MULTIPLY',g.mul(st,up),g.fmix(old,.25,.92),True),c,(.035,.036,.030,1))
    c=g.mix(g.m('MULTIPLY',g.rng(v,0.,.95,1.,0.),g.rng(g.noise(1.3,6,.65),.34,.62,.1,.85),True),c,(.115,.062,.036,1)); c=g.mix(g.m('MULTIPLY',g.m('SUBTRACT',1.,g.ao(.8)),1.1,True),c,(.05,.045,.035,1))
    g.surf(g.bsdf(Base_Color=c,Roughness=.86,Specular_IOR_Level=.22,Normal=g.bump(g.add(g.two('plastered_wall_04','Displacement',2.6),g.mul(st,.25)),.5,.012)),avg=g.v('SCALE',c0,s=.80))
    # flat roofs: old concrete with black algae
    g=mat('R Roof'); c0=g.attr('col','Color'); sd=g.attr('seed'); d=g.v('MULTIPLY',g.two('dirty_concrete','Diffuse',3.4),tuple(1/tmean('dirty_concrete'))); al=g.rng(g.noise(.42,9,.70,.6),.40,.60); al2=g.rng(g.m('FRACT',g.mul(sd,5.3)),.1,.9,.35,.95); c=g.mix(g.mul(al,al2),g.v('MULTIPLY',c0,d),(.045,.045,.038,1)); c=g.mix(g.mul(g.rng(g.noise(.9,5),.60,.66),.7),c,g.v('SCALE',c0,s=1.35)); c=g.mix(g.m('MULTIPLY',g.m('SUBTRACT',1.,g.ao(1.2)),1.4,True),c,(.03,.03,.025,1)); g.surf(g.bsdf(Base_Color=c,Roughness=.9,Specular_IOR_Level=.25,Normal=g.bump(g.two('dirty_concrete','Displacement',3.4),.5,.012)),avg=g.v('SCALE',c0,s=.72))
    # Mangalore tiles
    g=mat('R Tiles'); u=g.n('ShaderNodeUVMap').outputs[0]; c0=g.attr('col','Color'); sd=g.attr('seed'); m1=g.n('ShaderNodeMapping',{'Vector':u,'Scale':(1/2.1,1/2.1,1)}).outputs[0]; dif=g.n('ShaderNodeTexImage',{'Vector':m1},image=timg('clay_roof_tiles_02','Diffuse')).outputs[0]; ds=g.n('ShaderNodeTexImage',{'Vector':m1},image=timg('clay_roof_tiles_02','Displacement')).outputs[0]
    c=g.v('MULTIPLY',c0,g.v('MULTIPLY',dif,tuple(1/tmean('clay_roof_tiles_02')))); cell=g.n('ShaderNodeTexWhiteNoise',{'Vector':g.v('FLOOR',g.v('MULTIPLY',u,(4.2,2.9,1.)))},noise_dimensions='3D').outputs[0]; c=g.v('SCALE',c,s=g.rng(cell,0.,1.,.70,1.30)); old=g.rng(g.m('FRACT',g.mul(sd,2.71)),.15,1.); mo=g.rng(g.noise(.55,8,.68,.4),.40,.63); c=g.mix(g.mul(mo,g.mul(old,.88)),c,(.030,.030,.024,1)); c=g.mix(g.mul(g.rng(g.noise(1.4,6),.60,.70),g.mul(old,.5)),c,(.10,.105,.06,1)); g.surf(g.bsdf(Base_Color=c,Roughness=.82,Specular_IOR_Level=.25,Normal=g.bump(ds,.9,.05)),avg=g.v('SCALE',c0,s=.70))
    # coloured steel sheets
    g=mat('R Sheet'); u=g.n('ShaderNodeUVMap').outputs[0]; c0=g.attr('col','Color'); x=g.sep(u)[0]; w=g.m('SINE',g.mul(x,2*math.pi/.20)); fade=g.rng(g.noise(.6,7,.66),.38,.66); c=g.mix(g.mul(fade,.45),c0,g.v('ADD',g.v('SCALE',c0,s=.5),(.10,.095,.088))); c=g.mix(g.mul(g.rng(g.noise(1.7,7,.72),.60,.70),.75),c,(.115,.045,.018,1)); c=g.mix(g.m('MULTIPLY',g.m('SUBTRACT',1.,g.ao(.6)),1.,True),c,(.04,.035,.03,1)); g.surf(g.bsdf(Base_Color=c,Metallic=.35,Roughness=g.rng(fade,0,1,.34,.62),Normal=g.bump(w,.9,.02)),avg=g.v('SCALE',c0,s=.9))
    # glass with curtains and night light
    g=mat('R Glass'); r=g.rand(); r2=g.m('FRACT',g.mul(r,13.7)); cur=g.ramp(g.m('FRACT',g.mul(r,5.13)),[(0,(.022,.024,.026)),(.42,(.05,.045,.038)),(.52,(.42,.38,.30)),(.64,(.20,.13,.08)),(.74,(.10,.13,.17)),(.82,(.32,.10,.07)),(.90,(.45,.44,.40))],'CONSTANT'); u=g.sep(g.n('ShaderNodeTexCoord').outputs['Object']); fold=g.m('SINE',g.mul(u[0],46.)); part=g.m('GREATER_THAN',g.m('ABSOLUTE',g.m('SUBTRACT',u[0],g.rng(r2,0,1,-.35,.35))),.22); c=g.mix(part,(.018,.020,.022,1),g.v('SCALE',cur,s=g.rng(fold,-1,1,.55,1.1))); lit=g.mul(g.m('GREATER_THAN',r2,.52),g.n('ShaderNodeAttribute',attribute_type='VIEW_LAYER',attribute_name='city_lights').outputs['Fac']); warm=g.ramp(g.m('FRACT',g.mul(r,29.3)),[(0,(1.,.62,.28)),(.55,(1.,.74,.45)),(.8,(.86,.93,1.)),(1.,(1.,.85,.62))]); g.surf(g.bsdf(Base_Color=c,Roughness=.06,Specular_IOR_Level=.75,Emission_Color=warm,Emission_Strength=g.mul(lit,g.rng(g.m('FRACT',g.mul(r,3.3)),0,1,.7,2.6))))
    def simple(n,c,ro=.6,me=0.,var=.25,dirt=.5,cols=None):
        g=mat(n); b=g.ramp(g.m('FRACT',g.mul(g.rand(),9.77)),[(i/len(cols),lin(*q)[:3]) for i,q in enumerate(cols)],'CONSTANT') if cols else (*lin(*c)[:3],1); b=g.v('SCALE',b if hasattr(b,'is_output') else tuple(b[:3]),s=g.rng(g.noise(3.,6),.3,.7,1-var,1+var*.6)); b=g.mix(g.m('MULTIPLY',g.m('SUBTRACT',1.,g.ao(.25,samples=3)),dirt*1.5,True),b,(.05,.04,.03,1)); g.surf(g.bsdf(Base_Color=b,Roughness=ro,Metallic=me,Specular_IOR_Level=.35,Normal=g.bump(g.noise(24.,3),.12,.004)),avg=tuple(np.mean([lin(*q)[:3] for q in cols],0)) if cols else lin(*c)[:3])
    simple('R Trim',(214,206,190),.82,cols=[(226,221,210),(214,204,184),(226,221,210),(190,182,168),(206,176,140),(226,221,210),(168,150,134)],dirt=.8); simple('R Shade',(176,170,158),.9,dirt=1.); simple('R Frame',(196,198,200),.42,.2,cols=[(214,214,212),(96,62,40),(214,214,212),(70,66,62),(150,120,84),(200,200,198),(62,88,72)]); simple('R Wood',(98,60,36),.6,cols=[(98,60,36),(124,78,44),(74,46,30),(60,86,110),(66,98,74),(140,96,58)]); simple('R Grill',(60,62,64),.5,.5,cols=[(60,62,64),(210,206,196),(110,58,40),(64,96,120),(52,82,62)]); simple('R PVC',(196,192,182),.5); simple('R Dark',(24,22,20),.9,dirt=.1); simple('R Steel',(150,152,154),.35,.85); simple('R Cloth',(200,60,50),.95,cols=[(196,52,46),(238,232,220),(44,82,150),(236,186,60),(54,120,84),(226,130,150),(246,240,232),(90,60,120),(30,34,44)],dirt=.1); simple('R Pot',(150,84,56),.85); simple('R White Tank',(226,226,220),.5,dirt=.6); simple('R Blue Glass',(20,34,60),.12,dirt=.1)
    g=mat('R Shutter'); u=g.n('ShaderNodeTexCoord').outputs['Object']; z=g.sep(u)[2]; cc=g.ramp(g.m('FRACT',g.mul(g.rand(),6.7)),[(0,lin(150,154,158)[:3]),(.35,lin(60,98,140)[:3]),(.55,lin(150,154,158)[:3]),(.7,lin(66,112,84)[:3]),(.82,lin(172,60,44)[:3]),(.9,lin(186,180,166)[:3])],'CONSTANT'); w=g.m('SINE',g.mul(z,2*math.pi/.085)); ru=g.rng(g.noise(2.4,7,.7),.56,.70); c=g.mix(g.mul(ru,.8),g.v('SCALE',cc,s=g.rng(w,-1,1,.72,1.08)),(.11,.05,.022,1)); g.surf(g.bsdf(Base_Color=c,Roughness=.5,Metallic=.45,Normal=g.bump(w,.8,.012)))
    g=mat('R Board'); im=g.n('ShaderNodeTexImage',{'Vector':g.n('ShaderNodeUVMap').outputs[0]},image=pic(SG+'shops.png')).outputs[0]; c=g.v('SCALE',g.hsv(im,.5,.88,.88),s=g.rng(g.noise(1.2,6),.3,.7,.78,1.08)); c=g.mix(g.mul(g.rng(g.noise(1.,6,.7,vec=g.v('MULTIPLY',g.pos(),(3.,3.,.2))),.52,.74),.35),c,(.06,.05,.04,1)); em=g.n('ShaderNodeAttribute',attribute_type='VIEW_LAYER',attribute_name='city_lights').outputs['Fac']; g.surf(g.bsdf(Base_Color=c,Roughness=.42,Emission_Color=c,Emission_Strength=g.mul(em,2.4)))
    g=mat('R Goods'); im=g.n('ShaderNodeTexImage',{'Vector':g.n('ShaderNodeUVMap').outputs[0]},image=pic(SG+'shelves.jpg')).outputs[0]; em=g.n('ShaderNodeAttribute',attribute_type='VIEW_LAYER',attribute_name='city_lights').outputs['Fac']; g.surf(g.bsdf(Base_Color=im,Roughness=.6,Emission_Color=g.v('MULTIPLY',im,(1.,.90,.74)),Emission_Strength=g.m('ADD',g.mul(em,4.),.22)))
    g=mat('R Boundary'); d=g.v('MULTIPLY',g.two('worn_mossy_plasterwall','Diffuse',3.4),tuple(1/tmean('worn_mossy_plasterwall'))); lat=g.hsv(g.two('red_laterite_soil_stones','Diffuse',1.7),.5,.9,.75); c=g.mix(g.rng(g.noise(.035,3),.47,.50),g.v('MULTIPLY',g.attr('col','Color'),d),lat); c=g.mix(g.mul(g.rng(g.noise(.8,7,.7),.42,.62),.7),c,(.035,.037,.026,1)); g.surf(g.bsdf(Base_Color=c,Roughness=.93,Normal=g.bump(g.two('worn_mossy_plasterwall','Displacement',3.4),.8,.03)),avg=g.v('SCALE',g.attr('col','Color'),s=.6))
mats_house()
# ------------------------------------------------------------------ window, door, balcony and shop parts (x = along wall, y = outwards, z = up from floor)
def glassp(b,x0,x1,z0,z1,y=.02,m='R Glass'): b.poly([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)][::-1],m)
def frame_(b,x0,x1,z0,z1,n,m='R Frame',t=.045,d=.05):
    b.box(x0,x1,0,d,z0,z0+t,m); b.box(x0,x1,0,d,z1-t,z1,m)
    for i in range(n+1): x=x0+(x1-x0-t)*i/n; b.box(x,x+t,0,d,z0,z1,m,'k')
def chajja(b,x0,x1,z,d=.48,m='R Shade'): b.poly([(x0,0,z+.10),(x1,0,z+.10),(x1,d,z+.05),(x0,d,z+.05)][::-1],m); b.poly([(x0,0,z),(x1,0,z),(x1,d,z-.02),(x0,d,z-.02)],m); b.box(x0,x1,d-.02,d,z-.03,z+.055,m); b.poly([(x0,0,z),(x0,d,z-.02),(x0,d,z+.05),(x0,0,z+.10)][::-1],m); b.poly([(x1,0,z),(x1,d,z-.02),(x1,d,z+.05),(x1,0,z+.10)],m)
def band(b,x0,x1,z0,z1,w=.09,d=.055,m='R Trim'): b.box(x0-w,x1+w,0,d,z0-w,z0,m); b.box(x0-w,x1+w,0,d,z1,z1+w,m); b.box(x0-w,x0,0,d,z0,z1,m); b.box(x1,x1+w,0,d,z0,z1,m)
def grill(b,x0,x1,z0,z1,y=.045,st=.115,m='R Grill'):
    n=max(2,int((x1-x0)/st))
    for i in range(1,n): x=x0+(x1-x0)*i/n; b.box(x-.007,x+.007,y,y+.014,z0,z1,m,'tb')
    for z in(z0+(z1-z0)*.33,z0+(z1-z0)*.66): b.box(x0,x1,y,y+.014,z-.008,z+.008,m,'lr')
def W_slide(sh=True,w=1.5,h=1.2): b=MB(); z=.95; band(b,-w/2,w/2,z,z+h); glassp(b,-w/2,w/2,z,z+h); frame_(b,-w/2,w/2,z,z+h,3); b.box(-w/2-.12,w/2+.12,0,.12,z-.10,z-.04,'R Trim'); sh and chajja(b,-w/2-.25,w/2+.25,z+h+.12); return b
def W_grill(w=1.3,h=1.25): b=W_slide(True,w,h); grill(b,-w/2,w/2,.95,.95+h); return b
def W_wood(w=1.25,h=1.2,op=1):
    b=MB(); z=.95; band(b,-w/2,w/2,z,z+h,.07); glassp(b,-w/2,w/2,z,z+h,.012); frame_(b,-w/2,w/2,z,z+h,3 if not op else 1,'R Wood',.06); grill(b,-w/2,w/2,z,z+h,.02,.10)
    if op:
        for s in(1,-1):
            a=math.radians(105); x=s*w/2; dx,dy=-s*math.cos(a)*w/2,math.sin(a)*w/2; q=[(x,.05,z),(x+dx,.05+dy,z),(x+dx,.05+dy,z+h),(x,.05,z+h)]; b.poly(q,'R Wood'); b.poly(q[::-1],'R Wood')
    chajja(b,-w/2-.25,w/2+.25,z+h+.12); return b
def W_cage(w=1.5,h=1.25):
    b=W_slide(True,w,h); z=.95; d=.32
    for i in range(12): x=-w/2+w*i/11; b.box(x-.006,x+.006,d,d+.012,z-.05,z+h,'R Grill','tb')
    for zz in(z-.05,z+.35,z+.8,z+h): b.box(-w/2,w/2,d,d+.014,zz-.01,zz+.01,'R Grill'); b.box(-w/2,-w/2+.014,0,d,zz-.01,zz+.01,'R Grill'); b.box(w/2-.014,w/2,0,d,zz-.01,zz+.01,'R Grill')
    b.box(-w/2+.1,-w/2+.35,.06,.26,z-.04,z+.16,'R Pot'); return b
def W_vent(w=.62,h=.5): b=MB(); z=1.65; band(b,-w/2,w/2,z,z+h,.05,.035); b.box(-w/2,w/2,0,.008,z,z+h,'R Dark'); [b.poly([(-w/2,.05,z+h*i/5),(w/2,.05,z+h*i/5),(w/2,.01,z+h*(i+1)/5),(-w/2,.01,z+h*(i+1)/5)][::-1],'R Frame') for i in range(5)]; return b
def W_far(w=1.45,h=1.2): b=MB(); z=.95; glassp(b,-w/2,w/2,z,z+h,.02); b.box(-w/2-.08,w/2+.08,0,.05,z+h,z+h+.07,'R Trim'); b.box(-.03,.03,0,.045,z,z+h,'R Frame','bk'); chajja(b,-w/2-.2,w/2+.2,z+h+.12); return b
def D_main():
    b=MB(); band(b,-.55,.55,.0,2.15,.11,.07); b.box(-.55,.55,0,.03,0,2.15,'R Wood'); [b.box(x0,x0+.42,.03,.05,z,z+.8,'R Wood') for x0 in(-.48,.06) for z in(.2,1.15)]; b.box(.36,.42,.03,.09,1.0,1.06,'R Steel'); b.box(-1.0,1.0,0,.75,-.32,-.16,'R Shade'); b.box(-1.0,1.0,0,.42,-.16,.0,'R Shade'); chajja(b,-1.2,1.2,2.42,1.25); return b
def B_balc(kind,w=2.9,cl=0):
    b=MB(); D=1.2; b.box(-w/2,w/2,0,D,-.14,.0,'R Shade'); b.box(-w/2,w/2,D-.02,D+.02,-.20,.02,'R Trim'); glassp(b,-.85,.85,.05,2.15); frame_(b,-.85,.85,.05,2.15,2); band(b,-.85,.85,.05,2.15,.06,.04)
    if kind=='bars':
        for i in range(int(w/.12)+1): x=-w/2+.02+i*(w-.04)/int(w/.12); b.box(x-.008,x+.008,D-.04,D-.024,0,1.0,'R Grill','tb')
        for i in range(9): y=.04+i*(D-.08)/8; [b.box(s*w/2-.008-(s>0)*.008,s*w/2+.008-(s>0)*.008,y,y+.014,0,1.0,'R Grill','tb') for s in(1,-1)]
        for z in(.10,.95): b.box(-w/2,w/2,D-.05,D-.015,z,z+.04,'R Grill'); [b.box(s*w/2-.02,s*w/2+.02,0,D,z,z+.04,'R Grill') for s in(1,-1)]
    elif kind=='wall':
        b.box(-w/2,w/2,D-.11,D,0,.95,'R Trim'); [b.box(min(s*w/2,s*(w/2-.11)),max(s*w/2,s*(w/2-.11)),0,D,0,.95,'R Trim') for s in(1,-1)]; b.box(-w/2-.03,w/2+.03,D-.14,D+.03,.95,1.01,'R Shade')
    else:
        b.box(-w/2,w/2,D-.03,D-.018,.08,1.0,'R Blue Glass'); b.box(-w/2,w/2,D-.05,D,1.0,1.05,'R Steel'); [b.box(s*w/2-.012,s*w/2+.012,0,D,.08,1.0,'R Blue Glass') for s in(1,-1)]
    if cl:
        b.box(-w/2,w/2,.8,.806,2.05,2.056,'R Dark'); rr=random.Random(cl); x=-w/2+.15
        while x<w/2-.4: q=rr.uniform(.28,.6); h=rr.uniform(.4,.95); b.poly([(x,.80,2.05),(x+q,.80,2.05),(x+q-.02,.83,2.05-h),(x+.02,.79,2.05-h)],'R Cloth'); b.poly([(x,.805,2.05),(x+q,.805,2.05),(x+q-.02,.835,2.05-h),(x+.02,.795,2.05-h)][::-1],'R Cloth'); x+=q+rr.uniform(.03,.2)
    return b
def cell(i): c,r=i%4,i//4; return c/4+.004,1-(r+1)/16+.004,(c+1)/4-.004,1-r/16-.004
def shop(i,op,w=3.3):
    """shop front with its own board; returns mesh with picture coordinates"""
    b=MB(); b.box(-w/2,-w/2+.18,0,.10,0,3.,'R Trim'); b.box(w/2-.18,w/2,0,.10,0,3.,'R Trim'); U=[]
    if op: b.poly([(-w/2+.18,.012,.0),(w/2-.18,.012,.0),(w/2-.18,.012,2.35),(-w/2+.18,.012,2.35)][::-1],'R Goods'); U.append((len(b.f)-1,(i%4)/4,.05,(i%4+1)/4,.95)); b.box(-w/2+.2,-.1,.25,.75,0,.95,'R Wood'); b.box(-w/2+.18,w/2-.18,0,.35,2.32,2.42,'R Shutter'); b.box(.2,1.3,.3,.7,0,.35,'R Cloth')
    else: b.box(-w/2+.18,w/2-.18,.0,.05,.0,2.4,'R Shutter')
    b.box(-w/2-.02,w/2+.02,.10,.22,2.45,3.25,'R Steel'); b.poly([(-w/2,.225,2.47),(w/2,.225,2.47),(w/2,.225,3.23),(-w/2,.225,3.23)][::-1],'R Board'); U.append((len(b.f)-1,*cell(i))); b.poly([(-w/2-.1,.22,2.43),(w/2+.1,.22,2.43),(w/2+.1,1.35,2.12),(-w/2-.1,1.35,2.12)],'R Sheet S'); b.poly([(-w/2-.1,.22,2.44),(w/2+.1,.22,2.44),(w/2+.1,1.35,2.13),(-w/2-.1,1.35,2.13)][::-1],'R Sheet S')
    me=b.mesh(f'Shop {i:02d}'); u=me.uv_layers.new(name='UV')
    for f,x0,y0,x1,y1 in U:
        for l in me.polygons[f].loop_indices: c=me.vertices[me.loops[l].vertex_index].co; t=(c.x+w/2)/w; z0=2.47 if y1-y0<.2 else 0; z1=3.23 if y1-y0<.2 else 2.35; u.data[l].uv=(x1+(x0-x1)*t,y0+(y1-y0)*(c.z-z0)/(z1-z0))
    return me
g=mat('R Sheet S'); cc=g.ramp(g.m('FRACT',g.mul(g.rand(),11.3)),[(0,lin(60,92,132)[:3]),(.3,lin(168,172,174)[:3]),(.5,lin(130,50,42)[:3]),(.7,lin(56,104,72)[:3]),(.85,lin(200,170,70)[:3])],'CONSTANT'); g.surf(g.bsdf(Base_Color=g.v('SCALE',cc,s=g.rng(g.noise(2.,6),.3,.7,.6,1.1)),Roughness=.5,Metallic=.3,Normal=g.bump(g.m('SINE',g.mul(g.sep(g.n('ShaderNodeTexCoord').outputs['Object'])[0],38.)),.6,.012)))
MODS=[('slide',W_slide()),('slide2',W_slide(True,1.8,1.3)),('grill',W_grill()),('wood',W_wood()),('wood2',W_wood(1.25,1.2,0)),('cage',W_cage()),('vent',W_vent()),('far',W_far()),('door',D_main()),('bar',B_balc('bars')),('barc',B_balc('bars',2.9,3)),('wal',B_balc('wall')),('walc',B_balc('wall',2.9,8)),('gls',B_balc('glass')),('plain',W_slide(False))]
MODM=[b.mesh('House Part '+n) for n,b in MODS]+[shop(i,i%3!=0) for i in range(24)]; MI={n:i for i,(n,_) in enumerate(MODS)}; SH0=len(MODS)
ac=part('ac1'); MODM.append(ac); MI['ac']=len(MODM)-1; b=MB(); b.cyl(0,.09,0,1,.055,'R PVC',8,cap=False); MODM.append(b.mesh('Rain Pipe')); MI['pipe']=len(MODM)-1; LHP=library('House Parts',MODM)
# ------------------------------------------------------------------ things on roofs
def solar():
    b=MB(); b.poly([(-1.,-.7,.35),(1.,-.7,.35),(1.,.7,1.05),(-1.,.7,1.05)],'R Blue Glass'); b.poly([(-1.,-.7,.33),(1.,-.7,.33),(1.,.7,1.03),(-1.,.7,1.03)][::-1],'R Steel'); [b.box(x,x+.04,y,y+.04,0,z,'R Steel') for x in(-.95,.9) for y,z in((-.68,.35),(.64,1.05))]
    n=len(b.v); m0=b.M; b.M=Matrix.Translation((-1.05,.85,1.15))@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Rotation(math.pi/2,4,'Z'); b.cyl(0,0,0,2.1,.26,'R White Tank',14); b.M=m0; return b.mesh('Solar Water Heater')
def line_():
    b=MB(); [b.box(x-.02,x+.02,-.02,.02,0,1.9,'R Steel') for x in(-2,2)]; rr=random.Random(5)
    for y in(-.25,.25):
        b.box(-2,2,y-.003,y+.003,1.82,1.826,'R Dark'); x=-1.9
        while x<1.5: q=rr.uniform(.35,1.1); h=rr.uniform(.45,1.05); [b.poly([(x,y+e,1.82),(x+q,y+e,1.82),(x+q-.03,y+e+.05,1.82-h),(x+.03,y+e-.03,1.82-h)][::s],'R Cloth') for e,s in((0,1),(.004,-1))]; x+=q+rr.uniform(.04,.4)
    return b.mesh('Clothes Line')
wt=part('tank_black').copy(); wt.name='Part tank_white'; wt.materials.clear(); wt.materials.append(bpy.data.materials['R White Tank']); RT=['tank_black','tank_white','tank_blue','dish1','solar','line','ac1']; LRO=library('Things on Roofs',[part('tank_black'),wt,part('tank_blue'),part('dish1'),solar(),line_(),ac]); RI={k:i for i,k in enumerate(RT)}
# ------------------------------------------------------------------ all buildings
RB=random.Random(21); WALLS=[(236,232,222)]*5+[(240,238,232)]*4+[(230,220,196),(226,212,176),(222,206,164),(214,196,178),(206,180,160),(196,206,190),(182,200,186),(188,200,208),(170,190,206),(206,202,196),(190,186,180),(216,190,150),(200,160,128)]; ROOFS=[(150,146,138),(168,164,156),(132,128,120),(186,182,172),(150,132,116),(120,118,112),(196,192,182)]; TILES=[(150,74,48),(164,82,52),(138,64,42),(120,62,46),(172,96,64),(104,58,46)]; SHEETS=[(46,82,124),(46,82,124),(116,44,38),(116,44,38),(52,98,68),(150,154,158),(168,170,172),(140,60,44)]
rp=[];rw=[];rc_=[]
for r in LN['roads']:
    if r['c'] in('steps','path','footway'): continue
    for q in resample(r['p'],7.): rp.append(q); rw.append(max(r['w'],2.4)); rc_.append(r['c'] in('trunk','primary','secondary','tertiary','trunk_link'))
for y in np.arange(-2300,2050,7.): rp+=[(float(interp(y,hy,hc)),float(y))]; rw.append(24.); rc_.append(True)
KR=KDTree(len(rp)); [KR.insert((x,y,0),i) for i,(x,y) in enumerate(rp)]; KR.balance()
class BM_:
    def __init__(s): s.V=[];s.F=[];s.mi=[];s.uv=[];s.col=[];s.sd=[];s.h=[]
    def face(s,pts,m,uv,c,sd,h=0.): n=len(s.V); s.V+=pts; s.F.append(range(n,n+len(pts))); s.mi.append(m); s.uv+=uv; s.col.append(c); s.sd.append(sd); s.h.append(h)
    def out(s,name,mats,c): return put(fmesh(name,s.V,s.F,mats,s.mi,s.uv,dict(col=('FLOAT_COLOR','FACE',s.col),seed=('FLOAT','FACE',s.sd),hgt=('FLOAT','FACE',s.h))),c)
def obb(P):
    best=None
    for a,q in zip(P,np.roll(P,-1,0)):
        d=q-a; l=math.hypot(*d)
        if l<.5: continue
        d=d/l; n=np.array([-d[1],d[0]]); s=P@d; t=P@n; A=(s.max()-s.min())*(t.max()-t.min())
        if best is None or A<best[0]: best=(A,d,n,s.min(),s.max(),t.min(),t.max())
    return best
def inset(P,d):
    """move every side inwards by d"""
    n=len(P); o=[]
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]; u=b-a; v=c-b; u=u/max(1e-6,math.hypot(*u)); v=v/max(1e-6,math.hypot(*v)); n1=np.array([-u[1],u[0]]); n2=np.array([-v[1],v[0]]); m=n1+n2; k=d/max(.35,1+n1@n2); o.append(b+m*k)
    return np.array(o)
CEN=np.array([np.mean(o['p'],0) for o in BLD]); BAD=pip(CEN[:,0],CEN[:,1],SITE)|nearEntry(CEN[:,0],CEN[:,1],7.)|onMain(CEN[:,0],CEN[:,1],-2.5)|inRiver(CEN[:,0],CEN[:,1])|(np.hypot(CEN[:,0]+188,CEN[:,1]+12)<24)
KB=KDTree(len(CEN)); [KB.insert((x,y,0),i) for i,(x,y) in enumerate(CEN)]; KB.balance()
grp={k:BM_() for k in('near','mid','far')}; IP=[];IR=[];IS=[];IK=[]; TP=[];TR=[];TS=[];TK=[]; WL=BM_(); GP=[];GR_=[]; nb=0
def inst(x,y,z,yaw,k,s=(1,1,1)): IP.append((x,y,z)); IR.append(yaw); IS.append(s); IK.append(k)
def rthing(x,y,z,r,k,s=1.): TP.append((x,y,z)); TR.append(r); TS.append(s); TK.append(RI[k])
MATN=['R Wall','R Roof','R Tiles','R Sheet','R Trim']
for bi,o in enumerate(BLD):
    if BAD[bi]: continue
    P=np.array(o['p'],float); c=CEN[bi]; R=math.hypot(*c); g='near' if R<900 else 'mid' if R<1900 else 'far'; B=grp[g]; h=o['h']; a=o['a']; r=RB.random(); zz=Gz(P[:,0],P[:,1]); zg=float(zz.mean()); zb=float(zz.min())-.8; nb+=1; rich=R<1900
    if h>40 and R>400: h=min(h,130)
    tile=(h<8.5 and a<330 and (r<.62 if o['r']>.60 else r<.30)); sheet=(not tile) and a>260 and h<9 and r>.55; sd=RB.random()*97; w0=RB.choice(WALLS); sp=math.hypot(c[0]+475,c[1]-690)<42 and a>700
    if sp: w0=(74,78,88)
    k_=RB.uniform(.86,1.02); wc=(*[v*k_ for v in lin(*w0)[:3]],1.); top=zg+h; flat=not(tile or sheet); par=(.95 if RB.random()<.8 else .45) if flat and R<1900 else 0.; nf=max(1,round(h/3.15)); fh=h/nf
    kr=KR.find((c[0],c[1],0)); rd=kr[0]; ri=kr[1]; com=rc_[ri] and kr[2]<rw[ri]/2+19 and h<26; apt=h>12.5 and a>170; tr=RB.random(); fin=RB.choice(('slide','slide','grill','wood','wood2','cage','slide2')) if not apt else RB.choice(('slide','slide2','plain','grill')); bal=RB.choice(('bar','wal','gls','bar')) ; accent=(*lin(*RB.choice(((160,70,52),(90,110,120),(170,140,96),(228,224,214),(228,224,214))))[:3],1.)
    n=len(P); best=(-9,0)
    for i in range(n):
        p,q=P[i],P[(i+1)%n]; l=math.dist(p,q)
        if l<1.2: continue
        m_=(p+q)/2; nx,ny=(q[1]-p[1])/l,-(q[0]-p[0])/l; f=((rd.x-m_[0])*nx+(rd.y-m_[1])*ny)/max(3.,math.hypot(rd.x-m_[0],rd.y-m_[1])); s_=f*min(l,9)
        if s_>best[0]: best=(s_,i)
    for i in range(n):
        p,q=P[i],P[(i+1)%n]; l=math.dist(p,q)
        if l<.05: continue
        B.face([(p[0],p[1],zb),(q[0],q[1],zb),(q[0],q[1],top+par),(p[0],p[1],top+par)],0,[(0,zb-zg),(l,zb-zg),(l,h+par),(0,h+par)],wc,sd,h+par); nx,ny=(q[1]-p[1])/l,-(q[0]-p[0])/l; yaw=math.atan2(ny,nx)-math.pi/2; front=(i==best[1])
        if l<1.5: continue
        shops=com and l>3.6 and (front or (kr[2]<rw[ri]/2+10 and ((rd.x-(p[0]+q[0])/2)*nx+(rd.y-(p[1]+q[1])/2)*ny)>1.5)); f0=0
        if shops and rich:
            m=int(l//3.5); f0=1
            for j in range(m): t=(j+.5)/m; inst(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,zg+.12,yaw,SH0+RB.randrange(24),(l/m/3.35,1,min(1.12,fh/3.25)))
        bw=RB.uniform(2.7,3.7) if not apt else 3.3; m=int((l-.3)//bw)
        if m<1: m=1 if l>1.9 else 0
        for j in range(m):
            t=(j+.5)/m; x=p[0]+(q[0]-p[0])*t; y=p[1]+(q[1]-p[1])*t; u=RB.random(); wd=min(1.15,l/m/2.1)
            if apt and l>6 and ((j+i)%3==0 or (front and j%2==0)): ty=bal
            elif u<.10: ty=None
            elif u<.24 and not front: ty='vent'
            else: ty=fin
            for k in range(f0,nf):
                z=zg+k*fh+.05
                if not rich:
                    if ty and RB.random()<.8: inst(x,y,z,yaw,MI['far'] if ty!='vent' else MI['vent'],(wd,1,min(1.1,fh/3.1)))
                    continue
                if front and k==0 and j==m//2 and not shops: inst(x,y,z+.1,yaw,MI['door']); continue
                if ty is None: continue
                kk=ty
                if ty in('bar','wal') and RB.random()<.4: kk=ty+'c'
                if ty in('bar','wal','gls') and k==0: kk=fin
                if not apt and front and k>0 and nf>1 and l>4 and j==m//2 and tr<.55: kk=RB.choice(('bar','barc','wal','walc'))
                inst(x,y,z,yaw,MI[kk],(wd,1,min(1.12,fh/3.05)))
                if RB.random()<(.10 if not apt else .26) and R<1500 and l/m>2.7: inst(x+(q[0]-p[0])/l*(l/m*.42),y+(q[1]-p[1])/l*(l/m*.42),z+1.75,yaw,MI['ac'],(1,1,1))
        if rich and RB.random()<.30: inst(p[0]+(q[0]-p[0])/l*.25,p[1]+(q[1]-p[1])/l*.25,zg-.2,yaw,MI['pipe'],(1,1,h+.3))
        if rich and nf>1 and tr>.62:                                                     # coloured band at every floor
            for k in range(1,nf+(1 if flat else 0)):
                z=zg+k*fh-.12; e=.06; A=(p[0]+nx*e,p[1]+ny*e);C=(q[0]+nx*e,q[1]+ny*e); B.face([(*A,z),(*C,z),(*C,z+.22),(*A,z+.22)],0,[(0,k*fh),(l,k*fh),(l,k*fh+.2),(0,k*fh+.2)],accent,sd,h+3); B.face([(*A,z+.22),(*C,z+.22),(q[0],q[1],z+.22),(p[0],p[1],z+.22)],0,[(0,k*fh)]*4,accent,sd,h+3)
    if flat:
        rc=(*lin(*RB.choice(ROOFS))[:3],1); In=inset(P,.13) if par and n<14 and a>40 else P
        B.face([(x,y,top) for x,y in P],1,[(0,0)]*n,rc,sd)
        if par and R<1500 and In is not P:
            for i in range(n):
                p,q,s,t=P[i],P[(i+1)%n],In[(i+1)%n],In[i]; B.face([(p[0],p[1],top+par),(q[0],q[1],top+par),(s[0],s[1],top+par),(t[0],t[1],top+par)],1,[(0,0)]*4,rc,sd); B.face([(s[0],s[1],top),(t[0],t[1],top),(t[0],t[1],top+par),(s[0],s[1],top+par)],0,[(0,0),(1,0),(1,par),(0,par)],wc,sd,par+.2)
        if a>70 and rich:
            bx=obb(P)
            if bx:
                _,d,nn,a0,a1,b0,b1=bx; L1,L2=a1-a0,b1-b0; pr=(R<1500 and nf<=3 and a<420 and RB.random()<.34); yw=math.atan2(d[1],d[0])
                if pr:                                                                   # steel roof over the terrace, very common on this coast
                    if L2>L1: d,nn,a0,a1,b0,b1=nn,-d,b0,b1,-a1,-a0
                    ov=.7; a0-=ov;a1+=ov;b0-=ov;b1+=ov; hb=(b1-b0)/2; bm=(b0+b1)/2; ze=top+2.3; rh=hb*.26; mp=lambda s,t,z:(float(d[0]*s+nn[0]*t),float(d[1]*s+nn[1]*t),z); sc_=(*lin(*RB.choice(SHEETS))[:3],1) if RB.random()<.75 else None; sl=math.hypot(hb,rh); m=3 if sc_ else 2; sc_=sc_ or (*lin(*RB.choice(TILES))[:3],1); ln=a1-a0
                    B.face([mp(a0,b0,ze),mp(a1,b0,ze),mp(a1,bm,ze+rh),mp(a0,bm,ze+rh)],m,[(0,0),(ln,0),(ln,sl),(0,sl)],sc_,sd); B.face([mp(a1,b1,ze),mp(a0,b1,ze),mp(a0,bm,ze+rh),mp(a1,bm,ze+rh)],m,[(0,0),(ln,0),(ln,sl),(0,sl)],sc_,sd); B.face([mp(a0,bm,ze+rh-.05),mp(a1,bm,ze+rh-.05),mp(a1,b0,ze-.05),mp(a0,b0,ze-.05)],1,[(0,0)]*4,rc,sd); B.face([mp(a1,bm,ze+rh-.05),mp(a0,bm,ze+rh-.05),mp(a0,b1,ze-.05),mp(a1,b1,ze-.05)],1,[(0,0)]*4,rc,sd)
                    for s in np.arange(a0+ov+.2,a1-ov,max(2.4,(ln-2*ov-.4)/max(1,round((ln-1.8)/3.2)))):
                        for t in(b0+ov+.15,b1-ov-.15):
                            for e,f in(((-.05,-.05),(.05,-.05)),((.05,-.05),(.05,.05)),((.05,.05),(-.05,.05)),((-.05,.05),(-.05,-.05))): B.face([mp(s+e[0],t+e[1],top),mp(s+f[0],t+f[1],top),mp(s+f[0],t+f[1],ze+.05),mp(s+e[0],t+e[1],ze+.05)],4,[(0,0)]*4,rc,sd)
                    if R<1300 and RB.random()<.6: q=d*(a0+L1*.3)+nn*bm; rthing(q[0],q[1],top,yw,'line')
                else:
                    am=a0+L1*RB.choice((.24,.74)); bm=b0+L2*RB.choice((.28,.70)); w=min(1.9,L1*.18); e=min(1.6,L2*.2); q=[d*(am+s*w)+nn*(bm+t*e) for s,t in((-1,-1),(1,-1),(1,1),(-1,1))]; hh=2.45
                    if a>85:
                        for i in range(4): p1,p2=q[i],q[(i+1)%4]; B.face([(p1[0],p1[1],top),(p2[0],p2[1],top),(p2[0],p2[1],top+hh),(p1[0],p1[1],top+hh)],0,[(0,0),(3,0),(3,hh),(0,hh)],wc,sd,hh)
                        q2=[d*(am+s*(w+.25))+nn*(bm+t*(e+.25)) for s,t in((-1,-1),(1,-1),(1,1),(-1,1))]; B.face([(x[0],x[1],top+hh+.12) for x in q2],1,[(0,0)]*4,rc,sd); B.face([(x[0],x[1],top+hh) for x in q2][::-1],1,[(0,0)]*4,rc,sd)
                        for i in range(4): p1,p2=q2[i],q2[(i+1)%4]; B.face([(p1[0],p1[1],top+hh),(p2[0],p2[1],top+hh),(p2[0],p2[1],top+hh+.12),(p1[0],p1[1],top+hh+.12)],1,[(0,0)]*4,rc,sd)
                        f_=d*(am+(w+.02))+nn*bm; inst(f_[0],f_[1],top+.05,yw-math.pi/2,MI['door'],(.8,.5,.95)); tk=RB.choice(('tank_black','tank_black','tank_white','tank_blue')); ntk=1 if a<260 else 2+(a>600)+(h>15)
                        for i in range(ntk): t_=d*(am+(i-(ntk-1)/2)*1.35*(1 if ntk<4 else .9))+nn*(bm+RB.uniform(-.3,.3)); rthing(t_[0],t_[1],top+hh+.12,RB.uniform(0,6),tk,RB.uniform(.85,1.2))
                    elif RB.random()<.6: t_=d*am+nn*bm; rthing(t_[0],t_[1],top+.02,RB.uniform(0,6),RB.choice(('tank_black','tank_white','tank_blue')),RB.uniform(.7,1.))
                    if R<1500:
                        for kk,pp in(('solar',.20),('dish1',.34),('line',.26),('dish1',.12)):
                            if RB.random()<pp: t_=d*(a0+L1*RB.uniform(.15,.85))+nn*(b0+L2*RB.uniform(.15,.85)); rthing(t_[0],t_[1],top+.02,(math.radians(RB.uniform(-20,20)) if kk!='line' else yw),kk,RB.uniform(.8,1.05) if kk!='dish1' else RB.uniform(.55,.8))
                        if a>300 and h>9:
                            for i in range(RB.randint(1,5)): t_=d*(a0+L1*RB.uniform(.1,.9))+nn*(b0+L2*RB.uniform(.1,.9)); rthing(t_[0],t_[1],top+.05,yw,'ac1',1.2)
    else:
        bx=obb(P); _,d,nn,a0,a1,b0,b1=bx; ov=.62 if tile else .45
        if (b1-b0)>(a1-a0): d,nn,a0,a1,b0,b1=nn,-d,b0,b1,-a1,-a0
        a0-=ov;a1+=ov;b0-=ov;b1+=ov; hb=(b1-b0)/2; pitch=.50 if tile else .22; rh=hb*pitch; hip=min(hb*.9,(a1-a0)*.42) if tile and RB.random()<.7 else 0.
        mp=lambda s,t,z:(float(d[0]*s+nn[0]*t),float(d[1]*s+nn[1]*t),z); bm=(b0+b1)/2; ze=top-ov*pitch; rc=(*lin(*RB.choice(TILES if tile else SHEETS))[:3],1); m=2 if tile else 3; sl=math.hypot(hb,rh); A,Bb,C,D=mp(a0,b0,ze),mp(a1,b0,ze),mp(a1,b1,ze),mp(a0,b1,ze); R0_,R1_=mp(a0+hip,bm,ze+rh),mp(a1-hip,bm,ze+rh); ln=a1-a0
        B.face([A,Bb,R1_,R0_],m,[(0,0),(ln,0),(ln-hip,sl),(hip,sl)],rc,sd); B.face([C,D,R0_,R1_],m,[(0,0),(ln,0),(ln-hip,sl),(hip,sl)],rc,sd)
        if hip: B.face([Bb,C,R1_],m,[(0,0),(2*hb,0),(hb,sl)],rc,sd); B.face([D,A,R0_],m,[(0,0),(2*hb,0),(hb,sl)],rc,sd)
        else: B.face([Bb,C,R1_],0,[(0,h),(2*hb,h),(hb,h+rh)],wc,sd,h+rh); B.face([D,A,R0_],0,[(0,h),(2*hb,h),(hb,h+rh)],wc,sd,h+rh)
        B.face([D,C,Bb,A],1,[(0,0)]*4,wc,sd)
        if R<1300:                                                                       # edge boards and ridge
            for p,q in((A,Bb),(Bb,C),(C,D),(D,A)): B.face([(p[0],p[1],p[2]-.16),(q[0],q[1],q[2]-.16),(q[0],q[1],q[2]+.02),(p[0],p[1],p[2]+.02)],4,[(0,0)]*4,rc,sd)
            u_=np.array([nn[0],nn[1]])*.16; B.face([(R0_[0]-u_[0],R0_[1]-u_[1],R0_[2]-.05),(R1_[0]-u_[0],R1_[1]-u_[1],R1_[2]-.05),(R1_[0],R1_[1],R1_[2]+.09),(R0_[0],R0_[1],R0_[2]+.09)],m,[(0,0),(ln,0),(ln,.2),(0,.2)],rc,sd); B.face([(R1_[0]+u_[0],R1_[1]+u_[1],R1_[2]-.05),(R0_[0]+u_[0],R0_[1]+u_[1],R0_[2]-.05),(R0_[0],R0_[1],R0_[2]+.09),(R1_[0],R1_[1],R1_[2]+.09)],m,[(0,0),(ln,0),(ln,.2),(0,.2)],rc,sd)
    # plot walls round the houses near home
    if R<1050 and a<420 and not com and h<12 and RB.random()<.72:
        bx=obb(P); _,d,nn,a0,a1,b0,b1=bx; m1=RB.uniform(1.8,4.2); m2=RB.uniform(1.6,3.4); q=[d*s+nn*t for s,t in((a0-m1,b0-m2),(a1+m1,b0-m2),(a1+m1,b1+m2),(a0-m1,b1+m2))]; ok=True
        for (i,(co,ix,ds)) in enumerate(KB.find_n((c[0],c[1],0),5)):
            if ix!=bi and not BAD[ix] and any(pip([v[0]],[v[1]],np.array(q))[0] for v in BLD[ix]['p']): ok=False;break
        if ok:
            hw=RB.uniform(1.35,1.75); cw=(*[v*.92 for v in wc[:3]],1.); fr=None
            for i in range(4):
                p1,p2=q[i],q[(i+1)%4]; l=math.dist(p1,p2); nw=max(1,int(l/4)); pts=[p1+(p2-p1)*k/nw for k in range(nw+1)]; mid_=(p1+p2)/2; e=KR.find((mid_[0],mid_[1],0)); gate=(e[2]<9 and fr is None and l>6)
                if gate: fr=i
                for s,t in zip(pts,pts[1:]):
                    ms=(s+t)/2; e=KR.find((ms[0],ms[1],0))
                    if e[2]<rw[e[1]]/2+.7 or (gate and math.dist(ms,mid_)<2.1) or onMain(ms[0],ms[1],1): continue
                    zs,zt=float(Tz(*s)),float(Tz(*t)); v_=(t-s)/max(.1,math.dist(s,t)); k_=np.array([-v_[1],v_[0]])*.09
                    for sg in(1,-1): x1,x2=(s+k_*sg,t+k_*sg)[::sg]; z1,z2=(zs,zt)[::sg]; WL.face([(x1[0],x1[1],z1-.5),(x2[0],x2[1],z2-.5),(x2[0],x2[1],z2+hw),(x1[0],x1[1],z1+hw)][::-1],0,[(0,0)]*4,cw,sd)
                    WL.face([(s[0]-k_[0]*1.4,s[1]-k_[1]*1.4,zs+hw),(t[0]-k_[0]*1.4,t[1]-k_[1]*1.4,zt+hw),(t[0]+k_[0]*1.4,t[1]+k_[1]*1.4,zt+hw+.05),(s[0]+k_[0]*1.4,s[1]+k_[1]*1.4,zs+hw+.05)],0,[(0,0)]*4,cw,sd)
                if gate: GP.append((mid_[0],mid_[1],float(Tz(*mid_)))); GR_.append(math.atan2((p2-p1)[1],(p2-p1)[0]))
c34=col_('3.4 Buildings')
for o in find('^Buildings (within|900 m|1.9 to)|^Roof Water Tanks'): drop(o)
for k,nm in(('near','Buildings within 900 m'),('mid','Buildings 900 m to 1.9 km'),('far','Buildings 1.9 to 3 km')): grp[k].out(nm,MATN,c34)
WL.out('House Boundary Walls',['R Boundary'],c34)
A=np.array(IP); K=np.array(IK); Rr=np.hypot(A[:,0],A[:,1]); I_R=np.array(IR); I_S=np.array(IS)
for nm,m in(('Windows, Balconies, Shops (0 to 900 m)',Rr<900),('Windows, Balconies, Shops (900 m to 1.9 km)',(Rr>=900)&(Rr<1900)),('Windows (1.9 to 3 km)',Rr>=1900)): scatter(nm,A[m],I_R[m],I_S[m],K[m],LHP,c34)
scatter('Tanks, Dishes, Solar Heaters on Roofs',TP,TR,TS,TK,LRO,c34)
def gate_():
    b=MB(); 
    for s in(1,-1): b.box(s*2.0-.17,s*2.0+.17,-.17,.17,-.4,1.95,'R Trim'); b.box(s*2.0-.22,s*2.0+.22,-.22,.22,1.95,2.03,'R Shade')
    for s in(1,-1):
        x0,x1=(0.02,1.82) if s>0 else (-1.82,-.02); b.box(x0,x1,-.02,.02,.10,.95,'R Grill'); [b.box(x0+(x1-x0)*i/11-.01,x0+(x1-x0)*i/11+.01,-.012,.012,.95,1.55+.12*math.sin(i/11*3.14),'R Grill') for i in range(12)]; b.box(x0,x1,-.02,.02,1.45,1.49,'R Grill')
    return b.mesh('House Gate')
scatter('House Gates',GP,GR_,1.,0,library('House Gates',[gate_()]),c34)
print('   buildings',nb,'parts',len(IP),'roof things',len(TP),'gates',len(GP),flush=True)
# ------------------------------------------------------------------ wider city, 3 to 6.7 km
W=np.load(MD+'real/build_wide.npz')['a'].astype(float); mz_=TER['mid'].astype(float); rg=np.random.default_rng(8); cx,cy,ux,uy,L1,L2,hh,rd_,br=W.T; iz=lambda x,y:mz_[np.clip(((y+7000)/20).round().astype(int),0,700),np.clip(((x+7000)/20).round().astype(int),0,700)]; z0=iz(cx,cy); k=(z0>-12.5)&(L1<160)&(L2<160); cx,cy,ux,uy,L1,L2,hh,rd_,br,z0=[v[k] for v in(cx,cy,ux,uy,L1,L2,hh,rd_,br,z0)]; n=len(cx); ar=L1*L2; u=rg.random(n); town=np.exp(-((cx+4300)**2+(cy-300)**2)/(2*2100**2))+.6*np.exp(-((cx+2500)**2+(cy-3300)**2)/(2*1500**2))
hh=np.where(hh>2.5,hh,np.where(ar<70,3.4,np.where(ar<170,rg.choice((3.8,4.2,6.6,7.),n),np.where(ar<420,rg.choice((4.2,6.8,9.8,10.),n),rg.choice((6.,9.,12.5,15.),n))))); tall=(ar>240)&(ar<1500)&(u<.05+.16*town); hh=np.where(tall,rg.uniform(18,58,n),hh); tl=(hh<8)&(ar<330)&(rg.random(n)<np.where(rd_>.62,.62,.28)); sh=(~tl)&(hh<9)&(ar>240)&(rg.random(n)<.45)
vx,vy=-uy,ux; a_=L1/2; b_=L2/2; C=[(cx+ux*s*a_+vx*t*b_,cy+uy*s*a_+vy*t*b_) for s,t in((-1,-1),(1,-1),(1,1),(-1,1))]; V=np.concatenate([np.stack([x,y,z0-1.],1) for x,y in C]+[np.stack([x,y,z0+hh],1) for x,y in C]); i=np.arange(n); F=[];MI_=[];UV=[];CO=[];SD=[];HG=[]
wl=np.array([lin(*c)[:3] for c in WALLS]); rf=np.array([lin(*c)[:3] for c in ROOFS]); tc=np.array([lin(*c)[:3] for c in TILES]); sc_=np.array([lin(*c)[:3] for c in SHEETS]); wcol=wl[rg.integers(0,len(wl),n)]*rg.uniform(.85,1.,n)[:,None]; sd=rg.random(n)*97; nfl=np.maximum(1,np.round(hh/3.1))
for e,(p,q) in enumerate(((0,1),(1,2),(2,3),(3,0))): ln=(L1 if e%2==0 else L2); nb_=np.maximum(1,np.round(ln/3.3)); F.append(np.stack([p*n+i,q*n+i,(q+4)*n+i,(p+4)*n+i],1)); MI_.append(np.zeros(n)); UV.append(np.stack([np.stack([0*nb_,-.3*0+0*nb_],1),np.stack([nb_,0*nb_],1),np.stack([nb_,nfl],1),np.stack([0*nb_,nfl],1)],1)); CO.append(wcol); SD.append(sd); HG.append(hh)
rcol=np.where(tl[:,None],tc[rg.integers(0,len(tc),n)],np.where(sh[:,None],sc_[rg.integers(0,len(sc_),n)],rf[rg.integers(0,len(rf),n)])); fl=~(tl|sh); j=np.where(fl)[0]; F.append(np.stack([4*n+j,5*n+j,6*n+j,7*n+j],1)); MI_.append(np.ones(len(j))); UV.append(np.zeros((len(j),4,2))); CO.append(rcol[j]); SD.append(sd[j]); HG.append(hh[j])
j=np.where(~fl)[0]; lg=L1[j]>=L2[j]; ax_=np.where(lg[:,None],np.stack([ux,uy],1)[j],np.stack([vx,vy],1)[j]); h1=np.where(lg,a_[j],b_[j]); h2=np.where(lg,b_[j],a_[j]); rh=h2*np.where(tl[j],.5,.22); r0=np.stack([cx[j],cy[j]],1)-ax_*h1[:,None]; r1=np.stack([cx[j],cy[j]],1)+ax_*h1[:,None]; nv=len(V); V=np.concatenate([V,np.c_[r0,z0[j]+hh[j]+rh],np.c_[r1,z0[j]+hh[j]+rh]]); m=len(j); kk=np.arange(m); c4=[4*n+j,5*n+j,6*n+j,7*n+j]; q1=np.where(lg[:,None],np.stack([c4[0],c4[1],nv+m+kk,nv+kk],1),np.stack([c4[1],c4[2],nv+m+kk,nv+kk],1)); q2=np.where(lg[:,None],np.stack([c4[2],c4[3],nv+kk,nv+m+kk],1),np.stack([c4[3],c4[0],nv+kk,nv+m+kk],1)); slp=np.hypot(h2,rh); mm=np.where(tl[j],2,3)
for Q in(q1,q2): F.append(Q); MI_.append(mm); UV.append(np.stack([np.stack([0*h1,0*h1],1),np.stack([2*h1,0*h1],1),np.stack([2*h1,slp],1),np.stack([0*h1,slp],1)],1)); CO.append(rcol[j]); SD.append(sd[j]); HG.append(hh[j])
g=mat('R Wall Far'); c0=g.attr('col','Color'); sd_=g.attr('seed'); uv=g.sep(g.n('ShaderNodeUVMap').outputs[0]); fx,fy=g.m('FRACT',uv[0]),g.m('FRACT',uv[1]); ins=lambda f,a,b:g.mul(g.m('GREATER_THAN',f,a),g.m('LESS_THAN',f,b)); wn=g.mul(ins(fx,.24,.76),ins(fy,.32,.74)); wr=g.n('ShaderNodeTexWhiteNoise',{'Vector':g.n('ShaderNodeCombineXYZ',{0:g.m('FLOOR',uv[0]),1:g.m('FLOOR',uv[1]),2:sd_}).outputs[0]},noise_dimensions='3D').outputs[0]; st=g.rng(g.noise(1.,5,.66,vec=g.v('MULTIPLY',g.pos(),(1.2,1.2,.08))),.45,.75); c=g.mix(g.mul(st,.5),g.v('SCALE',c0,s=g.rng(g.noise(.12,5),.3,.7,.8,1.06)),(.04,.04,.034,1)); shd=ins(fy,.74,.80); c=g.mix(g.mul(shd,.75),c,(.05,.05,.05,1)); c=g.mix(wn,c,g.mix(g.m('GREATER_THAN',wr,.7),(.03,.034,.04,1),(.16,.14,.12,1))); lit=g.mul(g.mul(wn,g.m('GREATER_THAN',wr,.62)),g.n('ShaderNodeAttribute',attribute_type='VIEW_LAYER',attribute_name='city_lights').outputs['Fac']); g.surf(g.bsdf(Base_Color=c,Roughness=g.rng(wn,0,1,.85,.2),Emission_Color=(1.,.74,.42,1),Emission_Strength=g.mul(lit,1.8)))
F_=np.concatenate(F); col=np.c_[np.concatenate(CO),np.ones(len(F_))]; put(fmesh('Buildings 3 to 6.7 km',V,F_,['R Wall Far','R Roof','R Tiles','R Sheet'],np.concatenate(MI_),np.concatenate(UV).reshape(-1,2),dict(col=('FLOAT_COLOR','FACE',col),seed=('FLOAT','FACE',np.concatenate(SD)),hgt=('FLOAT','FACE',np.concatenate(HG)))),c34); print('   wide city',n,flush=True)
