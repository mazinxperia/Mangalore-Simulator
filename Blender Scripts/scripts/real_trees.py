# Real trees: positions and heights come from the 1 m tree map, models are real scanned or modelled species
say('trees')
def leafy(me,pat,gain=1.,hue=.5,sat=1.,var=.10,hv=.018,trans=None):
    """brighter, varied leaves: every tree gets its own shade"""
    done=set()
    def walk(t):
        if t in done: return
        done.add(t); g=type('T',(G,),{'__init__':lambda s,tt:(setattr(s,'t',tt),setattr(s,'x',0),setattr(s,'_p',None))[0]})(t)
        for n in list(t.nodes):
            if n.type=='GROUP' and n.node_tree: walk(n.node_tree)
            if n.type in('BSDF_PRINCIPLED','BSDF_TRANSLUCENT','BSDF_DIFFUSE'):
                i=n.inputs['Base Color' if n.type=='BSDF_PRINCIPLED' else 'Color']; src=i.links[0].from_socket if i.links else tuple(i.default_value); r=g.rand(); r2=g.m('FRACT',g.mul(r,7.31))
                t.links.new(g.hsv(src,g.rng(r,0.,1.,hue-hv,hue+hv),sat,g.rng(r2,0.,1.,gain*(1-var*1.6),gain*(1+var*1.6))),i)
                if n.type=='BSDF_PRINCIPLED': ([t.links.remove(l) for l in list(n.inputs['Roughness'].links)],setattr(n.inputs['Roughness'],'default_value',.58),setattr(n.inputs['Specular IOR Level'],'default_value',.28))
    for m in me.materials:
        if m and re.search(pat,m.name,re.I) and not m.get('leafy'): m['leafy']=1; walk(m.node_tree)
    return me
def arrays(me):
    n=len(me.vertices); V=np.empty(n*3,np.float32); me.vertices.foreach_get('co',V); l=len(me.loops); L=np.empty(l,np.int32); me.loops.foreach_get('vertex_index',L); f=len(me.polygons); S=np.empty(f,np.int32); me.polygons.foreach_get('loop_start',S); M=np.empty(f,np.int32); me.polygons.foreach_get('material_index',M); U=np.empty(l*2,np.float32); me.uv_layers[0].data.foreach_get('uv',U); return V.reshape(-1,3),L,S,M,U.reshape(-1,2),list(me.materials)
def merged(name,items):
    """join copies of parts: items=(mesh,x,y,z,rot,scale)"""
    C={}; V=[];L=[];S=[];M=[];U=[];mats=[];nv=nl=0
    for me,x,y,z,r,s in items:
        a=C.setdefault(me.name,None) or C.__setitem__(me.name,arrays(me)) or C[me.name]; v,l,st,mi,u,ms=a; c,q=math.cos(r)*s,math.sin(r)*s; P=np.stack([v[:,0]*c-v[:,1]*q+x,v[:,0]*q+v[:,1]*c+y,v[:,2]*s+z],1); mp=[]
        for m in ms:
            if m not in mats: mats.append(m)
            mp.append(mats.index(m))
        V.append(P);L.append(l+nv);S.append(st+nl);M.append(np.array(mp,np.int32)[mi]);U.append(u);nv+=len(P);nl+=len(l)
    V,L,S,M,U=map(np.concatenate,(V,L,S,M,U)); me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L.astype(np.int32)); me.polygons.add(len(S)); me.polygons.foreach_set('loop_start',S.astype(np.int32)); [me.materials.append(m) for m in mats]
    me.polygons.foreach_set('material_index',M.astype(np.int32)); w=me.uv_layers.new(name='UVMap'); w.data.foreach_set('uv',U.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(S),bool)); me.update(calc_edges=True); return me
def upimg(sock,depth=0):
    """the picture that feeds this socket"""
    if depth>9 or not sock.is_linked: return None
    n=sock.links[0].from_node
    if n.type=='TEX_IMAGE': return n
    for i in n.inputs:
        r=upimg(i,depth+1)
        if r: return r
    return None
