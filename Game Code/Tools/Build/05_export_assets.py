"""Blender -> Unreal: trees, bushes, cars, people. Thins leaves (fewer, a little bigger), one small colour+alpha picture per material.
-- <project> <kind: plants|vehicles|people|things>   Writes Models/Assets_<kind>.glb, Textures/Assets/*.png, Layout/assets_<kind>.json"""
import bpy,sys,os,re,json,math,time,glob
import numpy as np
A=sys.argv[sys.argv.index('--')+1:]; ROOT,KIND=A[0],A[1]; T0=time.time(); OT=ROOT+'/SourceFiles/Textures/Assets/'; os.makedirs(OT,exist_ok=True)
clean=lambda s:re.sub(r'_+','_',re.sub(r'[^A-Za-z0-9]+','_',s)).strip('_')
LIBS=dict(plants=['Real Trees','Garden Plants','Roof Garden Plants','Tower Small Parts','Banana Plants'],vehicles=['Real Vehicles'],people=['People'],things=['Things on Roofs','Garden Lamps and Bins','Ground Cover'])[KIND]
want={}
for c in LIBS:
    k=bpy.data.collections.get(c)
    for o in (k.objects if k else []):
        n=o.data.name
        if KIND=='plants' and not re.match(r'^(Real (?!AC)|Part |Areca|Vine|Pot Plant B|Roof (Hedge|Shrub)|Red |Yellow Canna|Frangipani)',n): continue
        if KIND=='vehicles' and 'rider' in n: continue
        if KIND=='things' and not re.match(r'^(Lawn|Meadow|Wild|Garden|Bin|Dust|Lamp)',n): continue
        want[n]=o.data
if KIND=='plants':
    for n in('Real Shrub A','Real Shrub B','Real Shrub Flower','Real Garden Tree A','Real Garden Tree B','Real Bougainvillea','Real Pot Plant A','Real Pot Plant C','Real Pot Plant D'):
        if bpy.data.meshes.get(n): want[n]=bpy.data.meshes[n]
if KIND=='things':
    for n in('Real AC Unit',):
        if bpy.data.meshes.get(n): want[n]=bpy.data.meshes[n]
BUD=[(r'jacaranda',70000),(r'Garden Tree|tree_small|island_tree',60000),(r'mango',50000),(r'areca2',35000),(r'forest1',34000),(r'banana$',24000),(r'Ground Cover',22000),(r'Shrub|Pot Plant [ACD]|Hedge|bush',18000),(r'Bougain',26000),(r'^(Lawn|Meadow|Wild)',26000)]
LEAF=re.compile(r'lea|foli|abelia|cano|bran.*palm|flower|blossom|petal|grass|cordyline|weed|fern|shrub|nettle|peri|dand|Material001|procedural',re.I)
# ------------------------------------------------------------------ reading a Blender material
def ups(n,seen,lim=400):
    q=[n]
    while q and len(seen)<lim:
        x=q.pop(0)
        if x in seen: continue
        seen.append(x)
        for i in x.inputs:
            for l in i.links: q.append(l.from_node)
    return seen
def chain(s,d=0):
    """(image, gain, flat colour, uses alpha output, inverted)"""
    if not s.is_linked: v=s.default_value; return (None,np.ones(3),np.array(v[:3]) if hasattr(v,'__len__') else np.array([v]*3),False,False)
    l=s.links[0]; n=l.from_node
    if d>14: return (None,np.ones(3),None,False,False)
    if n.type=='TEX_IMAGE': return (n.image,np.ones(3),None,l.from_socket.name=='Alpha',False)
    if n.type=='VALTORGB': e=n.color_ramp.elements; return (None,np.ones(3),np.mean([x.color[:3] for x in e],0),False,False)
    if n.type=='VECT_MATH':
        a=n.inputs[0]; b=n.inputs[1]
        if n.operation=='MULTIPLY':
            r=chain(a if a.is_linked else b,d+1); o=b if a.is_linked else a; g=r[1]*(np.array(o.default_value) if not o.is_linked else 1.); return (r[0],g,None if r[2] is None else r[2]*(np.array(o.default_value) if not o.is_linked else 1.),r[3],r[4])
        return chain(a if a.is_linked or not b.is_linked else b,d+1)
    if n.type=='HUE_SAT': return chain(n.inputs['Color'],d+1)
    if n.type=='MATH':
        k=next((i for i in n.inputs if i.is_linked),None)
        if k is None: return (None,np.ones(3),None,False,False)
        r=chain(k,d+1); return (r[0],r[1],r[2],r[3],r[4]^(n.operation=='SUBTRACT' and k==n.inputs[1]))
    if n.type=='MIX':
        k=[i for i in n.inputs if i.type=='RGBA' and i.enabled]; L=[chain(i,d+1) for i in k]; im=[x for x in L if x[0]]; return im[0] if im else (L[0] if L else (None,np.ones(3),None,False,False))
    for i in n.inputs:
        if i.is_linked:
            r=chain(i,d+1)
            if r[0] is not None or r[2] is not None: return r
    return (None,np.ones(3),None,False,False)
