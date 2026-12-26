"""Blender: turns a free downloaded vehicle (many parts, own materials) into a real game vehicle: right size, wheels on the ground, front to +x, every part with its number, inside kept, real glass as its own mesh, plates, shade in the corners, lighter mesh.
LOOK first:  blender -b --factory-startup -P v2_make.py -- <file> <name> <length m> look pic=<folder>       -> <folder>/<name>_look.png (left as it is, right every material in its own colour), list of materials with numbers
THEN make:   blender -b --factory-startup -P v2_make.py -- <file> <name> <length m> [turn=0|90|180|270] [up=z|y] [tri=180000] pic=<folder> map=0:paint,1:glass,... [rest=black] [plate=w|y|none] [pf=0.55] [pb=0.75] [pw=0.25] [sticker=z_back] [names=drop these objects,...]
kinds: paint canvas rubber rim black lamp orange red seat floor metal chrome cloth plastic own (keeps its colour, no gloss) glass drop.  A material with a picture keeps its picture automatically (pic=no after the kind, e.g. 3:paint!, takes the plain paint instead)
-> SourceFiles/Mangalore/glb/v2_<name>.glb, v2_<name>.json, tex/T_MG_V2_<name>_<n>_D.png, <folder>/<name>_done.png"""
import sys,os; A_=sys.argv[sys.argv.index('--')+1:]; D_=os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])).replace('\\','/'); OUT=D_+'/../../../SourceFiles/Mangalore/'
import bpy,math,struct,json,re,numpy as np; from mathutils import Vector,Matrix; from mathutils.bvhtree import BVHTree
src=open(D_+'/mlib.py',encoding='utf-8').read(); i=src.index('class GLB:'); e=min(x for x in(src.find('\nclass ',i+10),src.find('\ndef ',i+10),len(src)) if x>0); exec(src[i:e])
FILE,NAME,LEN=A_[0],A_[1],float(A_[2]); O=dict(a.split('=',1) for a in A_[3:] if '=' in a); LOOK='look' in A_; PIC=O['pic']; os.makedirs(PIC,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); x_=FILE.lower().rsplit('.',1)[1]; bpy.ops.import_scene.gltf(filepath=FILE) if x_ in('glb','gltf') else bpy.ops.wm.fbx_import(filepath=FILE) if x_=='fbx' else bpy.ops.wm.obj_import(filepath=FILE) if x_=='obj' else bpy.ops.wm.open_mainfile(filepath=FILE,load_ui=False,use_scripts=False)
any(o.type=='MESH' for o in bpy.context.scene.objects) or [bpy.context.scene.collection.objects.link(o) for o in bpy.data.objects if o.type=='MESH']     # a library .blend: its objects stand in no scene
dg=bpy.context.evaluated_depsgraph_get(); ROT=Matrix.Rotation(math.radians(float(O.get('turn','0'))),4,'Z')@(Matrix.Rotation(math.radians(90),4,'X') if O.get('up')=='y' else Matrix.Rotation(math.radians(-90),4,'X') if O.get('up')=='-y' else Matrix()); drop=[q for q in O.get('names','').split(',') if q]; MATS=[]; parts=[]
for ob in list(bpy.context.scene.objects):
    if ob.type!='MESH' or ob.hide_render or any(q.lower() in ob.name.lower() for q in drop): continue
    m=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); m.transform(ROT@ob.matrix_world); ob.matrix_world.determinant()<0 and m.flip_normals(); m.calc_loop_triangles(); nl=len(m.loops)
    if not nl: continue
    V=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',V); V=V.reshape(-1,3); L=np.empty(nl,int); m.loops.foreach_get('vertex_index',L); U=np.zeros(nl*2); (m.uv_layers.active or m.uv_layers[0]).data.foreach_get('uv',U) if m.uv_layers else 0; U=U.reshape(-1,2); T=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('loops',T); T=T.reshape(-1,3); mi=np.empty(len(T),int); m.loop_triangles.foreach_get('material_index',mi)
    for s in np.unique(mi):
        mt=m.materials[s] if s<len(m.materials) else None; n=mt.name if mt else 'none'
        if n not in MATS: MATS.append(n)
        k=T[mi==s]; parts.append((MATS.index(n),ob.name,V[L[k]].reshape(-1,3),U[k].reshape(-1,2)))
