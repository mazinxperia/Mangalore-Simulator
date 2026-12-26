# Cameras, sunset / day / night looks and the READ ME note for the full city file
print('>> cameras and looks',flush=True)
CTX=''; comp=lambda deg:Vector((math.sin(math.radians(deg)),math.cos(math.radians(deg)),0)); NSC_NIGHT=1
_src=open(os.path.join(HERE,'looks.py'),encoding='utf-8').read()
def part(a,b): i=_src.index(a); return _src[i:_src.index(b,i)]
exec(part("cc=newcol('CAMERAS'","CAM['hero']=")); exec(part('def sky(','def compositor(')); exec(part('def setup(','SAZ,SEL='))
def compositor(name,flare,glow,haze,hmax,s):
    s.view_layers[0].use_pass_mist=True; s.view_layers[0].use_pass_z=True
    ng=bpy.data.node_groups.new(name,'CompositorNodeTree'); ng.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); rl=ng.nodes.new('CompositorNodeRLayers'); rl.scene=s; o=ng.nodes.new('NodeGroupOutput'); img=rl.outputs['Image']; x=300; N_=ng.nodes; L_=ng.links
    def mth(op,a,b): 
        m=N_.new('ShaderNodeMath'); m.operation=op; m.use_clamp=True; m.location=(100,-300)
        for i,v in enumerate((a,b)):
            if hasattr(v,'is_output'): L_.new(v,m.inputs[i])
            else: m.inputs[i].default_value=v
        return m.outputs[0]
    f=mth('MULTIPLY',mth('POWER',rl.outputs['Mist'],.75),hmax); f=mth('MULTIPLY',f,mth('LESS_THAN',rl.outputs['Depth'],24000.)); mx=N_.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.name=mx.label='DISTANCE HAZE (colour in B)'; L_.new(f,mx.inputs[0]); L_.new(img,mx.inputs[6]); mx.inputs[7].default_value=(*haze,1); img=mx.outputs[2]
    for typ,ins in ([('Fog Glow',{'Threshold':1.6,'Strength':glow,'Size':.75})]+([('Ghosts',{'Threshold':60.0,'Clamp':True,'Maximum':420.0,'Strength':.12*flare,'Iterations':4,'Color Modulation':.35}),('Streaks',{'Threshold':60.0,'Clamp':True,'Maximum':420.0,'Strength':.055*flare,'Streaks':12,'Streaks Angle':math.radians(11),'Iterations':5,'Fade':.955,'Color Modulation':.12})] if flare else [])):
        g=N_.new('CompositorNodeGlare'); g.location=(x,0); x+=260; g.name=g.label='SUN FLARE - '+typ if flare else 'GLOW'; g.inputs['Type'].default_value=typ; g.inputs['Quality'].default_value='Medium' if typ=='Streaks' else 'High'
        for k,v in ins.items(): g.inputs[k].default_value=v
        L_.new(img,g.inputs['Image']); img=g.outputs['Image']
    o.location=(x,0); L_.new(img,o.inputs[0]); return ng
def view(name,p,t,lens,fstop=None):
    c=bpy.data.cameras.new(name); c.lens=lens; c.clip_end=30000; c.clip_start=.05; o=bpy.data.objects.new(name,c); p,t=Vector(p),Vector(t); o.location=p; o.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); cc.objects.link(o)
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=(t-p).length
    return o
if 'CAMS' in globals():
    for nm,p,t,ln in CAMS: CAM[nm]=view(nm,p,t,ln)
