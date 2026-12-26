# Ground, cameras and the three looks (sunset / day / night).  Shares variables with build_tower_a.py
print('>> ground, cameras, looks',flush=True)
CTX=''
comp=lambda deg:Vector((math.sin(math.radians(deg)),math.cos(math.radians(deg)),0))
# ---------------------------------------------------------------- temporary ground
gr=newcol('GROUND (temporary, until the site is built)',city,'COLOR_06')
def mat_ground():
    h=newmat('Grass Lawn'); pos=h.n('ShaderNodeNewGeometry').outputs['Position']; a=h.n('ShaderNodeTexNoise',{'Vector':pos,'Scale':.35,'Detail':6}).outputs[0]; c=h.n('ShaderNodeTexNoise',{'Vector':pos,'Scale':22,'Detail':4}).outputs[0]
    cr=h.n('ShaderNodeValToRGB',{'Fac':h.n('ShaderNodeMath',{0:h.n('ShaderNodeMath',{0:a,1:.55},operation='MULTIPLY').outputs[0],1:h.n('ShaderNodeMath',{0:c,1:.45},operation='MULTIPLY').outputs[0]},operation='ADD').outputs[0]}); e=cr.color_ramp.elements; e[0].position=.35; e[0].color=srgb(44,62,24); e[1].position=.66; e[1].color=srgb(112,122,58)
    surf(h,h.n('ShaderNodeBsdfPrincipled',{'Base Color':cr.outputs[0],'Roughness':.9,'Normal':h.n('ShaderNodeBump',{'Height':c,'Strength':.7,'Distance':.05}).outputs[0]}).outputs[0])
    h=newmat('Grass Block Paving'); pos=h.n('ShaderNodeNewGeometry').outputs['Position']; br=h.n('ShaderNodeTexBrick',{'Vector':pos,'Scale':2.4,'Color1':srgb(186,178,158),'Color2':srgb(170,162,142),'Mortar':srgb(74,96,38),'Mortar Size':.055,'Mortar Smooth':.35,'Brick Width':.62,'Row Height':.36})
    surf(h,h.n('ShaderNodeBsdfPrincipled',{'Base Color':br.outputs[0],'Roughness':.9,'Normal':h.n('ShaderNodeBump',{'Height':br.outputs[1],'Strength':.5,'Distance':.03}).outputs[0]}).outputs[0])
    for n,c1 in(('Path Cream',srgb(214,192,150)),('Path Terracotta',srgb(196,132,98))):
        h=newmat(n); pos=h.n('ShaderNodeNewGeometry').outputs['Position']; z=h.n('ShaderNodeTexNoise',{'Vector':pos,'Scale':.5,'Detail':7,'Roughness':.65}).outputs[0]; hs=h.n('ShaderNodeHueSaturation',{'Color':c1,'Value':h.n('ShaderNodeMapRange',{'Value':z,'From Min':.3,'From Max':.7,'To Min':.72,'To Max':1.12}).outputs[0]}).outputs[0]
        surf(h,h.n('ShaderNodeBsdfPrincipled',{'Base Color':hs,'Roughness':.62,'Normal':h.n('ShaderNodeBump',{'Height':h.n('ShaderNodeTexNoise',{'Vector':pos,'Scale':18}).outputs[0],'Strength':.12,'Distance':.02}).outputs[0]}).outputs[0])
    h=newmat('Far Land'); pos=h.n('ShaderNodeNewGeometry').outputs['Position']; v=h.n('ShaderNodeMath',{0:h.n('ShaderNodeMath',{0:1,1:h.n('ShaderNodeTexVoronoi',{'Vector':h.n('ShaderNodeVectorMath',{0:pos,1:h.n('ShaderNodeVectorMath',{0:h.n('ShaderNodeTexNoise',{'Vector':pos,'Scale':.3,'Detail':3}).outputs[1],'Scale':5},operation='SCALE').outputs[0]},operation='ADD').outputs[0],'Scale':.16,'Smoothness':.6},feature='SMOOTH_F1').outputs[0]},operation='SUBTRACT').outputs[0],1:h.n('ShaderNodeMath',{0:h.n('ShaderNodeTexNoise',{'Vector':pos,'Scale':1.1,'Detail':6}).outputs[0],1:.8},operation='MULTIPLY').outputs[0]},operation='ADD').outputs[0]; a=h.n('ShaderNodeTexNoise',{'Vector':pos,'Scale':.012,'Detail':8}).outputs[0]
    cr=h.n('ShaderNodeValToRGB',{'Fac':a}); e=cr.color_ramp.elements; e[0].position=.35; e[0].color=srgb(24,40,18); e[1].position=.7; e[1].color=srgb(66,84,38)
    p=h.n('ShaderNodeBsdfPrincipled',{'Base Color':cr.outputs[0],'Roughness':1,'Normal':h.n('ShaderNodeBump',{'Height':v,'Strength':.8,'Distance':1.1}).outputs[0]}).outputs[0]
    dist=h.n('ShaderNodeCameraData').outputs['View Distance']; f=h.n('ShaderNodeMapRange',{'Value':dist,'From Min':250,'From Max':3600,'To Min':0,'To Max':1},interpolation_type='SMOOTHSTEP').outputs[0]
    hz=h.n('ShaderNodeAttribute',attribute_type='VIEW_LAYER',attribute_name='haze_color').outputs['Color']
    surf(h,h.n('ShaderNodeMixShader',{0:f,1:p,2:h.n('ShaderNodeEmission',{'Color':hz}).outputs[0]}).outputs[0])
