# The NorthernSky compound: real plants, pool, lawns, residents
say('compound')
def leafplain(name,target,trans=.45,rough=.5,sat=1.):
    m=bpy.data.materials.get(name)
    if not m: return
    g=G(m,True); r=g.rand(); nz=g.noise(2.6,4); c=g.hsv(tuple(target)+(1.,),g.m('ADD',g.rng(r,0,1,.478,.522),g.mul(g.m('SUBTRACT',nz,.5),.05)),sat,g.mul(g.rng(g.m('FRACT',g.mul(r,7.7)),0,1,.8,1.2),g.rng(nz,.3,.7,.72,1.25))); g.surf(g.cheap(g.n('ShaderNodeMixShader',{0:trans,1:g.bsdf(Base_Color=c,Roughness=rough,Specular_IOR_Level=.35),2:g.n('ShaderNodeBsdfTranslucent',{'Color':g.v('MULTIPLY',c,(1.28,1.25,.72))}).outputs[0]}).outputs[0],target,None,trans))
for n,t in(('Leaf Dark',(.110,.180,.042)),('Leaf Light',(.185,.265,.062)),('Almond Leaf',(.185,.275,.058)),('Grass Blade',(.150,.215,.060)),('Casuarina Leaf',(.120,.165,.062)),('Palm Leaf',(.145,.205,.052)),('Palm Old',(.26,.19,.09)),('Cordyline',(.135,.020,.030)),('Flower Pink',(.62,.06,.22)),('Flower Yellow',(.80,.52,.05)),('Flower White',(.80,.78,.72))): leafplain(n,t)
bark_=mat('Bark'); g=bark_; g._p=g.n('ShaderNodeTexCoord').outputs['Object']; g.surf(g.bsdf(Base_Color=g.two('bark_brown_02','Diffuse',.7),Roughness=.9,Normal=g.bump(g.two('bark_brown_02','Displacement',.7),.8,.02)))
def bbox(me): v=arrays(me)[0] if len(me.uv_layers) else np.array([u.co for u in me.vertices]); return v.min(0),v.max(0)
def fit(new,old,wide=None):
    """same plant size as before, but the real model"""
    a,b=bbox(old); c,d=bbox(new); s=(b[2]-max(a[2],0))/(d[2]-c[2]); 
    if wide: s=max(b[0]-a[0],b[1]-a[1])/max(d[0]-c[0],d[1]-c[1])*wide
    me=merged('Real '+old.name,[(new,0,0,0,0,s)]); return me
def flowers(me,name,n,mats,size=.045,top=.25,seed=1):
    """add small blossoms on the outside of a bush"""
    v,L,S,M,U,ms=arrays(me); rr=np.random.default_rng(seed); z0,z1=v[:,2].min(),v[:,2].max(); r=np.hypot(v[:,0]-v[:,0].mean(),v[:,1]-v[:,1].mean()); sc=(r/r.max())+.9*(v[:,2]-z0)/(z1-z0); k=np.where((sc>np.quantile(sc,.70))&(v[:,2]>z0+(z1-z0)*top))[0]; q=v[rr.choice(k,min(n,len(k)),replace=False)]; b=MB()
    for p in q:
        a=rr.uniform(0,6.28); m=mats[rr.integers(len(mats))]; s=size*rr.uniform(.7,1.4); nrm=Vector((p[0],p[1],(p[2]-z0)*.8)).normalized(); t=nrm.orthogonal().normalized(); w=nrm.cross(t)
        for j in range(5):
            h=a+j*1.2566; d=(t*math.cos(h)+w*math.sin(h)); e=(t*math.cos(h+.6)+w*math.sin(h+.6)); f=(t*math.cos(h-.6)+w*math.sin(h-.6)); c=Vector(p.tolist())+nrm*.012; b.poly([tuple(c),tuple(c+f*s*.7+nrm*.008),tuple(c+d*s*1.1+nrm*.012),tuple(c+e*s*.7+nrm*.008)],m)
    fm=b.mesh(name+' blossoms'); fm.uv_layers.new(name='UVMap'); return merged(name,[(me,0,0,0,0,1),(fm,0,0,0,0,1)])