def leafmat(me,pat,target,trans=.46,var=.14,hv=.022,sat=1.,lumalpha=False,greens=None):
    """one honest leaf material: photo of the leaf, true brightness, light shining through, own shade for every tree"""
    for m in me.materials:
        if not m or not re.search(pat,m.name,re.I) or m.get('leafed'): continue
        m['leafed']=1; g=G(m); ci=ai=None
        for n in g.t.nodes:
            if n.type in('GROUP','BSDF_PRINCIPLED'):
                for i in n.inputs:
                    if i.name in('Diffuse','Base Color','Color','Albedo','BaseColor','Base color') and not ci: ci=upimg(i)
                    if i.name in('Alpha','Opacity') and not ai: ai=upimg(i)
        inv=False
        if not ai:
            for n in g.t.nodes:
                if n.type=='MIX_SHADER' and n.inputs[0].is_linked:
                    q=upimg(n.inputs[0]); tr=[k for k in(1,2) if n.inputs[k].is_linked and n.inputs[k].links[0].from_node.type=='BSDF_TRANSPARENT']
                    if q and tr: ai=q; inv=(tr[0]==2)
        r=g.rand(); r2=g.m('FRACT',g.mul(r,7.31)); r3=g.m('FRACT',g.mul(r,3.77)); nz=g.noise(1.1,3)
        if ci and not greens:
            i=ci.image; px=np.empty(i.size[0]*i.size[1]*4,np.float32); i.pixels.foreach_get(px); px=px.reshape(-1,4); A_=None
            if ai and ai.image and ai.image is not i and tuple(ai.image.size)==tuple(i.size): q=np.empty(len(px)*4,np.float32); ai.image.pixels.foreach_get(q); A_=q.reshape(-1,4)[:,0]; A_=1-A_ if inv else A_
            k=(A_>.5) if A_ is not None else (px[:,:3].max(1)>.10) if lumalpha else (px[:,3]>.5); s=px[k][::11,:3]; s=np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4); mean=np.maximum(s.mean(0),.004); f=np.array(target)/mean; f=.45*f+.55*(target[1]/mean[1]); c=g.v('MULTIPLY',ci.outputs[0],tuple(f)); print('   leaf',m.name,'mean',mean.round(3),'x',f.round(2))
        else: c=g.ramp(g.m('ADD',g.mul(r,.75),g.mul(nz,.35),True),[(i/len(greens),q) for i,q in enumerate(greens)]) if greens else tuple(target)
        c=g.hsv(c,g.m('ADD',g.rng(r3,0,1,.5-hv,.5+hv),g.mul(g.m('SUBTRACT',nz,.5),.03)),sat,g.mul(g.rng(r2,0,1,1-var*1.5,1+var*1.5),g.rng(nz,.3,.7,.82,1.16)))
        if ai: al=ai.outputs[0] if ai is not ci else ci.outputs[1]; al=g.m('SUBTRACT',1.,al) if inv else al
        elif lumalpha: al=g.m('GREATER_THAN',g.v('LENGTH',ci.outputs[0]),.035)
        elif ci and ci.image.filepath.lower().endswith('.png'): al=ci.outputs[1]
        else: al=None
        p=g.bsdf(Base_Color=c,Roughness=.52,Specular_IOR_Level=.32); t_=g.n('ShaderNodeBsdfTranslucent',{'Color':g.v('MULTIPLY',c,(1.45,1.30,.55))}).outputs[0]; s_=g.n('ShaderNodeMixShader',{0:trans,1:p,2:t_}).outputs[0]
        if al is not None: s_=g.n('ShaderNodeMixShader',{0:al,1:g.n('ShaderNodeBsdfTransparent').outputs[0],2:s_}).outputs[0]
        s_=g.cheap(s_,tuple(v*.92 for v in target),al,trans)
        o=next((n for n in g.t.nodes if n.type=='OUTPUT_MATERIAL'),None) or g.t.nodes.new('ShaderNodeOutputMaterial'); o.is_active_output=True; [g.t.links.remove(l) for l in list(o.inputs['Surface'].links)+list(o.inputs['Displacement'].links)]; g.t.links.new(s_,o.inputs['Surface'])
