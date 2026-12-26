# Real roads, real surfaces for every old material, real traffic
say('roads and surfaces')
VLA=lambda g,n:g.n('ShaderNodeAttribute',attribute_type='VIEW_LAYER',attribute_name=n).outputs['Fac']
for s,v in((SC['SUNSET'],.0),(SC['DAY'],0.),(SC['NIGHT'],.0)): s['wet_roads']=v; s.id_properties_ui('wet_roads').update(min=0,max=1,soft_max=1,description='0 = dry road, 1 = shining road after rain')
def road_mat(name,w,mid=True,edge=True,lanes=2,conc=False,dash=9.,dirt=1.,yellow=False):
    g=mat(name); uv=g.sep(g.n('ShaderNodeUVMap').outputs[0]); U,V=uv[0],uv[1]; wet=VLA(g,'wet_roads'); big=g.noise(.05,5,.6); f1=g.noise(.9,7,.66); f2=g.noise(5.,5,.6)
    if conc: a=g.two('concrete_pavement_02','Diffuse',3.4); c=g.hsv(a,.5,.85,.78); h=g.two('concrete_pavement_02','Displacement',3.4); jo=g.m('LESS_THAN',g.m('ABSOLUTE',g.m('SUBTRACT',g.m('FRACT',g.m('DIVIDE',V,4.)),.5)),.0035); c=g.mix(jo,c,(.03,.028,.025,1))
    else:
        a=g.mix(g.rng(big,.44,.56),g.v('SCALE',g.two('asphalt_04','Diffuse',2.7),s=1.25),g.v('SCALE',g.two('worn_asphalt','Diffuse',3.3),s=.74)); c=g.hsv(a,.5,.5,.74); h=g.fmix(g.rng(big,.44,.56),g.two('asphalt_04','Displacement',2.7),g.two('worn_asphalt','Displacement',3.3))
        cel=g.n('ShaderNodeTexVoronoi',{'Vector':g.v('MULTIPLY',g.pos(),(.16,.16,.16)),'Randomness':1.},distance='CHEBYCHEV',feature='F1'); pc=g.n('ShaderNodeSeparateColor',{0:cel.outputs['Color']}).outputs[0]; pt=g.mul(g.m('GREATER_THAN',pc,.86),g.m('LESS_THAN',cel.outputs['Distance'],g.rng(pc,.86,1.,.16,.34))); c=g.mix(g.mul(pt,.55),c,(.030,.030,.031,1))          # repaired patches
    lw=w/lanes; lf=g.m('MULTIPLY',g.m('FRACT',g.m('DIVIDE',U,lw)),lw); trk=0.
    for o in(-.82,.82): t=g.m('DIVIDE',g.m('SUBTRACT',lf,lw/2+o),.30); trk=g.m('ADD',trk,g.m('EXPONENT',g.mul(-1.,g.mul(t,t)))) if not isinstance(trk,float) else g.m('EXPONENT',g.mul(-1.,g.mul(t,t)))
    oil=g.m('DIVIDE',g.m('SUBTRACT',lf,lw/2),.28); oil=g.mul(g.m('EXPONENT',g.mul(-1.,g.mul(oil,oil))),g.rng(f1,.42,.62)); c=g.v('SCALE',c,s=g.m('SUBTRACT',g.m('SUBTRACT',1.06,g.mul(trk,.16)),g.mul(oil,.24)))
    wear=g.mul(g.rng(g.noise(3.4,7,.74),.36,.58),g.rng(f2,.25,.55,.45,1.)); ln=lambda x,hw:g.m('LESS_THAN',g.m('ABSOLUTE',g.m('SUBTRACT',U,x)),hw); m=None
    if edge: m=g.m('MAXIMUM',ln(.36,.055),ln(w-.36,.055))
    if mid: d=g.mul(ln(w/2,.055),g.m('LESS_THAN',g.m('FRACT',g.m('DIVIDE',V,dash)),.34)); m=g.m('MAXIMUM',m,d) if m is not None else d
    if m is not None: c=g.mix(g.mul(g.mul(m,wear),.80),c,(.52,.36,.08,1) if yellow else (.56,.55,.50,1))
    e=g.m('MINIMUM',U,g.m('SUBTRACT',w,U)); ed=g.rng(g.m('SUBTRACT',e,g.mul(g.m('SUBTRACT',f1,.42),1.7*dirt)),.55*dirt,.02,0.,1.,True) if dirt else 0.
    if dirt: c=g.mix(g.mul(ed,.88),c,g.hsv(g.two('red_dirt_mud_01','Diffuse',2.1),.497,.72,.70)); dust=g.mul(g.rng(g.noise(.32,6),.50,.72),.32*dirt); c=g.mix(dust,c,(.155,.115,.085,1))
    pud=g.mul(g.rng(g.noise(.33,4,.5),.46,.60,0.,1.,True),wet); c=g.v('SCALE',c,s=g.m('SUBTRACT',1.,g.mul(wet,.42))); ro=g.m('SUBTRACT',g.rng(g.mul(trk,1.),0.,1.,.90,.78),0.); ro=g.fmix(wet,ro,g.fmix(pud,.30,.045)); g.surf(g.bsdf(Base_Color=c,Roughness=ro,Specular_IOR_Level=g.fmix(wet,.32,.62),Normal=g.bump(h,g.fmix(pud,.55,.02),.012)),avg=(.21,.195,.17) if conc else (.092,.088,.082))