PHM=AST+'polyhaven/models/'
def phobj(k,pat):
    """small plants from Poly Haven"""
    f=f'{PHM}{k}/{k}_1k.blend'
    with bpy.data.libraries.load(f) as (a,b): b.objects=[n for n in a.objects if re.search(pat,n)]
    out=[]
    for o in b.objects:
        if o and o.type=='MESH' and len(o.data.polygons): me=o.data; me.name=f'PH {o.name}'; (len(me.uv_layers) or me.uv_layers.new(name='UVMap')); out.append(me)
        if o: bpy.data.objects.remove(o)
    for me in out:
        for m in me.materials:
            for n in (m.node_tree.nodes if m and m.node_tree else []):
                if n.type=='TEX_IMAGE' and n.image: n.image.filepath=PHM+k+'/textures/'+os.path.basename(n.image.filepath.replace('\\','/'))
    return out
GR={'berm':phobj('grass_bermuda_01','_(small|medium|single)_[a-f]$'),'med1':phobj('grass_medium_01','_(small|medium|large|tall)_[a-z]_LOD1$'),'med1t':phobj('grass_medium_01','_tiny_[a-z]_LOD1$'),'med2':phobj('grass_medium_02','_[a-e]$'),'weed':phobj('weed_plant_02','_LOD1$'),'dand':phobj('dandelion_01','_[a-e]_LOD1$'),'fern':phobj('fern_02','.'),'nettle':phobj('nettle_plant','_LOD1$'),'peri':phobj('periwinkle_plant','_LOD2$'),'sh1':phobj('shrub_01','_LOD2$'),'sh3':phobj('shrub_03','_LOD1$'),'sh4':phobj('shrub_04','_LOD2$'),'sh2':phobj('shrub_02','_LOD2$'),'twig':phobj('dry_branches_medium_01','.')}
TG={'berm':(.120,.200,.046),'med1':(.125,.195,.050),'med1t':(.120,.190,.048),'med2':(.130,.190,.055),'weed':(.105,.170,.046),'dand':(.110,.180,.048),'fern':(.095,.170,.044),'nettle':(.090,.150,.044),'peri':(.080,.150,.048),'sh1':(.100,.160,.050),'sh3':(.100,.165,.046),'sh4':(.095,.150,.046),'sh2':(.100,.165,.044)}
for k,t in TG.items():
    for me in GR[k]: leafmat(me,'.',t,trans=.42,var=.16,hv=.02)
print('   plants',{k:len(v) for k,v in GR.items()},flush=True)
def patch(name,mix,size,seed,mats=None):
    """one square of ground cover; mix=(kind,how many,small,big)"""
    rr=random.Random(seed); it=[]
    for k,n,a,b in mix:
        for _ in range(n): it.append((rr.choice(GR[k]),rr.uniform(-size/2,size/2),rr.uniform(-size/2,size/2),-.004,rr.uniform(0,6.283),rr.uniform(a,b)))
    return merged(name,it)
def litter(name,n,size,seed):
    b=MB(); rr=random.Random(seed)
    for _ in range(n):
        x,y=rr.uniform(-size/2,size/2),rr.uniform(-size/2,size/2); a=rr.uniform(0,6.28); l=rr.uniform(.035,.085); w=l*rr.uniform(.35,.55); t=Vector((math.cos(a),math.sin(a),0)); s=Vector((-t.y,t.x,0)); z=rr.uniform(.004,.02); c=rr.uniform(-.012,.02); p=Vector((x,y,z)); q=[p-t*l,p-s*w+Vector((0,0,c)),p+t*l+Vector((0,0,c*.6)),p+s*w+Vector((0,0,c))]; b.poly([tuple(v) for v in q],rr.choice(('Dry Leaf A','Dry Leaf A','Dry Leaf B','Dry Leaf C')))
    me=b.mesh(name); me.uv_layers.new(name='UVMap'); return me