def bark(me,pat,t='bark_brown_02',size=1.3,tint=None):
    for m in me.materials:
        if m and re.search(pat,m.name,re.I) and not m.get('leafed'):
            m['leafed']=1; g=G(m,True); g._p=g.n('ShaderNodeTexCoord').outputs['Object']; c=g.two(t,'Diffuse',size); c=g.v('MULTIPLY',g.v('MULTIPLY',c,tuple(1/tmean(t))),tint) if tint else c; c=g.mix(g.mul(g.rng(g.noise(1.3,6),.45,.65),.5),c,(.07,.085,.045,1)); g.surf(g.bsdf(Base_Color=c,Roughness=.9,Normal=g.bump(g.two(t,'Displacement',size),.9,.03)),avg=tuple(tint) if tint else tuple(tmean(t)))
PM={k:part(k) for k in('palm_a','palm_b','areca2','forest1','forest2','mango','jacaranda','tree_small','island_tree','banana','banana2','bush1','bush2','bush3')}
COC=(0.113,0.176,0.061); BRD=(0.090,0.160,0.054)
leafmat(PM['palm_a'],'leav|leaf',COC); bark(PM['palm_a'],'bark|trunk','palm_tree_bark',1.1,(0.189,0.171,0.186)); leafmat(PM['palm_b'],'cano',(0.135,0.185,0.077),hv=.03); leafmat(PM['areca2'],'leaf|bran',(0.117,0.190,0.067))
FG=[(0.063,0.128,0.036),(0.088,0.160,0.046),(0.072,0.135,0.051),(0.115,0.180,0.059),(0.081,0.133,0.044),(0.140,0.188,0.072)]
for k in('forest1','forest2'): leafmat(PM[k],'procedural|leaf',BRD,greens=FG,hv=.02); bark(PM[k],'bark')
leafmat(PM['mango'],'Material001',(0.074,0.133,0.051),lumalpha=True,hv=.02); leafmat(PM['jacaranda'],'lea',(0.099,0.171,0.056)); leafmat(PM['tree_small'],'lea',(0.101,0.167,0.064)); leafmat(PM['island_tree'],'lea',(0.090,0.147,0.067)); leafmat(PM['banana'],'.',(0.117,0.214,0.061),trans=.5); leafmat(PM['banana2'],'Tree_[12]',(0.113,0.190,0.064),trans=.5)
for k in('bush1','bush2','bush3'): leafmat(PM[k],'.',(0.090,0.162,0.059),var=.2,hv=.035)
TN=list(PM); TI={k:i for i,k in enumerate(TN)}; HT={k:float(np.ptp(arrays(PM[k])[0][:,2])) for k in TN}; LRT=library('Real Trees',[PM[k] for k in TN])
A=np.load(MD+'real/trees3.npz')['a'].astype(float); rg=np.random.default_rng(12); x,y,h,ty,cr=A.T; R=np.hypot(x,y)
HANDX=globals().get('HANDX',[]); NOT_=[(-470,612,34),(-505,612,26),(-188,-12,36),(-74.2,101.4,21),(-84,86,16)]+HANDX
k=~pip(x,y,SITE)&~onMain(x,y,4.6)&~nearEntry(x,y,5.4)&(R<3240)
for a,b,q in NOT_: k&=np.hypot(x-a,y-b)>q
x,y,h,ty,cr,R=[v[k] for v in(x,y,h,ty,cr,R)]; n=len(x); u=rg.random(n); kd=np.zeros(n,int); sc_=np.ones(n)
def choose(mask,names,w,byh=True,lo=.6,hi=1.5,rad=None):
    i=np.where(mask)[0]; c=rg.choice(len(names),len(i),p=np.array(w)/sum(w)); kd[i]=np.array([TI[q] for q in names])[c]; H=np.array([HT[q] for q in names])[c]; sc_[i]=np.clip(h[i]*rg.uniform(1.0,1.22,len(i))/H,lo,hi)