mat_ground()
def edge(th):                                                      # distance from centre to tower outline
    c,s=abs(math.cos(th)),abs(math.sin(th)); r=1e9
    for nx,ny,d in((1,0,HX),(0,1,HY),((HY-CY)/L,(HX-CX)/L,((HY-CY)*CX+(HX-CX)*HY)/L)):
        k=c*nx+s*ny
        if k>1e-6:r=min(r,d/k)
    return r
SEG=240; ED=[edge(2*math.pi*i/SEG) for i in range(SEG)]; ES=[sum(ED[(i+j)%SEG] for j in range(-16,17))/33 for i in range(SEG)]
def ring(b,f0,f1,z,mat):
    P=lambda i,f:(math.cos(2*math.pi*i/SEG)*f(i%SEG),math.sin(2*math.pi*i/SEG)*f(i%SEG),z)
    for i in range(SEG): b.poly([P(i,f0),P(i,f1),P(i+1,f1),P(i+1,f0)],mat)
w1=lambda i:ES[i]+5.2+1.1*math.sin(i*2*math.pi/SEG*3+1); w2=lambda i:ES[i]+8.4+1.5*math.sin(i*2*math.pi/SEG*2+.4); w3=lambda i:ES[i]+11.2+1.0*math.sin(i*2*math.pi/SEG*3+2)
b=MB(); ring(b,lambda i:ED[i]+.5,w1,-.03,'Grass Block Paving'); ring(b,w1,w2,-.02,'Path Cream'); ring(b,w2,w3,-.02,'Path Terracotta'); ring(b,w3,lambda i:58,-.04,'Grass Lawn')
o=bpy.data.objects.new('Ground - Paths and Lawn',b.mesh('Ground Paths')); o.rotation_euler=(0,0,math.radians(-40)); gr.objects.link(o)
b=MB(); n=96
for r0,r1 in((57.5,300),(300,1500),(1500,9000)):
    for i in range(n): a,c=2*math.pi*i/n,2*math.pi*(i+1)/n; b.poly([(r0*math.cos(a),r0*math.sin(a),-.06),(r1*math.cos(a),r1*math.sin(a),-.06),(r1*math.cos(c),r1*math.sin(c),-.06),(r0*math.cos(c),r0*math.sin(c),-.06)],'Far Land')
