"""Blender -> Unreal. Every shape once (.glb per group, each part at its own origin) + SourceFiles/Layout/placements.json.
blender -b NorthernSky_City_Real_2.blend -P 01_export_shapes.py -- <project folder> [groups, comma separated]
Unreal: x = Blender x, y = -Blender y, centimetres."""
import bpy,bmesh,json,os,sys,re,math,time
import numpy as np
from mathutils import Matrix,Vector,Quaternion
A=sys.argv[sys.argv.index('--')+1:]; ROOT=A[0]; ONLY=set(A[1].split(',')) if len(A)>1 and A[1]!='all' else None; T0=time.time()
C40,S40=math.cos(math.radians(-40)),math.sin(math.radians(-40)); PLAN=np.array([[C40,S40],[-S40,C40]])     # world -> plan axes
# group rules: collection path -> (group, part size in metres, world coordinates?)
RULES=[(r'TOWER [ABC]/[ABC]1 ',('Towers_Floors',9,0)),(r'TOWER [ABC]/[ABC]2 ',('Towers_Corners',0,0)),(r'TOWER [ABC]/[ABC]3 ',('Towers_Roof',12,0)),(r'TOWER A/A4 ',('Towers_Sign',0,0)),(r'TOWER [ABC]/([ABC]5 Inside|[BC]4 Inside)',('Towers_Rooms',0,0)),(r'TOWER [ABC]/(A6|[BC]5) Lights',('Towers_Lights',0,0)),(r'TOWER [ABC]/(A7|[BC]6) Balcony',('Towers_Balcony',0,0)),(r'TOWER [ABC]/(A8|[BC]7) Plants',('Plants',0,0)),(r'A9 REAL',('Flat14',5,0)),(r'/[ABC]10 ',('Lobby',5,0)),
 (r'2\.1 ',('Podium',16,1)),(r'2\.2 ',('Parking',16,1)),(r'2\.3 ',('Gate',14,1)),(r'2\.4 ',('Ramps',14,1)),(r'2\.5 ',('Courts',14,1)),(r'2\.6 ',('Garden',14,1)),(r'2\.7 |2\.9 ',('Plants',0,1)),(r'2\.8\.2',('Pool',10,1)),(r'2\.8\.1',('Clubhouse',8,1)),(r'2\.8\.',('ClubRooms',6,1)),(r'2 COMPOUND[^/]*$',('People',0,1)),
 (r'3\.1 ',('City_Land',1000,0)),(r'3\.2 ',('City_Roads',900,0)),(r'3\.[35] ',('City_Highway',900,0)),(r'3\.4 ',('City_Houses',400,0)),(r'3\.6 ',('City_Trees',0,0)),(r'3\.7 ',('City_Poles',0,0)),(r'/4\.[12] ',('City_Shops',0,0))]
SKIPOBJ=re.compile(r'^(Windows \(1\.9|Windows, Balconies, Shops \(900|Service Wires|Power Cables|Tanks, Dishes|Water\.|Flyover Sign MAHAVEERA CIRCLE)')
GLASS={'Rail Glass','Window Glass','Frosted Glass','Cabinet Glass','Shower Glass','Net Blue','Net Dark','Net Roof','Fence Mesh','Pool Water','Canopy Sheet','Sheer Curtain','Club Glass','Club Frost'}
ASSET=re.compile(r'^(Real |Part |PH |bush|Areca|Vine|Pot Plant|Roof (Hedge|Shrub)|Lawn|Meadow|Wild|Leaf Litter|Red |Yellow Canna|Frangipani|Coconut)')
NS_={'__name__':'openings','ROOT_':ROOT}; exec(open(ROOT+'/Tools/Build/01b_openings.py',encoding='utf-8').read(),NS_); exec(open(ROOT+'/Tools/Build/01c_real_club.py',encoding='utf-8').read(),NS_)
par={}
def walk(c,p):
    for k in c.children: par.setdefault(k.name,p+'/'+k.name); walk(k,p+'/'+k.name)
walk(bpy.context.scene.collection,'')
def rule(o):
    p=par.get(o.users_collection[0].name,'') if o.users_collection else ''
    return next((r for k,r in RULES if re.search(k,p)),None)
SH={}; PL={}; ASSETS=set()
F=np.diag([1,-1,1])
def place(group,me,M,cell,world):
    M=np.array(M,float); R=M[:3,:3]; mir=np.linalg.det(R)<0
    if mir: R=R@np.diag([-1,1,1])                                             # mirrored copies use a mirrored shape
    s=np.linalg.norm(R,axis=0); q=Matrix((F@(R/s)@F).tolist()).to_quaternion(); t=M[:3,3]; k=(me.name,mir); SH.setdefault(k,(me,mir,group,cell,world))
    PL.setdefault(group,{}).setdefault(me.name+('~m' if mir else ''),[]).append([round(float(v),4) for v in(t[0]*100,-t[1]*100,t[2]*100,q.x,q.y,q.z,q.w,*s)])