for n,t in(('Dry Leaf A',(.24,.14,.06)),('Dry Leaf B',(.34,.23,.08)),('Dry Leaf C',(.13,.07,.035))): (bpy.data.materials.get(n) or bpy.data.materials.new(n)); leafplain(n,t,.3,.7)
GCV=[patch('Lawn A',[('berm',1500,.55,.95)],1.15,1),patch('Lawn B',[('berm',1400,.55,1.0),('med1t',60,.5,.8)],1.15,2),patch('Lawn C',[('berm',1450,.5,.9),('weed',7,.5,.9)],1.15,3),
     patch('Meadow A',[('med1t',420,.7,1.3),('med1',110,.6,1.1),('weed',16,.7,1.5)],1.3,4),patch('Meadow B',[('med1t',380,.7,1.3),('med1',80,.7,1.2),('dand',12,.6,1.1),('weed',12,.8,1.5)],1.3,5),patch('Meadow C',[('med2',14,.6,1.1),('med1',120,.7,1.2),('nettle',8,.8,1.4)],1.3,6),
     patch('Wild A',[('fern',5,.6,1.1),('med2',10,.7,1.2),('nettle',22,1.,1.8),('sh4',6,.9,1.6),('med1',60,.7,1.2)],1.5,7),patch('Wild B',[('sh2',1,.45,.75),('fern',4,.7,1.2),('weed',26,.9,1.8),('med1',90,.7,1.3)],1.5,8),
     litter('Leaf Litter A',150,1.4,9),litter('Leaf Litter B',90,1.4,10)]; GC={k.name:i for i,k in enumerate(GCV)}; LGC=library('Ground Cover',GCV); print('   ground cover faces',[len(m.polygons) for m in GCV],flush=True)
gcover=patch('Flower Carpet',[('peri',190,.9,1.5)],1.25,11); tallg=patch('Grass Clump',[('med2',5,.9,1.5)],.45,12)
def casu(name,h,seed):
    """feathery casuarina: thin hanging needles"""
    b=MB(); rr=random.Random(seed); b.cyl(0,0,0,h*.55,.15,'Bark',9,r2=.09); b.cyl(0,0,h*.55,h*.97,.09,'Bark',7,r2=.015)
    for i in range(96):
        t=.16+.82*(i/96)**.92; a=i*2.4+rr.uniform(-.5,.5); L_=h*.20*(1-t)**.62*rr.uniform(.75,1.15)+.35; p=Vector((0,0,h*t)); d=Vector((math.cos(a),math.sin(a),rr.uniform(.35,.8))).normalized(); q=[p]
        for k in range(6): d=(d+Vector((0,0,-.10))).normalized(); q.append(q[-1]+d*L_/6)
        for u,v in zip(q,q[1:]): s=Vector((-d.y,d.x,0)).normalized()*.012; b.poly([tuple(u-s),tuple(u+s),tuple(v+s*.7),tuple(v-s*.7)],'Bark')
        for k in range(1,7):
            for _ in range(7):
                o=q[k-1].lerp(q[k],rr.random()); e=(d*rr.uniform(.3,1.)+Vector((rr.uniform(-.8,.8),rr.uniform(-.8,.8),rr.uniform(-1.1,.1)))).normalized(); m=rr.uniform(.22,.55)
                for _ in range(5): f=(e+Vector((rr.uniform(-.35,.35),rr.uniform(-.35,.35),rr.uniform(-.5,.1)))).normalized(); s=f.orthogonal().normalized()*.0055; w=o+f*m*.6+Vector((0,0,-.03)); z=o+f*m+Vector((0,0,-.12*m)); b.poly([tuple(o-s),tuple(o+s),tuple(w+s),tuple(w-s)],'Casuarina Leaf'); b.poly([tuple(w-s),tuple(w+s),tuple(z)],'Casuarina Leaf')
    me=b.mesh(name); me.uv_layers.new(name='UVMap'); return me
def layered(name,h,seed):
    """layered almond tree (Terminalia): flat storeys of small leaves"""
    b=MB(); rr=random.Random(seed); b.cyl(0,0,0,h*.96,.075,'Bark',9,r2=.02); T_=6
    for t in range(T_):
        z=h*(.36+.60*t/(T_-1)); R=h*(.40-.055*t)*rr.uniform(.92,1.08); n=rr.randint(6,8); a0=rr.uniform(0,6.28)
        for i in range(n):
            a=a0+i*6.283/n+rr.uniform(-.18,.18); d=Vector((math.cos(a),math.sin(a),0)); s=Vector((-d.y,d.x,0)); e=R*rr.uniform(.8,1.1); b.poly([(0,0,z-.012),tuple(d*e+Vector((0,0,z+.10))),tuple(d*e+Vector((0,0,z+.115))),(0,0,z+.022)],'Bark'); b.poly([tuple(s*.012+Vector((0,0,z))),tuple(d*e+Vector((0,0,z+.1))),tuple(-s*.012+Vector((0,0,z)))],'Bark')
            for k in range(1,12):
                r=e*k/11
                for sd in(-1,1):
                    w=(1-abs(k/11-.55)*1.1)*e*.36
                    for j in range(4):
                        o=d*r+s*sd*w*j/3.*rr.uniform(.7,1.1)+Vector((rr.uniform(-.05,.05),rr.uniform(-.05,.05),z+.09+.05*rr.random()))
                        for q in range(6): f=q*1.047+rr.uniform(-.3,.3); l=rr.uniform(.055,.095); u=Vector((math.cos(f),math.sin(f),rr.uniform(-.1,.45))).normalized(); v=Vector((-u.y,u.x,0)).normalized()*l*.30; b.poly([tuple(o),tuple(o+u*l*.6-v),tuple(o+u*l),tuple(o+u*l*.6+v)],'Almond Leaf')
    me=b.mesh(name); me.uv_layers.new(name='UVMap'); return me