gr.objects.link(bpy.data.objects.new('Ground - Far Land to Horizon',b.mesh('Far Land')))
# ---------------------------------------------------------------- temporary trees
def coconut(name,h,seed,fr=24):
    b=MB(); rr=random.Random(seed); lean=rr.uniform(.08,.22)*h; ph=rr.uniform(0,6.28); pts=[]
    for i in range(15): t=i/14; pts.append((Vector((math.cos(ph)*lean*t**1.8,math.sin(ph)*lean*t**1.8,h*t)),.17*(1-t*.45)+(.10 if i==0 else 0)))
    for (p,r),(q,s) in zip(pts,pts[1:]):
        for k in range(9): a,c=k*6.283/9,(k+1)*6.283/9; b.poly([tuple(p+Vector((math.cos(a)*r,math.sin(a)*r,0))),tuple(p+Vector((math.cos(c)*r,math.sin(c)*r,0))),tuple(q+Vector((math.cos(c)*s,math.sin(c)*s,0))),tuple(q+Vector((math.cos(a)*s,math.sin(a)*s,0)))],'Palm Trunk')
    top=pts[-1][0]
    for i in range(7): a=rr.uniform(0,6.28); c=top+Vector((math.cos(a)*.28,math.sin(a)*.28,-.32)); b.cyl(c.x,c.y,c.z-.14,c.z+.14,.13,'Coconut',7)
    for i in range(fr):
        a=i*2.399+rr.uniform(-.15,.15); el=1.15-1.75*(i/fr)**.9; ln=rr.uniform(3.9,4.9); P=[top+Vector((0,0,.1))]; d=Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el))); n=22; mat='Palm Old' if i>fr-4 else None
        for k in range(n): d=(d+Vector((0,0,-.062-.02*k/n))).normalized(); P.append(P[-1]+d*ln/n)
        side=Vector((-math.sin(a),math.cos(a),0))
        for k in range(n): w=.035*(1-k/n)+.008; b.poly([tuple(P[k]-side*w),tuple(P[k]+side*w),tuple(P[k+1]+side*w*.9),tuple(P[k+1]-side*w*.9)],mat or 'Palm Leaf')
        for k in range(2,n+1):
            f=(P[k]-P[k-1]).normalized()
            for j in range(3):
                p=P[k-1].lerp(P[k],j/3); u=(k+j/3)/n; l=1.12*math.sin(math.pi*min(1,u*.86+.12))**.7+.12
                for s in(1,-1): leafq(b,p,side*s+f*.55+Vector((0,0,-.40-rr.uniform(0,.45))),Vector((0,0,1)),l*rr.uniform(.88,1.1),.105,mat or ('Palm Leaf' if rr.random()<.7 else 'Leaf Light'))
    return b.mesh(name)
def canopy(name,h,rad,n,seed):
    b=MB(); rr=random.Random(seed); b.cyl(0,0,0,h*.55,.28,'Bark',8,r2=.17); blobs=[]
    for i in range(9):
        a=i*2.4; r=rad*rr.uniform(.25,.72) if i else 0; c=Vector((math.cos(a)*r,math.sin(a)*r,h*rr.uniform(.62,.84))); blobs.append((c,rad*rr.uniform(.36,.5))); o=Vector((0,0,h*.42)); s=Vector((-math.sin(a),math.cos(a),0))*.07; b.poly([tuple(o-s),tuple(o+s),tuple(c+s*.4),tuple(c-s*.4)],'Bark')
    for i in range(n):
        c,r=rr.choice(blobs); u=rr.uniform(-.55,1); a=rr.uniform(0,6.283); s=math.sqrt(1-u*u); q=rr.uniform(.6,1)**.4; v=Vector((s*math.cos(a),s*math.sin(a),u*.72)); leafq(b,c+v*r*q,v+Vector((rr.uniform(-.7,.7),rr.uniform(-.7,.7),rr.uniform(-.6,.3))),Vector((rr.uniform(-.3,.3),rr.uniform(-.3,.3),1)),rr.uniform(.28,.46),.20,'Leaf Dark' if rr.random()<.65 else 'Leaf Light')
    return b.mesh(name)
leaf('Palm Leaf',srgb(46,78,28),srgb(92,116,44)); leaf('Palm Old',srgb(120,96,44),srgb(156,128,66)); plain('Palm Trunk',srgb(118,106,90),.9,bump=.6,bscale=14,var=.25); plain('Coconut',srgb(122,126,52),.5)
tr=newcol('TREES (temporary, until the site is built)',city,'COLOR_04'); tp=newcol('Coconut Palms',tr,'COLOR_04'); tt=newcol('Leafy Trees',tr,'COLOR_04')
CO=[coconut(f'Coconut Palm {c}',h,i) for i,(c,h) in enumerate(zip('ABCD',(11,14,16.5,13)))]; CT=[canopy('Leafy Tree A',9,4.6,5200,1),canopy('Leafy Tree B',12,6.2,7000,2),canopy('Leafy Tree C',7,3.8,4200,3)]
rt=random.Random(21); used=[]; np_=nt=0
def free(x,y,d): return all((x-a)**2+(y-c)**2>d*d for a,c in used)
for i in range(9000):
    r=62+2300*rt.random()**2.2; a=rt.uniform(0,360); v=comp(a)*r
    if (100<a<128 and r<172) or (128<=a<206 and r<178): continue                                         # keep the main camera's view open
    w=v-comp(168)*148; az=math.degrees(math.atan2(w.x,w.y))%360
    if w.length<330 and 278.5<az<287.5: continue                              # nothing in front of the setting sun
    if 208<a<262 and r<215 and r>120 or not free(v.x,v.y,3.2 if r<220 else 5): continue
    used.append((v.x,v.y)); pal=rt.random()<(.62 if r<350 else .4); me=rt.choice(CO if pal else CT); k=rt.uniform(.82,1.2)
    if pal: np_+=1; nm=f'Coconut Palm {np_:04d}'
    else: nt+=1; nm=f'Leafy Tree {nt:04d}'
    o=bpy.data.objects.new(nm,me); o.matrix_world=Matrix.Translation((v.x,v.y,-.1))@Matrix.Rotation(rt.uniform(0,6.28),4,'Z')@Matrix.Scale(k,4); (tp if pal else tt).objects.link(o)