choose(ty==0,('palm_a','palm_b','areca2'),(.50,.38,.12),lo=.55,hi=1.35); big=ty==1
choose(big&(cr>6),('jacaranda','forest1','mango'),(.45,.33,.22),lo=.75,hi=1.7); choose(big&(cr>4.5)&(cr<=6),('mango','forest1','forest2','jacaranda'),(.36,.36,.2,.08),lo=.7,hi=1.5); choose(big&(cr<=4.5),('forest1','forest2','mango','tree_small'),(.38,.26,.24,.12),lo=.55,hi=1.35)
choose(ty==2,('forest1','forest2','tree_small','banana','mango','areca2','bush3'),(.22,.20,.16,.12,.14,.06,.10),lo=.4,hi=3.4); choose(ty==3,('bush1','bush2','bush3','banana2','forest2'),(.26,.24,.24,.12,.14),lo=.28,hi=2.6)
# most trees round home are coconut palms (seen in the 2021 drone photo): turn two of three trees into palms, in groves
gv=np.sin(x/61.+1.)*np.sin(y/47.)+.6*np.sin(x/23.+y/31.); pp=np.interp(R,[0,380,700,1300,2600],[.72,.68,.48,.30,.20])+.16*gv; cv=((ty==1)|(ty==2))&(rg.random(n)<pp); choose(cv,('palm_a','palm_b'),(.55,.45),lo=.62,hi=1.35)
ex=np.where(cv&(cr>3.6)&(R<1300))[0]; ex=np.repeat(ex,2); a_=rg.uniform(0,6.283,len(ex)); q_=cr[ex]*rg.uniform(.45,.75,len(ex)); X2,Y2=x[ex]+np.cos(a_)*q_,y[ex]+np.sin(a_)*q_; ok=~pip(X2,Y2,SITE)&~onMain(X2,Y2,4.6)&~nearEntry(X2,Y2,5.4)
for a,b,q in NOT_: ok&=np.hypot(X2-a,Y2-b)>q
ex=ex[ok]; m_=len(ex); x=np.r_[x,X2[ok]]; y=np.r_[y,Y2[ok]]; R=np.hypot(x,y); kd=np.r_[kd,np.where(rg.random(m_)<.55,TI['palm_a'],TI['palm_b'])]; sc_=np.r_[sc_,np.clip(sc_[ex]*rg.uniform(.75,1.1,m_),.55,1.35)]; n=len(x); print('   more palms',int(cv.sum()),'+',m_,flush=True)
z=Tz(x,y)-.10; tilt=np.c_[rg.normal(0,.035,n),rg.normal(0,.035,n),rg.uniform(0,6.283,n)]; s3=np.stack([sc_*rg.uniform(.92,1.12,n)]*2+[sc_],1)
for o in find('^Trees (near home|330 m|1.2 to)'): drop(o)
cT=col_('3.6 Trees')
for nm,m in(('Trees near home (0 to 400 m)',R<400),('Trees 400 m to 1.3 km',(R>=400)&(R<1300)),('Trees 1.3 to 3.2 km',R>=1300)): scatter(nm,np.stack([x,y,z],1)[m],tilt[m],s3[m],kd[m],LRT,cT)
print('   trees',n,'near',int((R<400).sum()),flush=True)
# groups of trees for the wider city
def tile(name,seed,palms):
    rr=random.Random(seed); it=[]
    for i in range(15):
        a=i*2.4+rr.uniform(-.4,.4); r=12.5*math.sqrt((i+.5)/15); p=rr.random()<palms; q=PM[rr.choice(('palm_b','palm_a')) if p else rr.choice(('forest2','forest2','forest1'))]; it.append((q,math.cos(a)*r,math.sin(a)*r,-.3,rr.uniform(0,6.28),rr.uniform(.62,.95) if p else rr.uniform(.7,1.15)))
    return merged(name,it)
LGR=library('Tree Groups (far)',[tile(f'Tree Group {i+1}',40+i,p) for i,p in enumerate((.15,.35,.55,.8))])
Q=np.load(MD+'real/groups.npz')['a'].astype(float); gx,gy,gh,gc=Q.T; mz_=TER['mid'].astype(float); i_=np.clip(((gx+7000)/20).round().astype(int),0,700); j_=np.clip(((gy+7000)/20).round().astype(int),0,700); gz=mz_[j_,i_]; k=(gz>-13)&~onMain(gx,gy,6); gx,gy,gh,gc,gz=[v[k] for v in(gx,gy,gh,gc,gz)]; m=len(gx); pn=np.sin(gx/310.)+np.sin(gy/270.+1.3)+rg.normal(0,.7,m)
scatter('Trees 3.2 to 6.7 km (groups)',np.stack([gx,gy,gz-.2],1),rg.uniform(0,6.283,m),np.clip(gh/13.,.55,1.25)*rg.uniform(.9,1.1,m),np.digitize(pn,(-1.,0.,1.1)),LGR,cT); print('   tree groups',m,flush=True)