def shade(n):
    d=dict(col=(.5,.5,.5),ro=.5,me=0.,al=1.,tr=0.,tex=None); mt=bpy.data.materials.get(n)
    if not mt or not mt.node_tree: return d
    b=next((q for q in mt.node_tree.nodes if q.type=='BSDF_PRINCIPLED'),None)
    if not b: return d
    g=lambda k:b.inputs[k]; d.update(col=tuple(g('Base Color').default_value[:3]),ro=g('Roughness').default_value,me=g('Metallic').default_value,al=g('Alpha').default_value,tr=g('Transmission Weight').default_value); sk=g('Base Color'); c=0
    while sk and sk.is_linked and c<6:
        q=sk.links[0].from_node; c+=1
        if q.type=='TEX_IMAGE': d['tex']=q.image; break
        sk=next((z for z in q.inputs if z.is_linked),None)
    return d
if 'cut' in O:      # cut=f: throw away what lies in the lowest f of the height (ground plate under a figure)
    z_=np.concatenate([p[2][:,2] for p in parts]); h_=z_.min()+float(O['cut'])*(z_.max()-z_.min()); parts=[(a,b,v.reshape(-1,3,3)[v[:,2].reshape(-1,3).mean(1)>h_].reshape(-1,3),u.reshape(-1,3,2)[v[:,2].reshape(-1,3).mean(1)>h_].reshape(-1,2)) for a,b,v,u in parts]
SH=[shade(n) for n in MATS]; allv=np.concatenate([p[2] for p in parts]); lo,hi=np.percentile(allv,.02,0),np.percentile(allv,99.98,0)
KN=dict(paint=0,canvas=1,rubber=2,rim=3,black=4,lamp=5,orange=6,red=7,seat=8,floor=9,metal=10,chrome=11,cloth=12,plastic=13,own=14); MP={}; NOP=set()
for a in O.get('map','').split(','):
    if ':' in a: k,v=a.rsplit(':',1); k=int(k) if k.isdigit() else MATS.index(k) if k in MATS else -1; NOP.add(k) if v.endswith('!') else 0; MP[k]=v.rstrip('!')
if not LOOK:      # measure without the dropped parts
    keep=np.concatenate([p[2] for p in parts if MP.get(p[0],O.get('rest','black'))!='drop']); lo,hi=np.percentile(keep,.02,0),np.percentile(keep,99.98,0)