road_mat('Road Highway',8.,dirt=.8); road_mat('Road Main 8.4',8.4); road_mat('Road Main 9',9.); road_mat('Road Main 8',8.); road_mat('Road Service',6.5,mid=False,dirt=1.3); road_mat('Road Lane',4.,mid=False,edge=False,lanes=1,dirt=1.5); road_mat('Road Concrete',4.,mid=False,edge=False,lanes=1,conc=True,dirt=1.3)
def grassy(name,soil=.35,tint=(.052,.082,.020),size=2.4,dry=.25,stripe=None):
    """living grass: photo detail with a natural green, some dry and bare spots"""
    g=mat(name); d=g.v('MULTIPLY',g.two('leafy_grass','Diffuse',size),tuple(1/tmean('leafy_grass'))); k=g.mix(g.rng(g.noise(.35,5,.6),.36,.64),tint,tuple(v*q for v,q in zip(tint,(1.45,1.22,1.1)))); k=g.mix(g.mul(g.rng(g.noise(.11,5,.62),.50,.68),dry),k,(.165,.125,.052,1)); c=g.v('MULTIPLY',k,d)
    if stripe: y=W_axis(g,stripe[0]); c=g.v('SCALE',c,s=g.fmix(g.m('LESS_THAN',g.m('FRACT',g.m('DIVIDE',y,stripe[1]*2)),.5),.86,1.12))
    if soil: s_=g.rng(g.noise(.42,8,.66),.60-soil*.12,.68-soil*.10,0.,1.); c=g.mix(s_,c,g.hsv(g.two('red_dirt_mud_01','Diffuse',2.2),.497,.72,.66))
    g.surf(g.bsdf(Base_Color=c,Roughness=.93,Specular_IOR_Level=.2,Normal=g.bump(g.two('leafy_grass','Displacement',size),.9,.05)),avg=tuple(v*1.15 for v in tint))