DONE={}
def px(i,n,noncol=False):
    c=i.copy(); w,h=c.size
    if not w: bpy.data.images.remove(c); return None
    if max(w,h)>n: c.scale(max(1,round(w*n/max(w,h))),max(1,round(h*n/max(w,h))))
    a=np.empty(c.size[0]*c.size[1]*4,np.float32); c.pixels.foreach_get(a); a=a.reshape(c.size[1],c.size[0],4); bpy.data.images.remove(c); return a
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); enc=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,0)**(1/2.4)-.055)
def save(a,name,alpha):
    i=bpy.data.images.new(name,a.shape[1],a.shape[0],alpha=alpha); i.pixels.foreach_set(a.astype(np.float32).ravel()); i.filepath_raw=OT+name+'.png'; i.file_format='PNG'; i.save(); bpy.data.images.remove(i)
def resize(a,h,w): y=(np.arange(h)*a.shape[0]/h).astype(int); x=(np.arange(w)*a.shape[1]/w).astype(int); return a[y][:,x]
def matinfo(m):
    if m.name in DONE: return DONE[m.name]
    nm='MA_'+clean(m.name)[:70]; e=dict(name=nm,leaf=bool(LEAF.search(m.name)),tex=None,normal=None,tint=[.5,.5,.5],rough=.55,metal=0.,alpha=False,glow=None); o=next((n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
    if o and o.inputs[0].is_linked:
        U=ups(o.inputs[0].links[0].from_node,[]); p=next((n for n in U if n.type=='BSDF_PRINCIPLED'),None); im=al=None; inv=useA=False; thr=False
        if p:
            im,g,flat,ua,_=chain(p.inputs['Base Color']); e['rough']=float(p.inputs['Roughness'].default_value) if not p.inputs['Roughness'].is_linked else .5; e['metal']=float(p.inputs['Metallic'].default_value) if not p.inputs['Metallic'].is_linked else 0.
            if p.inputs['Alpha'].is_linked: al,_,_,useA,inv=chain(p.inputs['Alpha'])
            elif p.inputs['Alpha'].default_value<.6 or p.inputs['Transmission Weight'].default_value>.5: e['glass']=True
            nn=next((n for n in ups(p.inputs['Normal'].links[0].from_node,[]) if n.type=='NORMAL_MAP'),None) if p.inputs['Normal'].is_linked else None
            if nn and not e['leaf']:
                ni=chain(nn.inputs['Color'])[0]
                if ni: a=px(ni,1024); (save(a,nm[3:]+'_N',False),e.update(normal=nm[3:]+'_N')) if a is not None else None
        else:
            d=next((n for n in U if n.type in('BSDF_DIFFUSE','EMISSION')),None); g=np.ones(3); flat=np.array(d.inputs[0].default_value[:3]) if d and not d.inputs[0].is_linked else np.array([.3,.3,.3])
            if any(n.type in('BSDF_GLASS','BSDF_TRANSPARENT') for n in U): e['glass']=True
        if not al:
            for n in U:
                if n.type=='MIX_SHADER' and n.inputs[0].is_linked:
                    tr=[k for k in(1,2) if n.inputs[k].is_linked and n.inputs[k].links[0].from_node.type=='BSDF_TRANSPARENT']
                    if tr:
                        thr=any(q.type=='MATH' and q.operation=='GREATER_THAN' for q in ups(n.inputs[0].links[0].from_node,[])[:4]); al,_,_,useA,inv=chain(n.inputs[0]); inv^=(tr[0]==2); break
        if im:
            a=px(im,1024 if KIND!='people' else 2048)
            if a is not None:
                c=np.clip(lin(a[...,:3])*g[:3],0,1); al_=np.ones(c.shape[:2])
                if al is not None:
                    b=a if al is im else resize(px(al,1024),*c.shape[:2]); al_=b[...,3] if useA else b[...,:3].max(2)
                    if thr: al_=(a[...,:3].max(2)>.10).astype(np.float32)
                    if inv: al_=1-al_
                elif e['leaf'] and a[...,3].min()<.5: al_=a[...,3]
                e['alpha']=bool((al_<.5).mean()>.02)
                if e['alpha']:                                           # spread leaf colour into the empty area, so no dark edges
                    k=al_>.5; mean=c[k].mean(0) if k.any() else np.array([.1,.2,.05]); c=np.where(k[...,None],c,mean)
                r=np.dstack([enc(c),np.where(al_>.5,np.maximum(al_,.6),al_) if e['alpha'] else np.ones_like(al_)]); save(r,nm[3:],True); e['tex']=nm[3:]; e['tint']=[1,1,1]
        elif flat is not None: e['tint']=[round(float(v),4) for v in np.clip(np.resize(flat,3),0,1)]
    DONE[m.name]=e; return e
# ------------------------------------------------------------------ thinning
def islands(L,S,nv):
    lab=np.arange(nv); fv=np.repeat(np.arange(len(S)),np.diff(np.r_[S,len(L)]))
    for _ in range(60):
        fm=np.full(len(S),nv); np.minimum.at(fm,fv,lab[L]); new=lab.copy(); np.minimum.at(new,L,fm[fv]); new=new[new]
        if (new==lab).all(): break
        lab=new
    fm=np.full(len(S),nv); np.minimum.at(fm,fv,lab[L]); return lab,fm
def thin(me,bud):
    n=len(me.polygons); nv=len(me.vertices); V=np.empty(nv*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); L=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',L); S=np.empty(n,np.int32); me.polygons.foreach_get('loop_start',S); C=np.diff(np.r_[S,len(L)]); M=np.empty(n,np.int32); me.polygons.foreach_get('material_index',M); U=np.zeros((len(L),2),np.float32)
    if len(me.uv_layers): q=np.empty(len(L)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',q); U=q.reshape(-1,2)
    tri=(C-2).sum(); keep=np.ones(n,bool)
    if bud and tri>bud:
        lm=np.array([bool(m and LEAF.search(m.name)) for m in me.materials]+[False]); lf=lm[np.minimum(M,len(lm)-1)]; lt=(C-2)[lf].sum(); f=max(.06,1-(tri-bud)/max(lt,1)); 
        if lt>0 and f<.95:
            lab,fm=islands(L,S,nv); ids=np.unique(fm[lf]); r=np.random.default_rng(4).random(nv+1); keep=(~lf)|(r[fm]<f); k=min(1.9,f**-.42); cnt=np.bincount(lab,minlength=nv).astype(float); cen=np.stack([np.bincount(lab,V[:,j],minlength=nv)/np.maximum(cnt,1) for j in range(3)],1); isl=np.zeros(nv,bool); isl[np.unique(L[np.repeat(lf,C)])]=True; V=np.where(isl[:,None],cen[lab]+(V-cen[lab])*k,V)
    lk=np.repeat(keep,C); L2=L[lk]; u,inv=np.unique(L2,return_inverse=True); C2=C[keep]; m=bpy.data.meshes.new('t'); m.vertices.add(len(u)); m.vertices.foreach_set('co',V[u].ravel()); m.loops.add(len(L2)); m.loops.foreach_set('vertex_index',inv.astype(np.int32).ravel()); m.polygons.add(len(C2)); m.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(C2)[:-1]].astype(np.int32)); m.polygons.foreach_set('material_index',M[keep]); w=m.uv_layers.new(name='UVMap'); w.data.foreach_set('uv',U[lk].ravel()); m.polygons.foreach_set('use_smooth',np.ones(len(C2),bool)); m.update(calc_edges=True); m.validate(); return m,int((C2-2).sum()),int(tri)
import bmesh
PAINT=re.compile(r'Swift_Pe|material_6$|material_9$|carroceria004|standard21|Paint|paint|body_color|Body')
def lighter(m,target):
    """cars: weld, throw away broken slivers, fewer triangles (Unreal needs minutes for messy ones)"""
    V=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',V); V=V.reshape(-1,3); s=float(np.linalg.norm(V.max(0)-V.min(0))); bm=bmesh.new(); bm.from_mesh(m); bmesh.ops.triangulate(bm,faces=bm.faces); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=s*9e-5); bmesh.ops.dissolve_degenerate(bm,dist=s*4e-5,edges=bm.edges); bmesh.ops.triangulate(bm,faces=bm.faces); bad=[f for f in bm.faces if f.calc_area()<s*s*2e-11]; bmesh.ops.delete(bm,geom=bad,context='FACES'); bm.to_mesh(m); bm.free(); n=len(m.polygons)
    if n>target: o=bpy.data.objects.new('t',m); sc.collection.objects.link(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=target/n; r=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); r.name=m.name; bpy.data.objects.remove(o); m=r
    m.validate(); return m
KEYS={}
def same(e):
    """materials that look alike share one"""
    k=(e['tex'],e.get('normal'),bool(e.get('glass')),bool(PAINT.search(e['name']) and not e['tex']),tuple(round(v*12) for v in e['tint']),round(e['rough']*4),round(e['metal']*2)) if e.get('tex') is None and KIND=='vehicles' else e['name']; return KEYS.setdefault(k,e)
sc=bpy.data.scenes.new('X'); bpy.context.window.scene=sc; mats={}; info={}
for n,me in sorted(want.items()):
    b=next((v for k,v in BUD if re.search(k,n)),None); m,t1,t0=thin(me,b)
    if KIND=='vehicles': [m.materials.append(x) for x in me.materials]; m=lighter(m,34000 if re.search(r'bike|vespa|bicycle',n) else 60000); t1=len(m.polygons)
    nm='SM_'+clean(n); m.name=nm; sl=[]; remap=[]; q0=np.empty(len(m.polygons),np.int32); m.polygons.foreach_get('material_index',q0); m.materials.clear()
    for x in me.materials:
        e=matinfo(x) if x and x.node_tree else dict(name='MA_None',tint=[.3,.3,.3],rough=.6,metal=0,leaf=False,tex=None,alpha=False)
        e=same(e)
        if e['name'] not in mats: mats[e['name']]=(bpy.data.materials.new(e['name']),e)
        remap.append(sl.index(e['name']) if e['name'] in sl else len(sl))
        if e['name'] not in sl: m.materials.append(mats[e['name']][0]); sl.append(e['name'])
    if remap: m.polygons.foreach_set('material_index',np.array(remap,np.int32)[np.minimum(q0,len(remap)-1)])
    if KIND in('vehicles','people'): m.set_sharp_from_angle(angle=math.radians(40))
    sc.collection.objects.link(bpy.data.objects.new(nm,m)); info[n]=dict(mesh=nm,slots=sl,tri=t1); print('AS',n,t0,'->',t1,f'{time.time()-T0:.0f}s',flush=True)
bpy.ops.export_scene.gltf(filepath=f'{ROOT}/SourceFiles/Models/Assets_{KIND}.glb',export_format='GLB',use_active_scene=True,export_materials='EXPORT',export_yup=True,export_animations=False,export_normals=True)
json.dump(dict(assets=info,materials={k:v[1] for k,v in mats.items()}),open(f'{ROOT}/SourceFiles/Layout/assets_{KIND}.json','w'),indent=0); print('ASSETS',KIND,len(info),'materials',len(mats),'pictures MB',round(sum(os.path.getsize(f) for f in glob.glob(OT+'*'))/1e6),flush=True); print('ALLDONE',flush=True); os._exit(0)
