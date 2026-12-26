# Street life: people, parked bikes, shop goods, poles boxes, manholes, wires to the houses
say('street life')
def clothes(me):
    """same person, different shirt colours; skin a little darker"""
    for m in me.materials:
        g=G(m)
        for b in [n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED']:
            i=b.inputs['Base Color']
            if not i.links: continue
            c=i.links[0].from_socket; s=g.n('ShaderNodeSeparateColor',{0:c},mode='HSV').outputs; hd=g.m('GREATER_THAN',g.sep(g.n('ShaderNodeTexCoord').outputs['Generated'])[2],.79); sk=g.m('MAXIMUM',hd,g.mul(g.m('MAXIMUM',g.m('LESS_THAN',s[0],.135),g.m('GREATER_THAN',s[0],.93)),g.m('GREATER_THAN',s[1],.10))); r=g.rand(); shirt=g.hsv(c,g.rng(g.m('FRACT',g.mul(r,5.7)),0,1,.08,.92),g.rng(g.m('FRACT',g.mul(r,3.1)),0,1,.55,1.2),g.rng(g.m('FRACT',g.mul(r,9.3)),0,1,1.1,2.3)); skin=g.v('MULTIPLY',c,(1.02,.90,.80)); g.t.links.new(g.mix(sk,shirt,skin),i); [g.t.links.remove(l) for l in list(b.inputs['Roughness'].links)]; b.inputs['Roughness'].default_value=.72; b.inputs['Specular IOR Level'].default_value=.3
    return me
PEO=['man_walk','man_stand','man_jacket','man_arms','man_bald','woman_stand','girl_white','girl_lilac','man_sit','man_sit2','girl_sit_pink','girl_sit_blue','girl_sit_floor']; PE={k:clothes(part(k)) for k in PEO}; LPE=library('People',[PE[k] for k in PEO]); PI={k:i for i,k in enumerate(PEO)}; STAND=[PI[k] for k in('man_walk','man_walk','man_stand','man_stand','man_jacket','man_bald','woman_stand','girl_white','girl_lilac')]
def tarp():
    b=MB(); rr=random.Random(3)
    for i in range(7): x=rr.uniform(-.7,.7);y=rr.uniform(-.25,.25);h=rr.uniform(.25,.5); b.box(x-.24,x+.24,y-.18,y+.18,0 if i<4 else .42,(0 if i<4 else .42)+h,'R Cloth' if i%2 else 'R Wood')
    return b.mesh('Boxes and Sacks')
CLT=['crates','barrels','trashbag1','trashbag2','dustbin','chairs','panipuri','elec_box','trash_heap','boxes']; CLM=[part(k) for k in CLT[:-1]]+[tarp()]; LCL=library('Street Things',CLM); CI={k:i for i,k in enumerate(CLT)}
rl=random.Random(77); HP_=[];HR=[];HK=[]; BP=[];BR=[];BK=[]; SP_=[];SR=[];SS=[];SK_=[]
def road_free(x,y): e=KR.find((x,y,0)); return e[2]>rw[e[1]]/2-.4 and not onMain(x,y,-1.2)
def add_p(x,y,r,k=None,z=None): HP_.append((x,y,float(Tz(x,y))+.02 if z is None else z)); HR.append(r); HK.append(rl.choice(STAND) if k is None else PI[k])
ns=0
for (x,y,z),yaw,k in zip(IP,IR,IK):
    if not SH0<=k<SH0+24 or math.hypot(x,y)>1500: continue
    ns+=1; nx,ny=math.cos(yaw+math.pi/2),math.sin(yaw+math.pi/2); tx,ty=-ny,nx; at=lambda d,s:(x+nx*d+tx*s,y+ny*d+ty*s)
    for _ in range(rl.choice((0,0,1,1,2,3))):
        q=at(rl.uniform(1.0,3.0),rl.uniform(-1.5,1.5))
        if not onMain(*q,-1.): add_p(*q,rl.uniform(0,6.28))
    if rl.random()<.5:
        s0=rl.uniform(-1.4,0)
        for i in range(rl.randint(1,3)):
            q=at(rl.uniform(1.9,2.4),s0+i*.85)
            if road_free(*q): BP.append((*q,float(Tz(*q))+.02)); BR.append(yaw+math.pi/2+rl.uniform(-.2,.2)+(math.pi if rl.random()<.6 else 0)); BK.append(VK[rl.choice(('vespa','vespa','bike_gd','bike_red','bike_rx'))])
    if rl.random()<.42: q=at(rl.uniform(.5,.9),rl.choice((-1.2,1.2))); SP_.append((*q,float(Tz(*q))+.02)); SR.append(yaw+rl.uniform(-.2,.2)); u=rl.choice(('crates','boxes','boxes','chairs','dustbin','trashbag1')); SS.append(.55 if u=='crates' else 1.); SK_.append(CI[u])
# walkers and roadside things
for r in LN['roads']:
    if r['c'] in('steps','path','footway') or r['w']<3: continue
    p=resample(r['p'],16.)
    if min(math.hypot(*q) for q in p)>1100: continue
    big=r['w']>5.5
    for a,c in zip(p,p[1:]):
        d=math.dist(a,c)
        if d<4 or math.hypot(*a)>1100 or pip([a[0]],[a[1]],SITE)[0]: continue
        dx,dy=(c[0]-a[0])/d,(c[1]-a[1])/d
        for s in(1,-1):
            o=max(r['w'],2.4)/2+.55; x,y=a[0]+dy*o*s,a[1]-dx*o*s
            if onMain(x,y,.5): continue
            if rl.random()<(.16 if big else .055): add_p(x,y,math.atan2(dy,dx)+(math.pi/2 if rl.random()<.5 else -math.pi/2),'man_walk' if rl.random()<.6 else None)
            if rl.random()<.016: SP_.append((x+dy*.4*s,y-dx*.4*s,float(Tz(x,y)))); SR.append(rl.uniform(0,6)); u=rl.choice(('trash_heap','trashbag1','trashbag2','dustbin','trash_heap')); SS.append(rl.uniform(.7,1.2)); SK_.append(CI[u])
            if big and rl.random()<.02: SP_.append((x+dy*.3*s,y-dx*.3*s,float(Tz(x,y))-.05)); SR.append(math.atan2(dy,dx)); SS.append(1.1); SK_.append(CI['elec_box'])
cL=newcol('6 PEOPLE AND STREET LIFE',CITY,'COLOR_05')
# a panipuri cart and more life at the shops near your entrance
for x,y,r in((-214.5,-34.,1.5),(-214.,60.,1.6)): SP_.append((x,y,float(Tz(x,y))+.02)); SR.append(r); SS.append(1.); SK_.append(CI['panipuri'])
for x,y,r,k in((-213.2,-5.,2.6,'man_stand'),(-213.6,-6.1,.4,'woman_stand'),(-215.4,-12.,3.,'man_walk'),(-212.6,-19.,1.2,'girl_white'),(-212.9,-20.,4.2,'girl_lilac'),(-214.8,-24.5,3.4,'man_jacket'),(-214.2,-1.2,2.,'man_bald'),(-213.,-15.5,5.,'man_arms')): add_p(x,y,r,k)
scatter('People in the City',HP_,HR,1.,HK,LPE,cL); scatter('Parked Bikes and Scooters',BP,BR,1.,BK,LRV,cL); scatter('Shop Goods, Bins, Boxes',SP_,SR,SS,SK_,LCL,cL)
# manholes in the roads near home
MP=[];MR=[];MK=[]
for r in LN['roads']:
    if r['w']<4 or r['c'] in('steps','path'): continue
    for a,c in zip(*(lambda q:(q,q[1:]))(resample(r['p'],38.))):
        if math.hypot(*a)<900 and rl.random()<.45 and not onMain(*a,0) and not pip([a[0]],[a[1]],SITE)[0]: d=max(.1,math.dist(a,c)); o=rl.uniform(-1.4,1.4); x,y=a[0]+(c[1]-a[1])/d*o,a[1]-(c[0]-a[0])/d*o; MP.append((x,y)); MR.append(math.atan2(c[1]-a[1],c[0]-a[0])); MK.append(rl.randrange(2))
BRD=[o for o in bpy.data.objects if o.name in('City Main Roads','City Second Roads','Service Roads and Links','Small Lanes (tar)','Small Lanes (concrete)','NH75 (Bengaluru road)')]
def topz(objs,pts,zmax=60.):
    dg=bpy.context.evaluated_depsgraph_get(); out=np.full(len(pts),np.nan)
    for o in objs:
        for i,(x,y) in enumerate(pts):
            ok,h,_,_=o.ray_cast(o.matrix_world.inverted()@Vector((x,y,zmax)),Vector((0,0,-1)),depsgraph=dg)
            if ok: z=(o.matrix_world@h).z; out[i]=z if np.isnan(out[i]) else max(out[i],z)
    return out
# ------------------------------------------------------------------ busier roads near home (India: keep left)
MIXR=['swift']*6+['alto']*4+['honda_city']*4+['duster']*3+['nano']*2+['landcruiser','audi']+['auto_b']*6+['auto']*2+['moto']*11+['mini_truck']*3+['lorry']*3+['bus']*3; OCC={}
def busy(x,y,r=8.5):
    i,j=int(x//10),int(y//10); return any(math.hypot(x-a,y-b)<r for u in(-1,0,1) for v in(-1,0,1) for a,b in OCC.get((i+u,j+v),()))
def take(x,y): OCC.setdefault((int(x//10),int(y//10)),[]).append((x,y))
for o in find('^Traffic and Parked Vehicles$'):
    P=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',P); [take(float(p[0]),float(p[1])) for p in P.reshape(-1,3)]
TX=[];TR_=[];TK=[]; dhc=np.gradient(hc,hy)
def car_at(x,y,a,big=True):
    if busy(x,y): return
    k=rl.choice(MIXR); k=k if big or k not in('bus','lorry') else 'swift'; take(x,y); TX.append((x,y)); TR_.append(a); TK.append(M0+rl.randrange(len(MOTO)) if k=='moto' else VK[k])
for s in(-1,1):
    for ln_ in(-1.9,1.9):
        y=-1500.
        while y<1700:
            y+=rl.uniform(15,58) if -650<y<900 else rl.uniform(28,120); tx,ty=float(interp(y,hy,dhc)),1.; l=math.hypot(tx,ty); tx/=l; ty/=l; of=s*float(interp(y,hy,hs))+ln_+rl.uniform(-.25,.25); car_at(float(interp(y,hy,hc))+ty*of,y-tx*of,math.atan2(ty,tx)+(0 if s<0 else math.pi))
NHW=len(TX)
for r in LN['roads']:
    d0=min(math.hypot(*q) for q in r['p']); dp=min(math.dist(q,(-490,612)) for q in r['p'])
    if r['c'] not in('primary','secondary','tertiary','trunk','unclassified') or min(d0,dp)>900 or r['w']<4: continue
    p=resample(r['p'],4.); i=rl.randrange(2,9)
    while i<len(p)-2:
        a,b=p[i-1],p[i+1]; d=max(.1,math.dist(a,b)); ux,uy=(b[0]-a[0])/d,(b[1]-a[1])/d; w=rl.random()<.5
        if w: ux,uy=-ux,-uy
        o_=min(r['w']*.25,1.9); x,y=p[i][0]-uy*o_,p[i][1]+ux*o_
        if not onMain(x,y,.5) and not pip([x],[y],SITE)[0]: car_at(x,y,math.atan2(uy,ux),r['w']>6)
        i+=rl.randrange(4,16) if min(d0,dp)<450 else rl.randrange(7,26)
z=topz([o for o in bpy.data.objects if o.name in('NH66 Deck','NH66 East Side (to Kerala)','NH66 West Side (to Udupi)')]+BRD,TX); k=~np.isnan(z); scatter('More Traffic',np.c_[np.array(TX)[k],z[k]+.02],np.array(TR_)[k],1.,np.array(TK)[k],LRV,next(c for c in bpy.data.collections if c.name.startswith('5 VEHICLES'))); print('   more traffic',int(k.sum()),'on the highway',NHW,flush=True)
# ------------------------------------------------------------------ head lamps, tail lamps and light on the road (evening only)
SLT=lambda g:g.n('ShaderNodeAttribute',attribute_type='VIEW_LAYER',attribute_name='street_lights').outputs['Fac']
def lampmat(name,col,k,soft=False):
    g=mat(name); a=SLT(g); on=g.m('GREATER_THAN',a,.05); st=g.mul(a,k)
    if soft: u=g.sep(g.n('ShaderNodeUVMap').outputs[0]); fx=g.mul(g.m('POWER',g.m('SUBTRACT',1.,u[0],True),1.6),g.rng(u[0],0.,.08)); fy=g.m('SUBTRACT',1.,g.m('POWER',g.m('ABSOLUTE',g.m('SUBTRACT',g.mul(u[1],2.),1.)),2.),True); fy=g.m('POWER',fy,2.4); fx=g.mul(fx,g.rng(u[0],0.,.30,.25,1.)); on=g.mul(on,g.mul(fx,fy)); on=g.mul(on,.55)
    g.surf(g.n('ShaderNodeMixShader',{0:on,1:g.n('ShaderNodeBsdfTransparent').outputs[0],2:g.n('ShaderNodeEmission',{'Color':(*col,1),'Strength':st}).outputs[0]}).outputs[0])
lampmat('Head Lamp',(1.,.93,.80),42.); lampmat('Tail Lamp',(1.,.03,.015),7.); lampmat('Light on the Road',(1.,.88,.68),.52,True)
SIZ={'bus':(5.1,.95,.85),'lorry':(3.7,.90,.95),'mini_truck':(2.25,.66,.72),'auto':(1.32,0,.72),'auto_b':(1.32,0,.72)}; V=[];F=[];MI_=[];UV=[]; nl=0
for o in find('^(Traffic and Parked Vehicles|More Traffic)$'):
    me=o.data; n=len(me.vertices); P=np.empty(n*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); ra=me.attributes['rot']; vec='VECTOR' in ra.data_type; R=np.empty(n*(3 if vec else 1),np.float32); ra.data.foreach_get('vector' if vec else 'value',R); R=R.reshape(n,-1)[:,-1]; K_=np.empty(n,np.int32); me.attributes['kind'].data.foreach_get('value',K_)
    for p,r_,k in zip(P,R,K_):
        x,y,z=map(float,p); e=KR.find((x,y,0)); 
        if not (onMain(x,y,.4) or e[2]<rw[e[1]]/2-.5) or pip([x],[y],SITE)[0] or math.hypot(x+462,y-604)<18: continue
        nm='moto' if k>=M0 else VLN[k]
        if nm in('vespa','bike_gd','bike_red','bike_rx','bicycle'): continue
        L_,w,h=SIZ.get(nm,(.72,0,.86) if nm=='moto' else (1.98,.60,.66)); c,s=math.cos(r_),math.sin(r_); W=lambda a,b,d:(x+a*c-b*s,y+a*s+b*c,z+d); nl+=1
        for b in ((-w,w) if w else (0.,)):
            for a,hw,hh,m in((L_+.03,.085,.055,0),(-L_-.03,.075,.05,1)): i=len(V); V+=[W(a,b-hw,h-hh),W(a,b+hw,h-hh),W(a,b+hw,h+hh),W(a,b-hw,h+hh)]; F.append((i,i+1,i+2,i+3)); MI_.append(m); UV+=[(0,0),(1,0),(1,1),(0,1)]
        i=len(V); g_=1.15 if nm!='moto' else .7; V+=[W(L_+.4,-g_,.03),W(L_+10.,-g_*2.,.03),W(L_+10.,g_*2.,.03),W(L_+.4,g_,.03)]; F.append((i,i+1,i+2,i+3)); MI_.append(2); UV+=[(0,0),(1,0),(1,1),(0,1)]
if F: put(fmesh('Vehicle Lamps (evening)',V,np.array(F),['Head Lamp','Tail Lamp','Light on the Road'],mi=MI_,uv=UV),next(c for c in bpy.data.collections if c.name.startswith('5 VEHICLES')))
print('   vehicles with lamps',nl,flush=True)
# ------------------------------------------------------------------ printed hoardings instead of drawn boards
for nm,face,f in(('Billboard A (Namma Mangaluru)','Sky Blue Board','hoarding_A.jpg'),('Billboard B (sale)','White Board','hoarding_B.jpg'),('Billboard C (coffee)','Navy Board','hoarding_C.jpg')):
    o=bpy.data.objects.get(nm)
    if not o or not os.path.exists(AST+'signs/'+f): print('   no board',nm); continue
    ix=[i for i,m in enumerate(o.data.materials) if m and m.name==face]; p=max((p for p in o.data.polygons if p.material_index in ix),key=lambda p:(round(p.area,2),(o.matrix_world.to_3x3()@p.normal).dot(Vector((0,0,0)))))
    lamps=[q for q in o.data.polygons if o.data.materials[q.material_index].name=='Billboard Lamp']; W=o.matrix_world; lc=sum(((W@q.center) for q in lamps),Vector())/max(1,len(lamps)); C=W@p.center; n=(W.to_3x3()@p.normal).normalized(); n=n if n.dot(lc-C)>0 else -n; q=[W@o.data.vertices[i].co for i in p.vertices]; up=Vector((0,0,1)); rt=up.cross(n).normalized(); us=[(v-C).dot(rt) for v in q]; zs=[v.z for v in q]; e=.05; off=n*(.075+max(0,max((W@v.co-C).dot(n) for v in o.data.vertices if (W@v.co).z<max(zs)-.05 and abs((W@v.co-C).dot(n))<.12)))
    V=[C+rt*a+off+Vector((0,0,b-C.z)) for a,b in((min(us)-e,min(zs)-e),(max(us)+e,min(zs)-e),(max(us)+e,max(zs)+e),(min(us)-e,max(zs)+e))]
    g=mat('Hoarding print '+f[9]); uv=g.n('ShaderNodeUVMap').outputs[0]; c=g.n('ShaderNodeTexImage',{'Vector':uv},image=pic(AST+'signs/'+f),extension='EXTEND').outputs[0]; c=g.hsv(c,.5,.92,.92); c=g.mix(g.mul(g.rng(g.noise(1.,5,.65,vec=g.v('MULTIPLY',g.pos(),(1.6,1.6,.16))),.55,.80),.22),c,(.10,.09,.075,1)); wr=g.noise(1.,3,.5,vec=g.v('MULTIPLY',g.pos(),(.9,.9,.22))); g.surf(g.bsdf(Base_Color=c,Roughness=.42,Specular_IOR_Level=.35,Normal=g.bump(wr,.35,.05)),avg=(.35,.33,.30))
    me=fmesh(nm+' print',[tuple(v) for v in V],np.array([[0,1,2,3]]),['Hoarding print '+f[9]],uv=[(0,0),(1,0),(1,1),(0,1)]); put(me,o.users_collection[0],nm+' print')
    for t_ in find('^'+re.escape(nm)+' (text|Kannada)'): drop(t_)
if MP: z=topz(BRD,MP); k=~np.isnan(z); scatter('Manhole Covers',np.c_[np.array(MP)[k],z[k]+.004],np.array(MR)[k],.82,np.array(MK)[k],library('Manholes',[part('manhole1'),part('manhole2')]),cL)
# service wires from the poles to the houses
W_=[]; o=next((o for o in bpy.data.objects if o.name.startswith('Street Lights and Power Poles')),None)
if o:
    me=o.data; n=len(me.vertices); P=np.empty(n*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); k=np.empty(n,np.int32); me.attributes['kind'].data.foreach_get('value',k); V=[];F=[]
    for p in P[k==2]:
        if math.hypot(p[0],p[1])>800: continue
        for co,ix,ds in KB.find_n((float(p[0]),float(p[1]),0),4):
            if ds>30 or BAD[ix] or rl.random()<.35: continue
            q=np.array(BLD[ix]['p']); j=np.hypot(q[:,0]-p[0],q[:,1]-p[1]).argmin(); h=min(BLD[ix]['h'],7.5); a=Vector((p[0],p[1],p[2]+7.7+rl.uniform(-.3,.3))); b=Vector((q[j][0],q[j][1],float(Gz(*q[j]))+h-.3)); L_=(b-a).length
            for rep in range(rl.choice((1,2))):
                pts=[a.lerp(b,t/8)-Vector((0,0,4*L_*(.022+.02*rep)*(t/8)*(1-t/8))) for t in range(9)]
                for u,v in zip(pts,pts[1:]):
                    for w in((0,0,.006),(.006,.0,0)): m=len(V); w=Vector(w); V+=[tuple(u-w),tuple(v-w),tuple(v+w),tuple(u+w)]; F.append((m,m+1,m+2,m+3))
    if F: put(fmesh('Service Wires',V,np.array(F),['Cable Black']),cL)
print('   shops',ns,'people',len(HP_),'bikes',len(BP),'things',len(SP_),'manholes',len(MP),flush=True)