def W_axis(g,a): return g.v('DOT_PRODUCT',g.pos(),(math.cos(math.radians(a)),math.sin(math.radians(a)),0))
grassy('Embankment Grass',.5,dry=.45); grassy('Road Shoulder',1.15,dry=.6); grassy('Lawn',0.,(.044,.084,.016),1.6,.06); grassy('Turf',0.,(.022,.085,.026),1.2,.0,(50,2.4)); grassy('Green Roof',.55,(.060,.085,.022),1.8,.4)
g=mat('Planter Soil'); g.surf(g.bsdf(Base_Color=g.hsv(g.mix(g.rng(g.noise(.8,6),.42,.58),g.two('brown_mud_leaves_01','Diffuse',1.7),g.two('forest_leaves_03','Diffuse',1.7)),.5,.9,.62),Roughness=.95,Normal=g.bump(g.two('brown_mud_leaves_01','Displacement',1.7),1.,.04))); g=mat('Soil'); g.surf(g.bsdf(Base_Color=g.hsv(g.two('brown_mud_leaves_01','Diffuse',1.4),.5,.9,.5),Roughness=.95))
def over(name,t,size,amount=.8,bump=.4,dist=.01,grime=.55,gd=.6,streak=0.,rough=None,val=1.,sat=1.,spec=None,metal=None,obj=False,dirtlow=0.):
    """keep the old colour or pattern, add real photo detail, stains and dirt on top"""
    m=bpy.data.materials.get(name)
    if not m or not m.node_tree: print('   no',name); return
    g=G(m); first=None
    if obj: g._p=g.n('ShaderNodeTexCoord').outputs['Object']
    for b in [n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED']:
        i=b.inputs['Base Color']; base=i.links[0].from_socket if i.links else tuple(i.default_value[:3]); first=base if first is None else first; r=g.v('MULTIPLY',g.two(t,'Diffuse',size),tuple(1/np.maximum(tmean(t),.01))); lum=g.v('DOT_PRODUCT',r,(.3,.5,.2)); r=g.mix(.55,r,g.n('ShaderNodeCombineXYZ',{0:lum,1:lum,2:lum}).outputs[0]); x=g.v('MULTIPLY',base,g.mix(amount,(1,1,1,1),r))
        if val!=1 or sat!=1: x=g.hsv(x,.5,sat,val)
        x=g.v('SCALE',x,s=g.rng(g.noise(.31,5),.3,.7,.88,1.08))
        if streak: x=g.mix(g.mul(g.rng(g.noise(1.,6,.68,vec=g.v('MULTIPLY',g.pos(),(2.1,2.1,.10))),.48,.76),streak),x,(.05,.047,.040,1))
        if grime: x=g.mix(g.m('MULTIPLY',g.mul(g.m('SUBTRACT',1.,g.ao(gd,samples=5)),1.6),g.mul(g.rng(g.noise(2.3,6),.25,.7),grime*1.5),True),x,(.052,.042,.030,1))
        g.t.links.new(x,i); ri=b.inputs['Roughness']; base_r=rough if rough is not None else (ri.default_value if not ri.links else .6); [g.t.links.remove(l) for l in list(ri.links)]; g.t.links.new(g.m('ADD',g.mul(g.m('SUBTRACT',g.two(t,'Rough',size),.5),.35),base_r,True),ri)
        nl=b.inputs['Normal'].links; g.t.links.new(g.bump(g.two(t,'Displacement',size),bump,dist,nl[0].from_socket if nl else None),b.inputs['Normal'])
        if spec is not None: b.inputs['Specular IOR Level'].default_value=spec
        if metal is not None: b.inputs['Metallic'].default_value=metal
    o=next((n for n in g.t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
    if o and first is not None and o.inputs['Surface'].links: g.t.links.new(g.cheap(o.inputs['Surface'].links[0].from_socket,g.v('SCALE',first,s=.88*val)),o.inputs['Surface'])
# towers
for n,a in(('White Paint',.55),('Balcony White',.5),('Soffit',.6),('Olive Paint',.6)): over(n,'plastered_wall_04',2.6,a,.35,.006,.75,.9,.30 if n in('White Paint','Olive Paint') else .12)
over('Roof Tile','dirty_concrete',2.6,.9,.4,.008,.9,1.2,rough=.85); over('Core','dirty_concrete',3.); over('Shaft Dark','dirty_concrete',3.); over('Deck Tile','granite_tile',1.6,.5,.2,.003,.7,.5); over('Louvre','plastered_wall_04',2.,.4,.1,.002,.8,.25); over('Screen White','plastered_wall_04',2.,.35,.12,.002,.6,.3)
over('Red Paint','plastered_wall_04',2.6,.5,.35,.006,.5,.9,.10,val=1.55)
# compound
over('Path Cream','dirty_concrete',2.8,.75,.4,.006,.6,.6,rough=.82,sat=.9); over('Path Terracotta','dirty_concrete',2.4,.8,.4,.006,.6,.6,rough=.82,sat=.88,val=.92); over('Kerb Pink','dirty_concrete',2.,.8,.4,.006,.7,.5,sat=.8,val=.9); over('Skating Concrete','concrete_pavement_03',2.6,.6,.25,.004,.6,.7,rough=.62,sat=.85); over('Ramp Concrete','concrete_pavement_02',3.,.85,.5,.008,.7,.8,rough=.85,val=.86,sat=.8); over('Rubber Waves','asphalt_04',1.4,.45,.4,.004,.5,.5,rough=.8,sat=.88); over('Acrylic Green','asphalt_04',1.4,.45,.3,.003,.4,.5,sat=.85); over('Acrylic Terracotta','asphalt_04',1.4,.45,.3,.003,.4,.5,sat=.85)
over('Entrance Pavers','brick_pavement_02',1.9,.55,.5,.008,.7,.7,rough=.85,sat=.85,val=.92); over('Striped Pavers','brick_pavement_02',1.9,.7,.6,.010,.8,.8,rough=.85,sat=.72,val=.82); over('Grass Block Paving','dirty_concrete',2.2,.7,.5,.01,.6,.5,sat=.9)
for n,s,v in(('Sage Wall',.26,1.22),('Sage Canopy',.24,1.12),('Clubhouse White',.24,1.),('Concrete Plain',.36,1.)): over(n,'plastered_wall_04',2.6,.75,.5,.01,.75,1.1,s,val=v)
over('Old Concrete','worn_mossy_plasterwall',3.4,.7,.5,.01,.85,1.2,.5,val=1.1)
over('Coping Stone','granite_tile',1.3,.6,.35,.004,.7,.4); over('Slate Strip','granite_tile',1.4,.7,.4,.005,.7,.5); over('Slate Tiles','concrete_wall_008',1.8,.6,.6,.01,.6,.6); over('Granite','granite_tile',1.4,.5,.2,.003,.5,.4); over('Bench Stone','granite_tile',1.1,.6,.3,.004,.7,.4)
over('Pergola Steel','rusty_painted_metal',1.4,.35,.2,.002,.6,.3,rough=.5); over('Bench Timber','weathered_brown_planks',1.2,.8,.5,.004,.6,.3)
g=mat('Deck Timber'); q=g.n('ShaderNodeMapping',{'Vector':g.pos(),'Rotation':(0,0,math.radians(50)),'Scale':(1/2.0,)*3}).outputs[0]; c=g.tex('weathered_brown_planks','Diffuse',q); c=g.hsv(c,.495,.92,.92); c=g.v('SCALE',c,s=g.rng(g.noise(.5,5),.3,.7,.8,1.1)); w=VLA(g,'wet_roads'); g.surf(g.bsdf(Base_Color=c,Roughness=g.fmix(w,.68,.22),Specular_IOR_Level=.38,Normal=g.bump(g.tex('weathered_brown_planks','Displacement',q),.75,.012)))
# flyover, highway sides, railway
for n in('Flyover Purple Paint','Flyover Purple Wall','Flyover Stripes'): over(n,'worn_mossy_plasterwall',3.6,.6,.4,.01,.85,1.1,.55,sat=.82,val=.95)
for n in('Barrier White Black','Barrier Yellow Black'): over(n,'worn_plaster_wall',1.8,.85,.5,.008,.9,.5,.4,sat=.8,val=.86)
over('Ballast','gravel_ground_01',1.6,.9,1.,.05,.6,.5); over('Truss Grey','rusty_painted_metal',2.4,.6,.3,.004,.7,.6); over('Galvanised','rusty_painted_metal',2.2,.25,.1,.002,.5,.3); over('Dark Metal','rusty_painted_metal',1.6,.3,.1,.002,.4,.3)
# highway shops: panels with joints
def panel(name,ro=.30,coat=.5,dirt=.35,seam=(1.22,2.44)):
    m=bpy.data.materials.get(name)
    if not m: return
    g=G(m); s=g.sep(g.pos()); first=None
    for b in [n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED']:
        i=b.inputs['Base Color']; base=i.links[0].from_socket if i.links else tuple(i.default_value[:3]); first=base if first is None else first; jy=g.m('LESS_THAN',g.m('ABSOLUTE',g.m('SUBTRACT',g.m('FRACT',g.m('DIVIDE',s[1],seam[0])),.5)),.0055); jz=g.m('LESS_THAN',g.m('ABSOLUTE',g.m('SUBTRACT',g.m('FRACT',g.m('DIVIDE',s[2],seam[1])),.5)),.0028); jn=g.m('MAXIMUM',jy,jz)
        cn=g.n('ShaderNodeTexWhiteNoise',{'Vector':g.n('ShaderNodeCombineXYZ',{0:g.m('FLOOR',g.m('ADD',g.m('DIVIDE',s[1],seam[0]),.5)),1:g.m('FLOOR',g.m('ADD',g.m('DIVIDE',s[2],seam[1]),.5))}).outputs[0]},noise_dimensions='3D').outputs[0]; x=g.v('SCALE',base,s=g.rng(cn,0,1,.90,1.05)); x=g.mix(g.mul(g.rng(g.noise(1.,6,.68,vec=g.v('MULTIPLY',g.pos(),(2.4,2.4,.09))),.46,.76),dirt),x,(.07,.062,.05,1)); x=g.mix(g.m('MULTIPLY',g.m('SUBTRACT',1.,g.ao(.5)),1.2,True),x,(.04,.035,.03,1)); x=g.mix(jn,x,(.012,.012,.012,1)); g.t.links.new(x,i); [g.t.links.remove(l) for l in list(b.inputs['Roughness'].links)]; g.t.links.new(g.m('ADD',ro,g.mul(g.rng(g.noise(1.7,5),.35,.7),.22)),b.inputs['Roughness']); b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.12; g.t.links.new(g.bump(g.add(g.mul(jn,-1.),g.mul(cn,.25)),.35,.006),b.inputs['Normal'])
    o=next((n for n in g.t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
    if o and first is not None and o.inputs['Surface'].links: g.t.links.new(g.cheap(o.inputs['Surface'].links[0].from_socket,g.v('SCALE',first,s=.9)),o.inputs['Surface'])
for n in('Navy Board','Yellow Board','Red Board','White Board','Black Board'): panel(n)
for n in('Bawa Brown','Bawa Mustard','Bawa Grey'): over(n,'plastered_wall_04',2.4,.7,.4,.006,.8,1.,.45)
for n in('Sheet Grey','Sheet Red','Corrugated Sheet'): over(n,'corrugated_iron_02',2.2,.75,.8,.02,.7,.6,.3)
for n in('Sky Blue Board','Leaf Board','Sea Board','Sun Board'): over(n,'painted_plaster_wall',3.,.35,.1,.002,.4,.5,.25)
# ------------------------------------------------------------------ traffic: real vehicles in many colours, with riders
CARC=[(.68,.69,.68)]*7+[(.40,.41,.42)]*3+[(.17,.175,.18)]*2+[(.012,.012,.013)]*2+[(.32,.012,.014),(.25,.02,.02),(.02,.06,.20),(.04,.10,.16),(.17,.09,.045),(.30,.25,.19)]
def paintjob(me,pat,cols=CARC,flake=.25,rough=.32):
    for m in me.materials:
        if m and re.search(pat,m.name,re.I):
            g=G(m); 
            for b in [n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED']: c=g.ramp(g.m('FRACT',g.mul(g.rand(),17.3)),[(i/len(cols),q) for i,q in enumerate(cols)][:32],'CONSTANT'); c=g.mix(g.m('MULTIPLY',g.rng(g.sep(g.n('ShaderNodeTexCoord').outputs['Object'])[2],.55,.1),g.rng(g.noise(3.,5),.35,.65,.05,.6),True),c,(.16,.115,.08,1)); g.t.links.new(c,b.inputs['Base Color']); b.inputs['Metallic'].default_value=flake; [g.t.links.remove(l) for l in list(b.inputs['Roughness'].links)]; b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=1.; b.inputs['Coat Roughness'].default_value=.03
    return me
def carglass(me,pat):
    for m in me.materials:
        if m and re.search(pat,m.name,re.I):
            g=G(m,True); fr=g.n('ShaderNodeFresnel',{'IOR':1.5}).outputs[0]; g.surf(g.n('ShaderNodeMixShader',{0:g.m('ADD',g.mul(fr,1.),.02,True),1:g.n('ShaderNodeBsdfTransparent',{'Color':(.20,.23,.22,1)}).outputs[0],2:g.n('ShaderNodeBsdfGlossy',{'Color':(1,1,1,1),'Roughness':.01}).outputs[0]}).outputs[0])
VP={k:part(k) for k in('swift','alto','nano','duster','honda_city','audi','landcruiser','mini_truck','auto','lorry','bus','bike_gd','bike_red','bike_rx','vespa','bicycle')}
def dump(k): print('   ',k,[(m.name.split(' - ')[-1],[round(v,2) for v in next((n.inputs['Base Color'].default_value[:3] for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),(9,9,9))]) for m in VP[k].materials if m][:40])
if 'dump' in ARG: [dump(k) for k in ARG['dump'].split(',')]
paintjob(VP['swift'],'Swift_Pe'); paintjob(VP['honda_city'],r'material_(6|9)$'); paintjob(VP['mini_truck'],'carroceria004',[(.62,.63,.62),(.62,.63,.62),(.02,.07,.22),(.55,.36,.03),(.30,.02,.02)]); paintjob(VP['bus'],r'standard21$',[(.42,.02,.02),(.03,.10,.32),(.04,.22,.08),(.62,.36,.02),(.42,.02,.02)],0.,.4); paintjob(VP['bus'],r'standard2$',[(.62,.30,.02),(.60,.05,.04),(.02,.18,.42),(.62,.50,.04)],0.,.4); paintjob(VP['alto'],r'- Material$'); paintjob(VP['nano'],'carpaint'); paintjob(VP['duster'],'varnish'); paintjob(VP['audi'],'carPaint'); paintjob(VP['landcruiser'],'Car Paint'); paintjob(VP['vespa'],r'- body',CARC[:6]+[(.30,.012,.014),(.02,.07,.22),(.05,.05,.055),(.10,.16,.13)]); paintjob(VP['bike_red'],'Material011',[(.45,.01,.01),(.01,.01,.012),(.02,.05,.2),(.01,.01,.012)]); paintjob(VP['bike_rx'],'Dark Steel',[(.35,.01,.01),(.01,.01,.012),(.02,.06,.03),(.05,.05,.055)])
def two_autos():
    """Mangalore autos: yellow top with black body, and yellow top with green body"""
    a=VP['auto']; b=a.copy(); b.name='Part auto black'; m=a.materials[0].copy(); m.name='auto - black and yellow'; b.materials.clear(); b.materials.append(m); g=G(m)
    for p in [n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED']:
        i=p.inputs['Base Color']; c=i.links[0].from_socket; s=g.n('ShaderNodeSeparateColor',{0:c},mode='HSV').outputs; gr=g.mul(g.mul(g.m('GREATER_THAN',s[0],.26),g.m('LESS_THAN',s[0],.56)),g.m('GREATER_THAN',s[1],.22)); g.t.links.new(g.mix(gr,c,g.v('SCALE',(.05,.05,.052),s=g.rng(s[2],0.,.5,.4,1.6))),i)
    return b
VP['auto_b']=two_autos()
def rider(v,man,z,x=-.12):
    """bike or scooter with a rider"""
    A=[arrays(VP[v]),arrays(part(man))]; return merged(f'Part {v} with rider',[(VP[v],0,0,0,0,1.),(part(man),x,0,z,math.pi/2,.98)])
MOTO=[rider('vespa','man_sit',.17,-.18),rider('bike_gd','man_sit2',.24,-.10),rider('bike_red','man_sit',.24,-.12),rider('vespa','girl_sit_pink',.12,-.2),rider('bike_rx','man_sit2',.22,-.12)]
VLN=['swift','alto','nano','duster','honda_city','audi','landcruiser','mini_truck','auto_b','auto','lorry','bus','bike_gd','bike_red','bike_rx','vespa','bicycle']; LRV=library('Real Vehicles',[VP[k] for k in VLN]+MOTO); VK={k:i for i,k in enumerate(VLN)}; M0=len(VLN)
rv=random.Random(4); C_=lambda *k:[VK[q] for q in k]
CLS={0:C_('swift','swift','alto','nano'),1:C_('duster','duster','landcruiser','audi'),2:C_('duster','swift','honda_city'),3:C_('honda_city','honda_city','alto','swift'),4:C_('auto_b','auto_b','auto'),5:C_('auto_b','auto'),6:C_('bus'),7:C_('bus'),8:C_('lorry'),11:C_('mini_truck')}; PARK={9:C_('vespa','vespa','bike_gd','bike_red','bike_rx'),10:C_('vespa','bike_gd','bike_rx','bicycle')}
def revehicle(o,parked=False):
    me=o.data; n=len(me.vertices); k=np.empty(n,np.int32); me.attributes['kind'].data.foreach_get('value',k); P=np.empty(n*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); onm=onMain(P[:,0],P[:,1],.5); out=np.empty(n,np.int32)
    for i in range(n):
        q=int(k[i]); shopfront=abs(P[i,0]+206)<9 and -34<P[i,1]<8
        out[i]=(rv.choice(PARK[q]) if (parked or shopfront) else M0+rv.randrange(len(MOTO))) if q in(9,10) else rv.choice(CLS[q])
    me.attributes['kind'].data.foreach_set('value',out); md=o.modifiers[0]; ng=md.node_group; next(x for x in ng.nodes if x.type=='COLLECTION_INFO').inputs['Collection'].default_value=LRV; md.show_viewport=False; print('   ',o.name,n)
for o in find('^Traffic and Parked Vehicles'): revehicle(o)
for o in find('^Parked Cars'): revehicle(o,True)
for o in find('^Car going up the Ramp'): o.data=VP['swift']
# ------------------------------------------------------------------ poles, transformers and thin wires
def pole():
    f=part('pole_power'); A=list(arrays(f)); return f
for o in LIBC.children['Lights and Poles'].objects:
    if 'Power Pole' in o.name and os.path.exists(AST+'lib/pole_real.blend'): o.data=part('pole_real'); o.scale=(.62,.62,1.)
for o in find('^Power Cables$'):
    me=o.data; n=len(me.vertices); v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,4,3); m1=(v[:,0]+v[:,3])/2; m2=(v[:,1]+v[:,2])/2; w=np.array([0,0,.0075],np.float32); v=np.stack([m1-w,m2-w,m2+w,m1+w],1); me.vertices.foreach_set('co',v.ravel()); me.update()

# ------------------------------------------------------------------ showroom windows: you can see the shelves and lamps inside
g=mat('Showroom Window'); nx=g.sep(g.v('ABSOLUTE',g.n('ShaderNodeNewGeometry').outputs['Normal'])); s=g.sep(g.pos()); u=g.fmix(g.m('GREATER_THAN',nx[0],nx[1]),s[0],s[1]); uv=g.n('ShaderNodeCombineXYZ',{0:g.m('FRACT',g.mul(u,1/4.7)),1:g.m('FRACT',g.mul(s[2],1/2.9))}).outputs[0]
if os.path.exists(AST+'signs/shelves.jpg'):
    c=g.n('ShaderNodeTexImage',{'Vector':uv},image=pic(AST+'signs/shelves.jpg'),extension='EXTEND').outputs[0]; c=g.v('MULTIPLY',g.hsv(c,.5,.62,.62),(1.,.93,.80)); fr=g.n('ShaderNodeFresnel',{'IOR':1.5}).outputs[0]; st=g.m('ADD',.32,g.mul(g.attr('city_lights') if 0 else g.n('ShaderNodeAttribute',attribute_name='city_lights',attribute_type='VIEW_LAYER').outputs['Fac'],1.6))
    g.surf(g.n('ShaderNodeMixShader',{0:g.m('ADD',g.mul(fr,.9),.03,True),1:g.n('ShaderNodeEmission',{'Color':c,'Strength':st}).outputs[0],2:g.n('ShaderNodeBsdfGlossy',{'Color':(1,1,1,1),'Roughness':.015}).outputs[0]}).outputs[0]); nw=0; SW=bpy.data.materials['Showroom Window']
    for c_ in [c for c in bpy.data.collections if c.name.startswith('4.1')]:
        for o in c_.objects:
            if o.type!='MESH': continue
            k=[i for i,m in enumerate(o.data.materials) if m and m.name=='Car Glass']
            if not k: continue
            o.data.materials.append(SW); ni=len(o.data.materials)-1
            for p in o.data.polygons:
                if p.material_index in k and p.area>5. and abs(p.normal.z)<.3 and (o.matrix_world@p.center).z-float(Tz(*(o.matrix_world@p.center)[:2]))<8.5: p.material_index=ni; nw+=1
    print('   showroom windows',nw,flush=True)
