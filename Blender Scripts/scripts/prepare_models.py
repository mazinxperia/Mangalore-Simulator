"""Turns the downloaded .blend library ("Free Models") into light, game ready models for Unreal.

plain python (starts the work, at most 2 Blenders, skips what is finished, isolates models that crash):
    python prepare_models.py run [folder names ...] [--redo]      make glb + textures
    python prepare_models.py check [names ...]                    small pictures of the finished glb + textures
    python prepare_models.py finish                               fills the unused parts of the pictures (before json)
    python prepare_models.py sheets                               numbered sheets of those pictures
    python prepare_models.py json                                 write models.json
The list of models with all their settings is prepare_models_list.txt next to this file.

Blender (called by the above):  blender -b --factory-startup --disable-autoexec -P prepare_models.py -- work|check <list file>

Conventions: metres, z up, foot centre = origin, props look to -y, vehicles to +x, wall things have the middle of the lower
edge of their back in the origin.  Textures: _D colour (alpha = leaf cutout), _N normal (DirectX), _M R occlusion G roughness B metal.
Leaf vertex colours: R random per leaf, G flutter (0 stalk .. 1 tip), B sway (0 ground .. 1 top of the plant)."""
import sys,os,json,math,time,re,zlib,struct,traceback
HERE=os.path.dirname(os.path.abspath(__file__)); DOC=os.path.dirname(HERE)
LIB=DOC+'/Free Models'; OUT='C:/Users/YOUR-NAME/Documents/Mangalore simulator/Game Project/NorthernSkyCity/SourceFiles/Mangalore/free'
TMP='C:/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/scripts/photos/work/prep'; LISTE=HERE+'/prepare_models_list.txt'
BLENDER='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
for d in ('/glb','/tex'): os.makedirs(OUT+d,exist_ok=True)
for d in ('/done','/log','/pics','/sheets'): os.makedirs(TMP+d,exist_ok=True)

# ------------------------------------------------------------------ the list of models
def read_list():
    """one model per line:  folder | short name | role | where,where | key=value key=value ...      '@group' lines give the library folder and defaults"""
    R=[]; grp=''; dflt={}
    def opts(s):
        o={}
        for m in re.finditer(r'(\w+)=("[^"]*"|\S+)',s): v=m[2].strip('"'); o[m[1]]=float(v) if re.fullmatch(r'-?\d*\.?\d+',v) else v
        return o
    for l in open(LISTE,encoding='utf-8'):
        l=l.split(' #')[0].strip()
        if not l or l[0] in '#!~': continue
        if l[0]=='@': p=[x.strip() for x in l[1:].split('|')]; grp=p[0]; dflt=opts(p[1]) if len(p)>1 else {}; continue
        p=[x.strip() for x in l.split('|',4)]+['']*5; o=dict(dflt); o.update(opts(p[4])); R.append(dict(folder=p[0],group=grp,name=p[1],role=p[2],where=[w for w in p[3].split(',') if w],opt=o))
    return R

def read_notes():
    """lines for single pieces:  ! name | why it is not usable        ~ name | role | where,where | note      (name may be a pattern)"""
    B=[]; C=[]
    for l in open(LISTE,encoding='utf-8'):
        l=l.split(' #')[0].strip()
        if l[:1]=='!': p=[x.strip() for x in l[1:].split('|',1)]; B.append((p[0],p[1]))
        if l[:1]=='~': p=[x.strip() for x in l[1:].split('|',3)]+['']*4; C.append(p[:4])
    return B,C

# ------------------------------------------------------------------ small tools for pictures (also used without Blender)
try: import numpy as np
except ImportError: sys.path.insert(0,os.path.dirname(TMP)+'/pylib'); import numpy as np
F32=np.float32
def half(a): return (a[0::2,0::2]+a[1::2,0::2]+a[0::2,1::2]+a[1::2,1::2])/4
def double(a): return np.repeat(np.repeat(a,2,0),2,1)
def resize(a,n):
    while a.shape[0]>n: a=half(a)
    while a.shape[0]<n: a=double(a)
    return a
def fill(rgb,w):
    """colours run on into the empty parts (no dark edges round leaves). w = 0..1 how much a pixel counts"""
    P=[(rgb*w[...,None],w)]
    while min(P[-1][1].shape)>1: c,q=P[-1]; P.append((half(c),half(q)))
    c,q=P[-1]; o=c/np.maximum(q,1e-6)[...,None]
    for c,q in P[-2::-1]: o=np.repeat(np.repeat(o,2,0),2,1); k=np.clip(q,0,1)[...,None]; o=np.where(q[...,None]>1e-4,(c/np.maximum(q,1e-6)[...,None])*k+o*(1-k),o)
    return o