BG=flowers(PM['bush3'],'Bougainvillea Real',2600,['Flower Pink','Flower Pink','Flower Pink','Flower White'],.030,.12,3); SF=flowers(PM['bush1'],'Flower Bush Real',420,['Flower Pink','Flower White','Flower Yellow'],.034,.15,4); HB=PM['bush2']
RP={'Casuarina Tree A':casu('Casuarina Real A',12.5,3),'Casuarina Tree B':casu('Casuarina Real B',9.,4),'Layered Almond Tree A':layered('Layered Almond Real A',6.2,1),'Layered Almond Tree B':layered('Layered Almond Real B',4.8,2),'Hedge Bush Light':PM['bush1'],'Hedge Bush':PM['bush2'],'Ground Cover White':gcover,'Bougainvillea':BG,'Garden Tree A':PM['tree_small'],'Garden Tree B':PM['tree_small'],'Shrub A':PM['bush1'],'Shrub B':PM['bush3'],'Shrub Flower':SF,'Tall Grass':tallg,'Coconut Palm A':PM['palm_a'],'Coconut Palm B':PM['palm_b'],'Pot Plant A':PM['bush1'],'Pot Plant C':SF,'Pot Plant D':PM['bush3']}
NEW={}
def newfor(me):
    k=re.sub(r'\.\d+$','',me.name); return None if k not in RP else NEW.setdefault(me.name,None) or NEW.__setitem__(me.name,fit(RP[k],me,1.05 if k in('Ground Cover White',) else None)) or NEW[me.name]
olds={m.name:m for m in list(bpy.data.meshes) if re.sub(r'\.\d+$','',m.name) in RP and m.users}
for m in list(olds.values()):
    nm=newfor(m); [setattr(o,'data',nm) for o in bpy.data.objects if o.type=='MESH' and o.data==m]
def lighter(me,ratio):
    """same shape with fewer faces"""
    o=bpy.data.objects.new('tmp',me); SC['DAY'].collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=ratio; vl=SC['DAY'].view_layers[0]; vl.update(); dg=vl.depsgraph; q=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); bpy.data.objects.remove(o); return q
