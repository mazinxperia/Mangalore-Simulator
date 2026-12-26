"""Blender: turns a downloaded car (zip, fbx, glb, blend; free licence, never NoAI) into a clean game car: right size, wheels on the ground, front to +y while working (choose turn= so), +x in the finished file, real glass, paint that can have any colour, lamps, chrome, rubber, own pictures kept where they help.
blender -b --factory-startup -P a57_new_cars.py -- <file> <name> <length m> [turn=0|90|180|270] [up=z|y] [tri=140000] [look] [map=Material:kind,...] -> SourceFiles/Mangalore/glb/car_<name>.glb, tex/T_MG_Car_<name>_*.png, car_<name>.json; look = only list and picture"""
import sys,os; A_=sys.argv[sys.argv.index('--')+1:]; D_=os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])); OUT=D_+'/../../../SourceFiles/Mangalore/'; PIC=os.environ.get('CARPIC',OUT)
import bpy,bmesh,math,re,json,zipfile,struct,numpy as np
from mathutils import Matrix,Vector
f,name,LEN=A_[0],A_[1],float(A_[2]); O=dict(a.split('=',1) for a in A_[3:] if '=' in a); LOOK='look' in A_; src=open(D_+'/mlib.py',encoding='utf-8').read(); i=src.index('class GLB:'); e=min(x for x in(src.find('\nclass ',i+10),src.find('\ndef ',i+10),len(src)) if x>0); exec(src[i:e])
if f.lower().endswith('.zip'):          # unpack into an own empty folder, only model and picture files
    T=OUT+f'cars_in/{name}/'; os.makedirs(T,exist_ok=True); z=zipfile.ZipFile(f)
    for n in z.namelist():
        b=os.path.basename(n)
        if b and b.lower().endswith(('.fbx','.glb','.gltf','.bin','.obj','.mtl','.blend','.png','.jpg','.jpeg','.tga','.bmp','.tif','.zip')): open(T+re.sub(r'[^A-Za-z0-9._ -]','_',b),'wb').write(z.read(n))
    for b in [b for b in os.listdir(T) if b.lower().endswith('.zip')]:
        y=zipfile.ZipFile(T+b); [open(T+re.sub(r'[^A-Za-z0-9._ -]','_',os.path.basename(n)),'wb').write(y.read(n)) for n in y.namelist() if os.path.basename(n).lower().endswith(('.fbx','.glb','.obj','.mtl','.blend','.png','.jpg','.jpeg','.tga'))]
    f=max((T+b for b in os.listdir(T) if b.lower().endswith(('.fbx','.glb','.gltf','.obj','.blend'))),key=os.path.getsize)
bpy.ops.wm.read_factory_settings(use_empty=True); x=f.lower().rsplit('.',1)[1]; bpy.ops.wm.fbx_import(filepath=f) if x=='fbx' else bpy.ops.import_scene.gltf(filepath=f) if x in('glb','gltf') else bpy.ops.wm.obj_import(filepath=f) if x=='obj' else bpy.ops.wm.open_mainfile(filepath=f)
for im in bpy.data.images:
    if not im.has_data and im.filepath:
        b=os.path.basename(im.filepath.replace('\\','/')); q=next((r+'/'+n for r,_,F in os.walk(os.path.dirname(f)) for n in F if n.lower()==b.lower()),None)
        if q: im.filepath=q; im.reload()