tb=newcol('Bushes',tr,'COLOR_04')
for i in range(5200):                                                         # low bushes hide the bare trunks
    r=64+900*rt.random()**1.9; a=rt.uniform(0,360); v=comp(a)*r
    if (100<a<200 and r<150) or (208<a<262 and 150<r<190): continue
    k=rt.uniform(.28,.55); me=rt.choice(CT); o=bpy.data.objects.new(f'Bush {i+1:04d}',me); o.matrix_world=Matrix.Translation((v.x,v.y,-k*4.4))@Matrix.Rotation(rt.uniform(0,6.28),4,'Z')@Matrix.Diagonal((k*1.25,k*1.25,k,1)); tb.objects.link(o)
tr.hide_viewport=True
print('   trees',np_,nt,flush=True)
# ---------------------------------------------------------------- cameras
cc=newcol('CAMERAS',sc.collection,'COLOR_08')
def cam(name,bearing,dist,h,look,lens,shift=(0,0),lookb=None,fstop=None):
    c=bpy.data.cameras.new(name); c.lens=lens; c.clip_end=20000; c.clip_start=.1; c.shift_x,c.shift_y=shift; o=bpy.data.objects.new(name,c); p=comp(bearing)*dist+Vector((0,0,h)); o.location=p
    t=Vector(look) if lookb is None else p+comp(lookb[0])*100+Vector((0,0,lookb[1])); o.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); cc.objects.link(o)
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=(t-p).length
    return o
CAM={}
def level(name,bearing,dist,h,aim,lens,sy):                             # level camera, keeps the walls upright
    return cam(name,bearing,dist,h,None,lens,shift=(0,sy),lookb=(aim,0))