ac_=lighter(part('ac1'),.16); print('   air conditioner faces',len(part('ac1').polygons),'->',len(ac_.polygons),flush=True)
for m in [m for m in bpy.data.meshes if re.sub(r'\.\d+$','',m.name)=='AC Unit']: q=merged('Real AC Unit',[(ac_,0,.15,0,0,.96)]); [setattr(o,'data',q) for o in bpy.data.objects if o.type=='MESH' and o.data==m]
print('   plants swapped',len(NEW),flush=True)
# pool: small blue mosaic, moving light lines, clear water
g=mat('Pool Mosaic'); p=g.pos(); q=g.v('SCALE',p,s=1/.05); wn=g.n('ShaderNodeTexWhiteNoise',{'Vector':g.v('FLOOR',g.v('ADD',q,(.013,.017,.011)))},noise_dimensions='3D').outputs[0]; tc=g.ramp(wn,[(0,(.006,.030,.150)),(.30,(.010,.055,.240)),(.55,(.016,.090,.330)),(.78,(.008,.040,.190)),(.92,(.040,.150,.420))],'CONSTANT'); f=g.v('FRACTION',g.v('ADD',q,(.013,.017,.011))); s=g.sep(g.v('ABSOLUTE',g.v('SUBTRACT',f,(.5,.5,.5)))); nr=g.sep(g.v('ABSOLUTE',g.n('ShaderNodeNewGeometry').outputs['Normal'])); mx=g.m('MAXIMUM',g.m('MAXIMUM',g.mul(s[0],g.m('LESS_THAN',nr[0],.7)),g.mul(s[1],g.m('LESS_THAN',nr[1],.7))),g.mul(s[2],g.m('LESS_THAN',nr[2],.7))); gr=g.m('GREATER_THAN',mx,.455); c=g.mix(gr,tc,(.34,.40,.44,1))
w=g.v('ADD',g.v('MULTIPLY',p,(1.,1.,.0)),g.v('SCALE',g.v('SUBTRACT',g.noise(1.1,3,.5,0.,None,True),(.5,.5,.5)),s=.62)); e1=g.n('ShaderNodeTexVoronoi',{'Vector':w,'Scale':1.55},feature='DISTANCE_TO_EDGE').outputs[0]; e2=g.n('ShaderNodeTexVoronoi',{'Vector':g.v('ADD',w,(3.3,1.7,0)),'Scale':2.3},feature='DISTANCE_TO_EDGE').outputs[0]; ln_=lambda e,k:g.m('POWER',g.m('SUBTRACT',1.,g.rng(e,0.,k)),3.); ca=g.m('MULTIPLY',g.m('ADD',ln_(e1,.17),g.mul(ln_(e2,.14),.65)),g.rng(g.noise(.7,3),.35,.62,.25,1.)); c=g.v('SCALE',c,s=g.m('ADD',.72,g.mul(ca,1.25))); g.surf(g.bsdf(Base_Color=c,Roughness=.18,Specular_IOR_Level=.5),avg=(.018,.075,.27))
g=mat('Pool Water'); p=g.pos(); h=g.add(g.mul(g.noise(1.5,4,.55,.5),1.),g.mul(g.noise(6.5,3,.5),.16)); n=g.bump(h,.16,.10); fr=g.n('ShaderNodeFresnel',{'IOR':1.33,'Normal':n}).outputs[0]; rf=g.n('ShaderNodeBsdfRefraction',{'Color':(.80,.95,.98,1),'Roughness':0.,'IOR':1.33,'Normal':n}).outputs[0]; gl=g.n('ShaderNodeBsdfGlossy',{'Color':(1,1,1,1),'Roughness':.0,'Normal':n}).outputs[0]; a=g.n('ShaderNodeMixShader',{0:fr,1:rf,2:gl}).outputs[0]; lp=g.n('ShaderNodeLightPath').outputs; g.surf(g.n('ShaderNodeMixShader',{0:g.m('MAXIMUM',lp['Is Shadow Ray'],lp['Is Diffuse Ray']),1:a,2:g.n('ShaderNodeBsdfTransparent',{'Color':(.72,.90,.95,1)}).outputs[0]}).outputs[0])
# residents, in plan metres (x along the towers, y across)
RS=[]; cR=col_('2 COMPOUND (inside the gate)')
def res(k,x,y,z,r,s=1.): X,Y=P2W(x,y); RS.append((X,Y,z,math.radians(r-40),PI[k],s))
for a in(('man_walk',47.,6.,.03,80),('woman_stand',33.,1.2,.03,200),('girl_white',31.8,.9,.03,60),('man_stand',62.,-6.,.03,140),('girl_lilac',88.,-8.,.03,20),('man_walk',30.,-14.,.03,250),('man_jacket',26.,-30.,.03,100),('man_bald',-116.2,27.5,-6.4,250),('man_stand',-112.5,30.4,-6.4,90),('man_walk',-90.,-2.,-6.3,60),('man_walk',113.,-44.,.05,10),('man_stand',109.,-51.,.05,130),('man_arms',117.,-38.,.05,300),('man_jacket',112.,-36.,.05,200),('girl_sit_floor',-68.,42.,-6.4,120),('woman_stand',-66.4,41.,-6.4,300),('man_walk',-30.,-10.,.03,170),('girl_white',-27.,12.,.03,30),('man_stand',-81.,46.,.075,220),('girl_lilac',-79.6,45.2,.075,40)): res(*a)
A_=np.array([r[:3] for r in RS]); scatter('Residents and Guard',A_,[r[3] for r in RS],1.,[r[4] for r in RS],LPE,cR)