if not any(o.type=='MESH' for o in bpy.context.scene.objects): [bpy.context.scene.collection.objects.link(o) for o in bpy.data.objects if o.name not in bpy.context.scene.objects]; bpy.context.view_layer.update()   # library file: nothing is in the scene
dg=bpy.context.evaluated_depsgraph_get(); P=[]; mats=[]; R=Matrix.Rotation(math.radians(float(O.get('turn','0'))),4,'Z')@(Matrix.Rotation(math.radians(90),4,'X') if O.get('up')=='y' else Matrix())
for o in list(bpy.context.scene.objects):
    if o.type!='MESH' or o.hide_render or o.hide_get(): continue
    ev=o.evaluated_get(dg); m=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg); m.transform(R@o.matrix_world); m.calc_loop_triangles()
    if o.matrix_world.determinant()<0: m.flip_normals(); m.calc_loop_triangles()
    nl=len(m.loops); V=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',V); V=V.reshape(-1,3); lv=np.empty(nl,int); m.loops.foreach_get('vertex_index',lv); U=np.zeros((nl,2))
    if m.uv_layers: u=np.empty(nl*2); (m.uv_layers.active or m.uv_layers[0]).data.foreach_get('uv',u); U=u.reshape(-1,2)
    N=np.empty(nl*3); m.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3); T=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('loops',T); T=T.reshape(-1,3); mi=np.empty(len(T),int); m.loop_triangles.foreach_get('material_index',mi)
    for s in np.unique(mi): mt=m.materials[s] if s<len(m.materials) else None; k=T[mi==s].ravel(); n=mt.name if mt else 'none'; P.append((n,o.name,V[lv[k]],N[k],U[k])); mats.append(n)