CAM['hero']=level('Camera 1 - Cinematic Sunset (main)',168,148,3.0,319,19.5,.200)
CAM['peek']=level('Camera 9 - Sun Behind the Tower',112.6,150,2.6,287,21,.200)
CAM['golden']=cam('Camera 2 - Golden Light Full Tower',238,175,42,(0,0,46),40)
CAM['drone']=cam('Camera 3 - Same as Drone Photo',58,235,64,(0,0,47),58)
CAM['balcony']=cam('Camera 4 - Balcony Close-up',226,46,33,tuple(comp(232)*17+Vector((0,0,36))),42)
CAM['corner']=cam('Camera 5 - Honeycomb Close-up',176,40,20,tuple(comp(176)*18+Vector((0,0,24))),40)
CAM['roof']=cam('Camera 6 - Roof from Drone',190,62,108,(0,0,86),34)
CAM['base']=cam('Camera 7 - Standing at the Base',182,44,1.7,tuple(comp(182)*16+Vector((0,0,9))),24)
CAM['entry']=cam('Camera 8 - Entrance Lobby',130,42,1.75,tuple(comp(130)*20+Vector((0,0,3.6))),32)
# ---------------------------------------------------------------- sky with clouds
def sky(name,az,el,strength,cover,sunlit,shade,top_mul,disc,stars=0,ground=(.02,.02,.02)):
    wd=bpy.data.worlds.new(name); wd.use_nodes=True; wd.node_tree.nodes.clear(); h=N(wd.node_tree); out=h.t.nodes.new('ShaderNodeOutputWorld')
    d=h.n('ShaderNodeTexCoord').outputs['Generated']; sd=comp(az)*math.cos(math.radians(el))+Vector((0,0,math.sin(math.radians(el))))
    st=h.n('ShaderNodeTexSky'); st.sky_type='MULTIPLE_SCATTERING'; st.sun_disc=False; st.sun_elevation=math.radians(max(el,.5)); st.sun_rotation=math.radians(az); st.altitude=60; st.air_density=1.0; st.aerosol_density=1.6 if el<20 else 1.0; st.ozone_density=1.2
    M=lambda op,a,b=0,clamp=False:h.n('ShaderNodeMath',{0:a,1:b},operation=op,use_clamp=clamp).outputs[0]
    sep=h.n('ShaderNodeSeparateXYZ',{0:d}); z=M('MAXIMUM',sep.outputs[2],0.0); den=M('ADD',z,.10)
    P=h.n('ShaderNodeCombineXYZ',{0:M('DIVIDE',sep.outputs[0],den),1:M('DIVIDE',sep.outputs[1],den),2:0}).outputs[0]
    toward=h.n('ShaderNodeVectorMath',{0:P,1:tuple(comp(az)*.16)},operation='ADD').outputs[0]
    def fbm(v,s,det,dist): return h.n('ShaderNodeTexNoise',{'Vector':v,'Scale':s,'Detail':det,'Roughness':.58,'Distortion':dist}).outputs[0]
    n1=fbm(P,.75,9,.35); n2=fbm(toward,.75,9,.35); cir=fbm(h.n('ShaderNodeVectorMath',{0:P,1:(.35,1.5,1)},operation='MULTIPLY').outputs[0],1.6,8,.9)
    cov=h.n('ShaderNodeMapRange',{'Value':n1,'From Min':.62-cover,'From Max':.80-cover*.8,'To Min':0,'To Max':1},interpolation_type='SMOOTHSTEP').outputs[0]
    cv2=M('MULTIPLY',h.n('ShaderNodeMapRange',{'Value':cir,'From Min':.50,'From Max':.82,'To Min':0,'To Max':.6}).outputs[0],1)
    hor=h.n('ShaderNodeMapRange',{'Value':sep.outputs[2],'From Min':.0,'From Max':.13,'To Min':.15,'To Max':1}).outputs[0]
    fac=M('MULTIPLY',M('MAXIMUM',cov,cv2),hor)
    rel=M('ADD',M('MULTIPLY',M('SUBTRACT',n1,n2),4.2),.42,True)
    dot=h.n('ShaderNodeVectorMath',{0:d,1:tuple(sd)},operation='DOT_PRODUCT').outputs['Value']; near=M('POWER',M('MAXIMUM',dot,0),5)
    lit=h.n('ShaderNodeMix',data_type='RGBA'); lit.inputs[6].default_value=shade; lit.inputs[7].default_value=sunlit; h.t.links.new(rel,lit.inputs[0])
    boost=h.n('ShaderNodeVectorMath',{0:lit.outputs[2],'Scale':M('ADD',M('MULTIPLY',near,2.4),.75)},operation='SCALE').outputs[0]
    mx=h.n('ShaderNodeMix',data_type='RGBA'); h.t.links.new(fac,mx.inputs[0]); h.t.links.new(h.n('ShaderNodeVectorMath',{0:st.outputs[0],'Scale':strength},operation='SCALE').outputs[0],mx.inputs[6]); h.t.links.new(boost,mx.inputs[7])
    col=mx.outputs[2]
    if disc:
        lim=(2.3,1.02,.40)                                                       # warm glow round the sun instead of plain white
        warm=h.n('ShaderNodeVectorMath',{0:h.n('ShaderNodeVectorMath',{0:col,1:lim},operation='MULTIPLY').outputs[0],1:h.n('ShaderNodeVectorMath',{0:col,1:lim},operation='ADD').outputs[0]},operation='DIVIDE').outputs[0]
        w_=h.n('ShaderNodeMix',data_type='RGBA'); h.t.links.new(h.n('ShaderNodeMapRange',{'Value':dot,'From Min':.62,'From Max':.965,'To Min':0,'To Max':1},interpolation_type='SMOOTHSTEP').outputs[0],w_.inputs[0]); h.t.links.new(col,w_.inputs[6]); h.t.links.new(warm,w_.inputs[7]); col=w_.outputs[2]
        cam_=h.n('ShaderNodeLightPath').outputs['Is Camera Ray']; core=h.n('ShaderNodeMapRange',{'Value':dot,'From Min':math.cos(math.radians(.42)),'From Max':math.cos(math.radians(.30)),'To Min':0,'To Max':disc}).outputs[0]
        halo=M('MULTIPLY',M('POWER',M('MAXIMUM',dot,0),1400),1.0); s=M('MULTIPLY',M('ADD',core,halo),cam_); col=h.n('ShaderNodeVectorMath',{0:col,1:h.n('ShaderNodeVectorMath',{0:(1,.62,.28),'Scale':s},operation='SCALE').outputs[0]},operation='ADD').outputs[0]
    if stars:
        v=h.n('ShaderNodeTexVoronoi',{'Vector':d,'Scale':190}).outputs[0]; s=h.n('ShaderNodeMapRange',{'Value':v,'From Min':.0,'From Max':.09,'To Min':stars,'To Max':0}).outputs[0]
        s=M('MULTIPLY',s,M('MULTIPLY',M('SUBTRACT',1,fac,True),hor)); col=h.n('ShaderNodeVectorMath',{0:col,1:h.n('ShaderNodeVectorMath',{0:(.9,.95,1),'Scale':s},operation='SCALE').outputs[0]},operation='ADD').outputs[0]
    h.t.links.new(h.n('ShaderNodeBackground',{'Color':col,'Strength':1}).outputs[0],out.inputs[0]); return wd