s=LEN/max(hi[0]-lo[0],1e-9) if not LOOK else LEN/max((hi-lo)[:2]); mid=np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]); parts=[(a,b,(v-mid)*s,u) for a,b,v,u in parts]; S=(hi-lo)*s
# cuts for models with many things on one material (all in final metres, |y| = distance from the middle, mats = numbers joined with '.', * = all):
#   wheel=x:z:R:r:yin[:mats];...                 inside radius R round (x,z) and |y|>yin: tyre outside r, plain grey rim inside r (r negative: tyre only)
#   box=kind[!]:x0:x1:y0:y1:z0:z1[:mats[:red|orange|white|dark]];...   col=<n>:r,g,b;...  (own base colour of a material)
if not LOOK:
    for q in filter(None,O.get('col','').split(';')): k,v=q.split(':'); SH[int(k)].update(col=tuple(map(float,v.split(','))),tex=None)
    NEW={}; DEF=dict(rubber=(.02,.02,.02),rim=(.55,.55,.57),lamp=(.8,.8,.75),red=(.45,.015,.015),orange=(.8,.3,.01),black=(.015,.015,.017),chrome=(.75,.75,.78),glass=(.2,.25,.25))
    def pixels(i):
        im=SH[i]['tex']
        if im not in PX: a=np.empty(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); PX[im]=a.reshape(im.size[1],im.size[0],4)
        return PX[im]
    def cut(kind,mats,test,flt='',obj=None):
        nop=kind.endswith('!'); kind=kind.rstrip('!'); out=[]
        for a,b,v,u in parts:
            src=NEW.get(('src',a),a)
            if (obj and b not in obj) or (mats and mats!='*' and str(src) not in mats.split('.')): out.append((a,b,v,u)); continue
            C=v.reshape(-1,3,3).mean(1); m=test(C)
            if flt and m.any():
                if SH[a]['tex']: A=pixels(a); t=u.reshape(-1,3,2).mean(1)%1.; c=A[(t[:,1]*(A.shape[0]-1)).astype(int),(t[:,0]*(A.shape[1]-1)).astype(int),:3]
                else: c=np.tile(np.clip(SH[a]['col'],0,1)**(1/2.2),(len(C),1))
                r,g,bl=c.T; m=m&dict(red=(r>.3)&(g<.4*r)&(bl<.45*r),orange=(r>.4)&(g>.3*r)&(g<.8*r)&(bl<.4*r),white=c.min(1)>.45,dark=c.max(1)<.22)[flt]
            if not m.any(): out.append((a,b,v,u)); continue
            key=(src,kind,nop)
            if key not in NEW:
                n=len(MATS); MATS.append(f'{MATS[src]}|{kind}{n}'); SH.append(dict(SH[src],col=DEF.get(kind,SH[src]['col']))); NEW[key]=n; NEW[('src',n)]=src; MP[n]=kind; nop and NOP.add(n)
            V=v.reshape(-1,3,3); U=u.reshape(-1,3,2); out.append((NEW[key],b,V[m].reshape(-1,3),U[m].reshape(-1,2)))
            if (~m).any(): out.append((a,b,V[~m].reshape(-1,3),U[~m].reshape(-1,2)))
        parts[:]=out
    PX={}
    for q in filter(None,O.get('wheel','').split(';')):
        x,z,R,r,yin,*mm=q.split(':'); x,z,R,r,yin=map(float,(x,z,R,r,yin)); mm=mm[0] if mm else '*'; d=lambda C:np.hypot(C[:,0]-x,C[:,2]-z); side=lambda C:np.abs(C[:,1])>yin
        cut('rubber',mm,lambda C:side(C)&(d(C)<R)&(d(C)>=abs(r))); r>0 and cut('rim!',mm,lambda C:side(C)&(d(C)<r))
    for q in filter(None,O.get('obj','').split(';')):      # obj=kind[!]:names joined with '+'[:x0:x1:z0:z1]   (parts of one object, when one material serves many things)
        kind,nm,*f=q.split(':'); x0,x1,z0,z1=map(float,f) if f else (-99,99,-99,99); cut(kind,'*',lambda C:(C[:,0]>=x0)&(C[:,0]<=x1)&(C[:,2]>=z0)&(C[:,2]<=z1),obj=set(nm.split('+')))
    for q in filter(None,O.get('box','').split(';')):
        kind,*f=q.split(':'); x0,x1,y0,y1,z0,z1=map(float,f[:6]); cut(kind,f[6] if len(f)>6 else '*',lambda C:(C[:,0]>=x0)&(C[:,0]<=x1)&(np.abs(C[:,1])>=y0)&(np.abs(C[:,1])<=y1)&(C[:,2]>=z0)&(C[:,2]<=z1),f[7] if len(f)>7 else '')