def raster(uv,n=512,ops=2.5e8):
    """how often every pixel of the picture is used by the layout"""
    t=uv.reshape(-1,3,2); q=np.ascontiguousarray(np.round(t*4096).astype(np.int32).reshape(-1,6)); _,f,w=np.unique(q.view(np.dtype((np.void,24))).ravel(),return_index=True,return_counts=True); t=t[f]*n; lo=np.floor(t.min(1)-.5).astype(int); hi=np.ceil(t.max(1)+.5).astype(int); s=(hi-lo).max(1); a,b,c=t[:,0],t[:,1],t[:,2]; den=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]); ok=(np.abs(den)>1e-9)&(s<=n*2); C=np.zeros(n*n,np.int32); cost=(np.maximum(1,2.**np.ceil(np.log2(np.maximum(s,1))))**2)*ok
    if cost.sum()>ops: r=np.random.default_rng(5).permutation(len(t)); ok&=np.isin(np.arange(len(t)),r[np.cumsum(cost[r])<=ops])
    k=1
    while k<=n*2:
        m=np.flatnonzero(ok&(s<=k)&(s>k//2 if k>1 else s<=1)); g=np.stack(np.meshgrid(np.arange(k),np.arange(k)),-1).reshape(-1,2) if len(m) else None; z=max(1,3000000//(k*k))
        for q in range(0,len(m),z):
            j=m[q:q+z]; p=lo[j][:,None]+g[None]; x,y=p[...,0]+.5,p[...,1]+.5; A_,B_,C_=a[j],b[j],c[j]; d=den[j][:,None]; u=((x-A_[:,:1])*(C_[:,1:]-A_[:,1:])-(y-A_[:,1:])*(C_[:,:1]-A_[:,:1]))/d; v=((B_[:,:1]-A_[:,:1])*(y-A_[:,1:])-(B_[:,1:]-A_[:,1:])*(x-A_[:,:1]))/d; h=(u>1e-6)&(v>1e-6)&(u+v<1-1e-6); r=p[h]; ww=np.broadcast_to(w[j][:,None],h.shape)[h]; i=(r>=0).all(1)&(r<n).all(1); C+=np.bincount(r[i,1]*n+r[i,0],ww[i],n*n).astype(np.int32)
        k*=2
    return C.reshape(n,n)

# ================================================================== everything that runs inside Blender
try: import bpy; BL=True
except ImportError: BL=False
if BL:
    from mathutils import Vector,Matrix
    from concurrent.futures import ThreadPoolExecutor
    POOL=ThreadPoolExecutor(4); JOBS=[]
    say=lambda *a:print('  ..',*a,flush=True)
    def gpu():
        """no scripts from the files, and the processor does the baking (the graphics card belongs to Unreal)"""
        bpy.context.preferences.filepaths.use_scripts_auto_execute=False
    nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
    s2l=lambda c:np.where(c<=.04045,c/12.92,((np.maximum(c,0)+.055)/1.055)**2.4)
    l2s=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)

    # -------------------------------------------------------------- pictures
    def png(path,a):
        """a: (h,w) or (h,w,3|4) floats 0..1, row 0 = bottom (as Blender has it)"""
        a=np.clip(np.asarray(a)*255+.5,0,255).astype(np.uint8)[::-1]
        if a.ndim==2: a=a[...,None]
        h,w,c=a.shape; b=a.reshape(h,w*c).astype(np.int16); up=b.copy(); up[1:]-=b[:-1]; sub=b.copy(); sub[:,c:]-=b[:,:-c]; pick=np.abs(((sub+128)&255)-128).sum(1)<np.abs(((up+128)&255)-128).sum(1)
        r=np.empty((h,w*c+1),np.uint8); r[:,0]=np.where(pick,1,2); r[:,1:]=np.where(pick[:,None],sub,up)&255; raw=r.tobytes()
        def write():
            z=zlib.compress(raw,5); ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
            with open(path+'.tmp','wb') as f: f.write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,{1:0,3:2,4:6}[c],0,0,0))+ch(b'IDAT',z)+ch(b'IEND',b''))
            os.replace(path+'.tmp',path)
        JOBS.append(POOL.submit(write))
    def flush():
        for j in JOBS: j.result()
        JOBS.clear()
    # -------------------------------------------------------------- shapes as plain arrays (triangles only)
    class A:
        """V points, T triangles, N normals per corner, UV {name: per corner}, M material number per triangle, P part number, X {extra: per point}"""
        def __init__(s,**k): s.__dict__.update(k)
        def n(s): return len(s.T)
        def take(s,m):
            """only the triangles m (mask or numbers)"""
            m=np.flatnonzero(m) if m.dtype==bool else m; c=(m[:,None]*3+np.arange(3)).ravel(); u,i=np.unique(s.T[m].ravel(),return_inverse=True)
            return A(V=s.V[u],T=i.reshape(-1,3),N=s.N[c],UV={k:v[c] for k,v in s.UV.items()},M=s.M[m],P=s.P[m],X={k:v[u] for k,v in s.X.items()},C=None if s.C is None else s.C[c])
        def area(s): a,b,c=(s.V[s.T[:,i]] for i in range(3)); return np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
        def fn(s): a,b,c=(s.V[s.T[:,i]] for i in range(3)); return nz(np.cross(b-a,c-a))
    def cat(L):
        L=[x for x in L if x is not None and x.n()]
        if not L: return None
        if len(L)==1: return L[0]
        o=np.cumsum([0]+[len(x.V) for x in L[:-1]]); un=list(dict.fromkeys(k for x in L for k in x.UV)); xn=list(dict.fromkeys(k for x in L for k in x.X)); C=None
        if any(x.C is not None for x in L): C=np.concatenate([x.C if x.C is not None else np.tile(np.array([0,0,0,1],F32),(x.n()*3,1)) for x in L])
        def ex(x,k):
            if k in x.X: return x.X[k]
            d=next(y.X[k].shape[1:] for y in L if k in y.X); return np.zeros((len(x.V),)+d,F32)
        return A(V=np.concatenate([x.V for x in L]),T=np.concatenate([x.T+q for x,q in zip(L,o)]),N=np.concatenate([x.N for x in L]),UV={k:np.concatenate([x.UV[k] if k in x.UV else x.UV.get('pm_src',np.zeros((x.n()*3,2),F32)) for x in L]) for k in un},M=np.concatenate([x.M for x in L]),P=np.concatenate([x.P for x in L]),X={k:np.concatenate([ex(x,k) for x in L]) for k in xn},C=C)
    def islands(nv,T):
        """number of the connected piece for every point"""
        e=np.concatenate([T[:,[0,1]],T[:,[1,2]]]); l=np.arange(nv)
        for _ in range(400):
            a,b=l[e[:,0]],l[e[:,1]]; m=np.minimum(a,b); q=l.copy(); np.minimum.at(q,a,m); np.minimum.at(q,b,m); q=q[q]; q=q[q]
            if (q==l).all(): break
            l=q
        return np.unique(l,return_inverse=True)[1]
    def weld(a,tol=None):
        """joins points that lie on each other (inside one part only)"""
        if not a.n(): return a
        s=float(np.ptp(a.V,axis=0).max()) or 1; tol=tol or max(s*2e-6,1e-6); pv=np.zeros(len(a.V),np.int64); pv[a.T.ravel()]=np.repeat(a.P,3); q=np.round((a.V-a.V.min(0))/tol).astype(np.int64)
        k=np.stack([pv,q[:,0],q[:,1],q[:,2]],1); _,f,i=np.unique(k,axis=0,return_index=True,return_inverse=True); i=i.ravel(); T=i[a.T]; ok=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]); c=(np.flatnonzero(ok)[:,None]*3+np.arange(3)).ravel()
        return A(V=a.V[f],T=T[ok],N=a.N[c],UV={k:v[c] for k,v in a.UV.items()},M=a.M[ok],P=a.P[ok],X={k:v[f] for k,v in a.X.items()},C=None if a.C is None else a.C[c])
    def to_mesh(a,name='pm',normals=True):
        me=bpy.data.meshes.new(name); n=a.n(); me.vertices.add(len(a.V)); me.loops.add(n*3); me.polygons.add(n); me.vertices.foreach_set('co',a.V.astype(F32).ravel()); me.loops.foreach_set('vertex_index',a.T.astype(np.int32).ravel()); me.polygons.foreach_set('loop_start',np.arange(0,n*3,3,dtype=np.int32)); me.polygons.foreach_set('material_index',a.M.astype(np.int32))
        for k,v in a.UV.items(): me.attributes.new(k,'FLOAT2','CORNER').data.foreach_set('vector',v.astype(F32).ravel())
        for k,v in a.X.items():
            if v.ndim==2 and v.shape[1]==2: v=np.concatenate([v,np.zeros((len(v),1),v.dtype)],1)
            if v.ndim==1: me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',v.astype(F32))
            elif v.shape[1]==3: me.attributes.new(k,'FLOAT_VECTOR','POINT').data.foreach_set('vector',v.astype(F32).ravel())
            else: me.attributes.new(k,'FLOAT_COLOR','POINT').data.foreach_set('color',v.astype(F32).ravel())
        me.attributes.new('pm_part','INT','FACE').data.foreach_set('value',a.P.astype(np.int32)); me.update(calc_edges=True); me.shade_smooth()
        if normals and n<1500000: me.normals_split_custom_set(a.N.reshape(-1,3).astype(F32))
        return me
    def attr(me,name):
        t=me.attributes.get(name)
        if t is None: return None
        f,w={'FLOAT2':('vector',2),'FLOAT_VECTOR':('vector',3),'FLOAT':('value',1),'FLOAT_COLOR':('color',4),'BYTE_COLOR':('color',4),'INT':('value',1),'BOOLEAN':('value',1),'INT8':('value',1)}.get(t.data_type,(None,0))
        if not f: return None
        d=np.empty(len(t.data)*w,np.int32 if t.data_type in('INT','INT8') else bool if t.data_type=='BOOLEAN' else F32); t.data.foreach_get(f,d); return (d.astype(F32) if d.dtype!=np.int32 else d).reshape(-1,w) if w>1 else d,t.domain
    def from_mesh(me,uvs=None,extra=()):
        """arrays of a Blender mesh. uvs: names of the picture layers wanted besides the active one ('pm_src')"""
        me.calc_loop_triangles(); n=len(me.loop_triangles); tl=np.empty(n*3,np.int32); me.loop_triangles.foreach_get('loops',tl); tp=np.empty(n,np.int32); me.loop_triangles.foreach_get('polygon_index',tp); lv=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',lv); V=np.empty(len(me.vertices)*3,F32); me.vertices.foreach_get('co',V); mi=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',mi); N=np.empty(len(me.loops)*3,F32); me.corner_normals.foreach_get('vector',N)
        def corner(name):
            r=attr(me,name)
            if r is None: return None
            d,dom=r; d=d.astype(F32); return d[tl] if dom=='CORNER' else d[lv[tl]] if dom=='POINT' else d[tp] if dom=='FACE' else None
        UV={}; act='pm_src' if 'pm_src' in me.attributes else next((u.name for u in me.uv_layers if u.active_render),None) or (me.uv_layers[0].name if len(me.uv_layers) else None)
        if act: UV['pm_src']=corner(act)
        for u in uvs or ():
            if u in me.attributes and u not in UV: c=corner(u); UV[u]=c if c is not None and c.ndim==2 and c.shape[1]==2 else UV.get('pm_src')
        V=V.reshape(-1,3); X={}
        for e in extra:
            r=attr(me,e)
            if r is None: continue
            d,dom=r; d=d.astype(F32); q=np.zeros((len(V),)+d.shape[1:],F32)
            if dom=='POINT': q=d
            elif dom=='CORNER': q[lv]=d
            elif dom=='FACE': q[lv[tl]]=d[np.repeat(tp,3)]
            else: continue
            X[e]=q
        p=attr(me,'pm_part'); P=p[0][tp] if p else np.zeros(n,np.int32)
        return A(V=V,T=lv[tl].reshape(-1,3).astype(np.int64),N=N.reshape(-1,3)[tl],UV=UV,M=mi[tp],P=P,X=X,C=None)
    def moved(a,m,part=0,rnd=0.):
        """a copy of source shape a, placed by matrix m"""
        m=np.array(m,dtype=np.float64); R=m[:3,:3]; V=(a.V@R.T+m[:3,3]).astype(F32); d=np.linalg.det(R); I=np.linalg.pinv(R).T; N=nz(a.N@I.T).astype(F32); T=a.T; UV=a.UV
        if d<0:
            f=(np.arange(a.n())[:,None]*3+np.array([0,2,1])).ravel(); T=T[:,[0,2,1]]; N=N[f]; UV={k:v[f] for k,v in UV.items()}
        X=dict(a.X); X['pm_rnd']=np.full(len(V),rnd,F32); return A(V=V,T=T,N=N,UV=UV,M=a.M,P=np.full(a.n(),part,np.int32),X=X,C=None)
    def obj(me,name='pm',scene=None):
        o=bpy.data.objects.new(name,me); (scene or bpy.context.scene).collection.objects.link(o); return o
    def rid(o): me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    def decimate(a,target,save=None):
        """fewer triangles (Blender's collapse). Keeps the edges of the picture layout"""
        if a.n()<=target: return a
        b=weld(a)
        if b.n()<=target: return b
        o=obj(to_mesh(b,normals=False));
        if save is not None:                                 # save(points) = True for the points that shall stay as they are
            g=o.vertex_groups.new(name='w'); g.add(np.flatnonzero(save(b.V)).tolist(),1.,'REPLACE')
        m=o.modifiers.new('d','DECIMATE')
        if save is not None: m.vertex_group='w'; m.invert_vertex_group=True; m.vertex_group_factor=100
        m.ratio=max(1e-5,min(1,target/b.n())); m.use_collapse_triangulate=True; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh(); r=from_mesh(me,[k for k in b.UV if k!='pm_src'],list(b.X))
        e.to_mesh_clear(); rid(o); ar=r.area(); ok=ar>1e-14; r=r.take(ok) if not ok.all() else r; return r
    def decimate_parts(a,B):
        """things of many parts: every part gets its share by size, so big simple parts keep their shape and dense little ones do not eat the whole budget"""
        a=weld(a)
        if a.n()<=B: return a
        lab=islands(len(a.V),a.T); n=lab.max()+1; L=lab[a.T[:,0]]; c=np.bincount(L,minlength=n).astype(float)
        if n<4: return decimate(a,B)
        ar=np.bincount(L,a.area(),n); w=ar**.72+1e-9; e0=np.full((n,3),1e9); e1=-e0; np.minimum.at(e0,lab,a.V); np.maximum.at(e1,lab,a.V); dg=np.linalg.norm(e1-e0,axis=1); dg/=max(float(np.linalg.norm(np.ptp(a.V,axis=0))),1e-9); least=np.minimum(c,np.minimum(np.clip(8+2800*dg,8,360),max(B*.08,4))); f_=min(1.,.40*B/max(least.sum(),1.)); least=np.maximum(least*f_,np.minimum(least,8)); o=np.argsort(-w); keep=np.zeros(n,bool); keep[o[np.cumsum(least[o])<=B*.42]]=True; keep[o[0]]=True; lo,hi=0.,B/w.min()
        for _ in range(60):
            k=(lo+hi)/2; t=np.where(keep,np.minimum(c,np.maximum(least,k*w)),0); lo,hi=(k,hi) if t.sum()<B else (lo,k)
        r=np.where(keep,t/np.maximum(c,1),0); g=np.where(r>.93,0,np.ceil(-np.log2(np.maximum(r,1e-6))*1.5)).astype(int); g[~keep]=99; R=[]
        for q in np.unique(g):
            if q==99: continue
            i=g==q; x=a.take(i[L]); R.append(x if q==0 else decimate(x,int(max(t[i].sum(),4))))
        return cat(R)
    def shade(a,angle=40.,weighted=True):
        """new smooth normals with sharp edges above the angle"""
        b=weld(a); o=obj(to_mesh(b,normals=False)); me=o.data
        if angle<180: me.set_sharp_from_angle(angle=math.radians(angle))
        if weighted: m=o.modifiers.new('w','WEIGHTED_NORMAL'); m.keep_sharp=True; m.weight=50
        bpy.context.view_layer.update(); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=e.to_mesh(); N=np.empty(len(q.loops)*3,F32); q.corner_normals.foreach_get('vector',N); e.to_mesh_clear(); rid(o)
        if len(N)//9==b.n(): b.N=N.reshape(-1,3)
        bad=~np.isfinite(b.N).all(1)|(np.linalg.norm(b.N,axis=1)<.5); b.N[bad]=np.repeat(b.fn(),3,0)[bad]; return b

    # -------------------------------------------------------------- reading the shader of a material
    GEO={'NEW_GEOMETRY','OBJECT_INFO','PARTICLE_INFO','HAIR_INFO','AMBIENT_OCCLUSION','BEVEL','VERTEX_COLOR','ATTRIBUTE','WIREFRAME','CAMERA'}
    PROC={'TEX_NOISE','TEX_VORONOI','TEX_MUSGRAVE','TEX_WAVE','TEX_MAGIC','TEX_GRADIENT','TEX_CHECKER','TEX_BRICK','TEX_WHITE_NOISE','TEX_GABOR'}
    RANK={'BSDF_PRINCIPLED':9,'EEVEE_SPECULAR':8,'BSDF_DIFFUSE':7,'SUBSURFACE_SCATTERING':7,'BSDF_SHEEN':5,'BSDF_VELVET':5,'BSDF_TOON':5,'BSDF_HAIR':5,'BSDF_HAIR_PRINCIPLED':5,'BSDF_TRANSLUCENT':4,'BSDF_GLOSSY':3,'BSDF_ANISOTROPIC':3,'BSDF_METALLIC':8,'BSDF_GLASS':3,'BSDF_REFRACTION':3,'EMISSION':2,'BSDF_TRANSPARENT':0,'HOLDOUT':0}
    GLASS={}; WEAR={}
    class Shader:
        """reads one material: gives colour, roughness, metal, alpha, normal as sockets or numbers and can switch its copy to show one of them as light"""
        def __init__(s,mat):
            s.src=mat; s.mat=mat.copy(); s.mat.name='pm_'+mat.name[:40]; s.t=s.mat.node_tree; s.cache={}; s.glass=False; s.seen=set(); s.per=(1.,1.); s.vals={}
            s.own(s.t)
            for n in s.t.nodes:                              # worn edges: not wider than asked for
                if n.type=='BEVEL' and WEAR:
                    for l in list(n.inputs['Radius'].links): s.t.links.remove(l)
                    n.inputs['Radius'].default_value=WEAR['r']
            for n in s.t.nodes:                              # a broken scale (endless) in the depth direction spoils the whole picture
                if n.type=='MAPPING' and not n.inputs['Scale'].is_linked: n.inputs['Scale'].default_value=[1. if not math.isfinite(x) else x for x in n.inputs['Scale'].default_value]
            o=s.t.get_output_node('CYCLES') or s.t.get_output_node('ALL') or next((n for n in s.t.nodes if n.type=='OUTPUT_MATERIAL'),None); s.out=o
            if o is None: o=s.out=s.t.nodes.new('ShaderNodeOutputMaterial')
            s.disp=s.link(s.t,o.inputs['Displacement']) if 'Displacement' in o.inputs else None
            for c in 'CRMAN': s.vals[c]=s.inp(s.t,o.inputs['Surface'],c)
            if s.vals['C'] is None: s.vals['C']=tuple(mat.diffuse_color[:3])+(1,)
            for c,d in (('R',.6),('M',0.),('A',1.)):
                if s.vals[c] is None: s.vals[c]=d
            s.used=s.upstream(); s.mesh=s.needs_mesh(); s.em=s.t.nodes.new('ShaderNodeEmission'); s.df=s.t.nodes.new('ShaderNodeBsdfDiffuse'); s.rma=s.t.nodes.new('ShaderNodeCombineColor'); s.pic=s.t.nodes.new('ShaderNodeTexImage'); s.end=s.t.nodes.new('ShaderNodeOutputMaterial')
            for i,c in enumerate('RMA'): s.put(s.t,s.vals[c],s.rma.inputs[i])
            if s.vals['N'] is None and s.disp is not None: s.vals['N']=s.bump()
            if s.vals['N'] is not None: s.put(s.t,s.vals['N'],s.df.inputs['Normal'])
            for n in s.t.nodes:
                if n.type=='OUTPUT_MATERIAL': n.is_active_output=n==s.end; n.target='ALL'
        def own(s,t):
            """private copies of all node groups"""
            for n in t.nodes:
                if n.type=='GROUP' and n.node_tree and not n.node_tree.name.startswith('pm_g'): g=n.node_tree.copy(); g.name='pm_g_'+g.name[:30]; n.node_tree=g; s.own(g)
        def link(s,t,i):
            """the socket an input really gets its value from"""
            k=0
            while i.is_linked and k<50:
                k+=1; l=i.links[0]
                if l.is_muted: return None
                o=l.from_socket; n=o.node
                if n.type=='REROUTE': i=n.inputs[0]; continue
                if n.mute:
                    j=next((x for x in n.internal_links if x.to_socket==o),None)
                    if j is None: return None
                    i=j.from_socket; continue
                return o
            return None
        def val(s,t,i):
            o=s.link(t,i)
            if o is not None: s.seen.add((t.name,o.node.name)); return o
            v=getattr(i,'default_value',None); return tuple(v) if hasattr(v,'__len__') else v
        def inp(s,t,i,c):
            o=s.link(t,i); return None if o is None else s.shader(t,o,c)
        def rank(s,t,o,d=0):
            if o is None or d>12: return -1
            n=o.node
            if n.type in('MIX_SHADER','ADD_SHADER'): return max(s.rank(t,s.link(t,i),d+1) for i in n.inputs if i.type=='SHADER')
            if n.type=='GROUP' and n.node_tree:
                go=next((x for x in n.node_tree.nodes if x.type=='GROUP_OUTPUT' and x.is_active_output),None); i=next((i for i in go.inputs if i.identifier==o.identifier),None) if go else None; return s.rank(n.node_tree,s.link(n.node_tree,i),d+1) if i else -1
            return RANK.get(n.type,-1)
        def shader(s,t,o,c):
            n=o.node; k=n.type; I=n.inputs
            if k=='GROUP' and n.node_tree:
                g=n.node_tree; key=(g.name,o.identifier,c)
                if key not in s.cache:
                    go=next((x for x in g.nodes if x.type=='GROUP_OUTPUT' and x.is_active_output),None); i=next((i for i in go.inputs if i.identifier==o.identifier),None) if go else None; v=s.inp(g,i,c) if i else None
                    if v is None: s.cache[key]=None
                    else: q=g.interface.new_socket('pm%d%s'%(len(s.cache),c),in_out='OUTPUT',socket_type={'C':'NodeSocketColor','N':'NodeSocketVector'}.get(c,'NodeSocketFloat')); s.put(g,v,next(i for i in go.inputs if i.identifier==q.identifier)); s.cache[key]=q.identifier
                q=s.cache[key]; return None if q is None else next(x for x in n.outputs if x.identifier==q)
            if k=='MIX_SHADER':
                f=s.val(t,I[0]); oa,ob=s.link(t,I[1]),s.link(t,I[2]); a,b=(s.shader(t,x,c) if x is not None else None for x in(oa,ob)); ra,rb=s.rank(t,oa),s.rank(t,ob)
                if c=='A': return s.mix(t,f,1. if a is None else a,1. if b is None else b,c)
                if c in 'CM' and ra>=5 and rb==3: return a
                if c in 'CM' and rb>=5 and ra==3: return b
                if c=='N': return a if a is not None and (ra>=rb or b is None) else b
                if ra<=0 or a is None: return b if b is not None else a
                if rb<=0 or b is None: return a
                return s.mix(t,f,a,b,c)
            if k=='ADD_SHADER':
                oa,ob=s.link(t,I[0]),s.link(t,I[1]); ra,rb=s.rank(t,oa),s.rank(t,ob); x,y=(oa,ob) if ra>=rb else (ob,oa); v=s.shader(t,x,c) if x is not None else None; return v if v is not None or y is None else s.shader(t,y,c)
            if k in('GROUP_INPUT','HOLDOUT'): return None
            if k=='BSDF_TRANSPARENT': return 0. if c=='A' else None
            if k in('BSDF_GLASS','BSDF_REFRACTION'): s.glass=True
            if k=='BSDF_PRINCIPLED':
                w=s.val(t,I['Transmission Weight']) if 'Transmission Weight' in I else 0
                if isinstance(w,float) and w>.5: s.glass=True
                if c=='C':
                    if 'Emission Strength' in I:
                        e=s.val(t,I['Emission Strength']); ec=s.val(t,I['Emission Color']); bc=s.val(t,I['Base Color'])
                        if isinstance(e,float) and e>0 and not isinstance(ec,tuple) and isinstance(bc,tuple): return ec
                        if isinstance(e,float) and e>.5 and isinstance(ec,tuple) and max(ec[:3])>.2 and isinstance(bc,tuple) and max(bc[:3])<.1: return ec
                    return s.val(t,I['Base Color'])
                return s.val(t,I[{'R':'Roughness','M':'Metallic','A':'Alpha'}[c]]) if c!='N' else s.link(t,I['Normal'])
            col=next((I[x] for x in('Color','Base Color','Tint') if x in I),None)
            if c=='C': return s.val(t,col) if col is not None else None
            if c=='R': return s.val(t,I['Roughness']) if 'Roughness' in I and k not in('BSDF_DIFFUSE',) else .85
            if c=='M': return 1. if k in('BSDF_GLOSSY','BSDF_ANISOTROPIC','BSDF_METALLIC') else 0.
            if c=='A': return 1.
            return s.link(t,I['Normal']) if 'Normal' in I else None
        def mix(s,t,f,a,b,c):
            if isinstance(f,(int,float)):
                if f<=.001: return a
                if f>=.999: return b
            if not hasattr(a,'node') and not hasattr(b,'node') and a==b: return a
            n=t.nodes.new('ShaderNodeMix'); n.data_type='RGBA' if c=='C' else 'FLOAT'; n.clamp_factor=True; i=[x for x in n.inputs if x.enabled]; o=next(x for x in n.outputs if x.enabled); s.put(t,f,i[0]); s.put(t,a,i[-2]); s.put(t,b,i[-1]); return o
        def put(s,t,v,i):
            if hasattr(v,'node'): t.links.new(v,i); return
            if v is None: return
            if i.type=='VALUE': i.default_value=float(v[0] if hasattr(v,'__len__') else v)
            else: v=(v,)*4 if not hasattr(v,'__len__') else tuple(v)+(1,)*(4-len(v)); i.default_value=v[:len(i.default_value)]
        def bump(s):
            n=s.disp.node
            if n.type!='DISPLACEMENT': return None
            h=s.link(s.t,n.inputs['Height'])
            if h is None: return None
            b=s.t.nodes.new('ShaderNodeBump'); s.t.links.new(h,b.inputs['Height']); b.inputs['Distance'].default_value=min(.02,abs(float(n.inputs['Scale'].default_value)) or .01); b.inputs['Strength'].default_value=.6; return b.outputs[0]
        def upstream(s):
            """all nodes that matter for the look, with their trees"""
            R=[]; seen=set()
            def go(t,o,d):
                if o is None or not hasattr(o,'node') or (t.name,o.node.name) in seen or d>200: return
                n=o.node; seen.add((t.name,n.name)); R.append((t,n))
                if n.type=='GROUP' and n.node_tree:
                    for x in n.node_tree.nodes:
                        if x.type=='GROUP_OUTPUT':
                            for i in x.inputs: go(n.node_tree,s.link(n.node_tree,i),d+1)
                for i in n.inputs: go(t,s.link(t,i),d+1)
            for c in 'CRMAN': go(s.t,s.vals[c],0)
            if s.vals['N'] is None and s.disp is not None: go(s.t,s.disp,0)
            return R
        def needs_mesh(s):
            """True when the look depends on the shape (not only on the picture layout). Finds how often the picture repeats"""
            per=set(); bad=False; s.imgs=[n.image for t,n in s.used if n.type=='TEX_IMAGE' and n.image and n.image.size[0]>0]; s.lost=[n.image.name if n.image else '?' for t,n in s.used if n.type=='TEX_IMAGE' and (not n.image or n.image.size[0]==0)]
            def vec(t,i,d=0):
                o=s.link(t,i);
                if o is None or d>20: return (1.,1.)
                n=o.node
                if n.type in('TEX_COORD','UVMAP','GROUP_INPUT'): return (1.,1.) if n.type!='TEX_COORD' or o.name=='UV' else None
                if n.type=='MAPPING' and n.vector_type=='POINT':
                    q=vec(t,n.inputs['Vector'],d+1); c=n.inputs['Scale']; r=n.inputs['Rotation']
                    if q is None or c.is_linked or r.is_linked: return None
                    z=abs(r.default_value[2])%math.pi; sx,sy=abs(c.default_value[0]),abs(c.default_value[1])
                    if z>.01 and abs(z-math.pi/2)<.01: sx,sy=sy,sx
                    elif z>.01 and abs(z-math.pi)>.01: return None
                    return (q[0]*sx,q[1]*sy) if sx>1e-5 and sy>1e-5 else None
                return None
            for t,n in s.used:
                k=n.type
                if k=='TEX_COORD' and any(o.is_linked for o in n.outputs if o.name in('Generated','Object','Normal','Camera','Window','Reflection')): bad=True
                elif k in PROC and s.link(t,n.inputs['Vector'] if 'Vector' in n.inputs else n.inputs[0]) is None: bad=True
                elif k=='NEW_GEOMETRY' and any(o.is_linked for o in n.outputs if o.name in('Position','Normal','True Normal','Pointiness','Random Per Island','Tangent')): bad=True
                elif k in('AMBIENT_OCCLUSION','BEVEL','VERTEX_COLOR','ATTRIBUTE','WIREFRAME'): bad=True
                elif k=='OBJECT_INFO' and any(o.is_linked for o in n.outputs if o.name in('Location','Color')): bad=True
                elif k=='TEX_IMAGE':
                    if n.projection!='FLAT': bad=True
                    else: per.add(vec(t,n.inputs['Vector']))
            s.proc=any(n.type in PROC for t,n in s.used); s.per=None if None in per else (1.,1.) if not per else sorted(per)[0] if len(per)==1 or max(abs(a[0]/b[0]-1)+abs(a[1]/b[1]-1) for a in per for b in per)<.02 else None
            if s.per is None and per and None not in per: s.per0=max(per)
            return bad
        def print(s):
            """everything that makes the look, to find materials that are the same"""
            R=[]
            for t,n in s.used:
                d=[]
                for i in n.inputs:
                    v=getattr(i,'default_value',None)
                    if not i.is_linked and v is not None and not isinstance(v,str): d.append(tuple(round(float(x),3) for x in v) if hasattr(v,'__len__') else round(float(v),3))
                R.append((n.type,n.image.name if n.type=='TEX_IMAGE' and n.image else '',getattr(n,'blend_type',''),getattr(n,'operation',''),tuple((round(e.position,3),tuple(round(c,3) for c in e.color)) for e in n.color_ramp.elements) if n.type=='VALTORGB' else (),tuple(round(float(x),3) for x in n.outputs[0].default_value) if n.type=='RGB' else round(float(n.outputs[0].default_value),3) if n.type=='VALUE' else '',tuple(d)))
            return str((sorted(map(str,R)),[None if hasattr(v,'node') else v for v in s.vals.values()]))
        def const(s,c): v=s.vals[c]; return not hasattr(v,'node')
        def show(s,c,img=None):
            """switches the copy to one channel; img = picture the baker writes to"""
            if c=='S': s.t.links.new(s.rma.outputs[0],s.em.inputs[0])
            if c=='C':
                for l in list(s.em.inputs[0].links): s.t.links.remove(l)
                s.put(s.t,s.vals['C'],s.em.inputs[0])
            s.t.links.new((s.df if c=='N' else s.em).outputs[0],s.end.inputs[0]); s.pic.image=img; s.t.nodes.active=s.pic
            for n in s.t.nodes: n.select=n==s.pic
        def geo_attributes(s):
            """coordinates that depend on the original object come from stored numbers, because all parts are joined"""
            for t,n in s.used:
                def swap(out,name,typ='Vector'):
                    if not out.is_linked: return
                    a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=name; q=a.outputs[typ]
                    for l in list(out.links): t.links.new(q,l.to_socket)
                if n.type=='TEX_COORD': swap(n.outputs['Generated'],'pm_gen'); swap(n.outputs['Object'],'pm_obj')
                elif n.type=='NEW_GEOMETRY': swap(n.outputs['Position'],'pm_pos')
                elif n.type=='OBJECT_INFO': swap(n.outputs['Random'],'pm_rnd','Fac'); swap(n.outputs['Location'],'pm_loc')
                elif n.type=='PARTICLE_INFO': swap(n.outputs['Random'],'pm_rnd','Fac')
                elif n.type in PROC and 'Vector' in n.inputs and s.link(t,n.inputs['Vector']) is None: a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='pm_gen'; t.links.new(a.outputs['Vector'],n.inputs['Vector'])
        def layout(s):
            """name of the picture layout when all pictures use one that is named in the material"""
            N=set()
            for t,n in s.used:
                if n.type=='TEX_IMAGE':
                    o=s.link(t,n.inputs['Vector']); k=0
                    while o is not None and o.node.type=='MAPPING' and k<5: o=s.link(t,o.node.inputs['Vector']); k+=1
                    N.add(o.node.uv_map if o is not None and o.node.type=='UVMAP' else '')
            return N.pop() if len(N)==1 else ''
        def names(s):
            """layers and stored numbers the material asks for by name"""
            u=set(); x=set()
            for t,n in s.used:
                if n.type in('UVMAP','NORMAL_MAP','TANGENT') and getattr(n,'uv_map',''): u.add(n.uv_map)
                if n.type=='ATTRIBUTE' and n.attribute_name: x.add(n.attribute_name)
                if n.type=='VERTEX_COLOR': x.add(n.layer_name or '*')
            return u,x

    # -------------------------------------------------------------- baking
    def stage():
        """an own empty scene for baking"""
        s=bpy.data.scenes.new('pm_stage'); bpy.context.window.scene=s; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.render.threads_mode='FIXED'; s.render.threads=int(os.environ.get('PM_T','11')); s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False; s.cycles.max_bounces=0; w=bpy.data.worlds.new('pm_w'); s.world=w; s.view_settings.view_transform='Standard'; s.render.use_simplify=False; return s
    def image(n): i=bpy.data.images.new('pm_t',n,n,alpha=True,float_buffer=True); i.colorspace_settings.name='Non-Color'; return i
    def pixels(i): n=i.size[0]; a=np.empty(n*n*4,F32); i.pixels.foreach_get(a); return a.reshape(n,n,4)
    def do_bake(kind,o,samples,margin,hi=None,ext=.0,far=.0):
        s=bpy.context.scene; s.cycles.samples=samples
        for x in s.objects: x.select_set(x==o or x==hi)
        bpy.context.view_layer.objects.active=o; k=dict(type=kind,margin=margin,margin_type='EXTEND',use_clear=True)
        if kind=='NORMAL': k.update(normal_space='TANGENT',normal_g='POS_Y')
        if hi is not None: k.update(use_selected_to_active=True,cage_extrusion=ext,max_ray_distance=far)
        bpy.ops.object.bake(**k)
    def plain_picture(sh,v):
        """(image, channel) when a socket is nothing but a picture on the normal layout"""
        ch=None; n=v.node; t=next((t for t,m in sh.used if m==n),sh.t)
        if n.type in('SEPARATE_COLOR','SEPRGB') and getattr(n,'mode','RGB')=='RGB': ch='RGB'.index(v.name[0]) if v.name[0] in 'RGB' else None; v=sh.link(t,n.inputs[0]); n=v.node if v else None
        if n is None or n.type!='TEX_IMAGE' or not n.image or n.projection!='FLAT' or n.image.source not in('FILE','GENERATED','PACKED') or n.image.size[0]!=n.image.size[1] or n.image.size[0]&(n.image.size[0]-1) or n.image.size[0]<64: return None
        if v.name=='Alpha': ch=3
        o=sh.link(t,n.inputs['Vector'])
        if o is not None:
            m=o.node
            if m.type=='MAPPING' and m.vector_type in('POINT','TEXTURE'):
                if any(m.inputs[k].is_linked for k in('Location','Rotation','Scale') if k in m.inputs) or any(abs(x)>1e-4 for k in('Location','Rotation') if k in m.inputs for x in m.inputs[k].default_value) or any(abs(x-1)>1e-4 for x in m.inputs['Scale'].default_value): return None
                o=sh.link(t,m.inputs['Vector']); m=o.node if o else None
            if m is not None and not(m.type=='UVMAP' or m.type=='TEX_COORD' and o.name=='UV'): return None
        return n.image,ch
    PIX={}
    def picture_pixels(im,n):
        """numbers of a picture as they are stored, brought to size n"""
        k=(im.name,n)
        if k not in PIX:
            if len(PIX)>5: PIX.clear()
            w=im.size[0]; a=np.empty(w*w*4,F32); im.pixels.foreach_get(a); a=a.reshape(w,w,4); srgb=im.colorspace_settings.name=='sRGB' and not im.is_float
            if srgb: a[...,:3]=s2l(a[...,:3])
            PIX[k]=resize(a,n)
        return PIX[k]
    def direct(sh,n,c):
        """the channel straight from the picture files, without baking (exact and quick). None when the material does more than that"""
        if c=='N':
            v=sh.vals['N']; m=v.node
            if m.type!='NORMAL_MAP' or m.space!='TANGENT' or m.inputs['Strength'].is_linked or abs(m.inputs['Strength'].default_value-1)>.02: return None
            v=sh.link(sh.t,m.inputs['Color'])
            if v is None or not v.node in [q for t,q in sh.used if t==sh.t]: return None
            p=plain_picture(sh,v)
            if p is None or p[1] is not None or p[0].colorspace_settings.name=='sRGB': return None
            return picture_pixels(p[0],n)[...,:3].copy()
        if c=='C':
            p=plain_picture(sh,sh.vals['C']); return None if p is None or p[1] is not None else picture_pixels(p[0],n)[...,:3].copy()
        O=np.empty((n,n,3),F32)
        for i,k in enumerate('RMA'):
            if sh.const(k): O[...,i]=float(sh.vals[k]); continue
            p=plain_picture(sh,sh.vals[k])
            if p is None: return None
            a=picture_pixels(p[0],n); O[...,i]=a[...,p[1]] if p[1] is not None else a[...,:3]@np.array([.2126,.7152,.0722],F32)
        return O
    def flat_bake(sh,n,per=(1.,1.),need='CSN'):
        """the material laid out flat on its picture layout (0..1 = one repeat). gives C(linear) S(rough,metal,alpha) N"""
        R={}
        if per==(1.,1.):
            for c in need:
                if not(all(sh.const(k) for k in 'RMA') if c=='S' else sh.const(c)):
                    d=direct(sh,n,c)
                    if d is not None: R[c]=d
            need=[c for c in need if c not in R]
            if not need: return R
        me=bpy.data.meshes.new('pm_q'); me.from_pydata([(0,0,0),(per[0],0,0),(per[0],per[1],0),(0,per[1],0)],[],[(0,1,2,3)]); un,xn=sh.names()
        for k in ['pm_src']+[u for u in un if u!='pm_src']+['pm_uv']:
            u=me.uv_layers.new(name=k);
            for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): u.uv[i].vector=(c[0]*(1 if k=='pm_uv' else per[0]),c[1]*(1 if k=='pm_uv' else per[1]))
        me.uv_layers.active=me.uv_layers['pm_uv']; me.uv_layers['pm_src'].active_render=True; o=obj(me); me.materials.append(sh.mat); big=max([i.size[0] for i in sh.imgs]+[1]); sm=4 if big<=n else 16
        for c in need:
            if c=='C' and sh.const('C'): v=tuple(sh.vals['C'])+(1,1,1); R['C']=np.tile(np.array(v[:3],F32),(8,8,1)); continue
            if c=='S' and all(sh.const(k) for k in 'RMA'): R['S']=np.tile(np.array([float(sh.vals[k]) for k in 'RMA'],F32),(8,8,1)); continue
            if c=='N' and sh.const('N'): R['N']=np.tile(np.array([.5,.5,1.],F32),(8,8,1)); continue
            im=image(n); sh.show(c,im); do_bake('NORMAL' if c=='N' else 'EMIT',o,sm,0); R[c]=pixels(im)[...,:3].copy(); bpy.data.images.remove(im)
        rid(o); return R
    def smart_uv(a,n,angle=66.):
        """new layout without overlaps, all pieces in one picture"""
        o=obj(to_mesh(A(V=a.V,T=a.T,N=a.N,UV={},M=a.M,P=a.P,X={},C=None),normals=False)); me=o.data; me.uv_layers.new(name='pm_uv')
        for x in bpy.context.scene.objects: x.select_set(x==o)
        bpy.context.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angle),island_margin=0.,area_weight=.3,correct_aspect=False,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT')
        try: bpy.ops.uv.average_islands_scale()
        except Exception: pass
        bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=max(2.5/n,.0012),shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); u=np.empty(len(me.loops)*2,F32); me.attributes['pm_uv'].data.foreach_get('vector',u); rid(o); return u.reshape(-1,2)
    def uv_area(uv): t=uv.reshape(-1,3,2); a,b,c=t[:,0],t[:,1],t[:,2]; return np.abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]))/2
    def bake_ao(a,uv,n,others=(),dist=None):
        """shadow in corners, from the shape itself"""
        b=A(V=a.V,T=a.T,N=a.N,UV={'pm_uv':uv},M=np.zeros(a.n(),np.int32),P=a.P,X={},C=None); o=obj(to_mesh(b)); m=bpy.data.materials.new('pm_ao'); m.use_nodes=True; im=image(n); p=m.node_tree.nodes.new('ShaderNodeTexImage'); p.image=im; m.node_tree.nodes.active=p; o.data.materials.append(m); X=[obj(to_mesh(A(V=q.V,T=q.T,N=q.N,UV={},M=np.zeros(q.n(),np.int32),P=q.P,X={},C=None),normals=False)) for q in others if q is not None]
        s=bpy.context.scene; s.world.light_settings.distance=dist or max(.02,.35*float(np.ptp(a.V,axis=0).max())); do_bake('AO',o,28,max(4,n//128)); r=pixels(im)[...,0].copy(); bpy.data.images.remove(im); [rid(q) for q in X+[o]]; bpy.data.materials.remove(m);
        for _ in range(2): r[1:-1,1:-1]=(r[1:-1,1:-1]*2+r[:-2,1:-1]+r[2:,1:-1]+r[1:-1,:-2]+r[1:-1,2:])/6
        return r
    def mesh_bake(lo,SH,n,hi=None,need='CSN'):
        """bakes all materials SH (by number) of lo on its new layout 'pm_uv'. hi: full shape, its look is thrown on lo"""
        R={}; me=to_mesh(lo); o=obj(me,'lo'); me.uv_layers.active=me.uv_layers['pm_uv']; h=None; mg=max(6,n//128)
        if hi is not None:
            hm=to_mesh(hi); h=obj(hm,'hi'); hu=hm.uv_layers.get('pm_src')
            if hu: hu.active_render=True
            for sh in SH: hm.materials.append(sh.mat)
            d=bpy.data.materials.new('pm_t'); d.use_nodes=True; tex=d.node_tree.nodes.new('ShaderNodeTexImage'); d.node_tree.nodes.active=tex; me.materials.append(d); me.polygons.foreach_set('material_index',np.zeros(lo.n(),np.int32))
            from mathutils.bvhtree import BVHTree
            bv=BVHTree.FromPolygons(lo.V.tolist(),lo.T.tolist()); rg=np.random.default_rng(1); q=hi.V[rg.integers(0,len(hi.V),min(6000,len(hi.V)))]; ds=np.array([bv.find_nearest(Vector(v))[3] or 0 for v in q]); sz=float(np.ptp(lo.V,axis=0).max()); ext=float(np.clip(np.quantile(ds,.995)*1.6,sz*.0015,sz*.04)); far=ext*2.2; say('thrown from',hi.n(),'to',lo.n(),'gap %.4f'%ext)
        else:
            if 'pm_src' in me.uv_layers: me.uv_layers['pm_src'].active_render=True
            for sh in SH: me.materials.append(sh.mat)
        for c in need:
            if hi is None and c=='N' and all(sh.const('N') for sh in SH): R['N']=np.tile(np.array([.5,.5,1.],F32),(8,8,1)); continue
            if c=='S' and all(sh.const(k) for sh in SH for k in 'RMA') and len({tuple(sh.vals[k] for k in 'RMA') for sh in SH})==1: R['S']=np.tile(np.array([float(SH[0].vals[k]) for k in 'RMA'],F32),(8,8,1)); continue
            im=image(n)
            for sh in SH: sh.show(c,im)
            if hi is not None: tex.image=im
            do_bake('NORMAL' if c=='N' else 'EMIT',o,16 if c=='C' else 8,mg,h,ext if h else 0,far if h else 0); p=pixels(im); bpy.data.images.remove(im); R[c]=p[...,:3].copy()
            if h and c=='C': R['miss']=p[...,3]<.5
        rid(o)
        if h: rid(h); bpy.data.materials.remove(d)
        return R
    # -------------------------------------------------------------- colours
    LOOK={'mango':((.045,.085,.018),.55),'raintree':((.060,.105,.022),.5),'darkleaf':((.035,.075,.018),.5),'dryleaf':((.20,.125,.055),.75),'grass':((.085,.125,.03),.35),'palm':((.055,.105,.022),.35),'banana':((.075,.15,.03),.35),'mangofruit':((.24,.22,.03),.8)}
    def tint(c,name,w=None):
        """pulls the mean colour to the wanted one and evens out foreign hues. c linear"""
        t,mixv=LOOK[name] if name in LOOK else (tuple(float(x) for x in name.split(',')),.5); t=np.array(t,F32); L=c@np.array([.25,.65,.10],F32); w=np.ones(L.shape,F32) if w is None else w; m=(L*w).sum()/max(w.sum(),1e-6); tl=float(t@np.array([.25,.65,.10])); mean=(c*w[...,None]).sum((0,1))/max(w.sum(),1e-6); own=c*(t/np.maximum(mean,1e-4)); flat=(L/max(m,1e-5))[...,None]*t; return np.clip(own*(1-mixv)+flat*mixv,0,1)
    def tune(c,opt,w=None):
        if 'tint' in opt: c=tint(c,opt['tint'],w)
        if 'gain' in opt: c=np.clip(c*opt['gain'],0,1)
        if 'sat' in opt: g=(c@np.array([.25,.65,.10],F32))[...,None]; c=np.clip(g+(c-g)*opt['sat'],0,1)
        return c
    def paint(a,opt):
        """paint=x0,y0,x1,y1;..  takes the colours from around;  smudge=..  only makes writing unreadable"""
        h,w=a.shape[:2]
        for k in('paint','smudge'):
            for r in str(opt.get(k,'')).split(';'):
                if not r: continue
                x0,y0,x1,y1=(float(v) for v in r.split(',')); m=np.zeros((h,w),F32); ys,xs=slice(int(h*(1-y1)),int(h*(1-y0))),slice(int(w*x0),int(w*x1)); m[ys,xs]=1
                if k=='paint': b=fill(a,1-m); rg=np.random.default_rng(1); b=b*(1+rg.normal(0,.03,(h,w,1)).astype(F32))
                else:
                    b=a.copy(); q=max(2,w//30); c=a[ys,xs]; K=np.ones(q,F32)/q
                    for _ in range(2):
                        c=np.apply_along_axis(lambda v:np.convolve(np.pad(v,(q//2,q-1-q//2),'edge'),K,'valid'),0,c); c=np.apply_along_axis(lambda v:np.convolve(np.pad(v,(q//2,q-1-q//2),'edge'),K,'valid'),1,c)
                    b[ys,xs]=c*.85+a[ys,xs].mean((0,1))*.15
                a=np.where(m[...,None]>0,b,a).astype(F32)
        return a
    def save_maps(name,C,S,N,ao,cut,opt,size,flat_ok=True):
        """writes _D _N _M. C linear, S rough/metal/alpha, N OpenGL tangent normal"""
        def fit(a,n): return resize(a,n) if a.shape[0]!=n else a
        rect=C.shape[1]//C.shape[0]
        al=S[...,2]; info={}; C=paint(C,opt) if 'paint' in opt or 'smudge' in opt else C
        if cut:
            n=max(C.shape[0],al.shape[0]); C=fit(C,n); al=fit(al,n); w=np.clip(al*1.5-.25,0,1); C=tune(C,opt,w); C=fill(C,w); N=fit(N,n) if N.shape[0]>8 else N
            if N.shape[0]==n: N=fill(N,w)
            png(OUT+f'/tex/{name}_D.png',np.concatenate([l2s(C),al[...,None]],-1)); info['D']=C.shape[1]
        else: C=tune(C,opt); C=C if C.std((0,1)).max()>1e-4 else resize(C[:8,:8],8); C=fit(C,64) if C.shape[0]<64 else C; png(OUT+f'/tex/{name}_D.png',l2s(C)); info['D']=C.shape[1]
        if N.shape[0]>8 and max(N[...,0].std(),N[...,1].std())<.0035: N=np.tile(np.array([.5,.5,1.],F32),(8,8,1))
        v=N*2-1; k=opt.get('bump',1.); v[...,:2]*=k; v=nz(v); v[...,1]*=-1; N=v*.5+.5; N=fit(N,64) if N.shape[0]<64 else N; png(OUT+f'/tex/{name}_N.png',N); info['N']=N.shape[1]
        s=S[...,:2]; big=info['D']; m=max(s.shape[0] if s.std((0,1)).max()>.004 else 8,ao.shape[0] if ao is not None and ao.std()>.004 else 8); m=min(m,big//2 if big>=2048 else max(big,64)); m=max(m,64); s=fit(s if s.std((0,1)).max()>.004 else np.tile(s.mean((0,1)),(8,8,1)),m); a=np.ones(s.shape[:2],F32) if ao is None else fit(ao,m); rg=np.clip(s[...,0]*opt.get('rough',1.)+opt.get('rough0',0.),.04,1); png(OUT+f'/tex/{name}_M.png',np.stack([a,rg,np.clip(s[...,1]*opt.get('metal',1.),0,1)],-1)); info['M']=m*rect if s.shape[1]!=s.shape[0] else m
        info['mean']=[round(float(x),3) for x in l2s((C*al[...,None]).sum((0,1))/max(al.sum(),1e-6) if cut else C.mean((0,1)))]; info['dark']=round(float((C.max(-1)<.004).mean()),3); info['pink']=round(float(((C[...,0]>.6)&(C[...,1]<.05)&(C[...,2]>.6)).mean()),3); return info

    # -------------------------------------------------------------- glb
    def write_glb(path,name,prims):
        """prims: [(material name, A with UV['uv'] and C or None)]. Blender x,y,z -> glTF x,z,-y"""
        B=[]; views=[]; acc=[]; off=0
        def add(d,target,ctype,typ,mm=None):
            nonlocal off
            b=d.tobytes(); b+=b'\0'*(-len(b)%4); views.append(dict(buffer=0,byteOffset=off,byteLength=len(b),target=target)); B.append(b); off+=len(b); a=dict(bufferView=len(views)-1,componentType=ctype,count=d.shape[0] if d.ndim>1 else len(d),type=typ)
            if mm: a.update(mm)
            acc.append(a); return len(acc)-1
        P=[]; tris=0
        for mi,(mn,a) in enumerate(prims):
            v=a.V[a.T.ravel()]; n=nz(a.N); uv=a.UV['uv']; row=[v.astype(F32),np.round(n,3).astype(F32),np.round(uv,6).astype(F32)]; col=a.C is not None
            if col: row.append(np.round(np.clip(a.C,0,1)*255).astype(F32))
            r=np.concatenate(row,1)+0.; k=np.ascontiguousarray(r).view(np.dtype((np.void,r.dtype.itemsize*r.shape[1]))).ravel(); _,f,i=np.unique(k,return_index=True,return_inverse=True); r=r[f]; i=i.ravel().astype(np.uint32); p=r[:,:3][:,[0,2,1]]*np.array([1,1,-1],F32); q=nz(r[:,3:6])[:,[0,2,1]]*np.array([1,1,-1],F32); u=np.stack([r[:,6],1-r[:,7]],1).astype(F32)
            at=dict(POSITION=add(p.astype(F32),34962,5126,'VEC3',dict(min=[float(x) for x in p.min(0)],max=[float(x) for x in p.max(0)])),NORMAL=add(q.astype(F32),34962,5126,'VEC3'),TEXCOORD_0=add(u,34962,5126,'VEC2'))
            if col: at['COLOR_0']=add(r[:,8:12].astype(np.uint8),34962,5121,'VEC4',dict(normalized=True))
            P.append(dict(attributes=at,indices=add(i,34963,5125,'SCALAR'),material=mi,mode=4)); tris+=len(i)//3
        j=dict(asset=dict(version='2.0',generator='prepare_models.py'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=name)],meshes=[dict(name=name,primitives=P)],materials=[dict(name=mn,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.7)) for mn,a in prims],accessors=acc,bufferViews=views,buffers=[dict(byteLength=off)]); t=json.dumps(j,separators=(',',':')).encode(); t+=b' '*(-len(t)%4); b=b''.join(B)
        with open(path,'wb') as f: f.write(struct.pack('<4sII',b'glTF',2,28+len(t)+len(b))+struct.pack('<I4s',len(t),b'JSON')+t+struct.pack('<I4s',len(b),b'BIN\0')+b)
        return tris

    # -------------------------------------------------------------- opening a model, choosing its objects
    SHAPES=('MESH','CURVE','SURFACE','FONT','META','CURVES')
    def open_model(d,k):
        f=sorted(x for x in os.listdir(d) if x.endswith('.blend')); e=[x for x in os.listdir(d) if x.endswith('.obj')]
        if k.startswith('acg_') and e:                       # ambientCG: shape + loose pictures
            bpy.ops.wm.open_mainfile(filepath=TMP+'/empty.blend',load_ui=False,use_scripts=False); bpy.ops.wm.obj_import(filepath=d+'/'+e[0]); b=e[0][:-4]; m=bpy.data.materials.new('main'); m.use_nodes=True; t=m.node_tree; p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
            def tx(s,cs):
                q=f'{d}/{b}_{s}.jpg'
                if not os.path.exists(q): return None
                n=t.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(q); n.image.colorspace_settings.name=cs; return n
            c=tx('Color','sRGB'); r=tx('Roughness','Non-Color'); n=tx('NormalGL','Non-Color'); t.links.new(c.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.62
            if r: t.links.new(r.outputs[0],p.inputs['Roughness'])
            if n: q=t.nodes.new('ShaderNodeNormalMap'); t.links.new(n.outputs[0],q.inputs['Color']); t.links.new(q.outputs[0],p.inputs['Normal'])
            for o in bpy.context.scene.objects:
                if o.type=='MESH': o.data.materials.clear(); o.data.materials.append(m)
            return
        bpy.ops.wm.open_mainfile(filepath=d+'/'+f[0],load_ui=False,use_scripts=False)
        for i in bpy.data.images:
            if i.source=='FILE' and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath)):
                b=os.path.basename(i.filepath.replace('\\','/')); q=next((p for p in (d+'/textures/'+b,d+'/'+b) if os.path.exists(p)),None)
                if q: i.filepath=q; i.reload()
    def choose(spec):
        o=spec['opt']
        if 'creeper' in o:                                   # the single leaves are only stored in the file, not placed
            L=[x for x in bpy.data.objects if x.type=='MESH' and re.search(o['keep'],x.name)]
            for x in L:
                if x.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(x)
                x.matrix_world=Matrix.Identity(4)
            return L
        S=[x for x in bpy.context.scene.objects if x.type in SHAPES]; kr,dr=o.get('keep'),o.get('drop'); base=[x for x in S if x.visible_get() and not x.hide_render]
        lv={}
        for x in S:
            m=re.match(r'(.*)_LOD(\d)$',x.name)
            if m and x.type=='MESH' and '_geonodes_' not in x.name and (not kr or re.search(kr,x.name)): lv.setdefault(m[1],[]).append((int(m[2]),len(x.data.loops)-2*len(x.data.polygons),x))
        if lv and any(len(v)>1 for v in lv.values()):
            base=[]; bb=o.get('b',12000)*1.15/(float(str(o['patch']).split(':')[0])*.55 if 'patch' in o else 1)
            for v in lv.values(): v.sort(key=lambda q:q[0]); base.append(next((q[2] for q in v if q[1]<=bb and ('lod' not in o or q[0]>=o['lod'])),v[-1][2]))
            kr=None; o['_lod']=1
        elif o.get('hidden') or not base:
            base=S
            for x in S: x.hide_viewport=False; x.hide_render=False
        if kr:
            base=[x for x in (S if o.get('hidden') else base) if re.search(kr,x.name) or any(re.search(kr,c.name) for c in x.users_collection)] if not o.get('all') else [x for x in S if re.search(kr,x.name)]
        base=[x for x in base if not re.search(r'^wdg_|_LOD[1-9]$|_geometry_nodes$|_geonodes_',x.name) or '_lod' in o or (kr and re.search(kr,x.name))]
        if dr: base=[x for x in base if not re.search(dr,x.name)]
        for x in [x for x in S if 'add' in o and re.search(o['add'],x.name) and x not in base]: x.parent=None; x.matrix_world=base[0].matrix_world.copy(); base.append(x)
        base=[x for x in base if x.display_type not in('WIRE','BOUNDS') or x.type!='MESH' or o.get('wire')]; return base
    def show_all(L):
        """makes chosen objects visible even when their collection is switched off"""
        def walk(c):
            c.exclude=False; c.hide_viewport=False; c.collection.hide_viewport=False; c.collection.hide_render=False
            for x in c.children: walk(x)
        walk(bpy.context.view_layer.layer_collection)
        for x in L: x.hide_viewport=False; x.hide_render=False; x.hide_set(False)
        bpy.context.view_layer.update()
    def lower_subdivision(L,budget):
        """less subdivision before anything else: cleaner than collapsing later"""
        def count():
            dg=bpy.context.evaluated_depsgraph_get(); t=0
            for x in L:
                e=x.evaluated_get(dg)
                if x.type=='MESH' and e.data: t+=len(e.data.loops)-2*len(e.data.polygons)
            return t
        for x in L:
            for m in x.modifiers:
                if m.type=='SUBSURF': m.levels=min(m.levels,m.render_levels) if m.render_levels else m.levels
        for _ in range(4):
            bpy.context.view_layer.update(); n=count()
            if n<budget*4: break
            ch=False
            for x in L:
                for m in x.modifiers:
                    if m.type=='SUBSURF' and m.show_viewport and m.levels>1: m.levels-=1; ch=True
            if not ch: break
    def gather(L,uvs,extra):
        """all shapes as they appear, copies counted. gives sources [A] and places [(source, matrix, object name, material list, number)]"""
        dg=bpy.context.evaluated_depsgraph_get(); want={x.name for x in L}; src=[]; key={}; pl=[]
        for i in dg.object_instances:
            o=i.object; top=(i.parent.original.name if i.parent and i.parent.original else i.parent.name if i.parent else o.name) if i.is_instance else (o.original or o).name
            if top not in want or o.type not in SHAPES: continue
            if i.is_instance and not i.show_self: continue
            q=(o.data.as_pointer() if o.data else 0,o.type,o.original.name if o.original else o.name)
            if q not in key:
                try: me=o.to_mesh()
                except Exception: me=None
                if me is None or not len(me.polygons): key[q]=None; o.to_mesh_clear() if me else None; continue
                xn=list(extra)
                if '*' in xn: xn.remove('*'); c=me.color_attributes.active_color; xn+=[c.name] if c else []
                a=from_mesh(me,uvs,xn)
                if not np.isfinite(a.V).all(): a=a.take(np.isfinite(a.V[a.T]).all((1,2)))      # points that lie nowhere
                if not a.n(): key[q]=None; o.to_mesh_clear(); continue
                mats=[s.material.original if s.material and s.material.original else s.material for s in o.material_slots]; lo,hi=a.V.min(0),a.V.max(0); a.X['pm_obj']=a.V.copy(); a.X['pm_gen']=((a.V-lo)/np.maximum(hi-lo,1e-9)).astype(F32); o.to_mesh_clear(); key[q]=len(src); src.append((a,mats))
            if key[q] is None or not np.isfinite(np.array(i.matrix_world)).all(): continue
            pl.append((key[q],np.array(i.matrix_world),top,len(pl)))
        return src,pl

    # -------------------------------------------------------------- leaves
    LEAF=r'(?i)leaf|leav|foli|grass|petal|flower|frond|needle|\bivy|vine|fern|blade|palmate|bloom|clover|weed|canopy|dypsis'
    LEAFTEX={'ovate':('Plants and grass/Climbing_Vine_Leaf_09_b099','leaf'),'heart':('Plants and grass/Climbing_Vine_Leaf_05_0d8d','leaf'),'mango':('Plants and grass/Large_Flower_Pot_with_plant_690d','.gs_tropical_leaves'),'pinnate':('Trees/Bush_d4f4','Material.003')}
    FOOT={}
    def recard(a,nx=1,ny=2,masks=None,new=None,solid=False):
        """every leaf becomes a small bent card (2*nx*ny triangles) cut close to its visible part. masks {material: visible part of its picture}; new: visible part of a new picture
        that all leaves get (stalk below). Without a cutout picture the outline of the shape itself goes to the alpha picture. solid=True: also gives back which leaves are no flat things (stems, heads)"""
        lab=islands(len(a.V),a.T); L=lab[a.T[:,0]]; n=lab.max()+1; uv=a.UV['pm_src'].reshape(-1,3,2).astype(np.float64); f=np.floor(uv.min(1)+1e-4); w=np.zeros((n,2))+1e9; np.minimum.at(w,L,f); uv=uv-w[L][:,None]; cl=np.repeat(L,3); q=uv.reshape(-1,2); X=a.V[a.T.ravel()].astype(np.float64); c=np.bincount(cl,minlength=n).astype(float); mu=np.stack([np.bincount(cl,q[:,i],n)/c for i in(0,1)],1); d=q-mu[cl]
        if new is None: xx,yy,xy=(np.bincount(cl,v,n) for v in(d[:,0]**2,d[:,1]**2,d[:,0]*d[:,1])); th=.5*np.arctan2(2*xy,xx-yy); e1=np.stack([np.cos(th),np.sin(th)],1); e2=np.stack([-e1[:,1],e1[:,0]],1)
        else: e1=np.tile([0.,1.],(n,1)); e2=np.tile([1.,0.],(n,1))
        s_=(d*e1[cl]).sum(1); t_=(d*e2[cl]).sum(1)
        def ext(v): lo=np.full(n,1e9); hi=-lo; np.minimum.at(lo,cl,v); np.maximum.at(hi,cl,v); return (lo+hi)/2,np.maximum((hi-lo)/2,1e-6)
        s0,sh=ext(s_); t0,tw=ext(t_); s_=(s_-s0[cl])/sh[cl]; t_=(t_-t0[cl])/tw[cl]; base=lambda s,t:np.stack([np.ones_like(s),s,t,s*s,s*t,t*t,s**3,s*s*t],-1); B=base(s_,t_); k=B.shape[1]; AA=np.zeros((n,k,k)); BB=np.zeros((n,k,3))
        for i in range(k):
            for j in range(i,k): AA[:,i,j]=AA[:,j,i]=np.bincount(cl,B[:,i]*B[:,j],n)
            for j in range(3): BB[:,i,j]=np.bincount(cl,B[:,i]*X[:,j],n)
        AA[:,range(k),range(k)]+=np.array([1e-9,1e-4,1e-3,.01,.01,.06,.02,.04])*c[:,None]+1e-9; K=np.linalg.solve(AA,BB); err=np.sqrt(np.bincount(cl,((np.einsum('ij,ijk->ik',B,K[cl])-X)**2).sum(1),n)/c); f0=np.cross(X.reshape(-1,3,3)[:,1]-X.reshape(-1,3,3)[:,0],X.reshape(-1,3,3)[:,2]-X.reshape(-1,3,3)[:,0]); fs=np.zeros((n,3)); np.add.at(fs,L,f0); flat=np.linalg.norm(fs,axis=1)/np.maximum(np.bincount(L,np.linalg.norm(f0,axis=1),n),1e-12); bad=(err>.45*np.maximum(np.linalg.norm(K[:,2],axis=1),1e-7))|(flat<.3)&(np.bincount(L,minlength=n)>5)     # closed round things have normals to all sides
        if solid and bad.any(): keepi=~bad
        else: keepi=np.ones(n,bool)
        first=np.unique(L,return_index=True)[1]; mat=a.M[first]; key=np.round(np.concatenate([mu,e1*.5,np.stack([s0,sh,t0,tw],1)],1)*96).astype(np.int64); key=np.concatenate([key,mat[:,None]],1); key[~keepi]=-9; _,rep_,cls=np.unique(key,axis=0,return_index=True,return_inverse=True); cls=cls.ravel(); st=(np.stack([t_,s_],1)+1)/2; order=np.argsort(cl,kind='stable'); start=np.concatenate([[0],np.cumsum(c.astype(int))]); R=96; parts=[]; g=(np.arange(R)+.5)/R*2-1
        def shape(r):
            """the outline of the visible part in the frame of the leaf: stations along it with left and right edge"""
            if new is not None: h=new.shape[0]; y,x=np.meshgrid((np.arange(R)+.5)/R*h,(np.arange(R)+.5)/R*h,indexing='ij'); V_=new[y.astype(int),x.astype(int)]
            else:
                V_=raster(st[order[start[r]:start[r+1]]].astype(F32),R)>0; V_[1:]|=V_[:-1]; V_[:-1]|=V_[1:]; V_[:,1:]|=V_[:,:-1]; V_[:,:-1]|=V_[:,1:]; m=(masks or {}).get(int(mat[r]))
                if m is not None: ss,tt=np.meshgrid(g,g,indexing='ij'); u=mu[r]+(ss*sh[r]+s0[r])[...,None]*e1[r]+(tt*tw[r]+t0[r])[...,None]*e2[r]; h=m.shape[0]; ij=np.clip(((u%1.)*h).astype(int),0,h-1); V_=V_&m[ij[...,1],ij[...,0]]
            rows=np.flatnonzero(V_.any(1))
            if len(rows)<2: return None
            r0,r1=rows[0],rows[-1]+1; lo=np.interp(np.arange(R),rows,V_[rows].argmax(1)); hi=np.interp(np.arange(R),rows,R-V_[rows][:,::-1].argmax(1)); S=np.linspace(r0,r1,ny+1); h=(r1-r0)/ny/2; a_=np.zeros(ny+1); b_=np.zeros(ny+1)
            for i,y in enumerate(S): w=slice(max(r0,int(y-h*.55)),max(min(r1,int(math.ceil(y+h*.55))),max(r0,int(y-h*.55))+1)); a_[i]=lo[w].min(); b_[i]=hi[w].max()
            for i in range(ny):
                y=np.arange(int(S[i]),max(int(math.ceil(S[i+1])),int(S[i])+1)); y=y[y<R]; w=np.clip((y+.5-S[i])/max(S[i+1]-S[i],1e-6),0,1); v=max(0,float((a_[i]*(1-w)+a_[i+1]*w-lo[y]).max())); a_[i]-=v; a_[i+1]-=v; v=max(0,float((hi[y]-b_[i]*(1-w)-b_[i+1]*w).max())); b_[i]+=v; b_[i+1]+=v
            a_=np.maximum(a_-.7,0); b_=np.minimum(b_+.7,R); b_=np.maximum(b_,a_+1.5); f=np.linspace(0,1,nx+1); tq=(a_[:,None]*(1-f)+b_[:,None]*f)/R*2-1; sq=np.repeat(S[:,None],nx+1,1)/R*2-1; return sq.ravel(),tq.ravel()
        i=(np.arange(nx)+np.arange(ny)[:,None]*(nx+1)).ravel(); F=np.concatenate([np.stack([i,i+nx+1,i+nx+2],1),np.stack([i,i+nx+2,i+1],1)]); kk=(nx+1)*(ny+1); o=np.zeros((n,3)); x=X.reshape(-1,3,3); np.add.at(o,L,np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])); cs=np.argsort(cls,kind='stable'); cb=np.concatenate([[0],np.cumsum(np.bincount(cls))]); same=None
        for ci,r in enumerate(rep_):
            I=cs[cb[ci]:cb[ci+1]]
            if not keepi[I[0]]: continue
            if new is not None: same=same or shape(r); sq=same
            else: sq=shape(r)
            if sq is None: continue
            sq,tq=sq; G=base(sq,tq); P=np.einsum('gi,nij->ngj',G,K[I]); U=np.tile(np.stack([(tq+1)/2,(sq+1)/2],1),(len(I),1,1)) if new is not None else mu[I][:,None]+(sq[None]*sh[I][:,None]+s0[I][:,None])[...,None]*e1[I][:,None]+(tq[None]*tw[I][:,None]+t0[I][:,None])[...,None]*e2[I][:,None]; T=np.tile(F,(len(I),1,1)); a0=np.cross(P[:,F[:,1]]-P[:,F[:,0]],P[:,F[:,2]]-P[:,F[:,0]]).sum(1); fl=(a0*o[I]).sum(1)<0; T[fl]=T[fl][:,:,[0,2,1]]; parts.append((P,U,T,I))
        if new is None and masks is not None:
            for m in np.unique(a.M):
                if masks.get(int(m)) is None: FOOT.setdefault(int(m),[]).append(uv[a.M==m].reshape(-1,2).astype(F32))
        r=None
        if parts:
            I=np.concatenate([q[3] for q in parts]); V=np.concatenate([q[0] for q in parts]).reshape(-1,3); U=np.concatenate([q[1] for q in parts]).reshape(-1,2); T=(np.concatenate([q[2] for q in parts])+np.arange(len(I))[:,None,None]*kk).reshape(-1,3); r=A(V=V.astype(F32),T=T,N=np.zeros((len(T)*3,3),F32),UV={'pm_src':U[T.ravel()].astype(F32)},M=np.repeat(mat[I],len(F)),P=np.repeat(a.P[first][I],len(F)),X={'pm_rnd':np.repeat(a.X['pm_rnd'][a.T[first[I],0]],kk)} if 'pm_rnd' in a.X else {},C=None); r.N=np.repeat(r.fn(),3,0).astype(F32)
        return (r,a.take(bad[L]) if bad.any() else None) if solid else r
    def footprint(ids,n):
        """soft picture of the outlines of all modelled leaves of these materials"""
        U=[u for i in ids for u in FOOT.get(i,[])]
        if not U: return None
        u=np.concatenate(U); m=np.zeros((n*2,n*2),F32); c=raster(u,n*2)>0; m[c]=1; p=np.pad(m,1); m=np.maximum.reduce([p[1:-1,1:-1],p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]]); return half(m)
    def leaf_cards(a,per_leaf,budget,rng,grow_max=1.75,near=None,keepd=None,card=None,masks=None,new=None,strips=False):
        """leaves: fewer triangles per leaf first, then leave some out at random and enlarge the others a little. strips: always cut the cards close to the visible part"""
        lab=islands(len(a.V),a.T); n=lab.max()+1; t=a.n()/n; cut=any(v is not None for v in (masks or {}).values()); sol=None; has='pm_src' in a.UV and card!=(0,0)
        if has and (new is not None or strips and cut or a.n()>budget and (card or t>12 and budget/n<14 or cut and t>3 and budget/n<20)):
            if card: a,sol=recard(a,card[0],card[1],masks,new,True)
            else:
                a_,sol=recard(a,1,1,masks,new,True); nc=max(a_.n()//2 if a_ is not None else 1,1); ns=0 if sol is None else min(sol.n(),int(budget*.4)); room=(budget-ns)/(2*nc); nx=2 if room>10 and t>40 else 1; ny=int(np.clip(room/nx,1,max(1,min(8 if nx==2 else 6,math.ceil(t/3))))); a,sol=recard(a,nx,ny,masks,new,True); say('strips of %dx%d for %d leaves, %d round parts'%(nx,ny,nc,0 if sol is None else sol.n()))
            if sol is not None: sol=shade(decimate_parts(sol,int(budget*.4) if a is not None else budget),180,False); budget=max(budget-sol.n(),budget*.4)
            if a is None: return sol,1.,1.
            lab=islands(len(a.V),a.T); n=lab.max()+1
        elif t>per_leaf*1.15 and a.n()>budget: a=decimate(a,int(max(per_leaf*n,budget,1))); lab=islands(len(a.V),a.T); n=lab.max()+1
        if a.n()<=budget*1.1: return cat([a,sol]),1.,1.
        p=budget/a.n(); w=rng.random(n)
        if near is not None:                                 # rather keep leaves that sit on a twig that is still there
            cen=np.zeros((n,3)); np.add.at(cen,lab,a.V); cen/=np.bincount(lab,minlength=n)[:,None]; d=near(cen); w=w+np.clip(d/keepd,0,1.5)*.6
        cnt=np.bincount(lab[a.T[:,0]],minlength=n); o=np.argsort(w); keep=np.zeros(n,bool); keep[o[np.cumsum(cnt[o])<=budget]]=True; g=min(p**-.5,grow_max); a=a.take(keep[lab[a.T[:,0]]])
        if sol is not None: a=cat([grow(a,g,nearest(sol.V)),sol]); g=1.
        return a,p,g
    def grow(a,g,anchor=None):
        """every leaf grows by g from the end where it is fixed"""
        if g<=1.01: return a
        lab=islands(len(a.V),a.T); n=lab.max()+1; b=leaf_base(a,lab,n,anchor); a.V=(b[lab]+(a.V-b[lab])*g).astype(F32); return a
    def leaf_base(a,lab,n,anchor=None):
        """the point where each leaf hangs on: nearest to a branch, else its lowest point"""
        d=anchor(a.V) if anchor is not None else a.V[:,2]; o=np.lexsort((d,lab)); f=np.unique(lab[o],return_index=True)[1]; return a.V[o[f]]
    def nearest(P,cell=None):
        """distance to a cloud of points (fast, with Blender's tree)"""
        from mathutils.kdtree import KDTree
        P=P[np.random.default_rng(3).permutation(len(P))[:40000]]; k=KDTree(len(P)); [k.insert(p,i) for i,p in enumerate(P.tolist())]; k.balance(); return lambda Q:np.array([k.find(q)[2] for q in Q.tolist()],F32)
    def leaf_finish(a,anchor,kind,rng,lo,hi,cen,soft):
        """vertex colours for wind and soft normals"""
        lab=islands(len(a.V),a.T); n=lab.max()+1; b=leaf_base(a,lab,n,anchor); d=np.linalg.norm(a.V-b[lab],axis=1); m=np.zeros(n); np.maximum.at(m,lab,d); r=rng.random(n); c=np.stack([r[lab],d/np.maximum(m[lab],1e-6),np.clip((a.V[:,2]-lo)/max(hi-lo,1e-6),0,1),np.ones(len(d))],1).astype(F32); a.C=c[a.T.ravel()]
        f=a.fn(); L=lab[a.T[:,0]]; mid=a.V[a.T].mean(1); o=np.tile(np.array([0,0,1.] if kind=='up' else nz(np.array([0,-1.,.35])),F32),(len(f),1)) if kind in('up','wall') else nz(mid-cen+np.array([0,0,.15*(hi-lo)])); turn=np.bincount(L,weights=(f*o).sum(1)*a.area(),minlength=n)<0; t=turn[L]     # the outside of a leaf is its front
        if t.any():
            c=(np.arange(a.n())[:,None]*3+np.where(t[:,None],np.array([[0,2,1]]),np.array([[0,1,2]]))).ravel(); a.T=a.T.ravel()[c].reshape(-1,3); a.N=a.N[c]; a.C=a.C[c]; a.UV={k:v[c] for k,v in a.UV.items()}; f=a.fn()
        if soft>0: g=np.zeros((n,3)); np.add.at(g,L,f*a.area()[:,None]); g=nz(g)[L]; f=np.where((f*g).sum(1,keepdims=True)<0,g,f); a.N=np.repeat(nz(f*(1-soft)+o*soft),3,0).astype(F32) if kind in('up','wall') else nz(np.repeat(f*(1-soft),3,0)+nz(a.V[a.T.ravel()]-cen+np.array([0,0,.15*(hi-lo)]))*soft).astype(F32); b_=(a.N*np.repeat(f,3,0)).sum(1); a.N=nz(a.N+np.repeat(f,3,0)*np.clip(.25-b_,0,1.3)[:,None]).astype(F32)
        return a

    # -------------------------------------------------------------- one model
    card_of=lambda o:None if 'card' not in o else (0,0) if o['card']==0 else tuple(int(x) for x in str(o['card']).split('x'))
    def slug(s): return re.sub(r'_+','_',re.sub(r'[^a-z0-9]+','_',s.lower())).strip('_')
    def letters(i): return chr(97+i) if i<26 else chr(96+i//26)+chr(97+i%26)
    def clusters(L,gap):
        """groups boxes that touch"""
        n=len(L); g=list(range(n))
        def f(i):
            while g[i]!=i: i=g[i]
            return i
        for i in range(n):
            for j in range(i):
                if (L[i][0]-gap<=L[j][1]).all() and (L[j][0]-gap<=L[i][1]).all(): a,b=f(i),f(j); g[max(a,b)]=min(a,b)
        return [f(i) for i in range(n)]
    def pick_size(area_m2,cover,dens,cap,srcmax):
        n=math.sqrt(max(area_m2,1e-9)/max(cover,.05))*dens; s=2**math.ceil(math.log2(max(n*.87,64))); return int(max(256,min(s,cap,srcmax)))
    def process(spec):
        t0=time.time(); k=spec['folder']; o=spec['opt']; d=f"{LIB}/{spec['group']}/{k}"; open_model(d,k); L=choose(spec)
        if not L: raise RuntimeError('no visible shape')
        show_all(L); budget=int(o.get('b',12000)); lower_subdivision(L,budget); SHD={}; uvs=set(); extra=set()
        for x in L:                                          # materials of the chosen objects and of what they scatter
            for s in x.material_slots:
                if s.material and s.material.name not in SHD: SHD[s.material.name]=None
        for m in list(bpy.data.materials):
            if m.name in SHD or m.users>0 and any(x.modifiers or getattr(x,'particle_systems',None) or x.type!='MESH' for x in L):
                if m.node_tree:
                    for t in [m.node_tree]+[n.node_tree for n in m.node_tree.nodes if n.type=='GROUP' and n.node_tree]:
                        for n in t.nodes:
                            if n.type in('UVMAP','NORMAL_MAP','TANGENT') and getattr(n,'uv_map',''): uvs.add(n.uv_map)
                            if n.type=='ATTRIBUTE' and n.attribute_name: extra.add(n.attribute_name)
                            if n.type=='VERTEX_COLOR': extra.add(n.layer_name or '*')
        for i in bpy.data.images:                            # stickers with real brands are wiped out
            if 'blank' in o and re.search(o['blank'],i.name) and i.size[0]: i.pixels.foreach_set(np.zeros(i.size[0]*i.size[1]*4,F32)); say('wiped',i.name)
        for k in('srcpaint','srcsmudge'):                    # the same for writing, in the original picture:  picture name@x0,y0,x1,y1;..
            if k in o:
                nm_,rc=str(o[k]).split('@')
                for i in bpy.data.images:
                    if re.search(nm_,i.name) and i.size[0]: w,h=i.size; a=np.empty(w*h*4,F32); i.pixels.foreach_get(a); a=a.reshape(h,w,4); a[...,:3]=paint(a[...,:3],{k[3:]:rc}); i.pixels.foreach_set(a.ravel()); say('painted',i.name)
        src,pl=gather(L,sorted(uvs),sorted(extra))
        if 'chain' in o:                                     # a bicycle chain with a million triangles becomes a band round its two wheels
            for i in {q[0] for q in pl if re.search(o['chain'],q[2])}:
                a,ms=src[i]; ax=int(np.ptp(a.V,axis=0).argmin()); u,v=[k for k in range(3) if k!=ax]; q=a.V[:,[u,v]].astype(float); m=q.mean(0); th=np.linspace(0,2*np.pi,72,endpoint=False); D=np.stack([np.cos(th),np.sin(th)],1); h=(q@D.T).max(0); n=np.roll(np.arange(72),-1); den=np.cross(D,D[n]); P=np.stack([(h*D[n][:,1]-h[n]*D[:,1])/den,(h[n]*D[:,0]-h*D[n][:,0])/den],1); w=float(np.ptp(a.V[:,ax])); y=(a.V[:,ax].min()+a.V[:,ax].max())/2; c=P.mean(0); r=np.linalg.norm(P-c,axis=1,keepdims=True); I=c+(P-c)*(1-.009/np.maximum(r,.02)); V=np.zeros((288,3),F32)
                for j,(X_,s_) in enumerate(((P,-.4),(P,.4),(I,.4),(I,-.4))): V[j*72:j*72+72,u]=X_[:,0]; V[j*72:j*72+72,v]=X_[:,1]; V[j*72:j*72+72,ax]=y+s_*w
                k=np.arange(72); T=np.concatenate([np.concatenate([np.stack([j*72+k,j*72+n,(j+1)%4*72+n],1),np.stack([j*72+k,(j+1)%4*72+n,(j+1)%4*72+k],1)]) for j in range(4)]); b=A(V=V,T=T,N=np.zeros((len(T)*3,3),F32),UV={k_:np.zeros((len(T)*3,2),F32) for k_ in a.UV},M=np.full(len(T),int(np.bincount(a.M).argmax())),P=np.zeros(len(T),np.int32),X={k_:np.zeros((288,)+x.shape[1:],F32) for k_,x in a.X.items()},C=None); b.N=np.repeat(b.fn(),3,0).astype(F32); src[i]=(b,ms)
        if not pl: raise RuntimeError('nothing to export')
        if 'skip_mat' in o:
            for a,ms in src: a.keepm=np.array([not(m and re.search(o['skip_mat'],m.name)) for m in ms]+[True]*4)
        MAT=[]; mid={}
        for a,ms in src:                                     # one common list of materials
            r=[]
            for m in ms or [None]:
                n=m.name if m else None
                if n not in mid: mid[n]=len(MAT); MAT.append(m)
                r.append(mid[n])
            r=np.array(r+[r[-1]]*8); loc=np.clip(a.M,0,len(r)-1);
            if hasattr(a,'keepm'): km=a.keepm[np.clip(a.M,0,len(a.keepm)-1)]; a.M=r[loc]; b=a.take(km); a.__dict__.update(b.__dict__)
            else: a.M=r[loc]
        src=[a for a,m in src]; none=[i for i,m in enumerate(MAT) if m is None]
        for i in none: m=bpy.data.materials.new('plain'); m.use_nodes=True; next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.5,.5,.5,1); MAT[i]=m
        rot=Matrix.Rotation(math.radians(o.get('rz',0)),4,'Z')@Matrix.Rotation(math.radians(o.get('ry',0)),4,'Y')@Matrix.Rotation(math.radians(o.get('rx',0)),4,'X')@Matrix.Scale(o.get('s',1.),4)@Matrix.Scale(-1 if o.get('mirror') else 1,4,(1,0,0)); G=np.array(rot)
        pl=[(s,G@m,n,i) for s,m,n,i in pl if src[s].n()]
        # ---- pieces
        mode=str(o.get('split','')); P={}
        def box(q):
            v=src[q[0]].V; c=np.array([[x,y,z] for x in(v[:,0].min(),v[:,0].max()) for y in(v[:,1].min(),v[:,1].max()) for z in(v[:,2].min(),v[:,2].max())]); w=c@q[1][:3,:3].T+q[1][:3,3]; return w.min(0),w.max(0)
        if not mode and 'patch' not in o: P['']=pl
        elif mode=='objs' or 'patch' in o:
            for q in pl: P.setdefault(q[2],[]).append(q)
        elif mode.startswith('re:'):                         # pieces by a part of the object name
            for q in pl:
                m=re.search(mode[3:],q[2]);
                if m: P.setdefault(m[1] if m.groups() else m[0],[]).append(q)
        elif mode=='col':
            for q in pl: P.setdefault(bpy.data.objects[q[2]].users_collection[0].name,[]).append(q)
        else:
            if mode.startswith('xy:'):                       # things whose middles lie above each other belong together
                e=float(mode[3:])/2; c=[sum(box(q))/2 for q in pl]; bx=[(np.array([x[0]-e,x[1]-e,0]),np.array([x[0]+e,x[1]+e,0])) for x in c]; g=clusters(bx,0.)
            else: g=clusters([box(q) for q in pl],float(mode.split(':')[1]) if ':' in mode else .01)
            for q,j in zip(pl,g): P.setdefault(j,[]).append(q)
        if 'creeper' in o:                                   # a climbing plant for a wall:  leaves:width:height:variants
            num,wd,ht,var=(float(x) for x in str(o['creeper']).split(':')); rg=np.random.default_rng(zlib.crc32(spec['name'].encode())); LV=[q[0] for q in pl]; P={}; m=bpy.data.materials.new('creeper_stem'); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(.20,.135,.075,1); b.inputs['Roughness'].default_value=.85; MAT.append(m)
            for v in range(int(var)):
                V=[]; T=[]; U=[]; pts=[]; todo=[(np.array([x+rg.normal(0,.04),0.]),rg.normal(0,.25),0,1.) for x in np.linspace(-.34,.34,int(5+rg.integers(0,3)))*wd]
                top=lambda x:ht*(1-.75*abs(2*x/wd)**2.2)
                while todo and len(pts)<620:
                    q,th,k,r=todo.pop(0); L_=[]
                    while len(L_)<60:
                        L_.append(q.copy()); th=th*.93+rg.normal(0,.22)-.25*q[0]/wd*(abs(q[0])>.42*wd); q=q+.055*np.array([math.sin(th),math.cos(th)])
                        if q[1]>top(q[0]) or q[1]<0 or rg.random()<.012: break
                        if rg.random()<.17 and k<3: todo.append((q.copy(),th+rg.choice([-1,1])*rg.uniform(.5,1.1),k+1,r*.65))
                    if len(L_)<3: continue
                    for i,z in enumerate(L_): pts.append((z,r*(1-i/len(L_)*.7)))
                    for i,z in enumerate(L_):                # a thin round stem
                        e=.0062*r*(1-.8*i/len(L_))+.0008; d=(L_[min(i+1,len(L_)-1)]-L_[max(i-1,0)]); d=d/max(np.linalg.norm(d),1e-6); side=np.array([d[1],-d[0]])
                        for a_ in (0,2.09,4.19): V.append((z[0]+side[0]*e*math.cos(a_),-e*(1+math.sin(a_))-.001,z[1]+side[1]*e*math.cos(a_)))
                        if i: b0=len(V)-6; [T.extend([(b0+j,b0+(j+1)%3,b0+3+(j+1)%3),(b0+j,b0+3+(j+1)%3,b0+3+j)]) for j in range(3)]
                V=np.array(V,F32); T=np.array(T); st=A(V=V,T=T,N=np.zeros((len(T)*3,3),F32),UV={'pm_src':np.zeros((len(T)*3,2),F32)+.5},M=np.full(len(T),len(MAT)-1),P=np.zeros(len(T),np.int32),X={},C=None); st.N=np.repeat(st.fn(),3,0).astype(F32); st.X={k:np.zeros((len(V),)+x.shape[1:],F32) for k,x in src[LV[0]].X.items()}; src.append(st); it=[(len(src)-1,np.eye(4),'stem',0)]
                for i in rg.choice(len(pts),int(num),replace=len(pts)<num):
                    z,r=pts[i]; f=rg.normal(0,.85); tilt=rg.uniform(.15,.75); t=np.array([math.sin(f),-math.sin(tilt),-math.cos(f)]); t/=np.linalg.norm(t); y=np.array([rg.normal(0,.15),-1.,.35]); y=y-t*(y@t); y/=np.linalg.norm(y); sc=float(o.get('leafscale',6))*rg.uniform(.7,1.25)*(.62+.38*min(r*1.4,1)); m4=np.eye(4); m4[:3,0]=np.cross(y,t)*sc; m4[:3,1]=y*sc; m4[:3,2]=t*sc; m4[:3,3]=[z[0]+rg.normal(0,.045),-rg.uniform(.004,.035),z[1]+rg.normal(0,.045)]; it.append((LV[rg.integers(len(LV))],m4,'leaf',len(it)))
                P['creeper%d'%v]=it
            mode='creeper'
        if 'patch' in o:                                     # small pieces strewn together to a patch:  pieces:diameter:variants
            num,dia,var=str(o['patch']).split(':'); rg=np.random.default_rng(zlib.crc32(spec['name'].encode())); Q=[P[k] for k in sorted(P,key=str)]; w=np.array([float(np.ptp(np.array(box(q[0])),axis=0)[:2].max()) for q in Q]); w=w/w.sum(); P={}
            def foot(q):
                v=np.concatenate([src[z[0]].V@z[1][:3,:3].T+z[1][:3,3] for z in q]); lo,hi=v[:,2].min(),v[:,2].max(); k=v[v[:,2]<=lo+max(.12*(hi-lo),1e-4)]; return (float(k[:,0].mean()),float(k[:,1].mean()),float(lo))
            FT=[foot(q) for q in Q]
            for v in range(int(var)):
                pos=[]; it=[]
                for i in range(int(num)):
                    c=[(lambda r,t:np.array([r*math.cos(t),r*math.sin(t)]))(float(dia)/2*math.sqrt(rg.random()),rg.random()*6.283) for _ in range(12)]; x=max(c,key=lambda p:min([float(np.hypot(*(p-q))) for q in pos] or [9]) if pos else -float(np.hypot(*p))); pos.append(x); j_=rg.choice(len(Q),p=w); q=Q[j_]; fx,fy,lo=FT[j_]; z=rg.uniform(.85,1.2)*(1.12-.35*float(np.hypot(*x))/(float(dia)/2)); t=Matrix.Translation((x[0],x[1],0))@Matrix.Rotation(rg.random()*6.283,4,'Z')@Matrix.Scale(z,4)@Matrix.Translation((-fx,-fy,-lo)); it+=[(z_[0],np.array(t)@z_[1],z_[2],len(it)+k_) for k_,z_ in enumerate(q)]
                P['patch%d'%v]=it
            mode='patch'
        stage(); SHD=[None]*len(MAT); FOOT.clear(); PIX.clear(); GLASS.clear(); WEAR.clear(); WEAR.update({'r':float(o['bevel'])} if 'bevel' in o else {})
        def sh(i):
            if SHD[i] is None:
                q=SHD[i]=Shader(MAT[i]); q.src_name=MAT[i].name; GLASS[i]=q
                if o.get('glass')==0:                        # see-through things that shall be solid
                    q.glass=False; q.vals['A']=1.
                    for l in list(q.rma.inputs[2].links): q.t.links.remove(l)
                    q.rma.inputs[2].default_value=1.
                elif q.const('A') and q.vals['A']<.6 or re.search('(?i)glass',MAT[i].name) and not q.const('A') and flat_bake(q,64,(1.,1.),'S')['S'][...,2].mean()<.6: q.glass=True
            return SHD[i]
        keys=list(P);
        if mode: keys.sort(key=lambda q:(str(q) if isinstance(q,str) else (round(float(min(box(x)[0][0] for x in P[q])),2)))) if all(isinstance(q,str) for q in keys) else keys.sort(key=lambda q:round(float(min(box(x)[0][0] for x in P[q])),2))
        if 'max' in o and len(keys)>o['max']: keys=keys[:int(o['max'])]
        done=[]; shared={}; many=len(keys)>1
        for pi,kk in enumerate(keys):
            nm=spec['name']+('_'+letters(pi) if many else ''); op=dict(o); op.update({k:o[k+'_'+letters(pi)] for k in('paint','smudge') if k+'_'+letters(pi) in o}); e=piece(spec,op,nm,src,P[kk],MAT,sh,budget,shared if many and 'bake' not in (o.get('bark'),o.get('mode')) else None)
            if e: e['part']=str(kk) if mode else ''; done.append(e)
        flush(); say(k,len(done),'pieces',round(time.time()-t0,1),'s'); return done
    def is_leaf(m,s,o,group):
        if 'leaf' in o: return bool(re.search(str(o['leaf']),m.name))
        if group not in('Trees','Plants and grass'): return False
        if s is not None and cutout(s): return True
        return bool(re.search(LEAF,m.name) and not re.search(r'(?i)pot\b|_pot|pot_|soil|dirt|ground|stone|bark|trunk|wood|stem\b|branch|twig|mulch|vase|planter',m.name))
    def cutout(s):
        """does the picture of the material have see-through parts?"""
        if not hasattr(s,'cut'): s.cut=bool(s.imgs and not s.const('A') and .003<float((flat_bake(s,256,(1.,1.),'S')['S'][...,2]<.5).mean())<.999)
        return s.cut
    def same_look(full,used,sh,leafs=()):
        """materials that use exactly the same pictures count as one"""
        K={}; 
        for i in used:
            s_=sh(i)
            if not s_.imgs: continue
            k=(True,tuple(sorted({x.name for x in s_.imgs}))) if i in leafs else s_.print(); j=K.setdefault(k,i)
            if j!=i: full.M[full.M==i]=j
    def one_bark(full,rest,sh,o):
        """trunk, branches and twigs all get the bark picture of the trunk, at the same grain"""
        ar=full.area(); z=full.V[full.T][:,:,2].mean(1); h=float(full.V[:,2].max()); low=z<min(2.6,.35*h); sc={}
        for i in rest: m=full.M==i; sc[i]=(float(ar[m&low].sum())+.04*float(ar[m].sum()))*(1 if sh(i).imgs else 1e-4)
        b=max(sc,key=sc.get); uv=full.UV.get('pm_src')
        if uv is None: return rest
        d=lambda m:math.sqrt(max(float(uv_area(uv[np.repeat(m,3)]).sum()),1e-12)/max(float(ar[m].sum()),1e-12)); q=sh(b).per or (1.,1.); d0=d(full.M==b)
        for i in rest:
            if i!=b: m=full.M==i; uv[np.repeat(m,3)]*=F32(np.clip(d0/max(d(m),1e-6),.02,50)); full.M[m]=b
        return [b]
    def piece(spec,o,nm,src,pl,MAT,sh,budget,shared):
        group=spec['group']; rng=np.random.default_rng(zlib.crc32(nm.encode())); used=sorted({int(x) for q in {p[0] for p in pl} for x in np.unique(src[q].M)}); leaf={i for i in used if is_leaf(MAT[i],sh(i),o,group)}; tot=sum(src[p[0]].n() for p in pl)
        # ---- many copies of a twig: make the twig light first, then leave some copies out
        grow_i=1.; cnt={}; masks={}; new=None
        if leaf and 'leaftex' in o: new=flat_bake(other_leaf(o['leaftex']),512,(1.,1.),'S')['S'][...,2]>.35
        elif leaf:
            for i in leaf: masks[i]=resize(flat_bake(sh(i),1024,(1.,1.),'S')['S'][...,2],1024)>.35 if cutout(sh(i)) else None
        for p in pl: cnt[p[0]]=cnt.get(p[0],0)+1
        if tot>budget*2.5 and max(cnt.values())>=30:
            red={};
            for q,c in cnt.items():
                a=src[q]
                if c<30: red[q]=a; continue
                il=np.isin(a.M,list(leaf)); parts=[]
                if il.any(): b=a.take(il); lab=islands(len(b.V),b.T); nl=lab.max()+1; cd=card_of(o) or ((1,2) if b.n()>12*nl and 'pm_src' in b.UV else (0,0)); parts.append(recard(b,*cd,masks,new) if cd!=(0,0) or new is not None and (cd:=(1,2)) else decimate(b,max(nl*int(o.get('tpl',6)),2)) if b.n()>nl*int(o.get('tpl',6)) else b)
                if (~il).any(): b=a.take(~il); lab=islands(len(weld(b).V),weld(b).T); parts.append(decimate(b,max(int(o.get('twig',14)),(lab.max()+1)*4)))
                red[q]=cat(parts)
            many=[p for p in pl if cnt[p[0]]>=30]; few=[p for p in pl if cnt[p[0]]<30]; tm=sum(red[p[0]].n() for p in many); room=budget-min(sum(red[p[0]].n() for p in few),budget*.4)
            if tm>room: f=room/tm; j=rng.permutation(len(many))[:max(1,int(len(many)*f))]; grow_i=min(f**-.5,float(o.get('grow',1.6))); many=[many[x] for x in sorted(j)]; say(nm,'copies kept %.2f, grown %.2f'%(f,grow_i))
            S=np.eye(4); S[:3,:3]*=grow_i; pl=[(red[p[0]],p) for p in few]+[(red[p[0]],(p[0],p[1]@S,p[2],p[3])) for p in many]
        else: pl=[(src[p[0]],p) for p in pl]
        full=cat([moved(a,p[1],i,(p[3]*.6180339)%1) for i,(a,p) in enumerate(pl)])
        for q in ('pm_pos',): full.X[q]=full.V.copy()
        for i in np.unique(full.M):
            q=sh(int(i)).layout()
            if q and q in full.UV and 'pm_src' in full.UV: k_=np.repeat(full.M==i,3); full.UV['pm_src']=np.where(k_[:,None],full.UV[q],full.UV['pm_src'])
        # ---- size and place
        ext=np.ptp(full.V,axis=0)
        if 'h' in o: full.V*=F32(o['h']/ext[2])
        if 'len' in o: full.V*=F32(o['len']/max(ext[:2]))
        lo,hi=full.V.min(0),full.V.max(0); wall=bool(o.get('wall')); org=np.array([(lo[0]+hi[0])/2,hi[1] if wall else (lo[1]+hi[1])/2,lo[2]],F32)
        if o.get('foot'): z=full.V[:,2]; f=full.V[z<lo[2]+max(.03*(hi[2]-lo[2]),.02)]; org[:2]=(f[:,:2].min(0)+f[:,:2].max(0))/2      # trees: the foot of the trunk, not the crown
        if 'z0' in o:                                        # the ground is higher than the lowest point (roots, border of a scan)
            org[2]=lo[2]+o['z0']; h_=hi[2]-org[2]; z=full.V[:,2]
            if o.get('foot'):
                f=full.V[full.T[(z[full.T].min(1)>org[2]+.04*h_)&(z[full.T].max(1)<org[2]+.09*h_)]].mean(1)
                if len(f)>5: org[:2]=np.median(f[:,:2],axis=0)
            k_=z[full.T].max(1)>org[2]-.4; full=full.take(k_) if not k_.all() else full
        full.V=full.V-org
        if 'trim' in o:                                      # the same for pieces that hang together with the rest
            c_=full.V[full.T].mean(1); bad=np.zeros(len(c_),bool)
            for r_ in str(o['trim']).split(';'): v_=np.array([float(x) for x in r_.split(',')]); bad|=((c_>=v_[:3])&(c_<=v_[3:])).all(1)
            say(nm,'trimmed',int(bad.sum()),'triangles'); full=full.take(~bad)
        if 'cut' in o:                                       # lettering and emblems: parts that lie completely in the box  x0,y0,z0,x1,y1,z1;..
            w_=weld(full); lab=islands(len(w_.V),w_.T); n_=lab.max()+1; e0=np.full((n_,3),1e9); e1=-e0; np.minimum.at(e0,lab,w_.V); np.maximum.at(e1,lab,w_.V); bad=np.zeros(n_,bool)
            for r_ in str(o['cut']).split(';'): v_=np.array([float(x) for x in r_.split(',')]); bad|=(e0>=v_[:3]).all(1)&(e1<=v_[3:]).all(1)
            say(nm,'cut away',int(bad.sum()),'parts'); full=w_.take(~bad[lab[w_.T[:,0]]])
        lo,hi=full.V.min(0),full.V.max(0); size=hi-lo; big=float(size.max())
        if 'swap' in o:                                      # one material takes the place of another:  regex>regex
            for z_ in str(o['swap']).split(';'):
                a_,b_=z_.split('>'); to=[int(i) for i in np.unique(full.M) if re.search(b_,MAT[int(i)].name)]
                for i in np.unique(full.M):
                    if to and re.search(a_,MAT[int(i)].name) and int(i) not in to: full.M[full.M==i]=to[0]; say(nm,'swapped',MAT[int(i)].name,'for',MAT[to[0]].name)
        # ---- what goes in which slot
        same_look(full,[int(x) for x in np.unique(full.M)],sh,leaf); used=[int(x) for x in np.unique(full.M)]; glass=[i for i in used if i not in leaf and (sh(i).glass or ('glass' in o and re.search(str(o['glass']),MAT[i].name)))]; glass=[] if o.get('glass')==0 else glass; light=[i for i in used if 'light' in o and re.search(str(o['light']),MAT[i].name)]
        leafs=[i for i in used if i in leaf and i not in light]; rest=[i for i in used if i not in leaf and i not in glass and i not in light]; slots=[]
        treebark=group=='Trees' and bool(leafs) and o.get('bark','one')!='bake'
        if treebark and len(rest)>1 and o.get('bark','one')=='one' and shared is None: rest=one_bark(full,rest,sh,o)
        if rest: slots.append(['bark' if group=='Trees' and leafs else 'main',rest])
        if leafs: slots.append(['leaf',leafs])
        if light: slots.append(['light',light])
        if glass: slots.append(['glass',glass])
        if shared is not None and len(used)>2: shared=None        # more than two pictures: this piece gets its own
        if shared is not None and all(okay(sh(i),full,i) for i in used): slots=[['leaf' if i in leafs else 'main',[i]] for i in used]; glass=[]; light=[]
        elif len(slots)==1 and len(rest)==2 and all(okay(sh(i),full,i) for i in rest) and str(o.get('mode',''))!='bake': slots=[['main',rest[:1]],['second',rest[1:]]]
        elif len(slots)>2:                                   # never more than two: small ones join the first
            say(nm,'slots',[s[0] for s in slots]);
            if 'glass' in [s[0] for s in slots] and 'light' in [s[0] for s in slots]: s=next(s for s in slots if s[0]=='light'); s[1]+=next(s for s in slots if s[0]=='glass')[1]; slots=[s for s in slots if s[0]!='glass']
            while len(slots)>2: s=slots.pop(); slots[0][1]+=s[1]
        # ---- triangles for each slot
        slots=[[s[0]+('' if [x[0] for x in slots].count(s[0])==1 else '%d'%j),s[1]] for j,s in enumerate(slots)]; W={s[0]:int(np.isin(full.M,s[1]).sum()) for s in slots}; tt=sum(W.values()); o=dict(o,_fol=bool(leafs)); prims=[]; S_=[]; share=float(o.get('leafpart',.68)); order=slots; anchor=None; parts={}
        for s in order:
            a=full.take(np.isin(full.M,s[1])); parts[s[0]]=a
        for s in order:
            a=parts[s[0]]; n=a.n(); b=budget if tt<=budget*1.2 else budget*(share if s[0]=='leaf' else 1-share) if len(order)==2 and 'leaf' in W else max(200,budget*n/tt)
            if tt>budget*1.2 and 'leaf' in W and len(order)==2:   # what one side does not need goes to the other
                other=next(x for x in W if x!=s[0]); b=max(b,budget-W[other])
            S_.append((s,a,b))
        S_.sort(key=lambda x:x[0][0].startswith('leaf')); fol=bool(leafs); cen=(lo+hi)/2; ent=[]; hist={}
        for s,a,b in S_:
            hiA=None; n0=a.n()
            if s[0].startswith('leaf'):
                if anchor is None and 'bark' in parts and prims: anchor=nearest(prims[0][1].V)
                elif anchor is None and prims: anchor=nearest(prims[0][1].V)
                sol=None; p=g=1.
                if 'solid' in o: k_=np.isin(a.M,[i for i in s[1] if re.search(str(o['solid']),MAT[i].name)]); sol=a.take(k_) if k_.any() else None; a=a.take(~k_)
                if sol is not None: li=islands(len(sol.V),sol.T); sol=shade(decimate(sol,int((li.max()+1)*o.get('solidt',24))),180,False); b=max(b-sol.n(),b*.5)
                strips=spec['role'] in('grass','plant','flower') and group=='Plants and grass'; done_=new is not None and tot>budget*2.5 and max(cnt.values())>=30
                if n0>b*1.15 or strips or new is not None and not done_: a,p,g=leaf_cards(a,float(o.get('tpl',6)),b,rng,float(o.get('grow',1.7)),anchor if spec['role'].startswith(('tree','palm','bush')) else None,.02*big,card_of(o),masks,None if done_ else new,strips); a=grow(a,g,anchor); hist['kept']=round(p,3); hist['grown']=round(g,2)
                if 'leafscale' in o and 'creeper' not in o: a=grow(a,o['leafscale'],anchor)
                if sol is not None: a=cat([a,sol])
            elif n0>b*1.15:
                if group=='Trees' and leafs or o.get('twigs'): a=bark_light(a,int(b))
                else:
                    hiA=a if (str(o.get('mode',''))=='s2a' or (str(o.get('mode','')) not in('keep','bake') and b/n0<.34 and len(np.unique(a.P))<=6 and not spec['role'].startswith('vehicle'))) and a.n()<4000000 else None; a=decimate(a,int(b)) if hiA is not None else decimate_parts(a,int(b)); a=shade(a,float(o.get('angle',180 if o.get('soft') else 45)),not o.get('soft'))
            e=slot_textures(spec,o,nm,s[0],s[1],a,hiA,MAT,sh,big,shared,[q for x,q in parts.items() if x!=s[0]] if not leafs else [])
            a.UV={'uv':a.UV['uv']}
            if s[0].startswith('leaf') and fol: kind=str(o.get('normals','up' if group!='Trees' and big<1.6 else 'out')); a=leaf_finish(a,anchor,kind,rng,0,float(size[2]),cen,float(o.get('softn',.55)))
            elif fol: c=np.zeros((a.n()*3,4),F32); c[:,3]=1; c[:,2]=np.clip(a.V[a.T.ravel()][:,2]/max(float(size[2]),1e-6),0,1)*.5; a.C=c
            prims.append((e['material'],a)); ent.append(e)
        tr=write_glb(f'{OUT}/glb/{nm}.glb',nm,prims); w=np.concatenate([a.V[np.unique(a.T)] for m,a in prims]); sz=np.ptp(w,axis=0)
        return dict(name=nm,source=spec['folder'],group=group,role=spec['role'],where=spec['where'],size=[round(float(x),3) for x in sz],box=[[round(float(x),3) for x in w.min(0)],[round(float(x),3) for x in w.max(0)]],tris=int(tr),tris_before=int(tot),foliage=bool(leafs),slots=ent,**hist)
    def thickness(a):
        """how thick the branch is at every triangle, and the triangles its piece needs at least"""
        from mathutils.bvhtree import BVHTree
        lab=islands(len(a.V),a.T); n=lab.max()+1; L=lab[a.T[:,0]]; ar=a.area(); lo=np.full((n,3),1e9); hi=-lo; np.minimum.at(lo,lab,a.V); np.maximum.at(hi,lab,a.V); c=np.bincount(L,minlength=n); d=(np.bincount(L,ar,n)/np.maximum(np.linalg.norm(hi-lo,axis=1),1e-4)/3.14)[L].astype(F32); big=c[L]>3000
        if big.any():                                        # one grown-together tree: measure with rays through to the other side
            q=a.take(big); bv=BVHTree.FromPolygons(q.V.tolist(),q.T.tolist()); N=np.zeros((len(q.V),3)); f=q.fn()*q.area()[:,None]; [np.add.at(N,q.T[:,k],f) for k in range(3)]; N=nz(N); P=(q.V-N*1e-4).tolist(); Q=(-N).tolist(); r=bv.ray_cast; e=np.array([r(p,v)[3] or np.nan for p,v in zip(P,Q)],F32); E=np.concatenate([q.T[:,[0,1]],q.T[:,[1,2]],q.T[:,[2,0]]]); m=len(e)
            for _ in range(8):                               # smooth; points without an answer take the one of their neighbours
                k=np.isfinite(e); v=np.where(k,e,0); w=k.astype(F32); a0,a1=E[:,0],E[:,1]; sv=v+np.bincount(a0,v[a1],m)+np.bincount(a1,v[a0],m); sw=w+np.bincount(a0,w[a1],m)+np.bincount(a1,w[a0],m); e=np.where(sw>0,sv/np.maximum(sw,1),np.nan)
            d[big]=np.nan_to_num(e,nan=.01)[q.T].mean(1)
        return np.maximum(d,.002),8./c[L]
    def bark_light(a,b):
        """branches: the thinnest twigs go (they hide among the leaves), then the rest is collapsed. The trunk, which a person sees from near, keeps a third of the triangles"""
        a=weld(a); zc=min(3.2,.32*float(a.V[:,2].max()))
        if a.n()>b*2.2:                                      # a round branch of thickness d needs about area/d2 triangles to look right
            d,least=thickness(a); need=np.maximum(a.area()/d**2,least); low=a.V[a.T][:,:,2].mean(1)<zc; need[low]=0; d[low]=99; o=np.argsort(-d,kind='stable'); keep=np.zeros(a.n(),bool); keep[o[np.cumsum(need[o])<=b*.62]]=True; say('twigs thinner than %.1f cm left out'%(100*d[keep].min()) if not keep.all() else 'all twigs stay'); a=a.take(keep); lab=islands(len(a.V),a.T); fl=lab[a.T[:,0]]; c=np.bincount(fl); a=a.take(c[fl]>=6)
        low=lambda V:V[:,2]<zc; nl=int(low(a.V)[a.T].all(1).sum()); want=max(int(b*.34),600)
        if a.n()<=b: return shade(a,180,False)
        if nl>want*1.1: a=decimate(a,a.n()-nl+want,lambda V:V[:,2]>=zc)
        return shade(decimate(a,int(b),low),180,False)
    def okay(s,a,i):
        """can the material keep its own picture layout?"""
        if s.mesh or not s.imgs and s.proc: return False
        if not s.imgs: return True
        uv=a.UV.get('pm_src')
        if uv is None: return False
        q=uv[np.repeat(a.M==i,3)]
        if not len(q) or uv_area(q).sum()<1e-9: return False
        inside=q.min()>-.02 and q.max()<1.02
        return inside or (s.per is not None and not s.proc)
    DENS=lambda big:(2400 if big<.35 else 2000 if big<.8 else 1500 if big<3 else 900 if big<8 else 500)
    def slot_textures(spec,o,nm,slot,ids,a,hiA,MAT,sh,big,shared,others):
        """makes the three pictures of one slot and leaves the final layout in a.UV['uv']"""
        if slot.startswith('leaf') and 'leaftex' in o: ids=[ids[0]]+[i for i in ids[1:] if 'solid' in o and re.search(str(o['solid']),MAT[i].name)]
        SHS=[sh(i) for i in ids]; mode=str(o.get('mode','')); cap=int(o.get('t',1024 if big<.75 else 2048)); fol=slot.startswith('leaf'); ok=[bool(s.imgs and 'pm_src' in a.UV) or not s.imgs if fol else okay(s,a,i) or slot=='bark' and bool(s.imgs) and 'pm_src' in a.UV for s,i in zip(SHS,ids)]; ok=[k and (fol or shared is not None or bool(s.imgs)) for k,s in zip(ok,SHS)];
        if fol and 'leaftex' in o: SHS[0]=other_leaf(o['leaftex'])
        lost=[x for s in SHS for x in s.lost]
        ar=float(a.area().sum()); D=(max(DENS(big),1300) if slot=='bark' else DENS(big))*float(o.get('dens',1))
        if slot=='glass' or slot=='light' and all(not s.imgs for s in SHS):
            return glass_slot(nm,slot,SHS,a,lost)
        joinb=slot=='bark' and o.get('bark')=='join' or mode=='join'; keep=hiA is None and all(ok) and (len(ids)==1 or fol or joinb) and mode not in('bake','s2a')
        if keep and len(ids)==1:
            s=SHS[0]; uv=a.UV.get('pm_src',np.zeros((a.n()*3,2),F32)); inside=uv.min()>-.02 and uv.max()<1.02; per=(1.,1.)
            if s.per and s.imgs and not inside and max(abs(s.per[0]-1),abs(s.per[1]-1))>.02: per=(1/s.per[0],1/s.per[1])
            elif s.per and s.imgs and inside and min(s.per)>1.5: per=(1/s.per[0],1/s.per[1])
            key=f"{o.get('tex',spec['name']) if shared is not None else nm}_{slot if shared is None or len(MAT)==1 else shname(MAT,ids[0],spec)}"
            if shared is not None and key in shared: a.UV['uv']=uv/np.array(per,F32); return dict(shared[key])
            ua=float(uv_area(uv).sum())/(per[0]*per[1]); srcmax=max([max(i.size) for i in s.imgs]+[64]); srcmax=2**round(math.log2(srcmax)); n=pick_size(ar,ua,D,cap,srcmax) if shared is None and not fol else leaf_size(a,uv/np.array(per,F32),big,cap,srcmax) if fol else min(cap,srcmax); n=max(n,min(512,srcmax)) if slot=='bark' else n; R=flat_bake(s,n,per); uv=uv/np.array(per,F32); a.UV['uv']=uv; ao=None; how='own layout'; one=per==(1.,1.) and inside
            if not fol and shared is None and one and not o.get('noao'):
                c=raster(uv); over=(c>1).sum()/max((c>0).sum(),1)
                if over<.04 and (c>0).mean()>.01: ao=bake_ao(a,uv,min(512 if big<1.6 else 1024,n),others)
                else: how+=' (overlaps %.2f)'%over
            R['S']=resize(R['S'],n).copy() if fol else R['S']
            if fol and R['S'][...,2].max()<.05: R['S'][...,2]=1
            if fol and 'leaftex' not in o:
                ft=footprint(ids,n) if (R['S'][...,2]<.5).mean()<.003 else None
                if ft is not None: R['S'][...,2]*=ft
            cut=float((R['S'][...,2]<.5).mean())>.002 and used_alpha(uv,R['S'][...,2])
            if cut and not fol and shared is None and clear_part(uv,R['S'][...,2])>.88: return glass_slot(nm,slot,SHS,a,lost)
            if not cut and one and R['C'].shape[0]==n and shared is None: clean(R,uv,n)
            i=save_maps(key,R['C'],R['S'],R['N'],ao,cut,look(o,slot),n); e=entry(key,slot,'cutout' if cut else 'opaque',i,how,lost,fol)
            if shared is not None: shared[key]=e
            return e
        if keep:                                             # several pictures side by side in one
            key=f"{o.get('tex',spec['name']) if shared is not None else nm}_{slot}"; uv=a.UV['pm_src'].copy(); fm=np.repeat(a.M,3); nid=len(ids); gx,gy=next(g for g in((2,1),(2,2),(4,2),(4,4),(8,4),(8,8)) if g[0]*g[1]>=nid); srcmax=2**round(math.log2(max([max(x.size) for s in SHS for x in s.imgs]+[256]))); cell=min(cap//gx if fol else cap//2 if gx<=4 else cap//4,srcmax); cell=min(cell,leaf_size(a,uv,big,cell,cell)) if fol else cell; oo=look(o,slot); w,h=cell*gx,cell*gy; C=np.zeros((h,w,3),F32)+.05; S=np.zeros((h,w,3),F32); S[...,0]=.7; N=np.tile(np.array([.5,.5,1.],F32),(h,w,1))
            for x,(s,i) in enumerate(zip(SHS,ids)):
                m=fm==i; q=uv[m].reshape(-1,3,2)
                if not len(q): continue
                q=q-np.floor(q.min(1,keepdims=True)+1e-3); f=max(1.,float(np.quantile(q.max((1,2)),.995))) if not fol else 1.; q=np.clip(q/f,0,1).reshape(-1,2); R=flat_bake(s,cell,(f,f)); cx,cy=x%gx*cell,x//gx*cell; S_=resize(R['S'],cell).copy(); C_=resize(R['C'],cell)
                if fol:
                    q_=dict(oo)
                    if 'solid' in o and re.search(str(o['solid']),MAT[i].name): q_={k[5:]:v for k,v in o.items() if k in('solidtint','solidgain')}
                    C_=tune(C_,q_,S_[...,2] if (S_[...,2]>.5).mean()>.003 else None)
                    if S_[...,2].max()<.05: S_[...,2]=1
                    ft=footprint([i],cell) if (S_[...,2]<.5).mean()<.003 else None
                    if ft is not None and not('leaftex' in o and x==0): S_[...,2]*=ft
                    elif S_[...,2].min()>.5 and R['C'].shape[0]==cell: r_=dict(R); clean(r_,q,cell); C_=r_['C']
                for T,c in ((C,C_),(S,S_),(N,resize(R['N'],cell))): T[cy:cy+cell,cx:cx+cell]=c
                e=1.5/cell; uv[m]=((np.array([x%gx,x//gx],F32)+np.clip(q,e,1-e))/np.array([gx,gy],F32)).astype(F32)
            a.UV['uv']=uv; cut=float((S[...,2]<.5).mean())>.002 and fol; i=save_maps(key,C,S,N,None,cut,{} if fol else oo,w); return entry(key,slot,'cutout' if cut else 'opaque',i,'%d pictures joined'%nid,lost,fol)
        # ---- new layout, everything baked on it
        for s in SHS: s.geo_attributes()
        cover=.62; n=pick_size(ar,cover,D,cap,4096); a.UV['pm_uv']=smart_uv(a,n,float(o.get('uvangle',66))); mp=np.zeros(max(ids)+1,np.int32); mp[ids]=np.arange(len(ids)); a.M=mp[a.M]
        if hiA is not None: hiA.M=mp[hiA.M]
        R=mesh_bake(a,SHS,n,hiA); key=f'{nm}_{slot}'; uv=a.UV['pm_uv']; ao=None if fol or o.get('noao') else bake_ao(a,uv,min(512 if big<1.6 else 1024,n),others)
        if hiA is not None:                                  # holes where nothing was hit
            c=resize_mask(raster(uv,min(n,1024))>0,n); miss=R.pop('miss')&c
            if miss.any(): w=np.where(miss|~c,0.,1.).astype(F32); hist=float(miss.sum()/max(c.sum(),1)); say(nm,'missed %.3f'%hist); R['C']=fill(R['C'],w) if hist<.5 else R['C']; R['S']=fill(R['S'],w) if R['S'].shape[0]==n else R['S']; R['N']=fill(R['N'],w)
        cut=float((R['S'][...,2]<.5).mean())>.002 and used_alpha(uv,R['S'][...,2]); a.UV['uv']=uv; i=save_maps(key,R['C'],R['S'],R['N'],ao,cut,look(o,slot),n); return entry(key,slot,'cutout' if cut else 'opaque',i,'baked'+(' from full shape' if hiA is not None else ''),lost,fol)
    def look(o,slot):
        """tint/gain/sat belong to the leaves; tint2/gain2/sat2 to the other slot. Things without leaves use the plain names"""
        o=dict(o); lf=slot.startswith('leaf')
        if o.get('_fol') and not lf:
            for k in('tint','gain','sat'): o.pop(k,None)
            for k in('tint','gain','sat'):
                if k+'2' in o: o[k]=o[k+'2']
        return o
    def clean(R,uv,n):
        """the unused parts of a picture take the colour next to them, so nothing dark bleeds in from far away"""
        c=raster(uv-np.repeat(np.floor(uv.reshape(-1,3,2).min(1)+1e-4),3,0),n)>0
        if not .02<c.mean()<.985: return
        w=c.astype(F32)
        for k in('C','S','N'):
            if R[k].shape[0]==n: R[k]=np.where(c[...,None],R[k],fill(R[k],w))
    def other_leaf(name):
        """a leaf picture from another model of the library"""
        d,m=LEAFTEX[name]; f=next(x for x in os.listdir(f'{LIB}/{d}') if x.endswith('.blend'))
        with bpy.data.libraries.load(f'{LIB}/{d}/{f}',link=False) as (src,dst): dst.materials=[next((x for x in src.materials if x==m),None) or next(x for x in src.materials if re.search(m,x))]
        return Shader(dst.materials[0])
    def leaf_size(a,uv,big,cap,srcmax):
        """picture size from the size of a single leaf"""
        lab=islands(len(a.V),a.T); n=lab.max()+1; L=lab[a.T[:,0]]; w=np.bincount(L,a.area(),n); u=np.bincount(L,uv_area(uv),n); k=(u>1e-9)&(w>1e-12); m=float(np.median(np.sqrt(w[k]/u[k]))) if k.any() else 1.; return int(max(min(512,srcmax),min(2**math.ceil(math.log2(max(m*(2600 if big<9 else 2000)*.72,64))),cap,srcmax)))
    def glass_slot(nm,slot,SHS,a,lost):
        """glass and lamp covers only get tiny plain pictures"""
        lamp=slot=='light'; ids=[int(x) for x in np.unique(a.M)]; col={}
        for i in ids:
            q=GLASS.get(i); c=np.array(tuple(q.vals['C'])[:3],F32) if q is not None and q.const('C') else np.array([.6,.65,.65],F32)
            if c.max()<.15 and q is not None and re.search('(?i)light|lamp|bub|bulb|head',q.src_name): c=np.array([.8,.8,.8],F32)
            col[i]=tuple(np.round(np.clip(c,.02,.95),2).tolist())
        K=sorted(set(col.values())); n=len(K); C=np.zeros((64,64,3),F32); e_=[round(64*k/n) for k in range(n+1)]
        for k,v in enumerate(K): C[:,e_[k]:e_[k+1]]=v
        S=np.tile(np.array([.3 if lamp else .06,0,1.],F32),(64,64,1)); key=f'{nm}_{slot}'; i=save_maps(key,C,S,np.tile(np.array([.5,.5,1.],F32),(64,64,1)),None,False,{},64); u=np.array([(K.index(col[int(m)])+.5)/n for m in a.M],F32); a.UV['uv']=np.stack([np.repeat(u,3),np.full(a.n()*3,.5,F32)],1); return entry(key,slot,'light' if lamp else 'glass',i,'plain',lost,False)
    def clear_part(uv,al):
        n=min(al.shape[0],512); c=raster(uv-np.floor(uv.reshape(-1,3,2).min(1)).repeat(3,0),n)>0; al=resize(al,n); return float((al[c]<.45).mean()) if c.any() else 0.
    def resize_mask(m,n):
        m=m.astype(F32); return resize(m,n)>.5
    def used_alpha(uv,al):
        """is the see-through part of the picture really used by the shape?"""
        n=al.shape[0]
        if n<16: return float(al.mean())<.5
        c=raster(uv-np.floor(uv.reshape(-1,3,2).min(1)).repeat(3,0),min(n,512))>0; al=resize(al,min(n,512)); return bool(c.any() and (al[c]<.5).mean()>.004)
    def shname(MAT,i,spec):
        s=slug(MAT[i].name); b=slug(spec['folder']); s=s.replace(b,'').strip('_') or 'main'; s=re.sub(r'^modular_','',s); return s[:28]
    def entry(key,slot,kind,i,how,lost,fol):
        e=dict(material=key,slot=slot,kind=kind,cutout=kind=='cutout',D=key+'_D.png',N=key+'_N.png',M=key+'_M.png',px=[i['D'],i['N'],i['M']],colour=i['mean'],how=how)
        if i['dark']>.5: e['dark']=i['dark']
        if i['pink']>.01: e['pink']=i['pink']
        if lost: e['lost']=lost[:4]
        return e

    def work(names):
        gpu(); L={s['name']:s for s in read_list()}
        if not os.path.exists(TMP+'/empty.blend'): bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True); bpy.ops.wm.save_as_mainfile(filepath=TMP+'/empty.blend',copy=True); gpu()
        for k in names:
            open(TMP+'/log/current_%s.txt'%WHO,'w').write(k); t=time.time(); r=dict(folder=L[k]['folder'],name=k)
            try: r['entries']=process(L[k])
            except Exception: r['error']=traceback.format_exc()[-1500:]; JOBS.clear()
            r['time']=round(time.time()-t,1); json.dump(r,open(f'{TMP}/done/{k}.json','w')); print('MADE' if 'entries' in r else 'FAILED',k,len(r.get('entries',[])),r['time'],'s' if 'entries' in r else r['error'][-300:],flush=True)

    # -------------------------------------------------------------- pictures of the finished things
    def check(names):
        """loads the finished glb and its textures again and takes a picture. names: entries in done/*.json"""
        E={}
        for f in os.listdir(TMP+'/done'):
            for e in json.load(open(f'{TMP}/done/{f}')).get('entries',[]): E[e['name']]=e
        bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.render.threads_mode='FIXED'; s.render.threads=int(os.environ.get('PM_T','11')); s.cycles.samples=int(os.environ.get('PM_S','28')); s.cycles.use_adaptive_sampling=False; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=24; s.render.use_persistent_data=False; s.render.resolution_x=s.render.resolution_y=int(os.environ.get('PM_PX','256')); s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=90; s.view_settings.view_transform='AgX'; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.62,.70,.80,1); b.inputs[1].default_value=.8
        l=bpy.data.lights.new('sun','SUN'); l.energy=3.6; l.color=(1,.95,.88); l.angle=.02; o=bpy.data.objects.new('sun',l); o.rotation_euler=(math.radians(48),0,math.radians(-28)); s.collection.objects.link(o); cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera=cam; cd=cam.data; cd.lens=60
        gm=bpy.data.meshes.new('g'); gm.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]); g=bpy.data.objects.new('g',gm); s.collection.objects.link(g); mg=bpy.data.materials.new('g'); mg.use_nodes=True; next(n for n in mg.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.32,.31,.29,1); gm.materials.append(mg)
        for k in names:
            e=E.get(k); jpg=f'{TMP}/pics/{k}.jpg'
            if not e or not os.path.exists(f'{OUT}/glb/{k}.glb'): continue
            keepo=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{OUT}/glb/{k}.glb'); N=[x for x in bpy.data.objects if x not in keepo]; ms=[x for x in N if x.type=='MESH']; S={q['material']:q for q in e['slots']}
            for m in {x for y in ms for x in y.data.materials if x}:
                q=S.get(m.name.split('.')[0]) or S.get(m.name);
                if not q: print('NO SLOT',k,m.name); continue
                m.use_nodes=True; t=m.node_tree; t.nodes.clear(); out=t.nodes.new('ShaderNodeOutputMaterial'); p=t.nodes.new('ShaderNodeBsdfPrincipled'); t.links.new(p.outputs[0],out.inputs[0])
                def tx(n,cs): x=t.nodes.new('ShaderNodeTexImage'); x.image=bpy.data.images.load(f'{OUT}/tex/{q[n]}',check_existing=True); x.image.colorspace_settings.name=cs; return x
                d,n,mm=tx('D','sRGB'),tx('N','Non-Color'),tx('M','Non-Color'); sp=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(mm.outputs[0],sp.inputs[0]); t.links.new(sp.outputs[1],p.inputs['Roughness']); t.links.new(sp.outputs[2],p.inputs['Metallic']); mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.8; i=[x for x in mx.inputs if x.enabled]; t.links.new(d.outputs[0],i[1]); t.links.new(sp.outputs[0],i[2]); t.links.new(next(x for x in mx.outputs if x.enabled),p.inputs['Base Color'])
                sn=t.nodes.new('ShaderNodeSeparateColor'); cn=t.nodes.new('ShaderNodeCombineColor'); iv=t.nodes.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; nm=t.nodes.new('ShaderNodeNormalMap'); t.links.new(n.outputs[0],sn.inputs[0]); t.links.new(sn.outputs[0],cn.inputs[0]); t.links.new(sn.outputs[1],iv.inputs[1]); t.links.new(iv.outputs[0],cn.inputs[1]); t.links.new(sn.outputs[2],cn.inputs[2]); t.links.new(cn.outputs[0],nm.inputs['Color']); t.links.new(nm.outputs[0],p.inputs['Normal'])
                if q['cutout']: a=t.nodes.new('ShaderNodeMath'); a.operation='GREATER_THAN'; a.inputs[1].default_value=.4; t.links.new(d.outputs[1],a.inputs[0]); t.links.new(a.outputs[0],p.inputs['Alpha'])
                if q['slot'].startswith('leaf'):             # light shines through leaves
                    tl=t.nodes.new('ShaderNodeBsdfTranslucent'); t.links.new(d.outputs[0],tl.inputs[0]); t.links.new(nm.outputs[0],tl.inputs['Normal']); ms_=t.nodes.new('ShaderNodeMixShader'); ms_.inputs[0].default_value=.45; t.links.new(p.outputs[0],ms_.inputs[1]); t.links.new(tl.outputs[0],ms_.inputs[2]); fin=ms_
                    if q['cutout']: tr_=t.nodes.new('ShaderNodeBsdfTransparent'); m2=t.nodes.new('ShaderNodeMixShader'); p.inputs['Alpha'].default_value=1; [t.links.remove(l) for l in list(p.inputs['Alpha'].links)]; t.links.new(a.outputs[0],m2.inputs[0]); t.links.new(tr_.outputs[0],m2.inputs[1]); t.links.new(ms_.outputs[0],m2.inputs[2]); fin=m2
                    t.links.new(fin.outputs[0],out.inputs[0])
                if q['kind']=='glass': p.inputs['Alpha'].default_value=.3
                if q['kind']=='light': p.inputs['Emission Color'].default_value=(1,.8,.5,1); p.inputs['Emission Strength'].default_value=.6
            bpy.context.view_layer.update(); c=np.array([x.matrix_world@Vector(v) for x in ms for v in x.bound_box]); lo,hi=c.min(0),c.max(0); mid=Vector((lo+hi)/2); r=max(float(np.linalg.norm(hi-lo))/2,.001);  v=Vector((.62,-1.,.46)).normalized(); cam.location=mid+v*r*3.45; cam.rotation_euler=v.to_track_quat('Z','Y').to_euler(); cd.clip_start=r*.01; cd.clip_end=r*60; g.scale=(r*14,r*14,1); g.location=(0,0,min(float(lo[2]),0)-r*.002); s.render.filepath=jpg; bpy.ops.render.render(write_still=True)
            tr=sum(len(x.data.loop_triangles) or (x.data.calc_loop_triangles(),len(x.data.loop_triangles))[1] for x in ms);
            if tr!=e['tris']: print('TRI DIFFER',k,tr,e['tris'])
            for x in N: bpy.data.objects.remove(x)
            for D in (bpy.data.meshes,bpy.data.images,bpy.data.materials): [D.remove(x) for x in list(D) if x.users==0]
            print('SEEN',k,flush=True)
    if __name__=='__main__' and '--' in sys.argv:
        a=sys.argv[sys.argv.index('--')+1:]; WHO=os.path.splitext(os.path.basename(a[1]))[0]; N=[l.strip() for l in open(a[1],encoding='utf-8') if l.strip()]; work(N) if a[0]=='work' else check(N); print('ALL DONE',flush=True)

# ================================================================== the driver (plain python)
def drive(kind,todo,finished,limit=1500,workers=int(os.environ.get('PM_W','2'))):
    """shares the names out to at most two Blenders, 25 at a time; a crash or a hang only costs the model at fault"""
    import subprocess
    B=[BLENDER,'-b','--factory-startup','--disable-autoexec','-P',os.path.abspath(__file__),'--',kind]; todo=list(todo); run={}; t0=time.time(); total=len(todo); bad=[]
    def start(w,L):
        f=f'{TMP}/log/{kind}_{w}.txt'; open(f,'w',encoding='utf-8').write('\n'.join(L)); g=open(f'{TMP}/log/{kind}_{w}.log','a',encoding='utf-8',errors='replace'); run[w]=dict(p=subprocess.Popen(B+[f],stdout=g,stderr=subprocess.STDOUT),L=L,t=time.time(),n=0)
    while todo or run:
        for w in range(workers):
            if w not in run and todo: n=min(25 if kind=='work' else 60,max(1,-(-len(todo)//workers))); L,todo=todo[:n],todo[n:]; start(w,L)
        time.sleep(2)
        for w,r in list(run.items()):
            left=[x for x in r['L'] if not finished(x)]
            if len(left)!=r['n']: r['n']=len(left); r['t']=time.time()
            dead=r['p'].poll() is not None
            if not dead and time.time()-r['t']>limit and left: r['p'].kill(); dead=True; print('too slow:',left[0],flush=True)
            if dead:
                del run[w]
                if left:
                    k=left[0]; bad.append(k); print('stopped at',k,flush=True)
                    if kind=='work': json.dump(dict(folder=k,error='Blender stopped (crash or too slow)'),open(f'{TMP}/done/{k}.json','w'))
                    todo=left[1:]+todo
    print(kind,'finished',total,'in',round((time.time()-t0)/60,1),'min; stopped at',bad,flush=True)
def glb_uv(path):
    """{material name: layout per corner} of a finished glb"""
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); d=b[28+n:]; R={}
    def arr(k):
        a=j['accessors'][k]; v=j['bufferViews'][a['bufferView']]; t={5126:np.float32,5125:np.uint32,5121:np.uint8}[a['componentType']]; w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(d,t,a['count']*w,v['byteOffset']).reshape(-1,w)
    for q in j['meshes'][0]['primitives']: u=arr(q['attributes']['TEXCOORD_0'])[arr(q['indices'])[:,0]].copy(); u[:,1]=1-u[:,1]; R[j['materials'][q['material']]['name']]=u
    return R
def finish_one(a):
    """unused parts of the pictures take the colours next to them: no dark lines from far away. Plain pictures become small, black is lifted a little"""
    key,glbs,which=a; from PIL import Image; U=np.concatenate([glb_uv(OUT+'/glb/'+g)[key] for g in glbs]); f=OUT+'/tex/'+key; rep=U.min()<-.02 or U.max()>1.02; done=[]; C={}
    for k in 'DNM':
        im=Image.open(f+'_'+k+'.png')
        if im.mode!='RGB': continue
        n=im.size[0]; x=np.asarray(im)[::-1].astype(np.float32)/255; y=x
        if not rep and k in which and im.size[0]==im.size[1] and n>=128:
            m=min(n,1024)
            if m not in C: C[m]=raster(U,m)>0
            c=C[m] if m==n else np.repeat(np.repeat(C[m],n//m,0),n//m,1)
            if .003<c.mean()<.985:
                y=np.where(c[...,None],x,fill(x,c.astype(np.float32)))
                if k=='N': v=y*2-1; v/=np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6); y=np.where(c[...,None],x,v*.5+.5)
        if k=='D': y=y+.07*np.square(np.clip(1-y/.35,0,1))    # nothing in the world is quite black
        if k=='M': y=y.copy(); y[...,0]=.25+.75*y[...,0]     # shade in the corners, never full darkness
        if n>64 and y.std((0,1)).max()<.0045: y=np.tile(y.mean((0,1)),(64,64,1)).astype(np.float32)      # one plain colour needs no big picture
        if y is x: continue
        Image.fromarray(np.clip(y[::-1]*255+.5,0,255).astype(np.uint8)).save(f+'_'+k+'.tmp.png',compress_level=4); os.replace(f+'_'+k+'.tmp.png',f+'_'+k+'.png'); done.append(k)
    return key,''.join(done)
def finish(E,names):
    """runs finish_one for all solid pictures that are new since the last time"""
    from concurrent.futures import ProcessPoolExecutor
    f=TMP+'/finished.json'; F=json.load(open(f)) if os.path.exists(f) else {}; G={}; H={}
    for e in E:
        for q in e['slots']:
            if q['kind']=='opaque' and os.path.exists(OUT+'/glb/'+e['name']+'.glb'): G.setdefault(q['material'],[]).append(e['name']+'.glb'); H[q['material']]='M' if q['how'].startswith('own') and q['material'].startswith(e['name']+'_') else 'DNM'
    mt=lambda k:max(os.path.getmtime(OUT+'/tex/'+k+'_'+q+'.png') for q in 'DNM'); J=[(k,g,H[k]) for k,g in G.items() if os.path.exists(OUT+'/tex/'+k+'_N.png') and (k not in F or mt(k)>F[k]+1) and (not names or any(x[:-4] in names for x in g))]; t=time.time()
    n=0; bad=[]; end=time.time()+float(os.environ.get('PM_MAX','1e9')); P=int(os.environ.get('PM_P','4'))
    for b in range(0,len(J),P*8):                            # a fresh pool now and then keeps the memory small
        if time.time()>end: break
        with ProcessPoolExecutor(P) as ex:
            for j,w in [(j,ex.submit(finish_one,j)) for j in J[b:b+P*8]]:
                try: w.result(timeout=240); F[j[0]]=mt(j[0]); n+=1
                except Exception as e: bad.append((j[0],repr(e)[:60]))
        json.dump(F,open(f,'w'))
    print(n,'of',len(J),'pictures cleaned in',round((time.time()-t)/60,1),'min; not:',bad[:5])
def main():
    a=sys.argv[1:]; redo='--redo' in a; a=[x for x in a if x!='--redo']; L=read_list(); D=lambda k:f'{TMP}/done/{k}.json'
    if a[0]=='run':
        N=[s['name'] for s in L if not s['opt'].get('off') and (len(a)<2 or s['name'] in a[1:] or s['folder'] in a[1:] or '@'+s['group'] in a[1:])]
        if redo: [os.remove(D(k)) for k in N if os.path.exists(D(k))]
        drive('work',[k for k in N if not os.path.exists(D(k))],lambda k:os.path.exists(D(k)))
    if a[0] in('check','sheets','json','finish'):
        E=[]; T=[]
        for s in L:
            if os.path.exists(D(s['name'])):
                r=json.load(open(D(s['name']))); T.append(os.path.getmtime(D(s['name'])))
                for e in r.get('entries',[]): e['_t']=T[-1]; e['spec']=s['name']; E.append(e)
        if a[0]=='check':
            pic=lambda k:f'{TMP}/pics/{k}.jpg'; W=set(a[1:]); N=[e['name'] for e in E if (not W or {e['name'],e['source'],e['spec'],'@'+e['group']}&W) and (redo or W or not os.path.exists(pic(e['name'])) or os.path.getmtime(pic(e['name']))<e['_t'])]; t=time.time(); drive('check',N,lambda k:os.path.exists(pic(k)) and os.path.getmtime(pic(k))>t-2,300)
        if a[0]=='sheets':
            sys.path.insert(0,os.path.dirname(TMP)+'/pylib'); from PIL import Image,ImageDraw,ImageFont
            f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',13); W=set(a[1:]); X=[e for e in E if os.path.exists(f"{TMP}/pics/{e['name']}.jpg") and (not W or {e['name'],e['source'],e['spec'],'@'+e['group']}&W)]; q=int(os.environ.get('PM_Q','200')); C=int(os.environ.get('PM_C','8')); R=int(os.environ.get('PM_R','6')); n=C*R; pre=os.environ.get('PM_NAME','pick') if W else 'sheet'
            if not W: [os.remove(TMP+'/sheets/'+x) for x in os.listdir(TMP+'/sheets') if x.startswith('sheet')]
            for i,e in enumerate(X): e['no']=i+1
            for j in range(0,len(X),n):
                o=Image.new('RGB',(C*(q+3),R*(q+33)),(18,18,18)); d=ImageDraw.Draw(o)
                for i,e in enumerate(X[j:j+n]):
                    x,y=i%C*(q+3),i//C*(q+33); o.paste(Image.open(f"{TMP}/pics/{e['name']}.jpg").resize((q,q)),(x,y)); d.text((x+2,y+q+1),f"{e['no']} {e['name']}"[:int(q/7.1)],fill=(255,255,130),font=f); z=e['size']; d.text((x+2,y+q+16),f"{z[0]:.2g}x{z[1]:.2g}x{z[2]:.2g} {e['tris']/1000:.1f}k {'/'.join(str(s['px'][0]) for s in e['slots'])}"[:int(q/6.6)],fill=(170,170,170),font=f)
                o.save(f'{TMP}/sheets/{pre}_{j//n:02d}.jpg',quality=88)
            print(len(X),'pictures on',-(-len(X)//n),'sheets')
        if a[0]=='finish': finish(E,set(a[1:]))
        if a[0]=='json': write_json(L,E,'--clean' in a)
ABOUT=dict(units='metres, z up in the glb scene (glTF itself is y up)',origin='middle of the foot on the ground; wall=true: middle of the lower edge of the back face, the thing stands out to -y',front='props -y, vehicles +x',
    unreal='glTF import turns x,y,z into x,-y,z: the front of props looks to +Y there, vehicles to +X; 1 m = 100 units',names='glb/<name>.glb holds one mesh <name>; its material names are the texture names without _D/_N/_M',D='colour, sRGB; alpha = cutout when kind is cutout',N='tangent normal, DirectX (green down), linear',M='R ambient occlusion, G roughness, B metallic, linear',
    kind='opaque | cutout (masked, for leaves two sided) | glass (tiny pictures with one strip per glass colour: use a glass material, D is the tint) | light (lamp glass or bulb, tiny pictures as well, may glow)',vertex_colour='only foliage: R random per leaf, G flutter 0 stalk..1 tip, B sway 0 ground..1 top, A 1; leaf normals are bent outwards (grass: up)',sink='only scans with an open lower border: lower the thing by so many metres and the border disappears in the ground',size='x,y,z in metres; box = lowest and highest corner',px='width of the D,N,M pictures')
def png_size(f): return struct.unpack('>I',open(f,'rb').read(20)[16:20])[0] if os.path.exists(f) else 0
def sink_of(path,low=.4):
    """how far (m) a scan has to go into the ground so that its open lower border does not show"""
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); d=b[28+n:]; Q=[]
    def arr(k):
        a=j['accessors'][k]; v=j['bufferViews'][a['bufferView']]; t={5126:np.float32,5125:np.uint32,5121:np.uint8}[a['componentType']]; w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(d,t,a['count']*w,v['byteOffset']).reshape(-1,w)
    for q in j['meshes'][0]['primitives']: Q.append(arr(q['attributes']['POSITION'])[arr(q['indices'])[:,0]].reshape(-1,3,3))
    T=np.concatenate(Q).astype(np.float64); lo,hi=T.reshape(-1,3).min(0),T.reshape(-1,3).max(0); _,i=np.unique(np.round((T.reshape(-1,3)-lo)/((hi-lo).max()*3e-5)).astype(np.int64),axis=0,return_inverse=True); i=i.reshape(-1,3); E=np.concatenate([i[:,[0,1]],i[:,[1,2]],i[:,[2,0]]]); X=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); k=E[:,0]!=E[:,1]; E=np.sort(E[k],1); X=X[k]
    _,f,c=np.unique(E[:,0].astype(np.int64)*(i.max()+1)+E[:,1],return_index=True,return_counts=True); B=X[f[c==1]]; e=B[:,1]-B[:,0]; l=np.linalg.norm(e,axis=1); y=B[:,:,1].mean(1); h=hi[1]-lo[1]; k=(abs(e[:,1])<.6*l)&(y-lo[1]<low*h)
    if not k.any() or l[k].sum()<.35*2*((hi-lo)[0]+(hi-lo)[2]): return 0.
    o=np.argsort(y[k]); w=np.cumsum(l[k][o]); return round(float(max(0.,min(y[k][o][np.searchsorted(w,.85*w[-1])],lo[1]+low*h))),3)
def write_json(L,E,clean=False):
    """models.json with everything finished so far. clean: what is not used is taken out of glb/ and tex/ (never while a batch runs)"""
    B,C=read_notes(); S={s['name']:s for s in L}; R=[]; G=OUT+'/glb/'; T=OUT+'/tex/'; SF=TMP+'/sink.json'; SK=json.load(open(SF)) if os.path.exists(SF) else {}
    for e in E:
        s=S[e['spec']]; o=s['opt']; q=dict(name=e['name'],glb=e['name']+'.glb',source=e['source'],group=e['group'],role=s['role'],where=s['where'],usable=True,reason='',size=e['size'],box=e['box'],tris=e['tris'],tris_before=e['tris_before'],foliage=e['foliage'],wall=bool(o.get('wall')),front='+x' if s['role']=='vehicle' else '-y',slots=[dict({k:v for k,v in x.items() if k in('material','slot','kind','cutout','D','N','M','colour')},px=[png_size(T+x[k]) for k in 'DNM']) for x in e['slots']])
        if e.get('part'): q['part']=e['part']
        n=[]
        if 's' in o or 'h' in o or 'len' in o: n.append('size corrected')
        if 'leaftex' in o: n.append('leaves replaced by '+{'mango':'mango-like whorls','pinnate':'feather leaves','ovate':'plain oval leaves','heart':'heart-shaped leaves'}[o['leaftex']])
        if 'skip_mat' in o: n.append('left out: '+o['skip_mat'].replace('|',', '))
        for p in C:
            if re.fullmatch(p[0],e['name']):
                if p[1]: q['role']=p[1]
                if p[2]: q['where']=p[2].split(',')
                if p[3]: n.append(p[3])
        if n: q['note']='; '.join(n)
        if o.get('soft') and not q['wall'] and (e['group']=='Rocks' or q['role'] in('rock','rubble','ruin','paving','trash','wall','facade','trunk')) and os.path.exists(G+q['glb']):
            m_=os.path.getmtime(G+q['glb'])
            if SK.get(e['name'],[0,0])[0]!=m_: SK[e['name']]=[m_,sink_of(G+q['glb'],.14 if q['role'] in('ruin','facade','wall') else .4)]
            if SK[e['name']][1]>=.01: q['sink']=SK[e['name']][1]
        w=o.get('bad') or next((b for a,b in B if re.fullmatch(a,e['name'])),None) or (None if os.path.exists(G+q['glb']) and all(os.path.exists(T+x[k]) for x in q['slots'] for k in 'DNM') else 'files missing')
        if w: q.update(usable=False,reason=w)
        R.append(q)
    json.dump(SK,open(SF,'w')); have={e['spec'] for e in E}; todo=0
    for s in L:
        if s['name'] not in have:
            f=TMP+'/done/'+s['name']+'.json'; r=json.load(open(f)) if os.path.exists(f) else {}
            if not r and not s['opt'].get('bad'): todo+=1; continue
            R.append(dict(name=s['name'],glb=None,source=s['folder'],group=s['group'],role=s['role'],where=s['where'],usable=False,reason=s['opt'].get('bad') or 'could not be made: '+r.get('error','not run').strip().split('\n')[-1][:120],size=None,tris=0,foliage=False,slots=[]))
    keep=set(); ok=[q for q in R if q['usable']]
    for q in ok: keep.add(q['glb']); keep|={x[k] for x in q['slots'] for k in 'DNM'}
    for q in R:
        if not q['usable']: q['glb']=None; q['slots']=[]
    for d in (G,T):
        for f in os.listdir(d):
            if clean and f not in keep: os.remove(d+f)
    json.dump(dict(about=ABOUT,models=R),open(OUT+'/models.json','w',encoding='utf-8'),indent=1,ensure_ascii=False); import collections
    mb=lambda d:round(sum(os.path.getsize(d+f) for f in os.listdir(d))/1e6); print(todo,'lines not made yet;',len(ok),'usable,',len(R)-len(ok),'not;',len({q['source'] for q in ok}),'folders used;',sum(q['tris'] for q in ok),'triangles;',mb(T),'MB pictures in',len(os.listdir(T)),'files;',mb(G),'MB shapes'); print(collections.Counter(q['reason'] for q in R if not q['usable']).most_common(40))
if not BL and __name__=='__main__': main()