def compositor(name,flare,glow):
    ng=bpy.data.node_groups.new(name,'CompositorNodeTree'); ng.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); rl=ng.nodes.new('CompositorNodeRLayers'); o=ng.nodes.new('NodeGroupOutput'); img=rl.outputs['Image']; x=300
    for typ,ins in ([('Fog Glow',{'Threshold':1.6,'Strength':glow,'Size':.75})]+([('Ghosts',{'Threshold':60.0,'Clamp':True,'Maximum':420.0,'Strength':.15*flare,'Iterations':4,'Color Modulation':.35}),('Streaks',{'Threshold':60.0,'Clamp':True,'Maximum':420.0,'Strength':.055*flare,'Streaks':12,'Streaks Angle':math.radians(11),'Iterations':5,'Fade':.955,'Color Modulation':.12})] if flare else [])):
        g=ng.nodes.new('CompositorNodeGlare'); g.location=(x,0); x+=260; g.name=g.label='SUN FLARE - '+typ if flare else 'GLOW'; g.inputs['Type'].default_value=typ; g.inputs['Quality'].default_value='Medium' if typ=='Streaks' else 'High'
        for k,v in ins.items(): g.inputs[k].default_value=v
        ng.links.new(img,g.inputs['Image']); img=g.outputs['Image']
    o.location=(x,0); ng.links.new(img,o.inputs[0]); return ng
def setup(s,sun_az,sun_el,sun_col,sun_pow,sun_size,world,exp,look,props,ng,camk):
    s.world=world; s.camera=CAM[camk]; s.render.engine='CYCLES'; c=s.cycles; c.samples=256; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=10; c.diffuse_bounces=4; c.glossy_bounces=5; c.transmission_bounces=6; c.transparent_max_bounces=24; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=8; c.device='GPU'
    s.render.resolution_x,s.render.resolution_y=2560,1280; s.render.film_transparent=False
    s.view_settings.view_transform='AgX'; s.view_settings.look=look; s.view_settings.exposure=exp; s.compositing_node_group=ng
    for nd in ng.nodes:
        if nd.type=='R_LAYERS': nd.scene=s
    for k,v in props.items(): s[k]=v
    for k,dsc in(('window_lights','Lights inside the homes. 0 = off, 1 = on'),('stair_lights','Staircase lights'),('facade_lights','Light lines on the building edges and the name sign'),('lobby_lights','Ground floor lobby and shop lights')): s.id_properties_ui(k).update(min=0,max=5,soft_max=2,description=dsc)
    if sun_pow:
        l=bpy.data.lights.new('SUN - '+s.name,'SUN'); l.energy=sun_pow; l.color=sun_col; l.angle=math.radians(sun_size); o=bpy.data.objects.new('SUN - '+s.name,l); v=comp(sun_az)*math.cos(math.radians(sun_el))+Vector((0,0,math.sin(math.radians(sun_el)))); o.rotation_euler=v.to_track_quat('Z','Y').to_euler(); o.location=(0,0,130); s.collection.objects.link(o)