print('@@ size',np.round(S,2),'materials',len(MATS),'triangles',sum(len(p[2])//3 for p in parts))
for i_,n in enumerate(MATS):
    if not any(p[0]==i_ for p in parts): continue
    P=np.concatenate([p[2] for p in parts if p[0]==i_]); d=SH[i_]; print(f"@@ {i_} {n[:34]} tri {len(P)//3} col {[round(c,2) for c in d['col']]} rough {d['ro']:.2f} metal {d['me']:.1f} alpha {d['al']:.2f} trans {d['tr']:.1f} {'picture '+str(tuple(d['tex'].size)) if d['tex'] else ''} box x {P[:,0].min():.2f}..{P[:,0].max():.2f} y {P[:,1].min():.2f}..{P[:,1].max():.2f} z {P[:,2].min():.2f}..{P[:,2].max():.2f}")
def scene(objs,file,views,wide=620,high=460,color='MATERIAL'):
    sc=bpy.data.scenes.new('S'); [sc.collection.objects.link(q) for q in objs]; sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type=color; sh.show_cavity=True; sh.show_shadows=False; sc.render.resolution_x=wide; sc.render.resolution_y=high; sc.render.film_transparent=False; w=bpy.data.worlds.new('w'); w.color=(.32,.34,.37); sc.world=w; sh.background_type='WORLD'; c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.angle=.5; R=float(np.linalg.norm(S))/2; F=[]
    for j,(a,el) in enumerate(views):
        v=Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),el)).normalized(); c.location=Vector((0,0,S[2]*.48))+v*R*(3.35 if j not in(1,) else 3.6); c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{file}_{j}.png'; bpy.ops.render.render(write_still=True,scene=sc.name); F.append(f'{file}_{j}.png')
    return F
def sheet(F,out,cols):
    im=[bpy.data.images.load(f) for f in F]; w,h=im[0].size; rows=(len(F)+cols-1)//cols; A=np.zeros((h*rows,w*cols,4),np.float32)
    for k,q in enumerate(im): a=np.empty(w*h*4,np.float32); q.pixels.foreach_get(a); r=rows-1-k//cols; A[r*h:(r+1)*h,(k%cols)*w:(k%cols+1)*w]=a.reshape(h,w,4)
    o=bpy.data.images.new('s',w*cols,h*rows); o.pixels.foreach_set(A.ravel()); o.filepath_raw=out; o.file_format='PNG'; o.save(); [os.remove(f) for f in F]
def mesh(P,col=None,name='q',mat=None,uv=None):
    q=bpy.data.meshes.new(name); u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True); F=inv.reshape(-1,3); ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); q.from_pydata(u.tolist(),[],F[ok].tolist())
    if uv is not None and len(q.loops)==ok.sum()*3: l=q.uv_layers.new(name='u'); l.data.foreach_set('uv',uv.reshape(-1,3,2)[ok].ravel())
    if mat: q.materials.append(mat)
    q.validate(); ob=bpy.data.objects.new(name,q); return ob
if LOOK:
    import colorsys; A=[];B=[]
    for i_,n in enumerate(MATS):
        P=np.concatenate([p[2] for p in parts if p[0]==i_]); Uv=np.concatenate([p[3] for p in parts if p[0]==i_]); a=bpy.data.materials.new('a'); a.diffuse_color=(*[max(c,.02)**.6 for c in SH[i_]['col']],1); b=bpy.data.materials.new('b'); b.diffuse_color=(*colorsys.hsv_to_rgb((i_*.381966)%1,.55+.45*((i_*7)%3)/2,.95-.35*((i_*5)%3)/2),1)
        if SH[i_]['tex']: a.use_nodes=True; t=a.node_tree.nodes.new('ShaderNodeTexImage'); t.image=SH[i_]['tex']; a.node_tree.nodes.active=t
        A.append(mesh(P,name=f'a{i_}',mat=a,uv=Uv)); B.append(mesh(P,name=f'b{i_}',mat=b)); print(f'@@ colour of {i_}: rgb',[round(v,2) for v in b.diffuse_color[:3]])
    F=[]; VW=((35,.28),(90,.06),(215,.28))
    a=scene(A,PIC+f'/{NAME}_A',VW,color='TEXTURE'); b=scene(B,PIC+f'/{NAME}_B',VW); sheet([a[0],b[0],a[1],b[1],a[2],b[2]],PIC+f'/{NAME}_look.png',2); raise SystemExit