def scatter(o,g,cell,world):
    n=o.data; md=next(m for m in o.modifiers if m.type=='NODES'); lib=next(x.inputs['Collection'].default_value for x in md.node_group.nodes if x.type=='COLLECTION_INFO'); L=sorted(lib.objects,key=lambda x:x.name); N=len(n.vertices)
    co=np.empty(N*3,np.float32); n.vertices.foreach_get('co',co)
    def rd(a,w):
        x=n.attributes.get(a)
        if x is None: return np.ones((N,w),np.float32)
        v=3 if 'VECTOR' in x.data_type else 1; b=np.empty(N*v,np.int32 if x.data_type=='INT' else np.float32); x.data.foreach_get('vector' if v==3 else 'value',b); b=b.reshape(N,v); return np.repeat(b,3,1) if w==3 and v==1 else b
    rot=rd('rot',3) if n.attributes.get('rot') and 'VECTOR' in n.attributes['rot'].data_type else np.c_[np.zeros((N,2)),rd('rot',1)]; scl=rd('scl',3); kd=rd('kind',1)[:,0]; co=co.reshape(-1,3); W=o.matrix_world
    from mathutils import Euler
    for i in range(0,N,3 if o.name.startswith('Trees 1.3') else 1):
        if L[int(kd[i])%len(L)].data.name=='Part pole_real': continue
        place(g,L[int(kd[i])%len(L)].data,W@Matrix.LocRotScale(Vector(co[i]),Euler(rot[i]),Vector(scl[i])),0,0)
bpy.context.view_layer.update(); cnt=0
def wm(o): return (wm(o.parent)@o.matrix_parent_inverse@o.matrix_basis) if o.parent else o.matrix_basis.copy()          # hidden folders are not updated by Blender, so work it out here
for o in bpy.data.objects:
    if o.type!='MESH' or SKIPOBJ.match(o.name): continue
    r=rule(o)
    if not r: continue
    if any(m.type=='NODES' for m in o.modifiers):
        o.matrix_world=wm(o); scatter(o,*r); continue
    if len(o.data.polygons)==0: continue
    cs=next((v for k,v in ((r'^Buildings within',600),(r'^Buildings 900',1400),(r'^Buildings',3500),(r'^House Boundary',700),(r'^Land \(real',1200),(r'^Land around',5000),(r'^Western',0),(r'^(Small Lanes|Road Edges|Service Roads|City |NH75|NH66|Rail|Netra)',2500)) if re.match(k,o.name)),r[1])
    place(r[0],o.data,wm(o),cs,r[2]); cnt+=1
# ------------------------------------------------------------------ shapes
def shape(me,mir,cell,world):
    """clean copy -> list of (suffix, mesh): solid parts by area, see-through parts apart; surface mapping in real metres"""
    bm=bmesh.new(); bm.from_mesh(me)
    if mir:
        for v in bm.verts: v.co.x=-v.co.x
        bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    asset=bool(ASSET.match(me.name)); CITYG=SH.get((me.name,mir),(0,0,''))[2].startswith('City_')
    if not asset and not CITYG: bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0004); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=.0002)
    names=[m.name if m else 'White Paint' for m in me.materials] or ['White Paint']; uv=bm.loops.layers.uv.active or bm.loops.layers.uv.new('UVMap'); SG=[i for i,m in enumerate(me.materials) if m and m.name.startswith('Sign_')]; own=len(me.uv_layers)>0 and (asset or CITYG); hasc='col' in me.attributes and me.attributes['col'].domain=='FACE' and me.name!='Shop Goods'; CO=None
    if hasc: CO=np.empty(len(me.polygons)*4,np.float32); me.attributes['col'].data.foreach_get('color',CO); CO=CO.reshape(-1,4)
    buck={}
    for f in bm.faces:
        n=f.normal; c=f.calc_center_median(); g=names[min(f.material_index,len(names)-1)] in GLASS
        if world: cx,cy=PLAN@np.array((c.x,c.y))
        else: cx,cy=c.x,c.y
        key=('G' if g else 'S',)+((int(math.floor(cx/cell)),int(math.floor(cy/cell))) if cell else (0,0)); buck.setdefault(key,[]).append(f)
        if own or f.material_index in SG: continue                          # signs keep their own picture position
        if abs(n.z)>.92:
            for l in f.loops:
                p=l.vert.co; u=PLAN@np.array((p.x,p.y)) if world else (p.x,p.y); l[uv].uv=(u[0],u[1])
        else:
            t=Vector((-n.y,n.x,0)).normalized(); b=n.cross(t)
            for l in f.loops: l[uv].uv=(l.vert.co.dot(t),l.vert.co.dot(b))
    if me.name=='Shop Goods':                                                  # colour of every packet -> one small palette picture
        at=me.attributes['col']; b=np.empty(len(at.data)*4,np.float32); at.data.foreach_get('color',b); b=np.round(b.reshape(-1,4),3); pal,ix=np.unique(b,axis=0,return_inverse=True); ix=ix.ravel(); json.dump(pal.tolist(),open(ROOT+'/SourceFiles/Layout/goods_palette.json','w')); bm.free(); bm=bmesh.new(); bm.from_mesh(me); uv=bm.loops.layers.uv.active or bm.loops.layers.uv.new('UVMap'); bm.faces.ensure_lookup_table(); buck={('S',0,0):list(bm.faces)}
        for f in bm.faces:
            for l in f.loops: l[uv].uv=((int(ix[f.index])+.5)/64,.5)
    out=[]; bm.faces.index_update(); order=sorted(buck)
    for i,k in enumerate(order):
        fs=buck[k]; ids=sorted({f.material_index for f in fs}); V={}; vs=[]; fc=[]; mi=[]; us=[]
        for f in fs:
            r=[]
            for l in f.loops:
                a=l.vert.index if False else l.vert
                if a not in V: V[a]=len(vs); vs.append(tuple(a.co))
                r.append(V[a]); us.extend(l[uv].uv)
            fc.append(r); mi.append(ids.index(f.material_index))
        m=bpy.data.meshes.new('t'); m.from_pydata(vs,[],fc); m.polygons.foreach_set('material_index',mi); [m.materials.append(bpy.data.materials.get(names[min(j,len(names)-1)])) for j in ids]; w=m.uv_layers.new(name='UVMap')
        if CO is not None:
            ca=m.color_attributes.new('Color','BYTE_COLOR','CORNER'); rep=np.repeat(CO[[f.index for f in fs]],[len(f.loops) for f in fs],0); ca.data.foreach_set('color',rep.astype(np.float32).ravel()); m.color_attributes.active_color=ca
        if len(w.data)*2==len(us): w.data.foreach_set('uv',np.array(us,np.float32))
        m.polygons.foreach_set('use_smooth',[True]*len(fc)); m.set_sharp_from_angle(angle=math.radians(33)); m.update(); out.append((f'{k[0]}{i}' if len(order)>1 else k[0],m))
    bm.free(); return out