SAZ,SEL=283,6.0
w_s=sky('Sky - Sunset',SAZ,SEL,.095,.20,(.52,.19,.080,1),(.060,.038,.070,1),1,620); w_d=sky('Sky - Day',95,44,.16,.13,(1.0,.98,.95,1),(.42,.47,.55,1),1,0); w_n=sky('Sky - Night',290,.5,.016,.15,(.050,.047,.062,1),(.016,.018,.032,1),1,0,stars=.35)
s2=bpy.data.scenes.new('2 DAY'); s3=bpy.data.scenes.new('3 NIGHT')
for s in(s2,s3): s.collection.children.link(city); s.collection.children.link(cc)
setup(sc,SAZ,SEL,(1,.42,.15),4.6,.8,w_s,.85,'AgX - Medium High Contrast',dict(window_lights=1.0,stair_lights=1.0,facade_lights=.05,lobby_lights=1.0,haze_color=[.33,.20,.155]),compositor('Sunset - Glow and Sun Flare',1,.45),'hero')
setup(s2,95,44,(1,.92,.80),5.0,.53,w_d,.45,'AgX - Medium High Contrast',dict(window_lights=0.0,stair_lights=0.0,facade_lights=0.0,lobby_lights=.3,haze_color=[.52,.64,.80]),compositor('Day - Soft Glow',0,.10),'drone')
setup(s3,75,48,(.62,.74,1),.085,2,w_n,1.75,'AgX - Medium High Contrast',dict(window_lights=1.0,stair_lights=1.0,facade_lights=1.0,lobby_lights=1.0,haze_color=[.020,.018,.026]),compositor('Night - Glow',0,.55),'golden')
README='''READ ME FIRST - NorthernSky City, Tower A
=========================================
You cannot break anything: press Ctrl+Z to undo.

LOOK AROUND
  Hold the middle mouse button (wheel) and move = turn around
  Scroll the wheel = zoom          Shift + middle mouse = slide
  Press 0 on the number pad = look through the camera
  Press Z, then choose "Rendered" = see real light and materials

CHANGE THE TIME OF DAY
  Top right corner of the window, next to the word "Scene":
  choose  1 SUNSET,  2 DAY  or  3 NIGHT

CHANGE THE LIGHTS
  Right side panel > Scene tab (cone and ball icon) > Custom Properties
  window_lights, stair_lights, facade_lights, lobby_lights   (0 = off, 1 = on)

CHANGE THE SUN FLARE
  Compositing tab at the top > boxes named SUN FLARE > Strength

MAKE A PICTURE
  Click a camera in the CAMERAS folder, press Ctrl + 0 on the number pad, then F12

THE FOLDERS (list at the top right)
  A1 Floors and Balconies     A5 Inside the Rooms
  A2 Red Corners, Honeycomb   A6 Lights
  A3 Roof                     A7 Balcony Items (AC, laundry, chairs)
  A4 Name Sign                A8 Plants
  Click the eye icon beside a folder to hide or show it.
  The TREES folder is switched off while you work, so your PC stays fast.
  Trees still appear in pictures (F12). To see them live, click the small screen icon beside TREES.

NAMES
  Example:  AC Unit 2 - Floor 05 - SW side
  Floor 00 = ground floor. SW = south-west side of the building.

MOVE THE WHOLE TOWER
  Click "TOWER A - MOVE ME" and press G. Everything follows it.
'''
tx=bpy.data.texts.new('READ ME FIRST'); tx.write(README)
bpy.context.window.scene=sc
from mathutils import Euler
for scr in bpy.data.screens:                                               # friendly start view
    for ar in scr.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces.active; sp.clip_end=20000; sp.clip_start=.2; sp.overlay.show_relationship_lines=False; sp.overlay.show_extras=False; sp.shading.type='SOLID'; sp.shading.color_type='MATERIAL'; sp.shading.light='STUDIO'; sp.shading.show_cavity=True
            r3=sp.region_3d; r3.view_perspective='PERSP'; r3.view_location=(0,0,44); r3.view_distance=175; r3.view_rotation=Euler((math.radians(80),0,math.radians(-12))).to_quaternion()
        elif ar.type=='TEXT_EDITOR': ar.spaces.active.text=tx; ar.spaces.active.top=0
    if scr.name=='Layout':
        for ar in scr.areas:
            if ar.type in('DOPESHEET_EDITOR','TIMELINE'): ar.type='TEXT_EDITOR'; ar.spaces.active.text=tx; ar.spaces.active.top=0; ar.spaces.active.show_line_numbers=False