CAM['hero']=view('Camera 01 - Sunset over NorthernSky City',(318,18,78),(20,-32,36),24); CAM['three']=view('Camera 08 - All Three Towers',(330,-20,66),(34,-68,33),31); CAM['west']=view('Camera 09 - Three Towers from the West',(-262,-262,58),(36,-74,38),32)
CAM['wide']=view('Camera 02 - Whole Compound from Drone',(178,196,150),(30,-38,26),26)
CAM['mid']=view('Camera 16 - Tower B from Skating Rink',W3(47.5,13.2,1.7),W3(77,-27,12.),18); CAM['photo']=view('Camera 17 - Same as Real Drone Photo',(205,128,66),(20,-50,39),32); CAM['pump']=view('Camera 03 - Pumpwell Flyover',(-462.5,604.5,-1.2),(-492,613.6,1.6),18); CAM['pump2']=view('Camera 07 - Pumpwell from Above',tuple(HP(515.,-26.,25.)[0]),tuple(HP(618.,3.,-1.)[0]),24)
CAM['nh66']=view('Camera 04 - NH66 near Home',tuple(HP(-187.,-5.6,6.)[0]),tuple(HP(70.,3.,1.)[0]),26)
CAM['river']=view('Camera 05 - Netravati River and Bridges',(-650,-1700,150),(-1000,-2900,-10),26)
CAM['sky']=view('Camera 06 - City from High Up',(620,-930,640),(-110,120,0),32)
SAZ,SEL=283,6.0
w_s=sky('Sky - Sunset',SAZ,SEL,.095,.20,(.52,.19,.080,1),(.060,.038,.070,1),1,620); w_d=sky('Sky - Day',215,50,.16,.13,(1.0,.98,.95,1),(.42,.47,.55,1),1,0); w_n=sky('Sky - Night',290,.5,.016,.15,(.050,.047,.062,1),(.016,.018,.032,1),1,0,stars=.35)
for w,st,dp in((w_s,60,5200),(w_d,150,8500),(w_n,100,6000)): w.mist_settings.start=st; w.mist_settings.depth=dp; w.mist_settings.falloff='LINEAR'
s2=bpy.data.scenes.new('2 DAY'); s3=bpy.data.scenes.new('3 NIGHT')
for s in(s2,s3): s.collection.children.link(city); s.collection.children.link(cc)
setup(sc,SAZ,SEL,(1,.44,.17),6.2,.8,w_s,.95,'AgX - Medium High Contrast',dict(window_lights=1.0,stair_lights=1.0,facade_lights=.05,lobby_lights=1.0,inside_lights=1.0,city_lights=.16,street_lights=.25,haze_color=[.33,.20,.155]),compositor('Sunset - Haze, Glow, Sun Flare',1,.45,(.50,.27,.17),.58,sc),'hero')
setup(s2,215,50,(1,.93,.82),4.6,.53,w_d,.35,'AgX - Medium High Contrast',dict(window_lights=0.0,stair_lights=0.0,facade_lights=0.0,lobby_lights=.3,inside_lights=1.0,city_lights=0.0,street_lights=0.0,haze_color=[.52,.64,.80]),compositor('Day - Haze and Soft Glow',0,.10,(.50,.60,.72),.42,s2),'wide')
setup(s3,75,48,(.62,.74,1),.13,2,w_n,2.25,'AgX - Medium High Contrast',dict(window_lights=1.0,stair_lights=1.0,facade_lights=1.0,lobby_lights=1.0,inside_lights=.8,city_lights=.8,street_lights=1.0,haze_color=[.020,.018,.026]),compositor('Night - Haze and Glow',0,.55,(.020,.018,.027),.75,s3),'hero')
for s in(sc,s2,s3):
    for k,d_ in(('inside_lights','Lights inside the clubhouse, show flats and parking'),('city_lights','Windows of the houses around'),('street_lights','Street and highway lamps')): s.id_properties_ui(k).update(min=0,max=5,soft_max=2,description=d_)
    vl=s.view_layers[0]; vl.use_pass_mist=True; vl.use_pass_z=True
bpy.context.window.scene=sc; bpy.context.view_layer.update(); sc.view_layers[0].layer_collection.children[ASSET.name].exclude=True
if os.path.exists(os.path.join(HERE,'readme_city.py')): exec(open(os.path.join(HERE,'readme_city.py'),encoding='utf-8').read())