allv=np.concatenate([p[2] for p in P]); lo,hi=np.percentile(allv,.02,0),np.percentile(allv,99.98,0); s=LEN/max(hi[1]-lo[1],1e-9); mid=(lo+hi)/2; info={}
def bs(mt):
    d=dict(col=(.5,.5,.5),ro=.5,me=0.,al=1.,tr=0.,tex=None,nor=None,em=0.)
    if not mt or not mt.node_tree: return d
    n=next((n for n in mt.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not n: return d
    g=lambda k:n.inputs[k] if k in n.inputs else None; c=g('Base Color'); d.update(col=tuple(c.default_value[:3]),ro=g('Roughness').default_value,me=g('Metallic').default_value,al=g('Alpha').default_value,tr=(g('Transmission Weight').default_value if g('Transmission Weight') else 0.),em=(max(g('Emission Color').default_value[:3])*g('Emission Strength').default_value if g('Emission Strength') else 0.))
    def img(sk,seen=0):
        while sk and sk.is_linked and seen<6:
            q=sk.links[0].from_node; seen+=1
            if q.type=='TEX_IMAGE': return q.image
            sk=next((z for z in q.inputs if z.is_linked),None)
    d['tex']=img(c); d['nor']=img(g('Normal')); return d
MP=dict(a.split(':') for a in O.get('map','').split(',') if ':' in a); IDF=OUT+f'cars_in/ids/id_{name}.json'; IDS=[m[0] for m in json.load(open(IDF))['mats']] if os.path.exists(IDF) else []; REST=MP.pop('rest',None); MP={(IDS[int(k)] if k.isdigit() and int(k)<len(IDS) else k):v for k,v in MP.items()}; FR=-1. if O.get('front')=='-' else 1.; KIND=[('glass',r'glass|window|wind|screen|vidro|cristal|kaca|glas\b'),('red',r'tail|brake|break|rear.*(light|lamp)|back.*(light|lamp)|stop|red.?(glass|light)'),('orange',r'indicat|blink|orange|amber|turn.?sig'),('lamp',r'head.?(light|lamp)|front.*(light|lamp)|fog|lens|light|lamp|led\b'),('chrome',r'chrom|silver|rim\b|rims|alloy|alu|steel|metal|mirror|exhaust|disc|disk|brake.?d'),('rubber',r'tyre|tire|rubber|wheel.?rub|ban\b'),('plate',r'plate|licen|number'),('inside',r'inter|seat|dash|leather|fabric|carpet|steer|cabin|cloth|door.?card'),('black',r'black|plastic|trim|grill|bumper.?b|under|chassis|dark|carbon'),('paint',r'paint|body|primary|car.?col|carroc|main|exterior|shell')]
def kind(n,d):
    if n in MP: return MP[n]
    if REST: return REST
    if d['tr']>.4 or d['al']<.75: return 'glass'
    for k,r in KIND:
        if re.search(r,n,re.I): return k
    if d['tex']: return 'pic'
    l=max(d['col']); return 'black' if l<.05 else 'chrome' if d['me']>.7 else 'paint' if d['ro']<.45 and l>.05 else 'grey'
B={}
for n,on,V,N,U in P:
    d=bs(bpy.data.materials.get(n)); k=kind(n,d); a=np.prod(np.ptp(V,0)+1e-6); t=len(V)//3; q=info.setdefault(n,dict(kind=k,tri=0,col=[round(c,3) for c in d['col']],ro=round(d['ro'],2),me=round(d['me'],2),al=round(d['al'],2),tex=d['tex'].name if d['tex'] else None,size=list(d['tex'].size) if d['tex'] else None)); q['tri']+=t
    if k=='drop': continue
    if k in('glass','ends') and 'nosplit' not in A_:     # lamps are often made of the same glass as the windows: take them apart by their place
        c=((V.reshape(-1,3,3).mean(1)-lo)/(hi-lo)); y=(c[:,1]-.5)*FR; xa=np.abs(c[:,0]-.5); z=c[:,2]; la=(y>0) if k=='ends' else (y>.33)&(z<float(O.get('lampz','.62'))); re_=(y<=0) if k=='ends' else (y<-.38)&(z<float(O.get('redz','.69')))&(xa>.28); w=~(la|re_)
        for kk,mk in(('lamp',la),('red',re_),(k,w)):
            if mk.any(): m3=np.repeat(mk,3); B.setdefault((kk,n),[]).append((V[m3],N[m3],U[m3]))
        continue
    B.setdefault((k,n),[]).append((V,N,U))
print('CAR',name,'file',os.path.basename(f),'size before',[round(float(v),2) for v in hi-lo],'scale',round(s,4),'triangles',sum(q['tri'] for q in info.values()))
for n,q in sorted(info.items(),key=lambda z:-z[1]['tri']): print('  ',q['kind'].ljust(7),q['tri'],n[:40],q['col'],'rough',q['ro'],'metal',q['me'],'alpha',q['al'],q['tex'],q['size'])
COL=dict(paint=(.5,.05,.05,1),glass=(.05,.07,.08,1),red=(.6,.02,.02,1),orange=(.8,.3,.02,1),lamp=(.85,.85,.8,1),chrome=(.6,.6,.62,1),alloy=(.42,.42,.44,1),rubber=(.02,.02,.02,1),plate=(.8,.8,.75,1),inside=(.25,.22,.18,1),black=(.04,.04,.04,1),pic=(.4,.5,.6,1),grey=(.35,.35,.35,1))
bpy.ops.wm.read_factory_settings(use_empty=True) if False else None; sc=bpy.data.scenes.new('S'); bpy.context.window.scene=sc if bpy.context.window else None; budget=int(O.get('tri','140000')); tot=sum(q['tri'] for q in info.values()); prim=[]; pics={}
for (k,n),L in B.items():
    V=(np.concatenate([a for a,_,_ in L])-[mid[0],mid[1],lo[2]])*s; U=np.concatenate([c for _,_,c in L]); me=bpy.data.meshes.new(k); uq,inv=np.unique(np.round(V,5),axis=0,return_inverse=True); F=inv.reshape(-1,3); ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); F=F[ok]; UU=U.reshape(-1,3,2)[ok]
    if not len(F): continue
    me.from_pydata(uq.tolist(),[],F.tolist()); l=me.uv_layers.new(name='u'); l.data.foreach_set('uv',UU.reshape(-1,2).ravel()) if len(me.loops)==UU.size//2 else None; me.validate(); ob=bpy.data.objects.new(f'{k}__{n}',me); sc.collection.objects.link(ob); mt=bpy.data.materials.new('v_'+k); mt.diffuse_color=COL[k]; me.materials.append(mt)
    cap=(60000 if k=='paint' else 14000)*budget/140000; nt=len(me.polygons)
    if nt>cap: d=ob.modifiers.new('d','DECIMATE'); d.ratio=max(cap/nt,.02); d.use_collapse_triangulate=True
if not LOOK:
    dg=sc.view_layers[0].depsgraph if sc.view_layers[0].depsgraph else bpy.context.evaluated_depsgraph_get(); dg=bpy.context.evaluated_depsgraph_get() if bpy.context.scene==sc else dg
    for ob in list(sc.collection.objects):
        k,n=ob.name.split('__',1); n=n if (k,n) in B else next((b for a,b in B if a==k and b.startswith(n[:50])),n); m=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); m.calc_loop_triangles(); 
        for p in m.polygons: p.use_smooth=True
        m.set_sharp_from_angle(angle=math.radians(38)); nl=len(m.loops); V=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',V); V=V.reshape(-1,3); lv=np.empty(nl,int); m.loops.foreach_get('vertex_index',lv); N=np.empty(nl*3); m.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3); U=np.zeros((nl,2))
        if m.uv_layers: u=np.empty(nl*2); m.uv_layers[0].data.foreach_get('uv',u); U=u.reshape(-1,2)
        T=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('loops',T); key=np.round(np.c_[lv[T],N[T],U[T]],4); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); g=T[fi]; d=bs(bpy.data.materials.get(n)); mat={'paint':'V_Paint','glass':'V_Glass','red':'V_Red','orange':'V_Orange','lamp':'V_Lamp','chrome':'V_Chrome','alloy':'V_Alloy','rubber':'V_Rubber','plate':'V_Plate','inside':'V_Inside','black':'V_Black','grey':'V_Grey'}.get(k); c=list(d['col'])
        if k=='pic' or (n not in MP and not REST and d['tex'] and k in('inside','plate','black','grey','rubber') and d['tex'].size[0]>=64): kn=re.sub(r'[^A-Za-z0-9]','',n)[:20]; mat=f'V_{name}_{kn}'; pics[mat]=dict(tex=d['tex'],nor=d['nor'],ro=d['ro'],me=d['me'])
        tu=lambda a: np.c_[a[:,1],-a[:,0],a[:,2]]     # the finished model looks to +x like the other vehicles
        prim.append(dict(mat=mat,P=tu(V[lv[g]]),F=inv.reshape(-1,3),N=tu(N[g]),UV=[np.c_[U[g][:,0],1-U[g][:,1]]]*2,C=np.tile([*np.clip(c,0,1),1.],(len(g),1))))
    G=GLB(); G.add('SM_Car_'+name,prim); G.save(OUT+f'glb/car_{name}.glb'); W={}
    for mat,q in pics.items():
        if q['tex'] and q['tex'].has_data:
            im=q['tex'].copy(); w=min(max(im.size),2048); im.scale(max(4,round(im.size[0]*w/max(im.size))),max(4,round(im.size[1]*w/max(im.size)))); fn=f'T_MG_{mat}_D.png'; im.filepath_raw=OUT+'tex/'+fn; im.file_format='PNG'; im.save(); W[mat]=dict(tex=fn,ro=q['ro'],me=q['me'])
    json.dump(dict(name=name,length=LEN,pictures=W,surfaces=info,triangles=sum(len(p['F']) for p in prim)),open(OUT+f'car_{name}.json','w'),indent=0); print('WRITTEN triangles',sum(len(p['F']) for p in prim),'surfaces',sorted({p['mat'] for p in prim}))
sc.render.engine='BLENDER_WORKBENCH'; h=sc.display.shading; h.light='STUDIO'; h.color_type='MATERIAL'; h.show_cavity=True; h.show_shadows=True; sc.render.resolution_x=1500; sc.render.resolution_y=560; w=bpy.data.worlds.new('w'); sc.world=w; w.color=(.6,.6,.6)
for i,(l,t) in enumerate((((-4.2,-6.2,2.2),(0,0,.7)),((4.6,5.6,2.6),(0,0,.7)))): c=bpy.data.cameras.new('c'); c.lens=46; q=bpy.data.objects.new('c',c); sc.collection.objects.link(q); k=LEN/4.; q.location=[v*k for v in l]; q.rotation_euler=(Vector([v*k for v in t])-Vector(q.location)).to_track_quat('-Z','Y').to_euler(); sc.camera=q; sc.render.resolution_x=760; sc.render.filepath=f'{PIC}/car_{name}_{i}.png'; bpy.ops.render.render(write_still=True,scene=sc.name)
print('CARDONE')