clean=lambda s:re.sub(r'_+','_',re.sub(r'[^A-Za-z0-9]+','_',s)).strip('_')
IDX={}; col=bpy.data.collections.new('EXPORT'); sc=bpy.data.scenes.new('EXPORT'); sc.collection.children.link(col); bpy.context.window.scene=sc
PLAINM={}
def plainmat(m):
    if m.name not in PLAINM: x=bpy.data.materials.new('MI_'+clean(m.name)); PLAINM[m.name]=x
    return PLAINM[m.name]
groups=sorted({v[2] for v in SH.values()}); os.makedirs(ROOT+'/SourceFiles/Models',exist_ok=True); used=set()
for g in groups:
    if ONLY and g not in ONLY: continue
    n=0; tri=0
    for k,(me,mir,gg,cell,world) in SH.items():
        if gg!=g: continue
        if ASSET.match(me.name): ASSETS.add(me.name); continue
        parts=[]
        for suf,m in shape(me,mir,cell,world):
            nm='SM_'+clean(me.name)+('_Mir' if mir else '')+'_'+suf
            while nm in used: nm+='x'
            used.add(nm); [m.materials.__setitem__(i,plainmat(q)) for i,q in enumerate(m.materials) if q]; m.name=nm; o=bpy.data.objects.new(nm,m); col.objects.link(o); parts.append(nm); n+=1; tri+=sum(len(p.vertices)-2 for p in m.polygons)
        IDX[me.name+('~m' if mir else '')]=parts
    if n: bpy.ops.export_scene.gltf(filepath=f'{ROOT}/SourceFiles/Models/{g}.glb',export_format='GLB',use_active_scene=True,export_materials='EXPORT',export_yup=True,export_apply=False,export_animations=False,export_normals=True,export_tangents=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
    for o in list(col.objects): me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    print('GROUP',g,'parts',n,'triangles',tri,'copies',sum(len(v) for v in PL.get(g,{}).values()),f'{time.time()-T0:.0f}s',flush=True)
os.makedirs(ROOT+'/SourceFiles/Layout/trees',exist_ok=True)
if 'City_Trees' in PL:
    for k,v in PL['City_Trees'].items(): np.array(v,np.float32).tofile(ROOT+'/SourceFiles/Layout/trees/'+clean(k)+'.f32')
    print('TREES',{k:len(v) for k,v in PL['City_Trees'].items()}); PL['City_Trees']={}
f=ROOT+'/SourceFiles/Layout/placements.json'; old=json.load(open(f)) if ONLY and os.path.exists(f) else {'place':{},'parts':{},'assets':[]}
old['place'].update({g:PL[g] for g in PL if not ONLY or g in ONLY}); old['parts'].update(IDX); old['assets']=sorted(set(old['assets'])|ASSETS); json.dump(old,open(f,'w')); print('PLACED',sum(len(v) for g in PL.values() for v in g.values()),'heavy assets kept for later:',len(old['assets']),flush=True); print('ALLDONE',flush=True); os._exit(0)