# ---------------- make
G=GLB(); prim=[]; glass=[]; pics={}; budget=int(O.get('tri','180000')); kinds={i_:MP.get(i_,O.get('rest','black')) for i_ in range(len(MATS))}; tot=sum(len(p[2])//3 for p in parts if kinds[p[0]] not in('drop',)); shell=np.concatenate([p[2] for p in parts if kinds[p[0]] not in('drop','glass')]); step=max(1,len(shell)//3//220000)
sf=shell.reshape(-1,3,3)[::step]; bt=BVHTree.FromPolygons([tuple(v) for v in sf.reshape(-1,3)],[(3*a,3*a+1,3*a+2) for a in range(len(sf))]); rg=np.random.default_rng(1); D=rg.normal(size=(24,3)); D/=np.linalg.norm(D,axis=1)[:,None]
def shadeof(P,N,cell):
    g=np.round(P/cell).astype(int); g=np.c_[g,np.round(N).astype(int)]; uq,inv=np.unique(g,axis=0,return_inverse=True); ct=np.bincount(inv)[:,None]; c=np.zeros((len(uq),3)); n=np.zeros((len(uq),3)); np.add.at(c,inv,P); np.add.at(n,inv,N); c/=ct; n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; ao=np.ones(len(uq))
    for a in range(len(uq)):
        o=Vector(c[a]+n[a]*cell*.7); s_=wt=0.
        for d in D:
            q=float(d@n[a]); r=d if q>0 else -d; q=abs(q); wt+=q
            if bt.ray_cast(o,Vector(r),1.6)[0] is None: s_+=q
        ao[a]=s_/max(wt,1e-6)
    return (ao*.9+.1)[inv]
# flat or tiny pictures cost a surface each and show nothing: their colour goes into the mesh. Only the four pictures that matter most stay (keep=<number> of others)
def pix(im): w,h=im.size; p=np.empty(w*h*4,np.float32); im.pixels.foreach_get(p); return p.reshape(h,w,4)[...,:3]
def area(i_): Q=np.concatenate([p[2] for p in parts if p[0]==i_]).reshape(-1,3,3); return float(np.linalg.norm(np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]),axis=1).sum())
CAND=[i_ for i_ in range(len(MATS)) if SH[i_]['tex'] is not None and SH[i_]['tex'].size[0]>=32 and i_ not in NOP and kinds[i_] not in('rubber','lamp','drop','glass') and any(p[0]==i_ for p in parts)]; SD={}
for i_ in CAND:
    im=SH[i_]['tex']
    if im.name not in SD: SD[im.name]=float(pix(im)[::max(1,im.size[1]//64),::max(1,im.size[0]//64)].std((0,1)).mean())
rank=sorted([i_ for i_ in CAND if SD[SH[i_]['tex'].name]>.018],key=lambda i_:-area(i_)*SD[SH[i_]['tex'].name]); names=[]
for i_ in rank:
    n=SH[i_]['tex'].name
    if n not in names: names.append(n)
STAY=set(names[:int(O.get('keep','4'))]); BAKE={i_ for i_ in CAND if SH[i_]['tex'].name not in STAY}; print('@@ pictures kept',len(STAY),'put into the mesh',len(BAKE))
for i_ in range(len(MATS)):
    k=kinds[i_]
    if k=='drop' or not any(p[0]==i_ for p in parts): continue
    P=np.concatenate([p[2] for p in parts if p[0]==i_]); Uv=np.concatenate([p[3] for p in parts if p[0]==i_]); ob=mesh(P,name=f'm{i_}',uv=Uv); bpy.context.scene.collection.objects.link(ob); nt=len(ob.data.polygons)
    if nt==0: continue
    want=max(300,budget*nt/max(tot,1)) if tot>budget else nt
    if want<nt: d=ob.modifiers.new('d','DECIMATE'); d.ratio=want/nt; d.use_collapse_triangulate=True
    m=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); m.calc_loop_triangles()
    for p in m.polygons: p.use_smooth=True
    m.set_sharp_from_angle(angle=math.radians(38)); nl=len(m.loops); V=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',V); V=V.reshape(-1,3); L=np.empty(nl,int); m.loops.foreach_get('vertex_index',L); N=np.empty(nl*3); m.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3); U=np.zeros((nl,2))
    if m.uv_layers: u=np.empty(nl*2); m.uv_layers[0].data.foreach_get('uv',u); U=u.reshape(-1,2)
    T=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('loops',T); key=np.round(np.c_[L[T],N[T],U[T]],4); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); g=T[fi]; P,N,U,F=V[L[g]],N[g],U[g],inv.reshape(-1,3)
    if k=='glass': glass.append(dict(mat='V2_Glass',P=P,F=F,N=N,UV=[np.c_[U[:,0],1-U[:,1]],np.zeros((len(P),2))],C=np.ones((len(P),4)))); continue
    d=SH[i_]; pic=d['tex'] is not None and d['tex'].size[0]>=32 and i_ not in NOP and k not in('rubber','lamp'); mat='V2_Plain'; c=np.tile([*np.clip(d['col'],0,1),1.],(len(P),1))
    if pic and i_ in BAKE: q_=pix(d['tex']); h_,w_=q_.shape[:2]; c[:,:3]=q_[np.clip((U[:,1]%1*h_).astype(int),0,h_-1),np.clip((U[:,0]%1*w_).astype(int),0,w_-1)]
    elif pic: mat=next((m_ for m_,im_ in pics.items() if im_==d['tex']),f'V2I_{NAME}_{i_}'); pics[mat]=d['tex']; c[:]=1.
    elif k=='rubber' and d['tex'] is not None: c[:,:3]=.018      # a tyre with a picture gets no white plain colour
    ao=shadeof(P,N,.05*max(1.,LEN/4)); prim.append(dict(mat=mat,P=P,F=F,N=N,UV=[np.c_[U[:,0],1-U[:,1]],np.c_[np.full(len(P),KN[k]+.5),ao]],C=c))
def quad(mat,p,n,hw,hh,off):
    up=np.array([0,0,1.]); u=np.cross(up,n); u/=np.linalg.norm(u); v=np.cross(n,u); q=np.array([p-u*hw-v*hh,p+u*hw-v*hh,p+u*hw+v*hh,p-u*hw+v*hh])+n*off; return dict(mat=mat,P=q,F=np.array([[0,1,2],[0,2,3]]),N=np.tile(n,(4,1)),UV=[np.array([[0,1],[1,1],[1,0],[0,0]],float)]*2,C=np.ones((4,4)))
def hit(x,dx,z):
    q=bt.ray_cast(Vector((x,0,z)),Vector((dx,0,0)),20.); return (np.array(q[0]),np.array(q[1])*(1 if q[1][0]*dx<0 else -1)) if q[0] else (None,None)
if O.get('plate','w')!='none':
    for z,x,dx in((float(O.get('pf','.55')),20.,-1.),(float(O.get('pb','.75')),-20.,1.)):
        p,n=hit(x,dx,z)
        if 'pfar' in O:      # the middle is open (grille, recess): the plate sits as far out as the parts beside it
            q_=[bt.ray_cast(Vector((x,y_,z)),Vector((dx,0,0)),20.)[0] for y_ in np.linspace(-.3,.3,13)]; p=np.array([(min if dx>0 else max)(q.x for q in q_ if q),0,z]); n=np.array([-dx,0,0.])
        if p is not None: w_=float(O.get('pw','.25')); n=np.array([-dx,0,0.]) if abs(n[0])<.75 else n; prim.append(quad('V2_PlateY' if O.get('plate')=='y' else 'V2_PlateW',p,n,w_,w_*.28,float(O.get('po','.012')))); print('@@ plate at',np.round(p,2))
for q_ in filter(None,O.get('lamps','').split(';')):      # lamps for a model without: lamps=kind:end(1 front, -1 back):|y|:z:half width:half height
    k_,e_,y_,z_,hw_,hh_=q_.split(':'); e_=float(e_)
    for side in(-1,1):
        r_=bt.ray_cast(Vector((20*e_,side*float(y_),float(z_))),Vector((-e_,0,0)),40.)
        if not r_[0]: continue
        q=quad('V2_Plain',np.array(r_[0]),np.array([e_,0,0.]),float(hw_),float(hh_),.015); q['UV']=[q['UV'][0],np.tile([KN[k_]+.5,1.],(4,1))]; q['C']=np.tile([*dict(red=(.45,.015,.015),orange=(.8,.3,.01),lamp=(.8,.8,.75)).get(k_,(.015,.015,.017)),1.],(4,1)); prim.append(q)
if 'sticker' in O: p,n=hit(-20.,1.,float(O['sticker'])); p is not None and prim.append(quad('V2_Sticker',p,n,min(S[1]*.32,.8),min(S[1]*.32,.8)*.25,.008))
def one(ps):      # one piece for each surface
    out={}
    for p in ps:
        q=out.get(p['mat'])
        if q is None: out[p['mat']]=dict(p); continue
        q['F']=np.concatenate([q['F'],p['F']+len(q['P'])]); q['UV']=[np.concatenate([a,b]) for a,b in zip(q['UV'],p['UV'])]
        for k_ in('P','N','C'): q[k_]=np.concatenate([q[k_],p[k_]])
    return list(out.values())
prim=one(prim); glass=one(glass)
G.add('SM_V2_'+NAME,prim)
if glass: G.add('SM_V2_'+NAME+'_Glass',glass); G.add('SM_V2_'+NAME+'_GlassFar',[dict(q,mat='V2_GlassFar') for q in glass])
G.save(OUT+f'glb/v2_{NAME}.glb'); W={}
for mat,im in pics.items():
    q=im.copy(); w=min(max(im.size),2048); q.scale(max(4,round(im.size[0]*w/max(im.size))),max(4,round(im.size[1]*w/max(im.size)))); fn=f'T_MG_{mat}_D.png'; q.filepath_raw=OUT+'tex/'+fn; q.file_format='PNG'; q.save(); W[mat]=fn
json.dump(dict(name=NAME,size=[round(float(v),3) for v in S],pictures=W,triangles=sum(len(p['F']) for p in prim),glass=sum(len(p['F']) for p in glass)),open(OUT+f'v2_{NAME}.json','w'),indent=0); print('@@ WRITTEN',NAME,'triangles',sum(len(p['F']) for p in prim),'glass',sum(len(p['F']) for p in glass),'slots',sorted({p['mat'] for p in prim}))
pal=[(.8,.12,.08),(.35,.33,.30),(.04,.04,.04),(.6,.6,.62),(.10,.10,.11),(1,1,.75),(1,.4,0),(.9,0,0),(.25,.45,.7),(.35,.22,.12),(.45,.45,.5),(.85,.85,.9),(.45,.35,.6),(.7,.7,.66),(.2,.6,.3)]; OB=[]
for p in prim+glass:
    ids=np.floor(p['UV'][1][:,0]).astype(int)[p['F'][:,0]] if any(p is z_ for z_ in prim) else np.full(len(p['F']),-1)
    for v in np.unique(ids): b=bpy.data.materials.new('b'); b.diffuse_color=(*(pal[v] if 0<=v<15 else (.3,.75,.95)),1) if 'Plate' not in p['mat'] else (1,.85,.1,1); OB.append(mesh(p['P'][p['F'][ids==v]].reshape(-1,3),name='z',mat=b))
sheet(scene(OB,PIC+f'/{NAME}_C',((35,.28),(90,.06),(215,.28),(0,.1))),PIC+f'/{NAME}_done.png',2)
