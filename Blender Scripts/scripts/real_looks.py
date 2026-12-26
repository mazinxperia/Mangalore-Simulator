# Real skies, clean air, photographic colours and cameras
say('looks')
HD=AST+'polyhaven/hdri/'
SUNMAX=40.                                                                 # brightest spot left in the sky picture
_SUN={}
def sunpos(i):
    """where the sun is in a sky photo, and how strong it is (so a clean sun lamp can replace it)"""
    if not _SUN and os.path.exists(MD+'real/suns.json'): _SUN.update({k:(v[0],v[1],v[2],np.array(v[3])) for k,v in json.load(open(MD+'real/suns.json')).items()})      # measured once, kept
    if i.name not in _SUN:
        w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(h,w,4)[h//2:,:,:3]; l=a.max(2); y,x=np.unravel_index(l.argmax(),l.shape); k=np.where(l>SUNMAX); c=a[k]; om=(2*math.pi/w)*(math.pi/h)*np.cos((k[0]+.5)/h*math.pi); E=((c-np.minimum(c,SUNMAX))*om[:,None]).sum(0) if len(c) else np.zeros(3); W_=(c.sum(1)*om) if len(c) else None
        if W_ is not None and W_.sum()>0 and float(l.max())>5000: q=k[1]-x; q=(q+w//2)%w-w//2; x=x+(q*W_).sum()/W_.sum(); y=(k[0]*W_).sum()/W_.sum()
        _SUN[i.name]=((float(x)+.5)/w,(float(y)+.5)/h*180,float(l.max()),E); del a; json.dump({k:(v[0],v[1],v[2],[float(q) for q in v[3]]) for k,v in _SUN.items()},open(MD+'real/suns.json','w'))
    return _SUN[i.name]
def realsky(name,file,az,strength,sat=1.,gain=(1,1,1),lift=0.):
    """photo sky turned so that its sun stands at compass direction az; the sun itself is cut out and given to a lamp"""
    w=bpy.data.worlds.get(name) or bpy.data.worlds.new(name); w.use_nodes=True; g=type('T',(G,),{'__init__':lambda s,tt:(setattr(s,'t',tt),setattr(s,'x',0),setattr(s,'_p',None))[0]})(w.node_tree); g.t.nodes.clear(); i=pic(HD+file); u,el,pk,E=sunpos(i)
    a=math.radians(az); rot=(.5-u)*2*math.pi-math.atan2(math.cos(a),math.sin(a)); d=g.n('ShaderNodeTexCoord').outputs['Generated']; vec=g.n('ShaderNodeMapping',{'Vector':d,'Rotation':(0,0,rot),'Location':(0,0,lift)}).outputs[0]
    c=g.v('MINIMUM',g.n('ShaderNodeTexEnvironment',{'Vector':vec},image=i).outputs[0],(SUNMAX,)*3); c=g.v('MULTIPLY',g.hsv(c,.5,sat,1.),gain); g.t.links.new(g.n('ShaderNodeBackground',{'Color':c,'Strength':strength}).outputs[0],g.n('ShaderNodeOutputWorld').inputs[0]); w['sun_el']=el; w['sun_az']=az; w['sun_E']=[float(v)*strength for v in E]; print('   sky',name,'sun height',round(el,1),'peak',round(pk),'sun power',[round(float(v)*strength,2) for v in E],flush=True); return w
def compose(s,haze,hmax,start,depth,glow=.0,flare=0.,pw=.72):
    """clean air: only the far distance gets a little blue or gold"""
    old=s.compositing_node_group; ng=bpy.data.node_groups.new('Photo finish - '+s.name,'CompositorNodeTree'); ng.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); N_=ng.nodes; L_=ng.links; rl=N_.new('CompositorNodeRLayers'); rl.scene=s; o=N_.new('NodeGroupOutput'); img=rl.outputs['Image']
    vl=s.view_layers[0]; vl.use_pass_mist=False; vl.use_pass_z=True; s.world.mist_settings.start=start; s.world.mist_settings.depth=depth; s.world.mist_settings.falloff='LINEAR'
    def mth(op,a,b,cl=True):
        m=N_.new('ShaderNodeMath'); m.operation=op; m.use_clamp=cl
        for k,v in enumerate((a,b)):
            if hasattr(v,'is_output'): L_.new(v,m.inputs[k])
            else: m.inputs[k].default_value=v
        return m.outputs[0]
    far=mth('DIVIDE',mth('SUBTRACT',rl.outputs['Depth'],start,False),depth); f=mth('MULTIPLY',mth('MULTIPLY',mth('POWER',far,pw),hmax),mth('LESS_THAN',rl.outputs['Depth'],85000.))      # true distance; the sky itself gets no haze
    vl.use_pass_material_index=True; f=mth('MULTIPLY',f,mth('LESS_THAN',rl.outputs['Material Index'],6.5))      # the mountains carry their own haze (smooth edges)
    s['haze_color']=[float(q) for q in haze]; s['haze_set']=[float(hmax),float(pw),1./depth]
    mx=N_.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.name=mx.label='DISTANCE HAZE (colour in B)'; L_.new(f,mx.inputs[0]); L_.new(img,mx.inputs[6]); mx.inputs[7].default_value=(*haze,1); img=mx.outputs[2]
    J=[]
    if glow: J.append(('Fog Glow',{'Threshold':3.,'Strength':glow,'Size':.6}))
    if flare: J+=[('Streaks',{'Threshold':60.,'Clamp':True,'Maximum':420.,'Strength':.045*flare,'Streaks':12,'Streaks Angle':math.radians(11),'Iterations':4,'Fade':.93}),('Ghosts',{'Threshold':60.,'Clamp':True,'Maximum':420.,'Strength':.05*flare,'Iterations':3,'Color Modulation':.3})]
    for typ,ins in J:
        g=N_.new('CompositorNodeGlare'); g.name=g.label='GLOW' if typ=='Fog Glow' else 'SUN FLARE - '+typ; g.inputs['Type'].default_value=typ; g.inputs['Quality'].default_value='High'
        for k,v in ins.items():
            try: g.inputs[k].default_value=v
            except Exception as e: print('glare',k,e)
        L_.new(img,g.inputs['Image']); img=g.outputs['Image']
    L_.new(img,o.inputs[0]); s.compositing_node_group=ng; s.render.use_compositing=True
def film(s,expo,look='AgX - Medium High Contrast',samples=320,temp=None):
    s.view_settings.view_transform='AgX'; s.view_settings.look=look; s.view_settings.exposure=expo; s.view_settings.gamma=1.; c=s.cycles; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.012; c.use_denoising=True; c.max_bounces=8; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=6; c.transparent_max_bounces=20; s.render.use_texture_cache=True; s.render.use_auto_generate_texture_cache=True; c.sample_clamp_indirect=8.; c.use_fast_gi=False
    if temp and hasattr(s.view_settings,'use_white_balance'): s.view_settings.use_white_balance=True; s.view_settings.white_balance_temperature=temp
def nosun(s):
    for o in s.objects:
        if o.type=='LIGHT' and o.data.type=='SUN': o.hide_render=True; o.hide_viewport=True
DAYSKY='kloofendal_48d_partly_cloudy_puresky_8k.hdr'
def scene4():
    s=next((x for x in bpy.data.scenes if 'AFTERNOON' in x.name),None)
    if not s:
        s=SC['DAY'].copy(); s.name='4 AFTERNOON'
        for o in [o for o in s.collection.objects if o.type=='LIGHT']: s.collection.objects.unlink(o)              # its own sun lamp
    SC['AFTERNOON']=s; return s
scene4()
def sunlamp(s,az,el,energy,col,size):
    """the warm low sun: same direction as the bright spot in the photo sky"""
    o=next((o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN'),None)
    if not o: l=bpy.data.lights.new('SUN - '+s.name,'SUN'); o=bpy.data.objects.new('SUN - '+s.name,l); s.collection.objects.link(o)
    o.hide_render=False; o.hide_viewport=False; l=o.data; l.energy=energy; l.color=col; l.angle=math.radians(size); a,e=math.radians(az),math.radians(el); o.rotation_euler=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y').to_euler(); return o
def sliders(s,**k):
    for a,b in k.items(): s[a]=float(b)
# 1 SUNSET: sun rays through clouds, low golden sun over the sea
SAZ=float(os.environ.get('SAZ',283)); SC['SUNSET'].world=realsky('Real Sky - Sunset','kloppenheim_06_puresky_8k.hdr',SAZ,.42,1.18,(1.10,.97,.88)); sunlamp(SC['SUNSET'],SAZ,7.2,5.4,(1.,.50,.21),.7); film(SC['SUNSET'],.62); compose(SC['SUNSET'],(.78,.50,.33),.42,60,24000,glow=.16,flare=.55,pw=.62); sliders(SC['SUNSET'],window_lights=.6,city_lights=.16,street_lights=.35,inside_lights=1.,facade_lights=.1,stair_lights=1.,lobby_lights=1.)
# 3 NIGHT: blue hour, twenty minutes after sunset, every lamp on
SC['NIGHT'].world=realsky('Real Sky - Blue Hour','qwantani_dusk_2_puresky_4k.hdr',285,.115,1.25,(.62,.74,1.12)); nosun(SC['NIGHT']); film(SC['NIGHT'],2.05); compose(SC['NIGHT'],(.075,.085,.150),.42,500,20000,glow=.30); sliders(SC['NIGHT'],window_lights=.55,city_lights=.30,street_lights=1.,inside_lights=1.,facade_lights=1.,stair_lights=1.,lobby_lights=1.)
SC['DAY'].world=realsky('Real Sky - Morning',DAYSKY,74,.98,1.12,(.975,1.,1.03)); SC['AFTERNOON'].world=realsky('Real Sky - Afternoon',DAYSKY,246,.98,1.12,(.975,1.,1.03))
def scene5():
    """5 ROOMS: soft daylight through the windows, lamps only help a little"""
    s=next((x for x in bpy.data.scenes if 'ROOMS' in x.name),None)
    if not s:
        s=SC['DAY'].copy(); s.name='5 ROOMS (daylight)'
        for o in [o for o in s.collection.objects if o.type=='LIGHT']: s.collection.objects.unlink(o)
    SC['ROOMS']=s; s.world=realsky('Real Sky - Rooms',DAYSKY,300,1.); film(s,2.15); compose(s,(.56,.68,.84),.40,900,34000,glow=.10); sunlamp(s,300,27.,3.4,(1.,.80,.58),.6); c=s.cycles; c.max_bounces=12; c.diffuse_bounces=7; c.transmission_bounces=8; c.sample_clamp_indirect=4.; sliders(s,inside_lights=.20,city_lights=0.,street_lights=0.,window_lights=.2,lobby_lights=1.,stair_lights=1.); return s
def skysun(s,size=.53,k=1.):
    """sun lamp with the strength, colour and direction measured from the sky photo"""
    w=s.world; E=np.array(w['sun_E'][:])*k; m=float(E.max()); return sunlamp(s,w['sun_az'],w['sun_el'],m,tuple(float(v) for v in E/m),size)
for k,az in(('DAY',74),('AFTERNOON',246)): film(SC[k],.42); compose(SC[k],(.56,.70,.92),.24,25,34000,glow=.06,pw=.46); sunlamp(SC[k],az,37.,5.6,(1.,.905,.77),.53); SC[k]['city_lights']=0.; SC[k]['inside_lights']=1.
scene5()
