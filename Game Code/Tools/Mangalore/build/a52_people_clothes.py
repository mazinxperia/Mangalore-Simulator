"""Blender: everyday Mangaluru clothes for 8 people, sewn on their real MetaHuman bodies; cloth simulation makes the folds (tools after a50_clothes.py).
blender -b --factory-startup -P a52_people_clothes.py -- <mh folder> <picture folder> id=P1 [body=Man] [nosim]
body=Man: test on another body; the .fbx then goes to the picture folder, not to the mh folder."""
import bpy,bmesh,sys,math,time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A_=sys.argv[sys.argv.index('--')+1:]; D,PIC=A_[0],A_[1]; opt=dict(a.split('=') for a in A_[2:] if '=' in a); PID=opt.get('id','P1'); BODY=opt.get('body',PID); SIM='nosim' not in A_
T0=time.time(); say=lambda *a:print('[%4.0fs]'%(time.time()-T0),*a,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
PEOPLE=dict(
 P1=dict(top='shirt',tuck=False,low='trousers',feet='chappal'),
 P2=dict(top='shirt',tuck=True,low='trousers',belt=True,feet='sandal'),
 P3=dict(top='shirt',tuck=False,low='mundu',towel=True,feet='chappal',white=True),
 P4=dict(top='tee',low='jeans',feet='sandal'),
 P5=dict(top='blouse',low='saree',loose=0.,feet='chappal'),
 P6=dict(top='kameez',low='leggings',dupatta=True,feet='sandal'),
 P7=dict(top='blouse',low='saree',loose=1.,plain=True,feet='chappal'),
 P8=dict(top='kurti',low='jeans',feet='sandal'))
C=PEOPLE[PID]
# ------------------------------------------------------------------ body
def load(n):
    b=set(bpy.data.objects); bpy.ops.wm.fbx_import(filepath=f'{D}/{n}.fbx'); N=set(bpy.data.objects)-b; return next(o for o in N if o.type=='ARMATURE'),next(o for o in N if o.type=='MESH')
BA,BM=load(BODY+'_Body'); FA,FM=load(BODY+'_Face'); BL=[b.name for b in BA.data.bones]; BI={k:i for i,k in enumerate(BL)}; hd=lambda k:np.array((BA.matrix_world@BA.data.bones[k].head_local)[:]); par={b.name:(b.parent.name if b.parent else None) for b in FA.data.bones}
def data(o,mats=None):
    me=o.data; M=np.array(o.matrix_world); V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]; F=[tuple(p.vertices) for p in me.polygons if mats is None or p.material_index in mats]; g=[x.name for x in o.vertex_groups]; up=[]
    for n in g:
        while n and n not in BI: n=par.get(n)
        up.append(BI.get(n,BI['head']))
    W=np.zeros((len(V),len(BL)),np.float32)
    for i,v in enumerate(me.vertices):
        for e in v.groups: W[i,up[e.group]]+=e.weight
    W/=np.maximum(W.sum(1,keepdims=True),1e-6); use=np.unique(np.concatenate([np.array(f) for f in F])); q=-np.ones(len(V),int); q[use]=np.arange(len(use)); return V[use],[tuple(q[list(f)]) for f in F],W[use],use
bV,bF,bW,bU=data(BM); _mi=np.empty(len(FM.data.polygons),int); FM.data.polygons.foreach_get('material_index',_mi); HEADMI=int(np.bincount(_mi).argmax()); hV,hF,hW,_=data(FM,{HEADMI}); say(PID,'on',BODY,'body',len(bV),bV.min(0).round(3),bV.max(0).round(3))
dV=np.concatenate([bV,hV]); dF=bF+[tuple(i+len(bV) for i in f) for f in hF]; dW=np.concatenate([bW,hW]); dT=BVHTree.FromPolygons([tuple(v) for v in dV],dF)
# ------------------------------------------------------------------ tools
def obj(V,F,n='m'): me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V],[],[tuple(int(i) for i in f) for f in F]); me.update(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
def mesh_of(o):
    m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',V); F=[tuple(p.vertices) for p in m.polygons]; MI=np.array([p.material_index for p in m.polygons]); bpy.data.meshes.remove(m); return V.reshape(-1,3),F,MI
def ev(o): V,F,_=mesh_of(o); return V,F
def normals(V,F):
    N=np.zeros_like(V)
    for f in F:
        n=np.cross(V[f[2]]-V[f[0]],V[f[3]]-V[f[1]]) if len(f)==4 else np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]); N[list(f)]+=n
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def nbr(n,F):
    a=np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]); return np.unique(np.sort(a,1),axis=0)
def lap(X,E,it,k=.5,fix=None):
    X=X.copy(); d=np.zeros(len(X)); np.add.at(d,E[:,0],1); np.add.at(d,E[:,1],1); d=np.maximum(d,1)[:,None]
    for _ in range(it):
        S=np.zeros_like(X); np.add.at(S,E[:,0],X[E[:,1]]); np.add.at(S,E[:,1],X[E[:,0]]); Y=X+(S/d-X)*k
        if fix is not None: Y[fix]=X[fix]
        X=Y
    return X
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def wsum(*pre): return [i for i,k in enumerate(BL) if k.startswith(pre)]
ARMB=wsum('upperarm','lowerarm','hand','thumb','index_','middle_','ring_','pinky','wrist'); LEGB=wsum('thigh','calf','foot','ball','ankle','bigtoe','indextoe','middletoe','ringtoe','littletoe')
bArm=bW[:,ARMB].sum(1); bLeg=bW[:,LEGB].sum(1)
def voxel(L,size,smooth=6):
    o=obj(np.concatenate([v for v,_ in L]),sum([[tuple(i+s for i in f) for f in F] for (_,F),s in zip(L,np.cumsum([0]+[len(v) for v,_ in L[:-1]]))],[])); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=size; r.adaptivity=0; V,F=ev(o); bpy.data.objects.remove(o); return lap(V,nbr(len(V),F),smooth),F
def hull(P):
    bm=bmesh.new(); [bm.verts.new(tuple(p)) for p in P]; bmesh.ops.convex_hull(bm,input=bm.verts); [bm.verts.remove(v) for v in list(bm.verts) if not v.link_faces]; bm.verts.index_update(); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); V=np.array([v.co[:] for v in bm.verts]); F=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return V,F
def compact(V,F,keep):
    """faces where keep is true, unused points thrown away"""
    G=[f for f,k in zip(F,keep) if k]; use=np.unique(np.concatenate([np.array(f) for f in G])); r=-np.ones(len(V),int); r[use]=np.arange(len(use)); return V[use],[tuple(int(i) for i in r[list(f)]) for f in G],use
def cent(V,F): return np.array([V[list(f)].mean(0) for f in F])
def cut(V,F,dist):
    """cuts a sheet along dist(points)=0 and throws away where it is >0 (clean edge)"""
    d=dist(V); bm=bmesh.new(); lay=bm.verts.layers.float.new('d'); vs=[bm.verts.new(tuple(v)) for v in V]; [bm.faces.new([vs[i] for i in f]) for f in F]; bm.verts.index_update()
    for v,x in zip(vs,d): v[lay]=x
    ne=[]
    for e in list(bm.edges):
        a,b=e.verts
        if (a[lay]>0)!=(b[lay]>0):
            va=a; t=a[lay]/(a[lay]-b[lay]); _,nv=bmesh.utils.edge_split(e,va,float(np.clip(t,.02,.98))); nv[lay]=0.; ne.append(nv)
    new=set(ne)
    for f in list(bm.faces):
        q=[v for v in f.verts if v in new]
        if len(q)==2:
            try: bmesh.utils.face_split(f,q[0],q[1])
            except ValueError: pass
    k=[f for f in bm.faces if sum(v[lay] for v in f.verts)>1e-7]; bmesh.ops.delete(bm,geom=k,context='FACES'); [bm.verts.remove(v) for v in list(bm.verts) if not v.link_faces]; bm.verts.index_update(); V=np.array([v.co[:] for v in bm.verts]); F=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return V,F
def big(V,F):
    E=nbr(len(V),F); p=np.arange(len(V))
    while True:
        q=p.copy(); np.minimum.at(q,E[:,0],p[E[:,1]]); np.minimum.at(q,E[:,1],p[E[:,0]]); q=q[q]
        if (q==p).all(): break
        p=q
    u,c=np.unique(p,return_counts=True); k=p==u[c.argmax()]; V,F,_=compact(V,F,[k[f[0]] for f in F]); return V,F
def loops(F):
    c={}
    for f in F:
        for i in range(len(f)): c[(f[i],f[(i+1)%len(f)])]=1
    nx={}
    for a,b in c:
        if (b,a) not in c: nx.setdefault(a,[]).append(b)
    O=[]
    while nx:
        a=next(iter(nx)); L=[a]; b=nx[a].pop();
        if not nx[a]: del nx[a]
        while b!=a and b in nx:
            L.append(b); n=nx[b].pop()
            if not nx[b]: del nx[b]
            b=n
        if len(L)>3: O.append(L)
    return sorted(O,key=len,reverse=True)
def smooth_edges(V,F,it=8):
    V=V.copy()
    for q in loops(F):
        P=V[q]
        for _ in range(it): P=(np.roll(P,1,0)+np.roll(P,-1,0)+2*P)/4
        V[q]=P
    return V
def decimate(V,F,tris,mi=None):
    n=sum(len(f)-2 for f in F)
    if n<=tris: return V,F,(np.zeros(len(F),int) if mi is None else mi)
    o=obj(V,F)
    if mi is not None:
        for i in range(int(mi.max())+1): o.data.materials.append(bpy.data.materials.new('t%d'%i))
        o.data.polygons.foreach_set('material_index',mi.astype(np.int32))
    m=o.modifiers.new('d','DECIMATE'); m.ratio=tris/n; m.use_collapse_triangulate=True; r=mesh_of(o); bpy.data.objects.remove(o); return r
def surf(V,F): return BVHTree.FromPolygons([tuple(v) for v in V],[tuple(f) for f in F])
def push_out(X,T,d,reach=.06,mask=None):
    """no point closer than d to the surface T, none behind it"""
    X=X.copy(); d=np.broadcast_to(d,len(X))
    for i,v in enumerate(X):
        if mask is not None and not mask[i]: continue
        c,n,f,l=T.find_nearest(Vector(v),reach)
        if c is None: continue
        s=(Vector(v)-c).dot(n)
        if s<d[i]: X[i]=np.array(c+n*float(d[i]))if s<0 or l<1e-5 else np.array(Vector(v)+n*float(d[i]-s))
    return X
def even(P,n,closed=False):
    Q=np.concatenate([P,P[:1]]) if closed else P; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; t=np.linspace(0,s[-1],n+(1 if closed else 0)); O=np.stack([np.interp(t,s,Q[:,k]) for k in range(Q.shape[1])],1); return O[:-1] if closed else O
def spline(P,n):
    P=np.array(P,float); Q=np.concatenate([2*P[:1]-P[1:2],P,2*P[-1:]-P[-2:-1]]); O=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,24,endpoint=False): O.append(.5*(2*Q[i]+(-Q[i-1]+Q[i+1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(-Q[i-1]+3*Q[i]-3*Q[i+1]+Q[i+2])*t**3))
    O.append(P[-1]); return even(np.array(O),n)
def grid(G,closed=False,flip=False):
    """G[rows,cols,3] -> mesh"""
    r,c=G.shape[:2]; F=[]
    for j in range(r-1):
        for i in range(c if closed else c-1):
            f=(j*c+i,j*c+(i+1)%c,(j+1)*c+(i+1)%c,(j+1)*c+i); F.append(f[::-1] if flip else f)
    return G.reshape(-1,3).copy(),F
def facing_out(V,F,ref):
    """turn faces so the normals point away from ref(point)"""
    N=normals(V,F); return F if np.sum(N*(V-ref(V)))>0 else [f[::-1] for f in F]
# ------------------------------------------------------------------ measures
SH,EL,WR={},{},{}
for s in'lr': SH[s],EL[s],WR[s]=hd('upperarm_'+s),hd('lowerarm_'+s),hd('hand_'+s)
PEL=hd('pelvis'); HIP=hd('thigh_l')[2]; KNEE=hd('calf_l')[2]; ANK=hd('foot_l')[2]; NECK=hd('neck_01'); CLAV=hd('clavicle_l')[2]
UNDERBUST=hd('spine_04')[2]-.005; WAIST=hd('spine_02')[2]+.0; SHX=abs(SH['l'][0]); K=NECK[2]/1.487      # size compared with the first man
AXY=float(np.mean([hd('spine_0%d'%i)[1] for i in(1,2,3,4)]))
torsoV=bV[bArm<.35]
def profile(z,n=96,off=0.,legs=True,dz=.022):
    """the outline a tight string would make round the body (no arms) at height z: centre and radius per angle (0 = front, + towards the wearer's left)"""
    P=torsoV[np.abs(torsoV[:,2]-z)<dz]
    if len(P)<8: P=torsoV[np.argsort(np.abs(torsoV[:,2]-z))[:60]]
    c=np.array([0.,(P[:,1].min()+P[:,1].max())/2]); ph=np.linspace(-math.pi,math.pi,180,endpoint=False); d=np.stack([np.sin(ph),-np.cos(ph)],1); h=((P[:,:2]-c)@d.T).max(0)
    th=np.linspace(-math.pi,math.pi,n,endpoint=False); cs=np.cos(th[:,None]-ph[None,:]); r=np.where(cs>.3,h[None,:]/np.maximum(cs,.3),9.).min(1); return c,r+off
def dirs(th): return np.stack([np.sin(th),-np.cos(th),np.zeros_like(th)],1)
def arm_param(V,s):
    """(length along the arm from the shoulder, distance from the arm line)"""
    best=np.full(len(V),9.); L=np.zeros(len(V)); acc=0
    for a,b,ext0,ext1 in((SH[s],EL[s],0,0),(EL[s],WR[s],0,.1)):
        d=b-a; l=np.linalg.norm(d); d=d/l; t=np.clip((V-a)@d,-ext0,l+ext1); q=np.linalg.norm(V-a-t[:,None]*d,axis=1); k=q<best; best[k]=q[k]; L[k]=acc+t[k]; acc+=l
    return L,best
UPL=np.linalg.norm(EL['l']-SH['l']); FOL=np.linalg.norm(WR['l']-EL['l'])
def weights(V,it,E=None,noarm=False,skirt=None):
    """bone weights of the nearest skin, made soft; skirt=(amount) mixes long cloth softly between both thighs and calves"""
    O=np.zeros((len(V),len(BL)),np.float32)
    for i,v in enumerate(V):
        c,n,f,d=dT.find_nearest(Vector(v)); q=dF[f]; p=np.array([1/max(np.linalg.norm(dV[j]-np.array(c)),1e-4) for j in q]); O[i]=(dW[list(q)]*(p/p.sum())[:,None]).sum(0)
    if noarm:
        O[:,ARMB]=0; z=O.sum(1)<.15; O[z,BI['spine_05']]+=1
    O/=np.maximum(O.sum(1,keepdims=True),1e-6)
    if E is not None and it: O=lap(O,E,it)
    if skirt is not None:
        f=sm(HIP+.07,HIP-.20,V[:,2])*skirt; lf=sm(-.15,.15,V[:,0]); kn=sm(KNEE+.20,KNEE-.18,V[:,2])*.9; S=np.zeros_like(O)
        for s,share in(('l',lf),('r',1-lf)): S[:,BI['thigh_'+s]]=share*(1-kn)*.86; S[:,BI['calf_'+s]]=share*kn*.86
        S[:,BI['pelvis']]=.14
        below=sm(HIP+.10,HIP-.04,V[:,2])*skirt; O[:,LEGB]*=(1-below)[:,None]; O/=np.maximum(O.sum(1,keepdims=True),1e-6)
        O=O*(1-f[:,None])+S*f[:,None]
    return O/np.maximum(O.sum(1,keepdims=True),1e-6)
# ------------------------------------------------------------------ cloth
cT=None
def collider(extra=None):
    c=obj(dV,dF,'col'); dm=c.modifiers.new('d','DECIMATE'); dm.ratio=.22; v,f=ev(c); bpy.data.objects.remove(c)
    if extra is not None: v,f=np.concatenate([v,extra[0]]),f+[tuple(i+len(v) for i in q) for q in extra[1]]
    c=obj(v,f,'col'); c.modifiers.new('c','COLLISION'); c.collision.thickness_outer=.004; c.collision.cloth_friction=14; return c
def simulate(V,F,pin,rib,frames,grow,mass,ten,bend,name,goal=1.,extra=None):
    if not SIM: return V.copy()
    o=obj(V,F,name); g=o.vertex_groups.new(name='pin'); [g.add([int(i)],float(w),'REPLACE') for i,w in enumerate(pin) if w>0]; h=o.vertex_groups.new(name='rib'); [h.add([int(i)],float(w),'REPLACE') for i,w in enumerate(rib) if w>0]
    c=collider(extra); m=o.modifiers.new('cl','CLOTH'); s=m.settings; s.quality=5; s.mass=mass; s.tension_stiffness=ten; s.compression_stiffness=ten*.7; s.shear_stiffness=ten*.4; s.bending_stiffness=bend; s.tension_damping=8; s.compression_damping=8; s.bending_damping=1.; s.air_damping=2.; s.vertex_group_mass='pin'; s.pin_stiffness=goal; s.shrink_min=-grow; s.shrink_max=.0; s.vertex_group_shrink='rib'; m.collision_settings.collision_quality=2; m.collision_settings.distance_min=.003; m.collision_settings.use_self_collision=False; m.point_cache.frame_start=1; m.point_cache.frame_end=frames; sc.frame_start=1; sc.frame_end=frames
    for i in range(1,frames+1): sc.frame_set(i)
    X,_=ev(o); bpy.data.objects.remove(o); bpy.data.objects.remove(c); sc.frame_set(1); say('simulated',name,len(V))
    if not np.isfinite(X).all() or np.abs(X-V).max()>.35: say('WARNING sim unstable',name,float(np.nanmax(np.abs(X-V)))); bad=~np.isfinite(X).all(1)|(np.linalg.norm(np.nan_to_num(X)-V,axis=1)>.2); X[bad]=V[bad]
    return X
def edge_dist(V,F,src=None,n=14):
    """walking distance from the open edges (or from the points src)"""
    E=nbr(len(V),F); d=np.full(len(V),9.)
    if src is None:
        for q in loops(F): d[q]=0
    else: d[src]=0
    l=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1)
    for _ in range(n): np.minimum.at(d,E[:,0],d[E[:,1]]+l); np.minimum.at(d,E[:,1],d[E[:,0]]+l)
    return d
# ------------------------------------------------------------------ parts
PARTS=[]
def part(mats,V,F,mi=None,W=None,uv=None,uv2=None,it=6,noarm=False,skirt=None,ao=True,shade=1.,uvmode='body'):
    """mats: material name or list (mi picks per face); uv0/uv1 are per face corner"""
    if len(F)==0: return
    mats=[mats] if isinstance(mats,str) else list(mats); mi=np.zeros(len(F),int) if mi is None else np.asarray(mi); E=nbr(len(V),F)
    if W is None: W=weights(V,it,E,noarm,skirt)
    if uv is None: uv=cloth_uv(V,F,uvmode)
    elif np.ndim(uv)==2: uv=[uv[list(f)] for f in F]
    if uv2 is None:
        d=edge_dist(V,F); uv2=np.c_[d,V[:,2]+V[:,0]]
    if np.ndim(uv2)==2: uv2=[uv2[list(f)] for f in F]
    PARTS.append(dict(mats=mats,mi=mi,V=V,F=[tuple(int(i) for i in f) for f in F],W=W,uv=uv,uv2=uv2,col=np.ones(len(V))*shade,ao=ao))
def cloth_uv(V,F,mode):
    """metres: u round the body / arm / leg, v along it"""
    Z=V[:,2]; out=[]; arms={s:arm_param(V,s) for s in'lr'}; cc=cent(V,F); ca={s:arm_param(cc,s) for s in'lr'}
    for fi,f in enumerate(F):
        p=cc[fi]; s='l' if p[0]>0 else 'r'; ii=list(f)
        if mode in('body','top') and abs(p[0])>SHX*1.02 and ca[s][1][fi]<.11 and ca[s][0][fi]>.02:
            a=(EL[s]-SH[s])/UPL; e1=np.cross(a,[0,1.,0]); e1/=np.linalg.norm(e1); e2=np.cross(a,e1); q=V[ii]-SH[s]; th=np.arctan2(q@e2,q@e1); R=.055; v=arms[s][0][ii]
        elif mode=='legs' and p[2]<HIP-.03:
            a,b=hd('thigh_'+s),hd('foot_'+s); t=np.clip((V[ii,2]-b[2])/(a[2]-b[2]),0,1); cx=b[0]+(a[0]-b[0])*t; cy=b[1]+(a[1]-b[1])*t; th=np.arctan2(V[ii,0]-cx,-(V[ii,1]-cy)); R=.075; v=Z[ii]
        else: th=np.arctan2(V[ii,0],-(V[ii,1]-AXY)); R=.16*K; v=Z[ii]
        th=np.where(th-th[0]>math.pi,th-2*math.pi,th); th=np.where(th-th[0]<-math.pi,th+2*math.pi,th); out.append(np.c_[th*R,v])
    return out
def hem_strip(V,F,q,thick=.0028,depth=.010):
    """the turned-under edge of an open ring: gives the cloth visible thickness"""
    N=normals(V,F); P=V[q]; n=N[q]; t=np.roll(P,-1,0)-np.roll(P,1,0); inw=np.zeros_like(P); adj={}
    s=set(q)
    for f in F:
        for i in f:
            if i in s: adj.setdefault(i,set()).update(j for j in f if j not in s)
    for k,i in enumerate(q):
        b=np.cross(n[k],t[k]); b/=np.linalg.norm(b)+1e-9
        if adj.get(i):
            m=V[list(adj[i])].mean(0)-P[k]
            if b@m<0: b=-b
        inw[k]=b
    G=np.stack([P,P-n*thick*.8-inw*thick*.35,P-n*thick+inw*depth]); T=surf(V,F)
    for k in(1,2):   # the turned-under part must stay behind the cloth
        for i,v in enumerate(G[k]):
            c,nn,fi,l=T.find_nearest(Vector(v),.03)
            if c is not None and (Vector(v)-c).dot(nn)>-thick*.6: G[k][i]=np.array(c-nn*thick*.8)
    U,Fh=grid(G,closed=True)
    ref=P+inw*.006-n*thick*.5; m=len(q)
    if np.sum(normals(U,Fh)[m:2*m]*(U[m:2*m]-ref))<0: Fh=[f[::-1] for f in Fh]
    return U,Fh
def hems(mat,V,F,W,pick=lambda c:True,**kw):
    for q in loops(F):
        if not pick(V[q].mean(0)): continue
        U,Fh=hem_strip(V,F,q,**kw); Wh=np.concatenate([W[q]]*3); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V[q],axis=0),axis=1))]
        uv=np.array([(t[i],j*.007) for j in range(3) for i in range(len(q))]); part(mat,U,Fh,W=Wh,uv=uv,uv2=np.c_[np.tile([0,.003,.016],(len(q),1)).T.ravel(),uv[:,0]],ao=False,shade=.85)
def tube(P,r,mat,n=6,closed=False,flat=1.,up=None,**kw):
    G=[]; m=len(P)
    for i,p in enumerate(P):
        t=P[(i+1)%m if closed else min(i+1,m-1)]-P[i-1 if closed or i else 0]; t/=np.linalg.norm(t)+1e-12; u=np.array([0,0,1.]) if up is None else (up[i] if np.ndim(up)==2 else up)
        if abs(t@u)>.95: u=np.array([0,1.,0])
        a=np.cross(t,u); a/=np.linalg.norm(a); b=np.cross(a,t); G.append([p+a*math.cos(2*math.pi*j/n)*r+b*math.sin(2*math.pi*j/n)*r*flat for j in range(n)])
    G=np.array(G)
    if closed: G=np.concatenate([G,G[:1]])
    V,F=grid(G,closed=True); N=normals(V,F)
    if np.sum(N[n:2*n]*(V[n:2*n]-G[1].mean(0)))<0: F=[f[::-1] for f in F]
    if not closed: F+=[tuple(range(n))[::-1],tuple((m-1)*n+j for j in range(n))]
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G.mean(1),axis=0),axis=1))]; uv=np.array([(j/n*2*math.pi*r,s[i]) for i in range(len(G)) for j in range(n)]); part(mat,V,F,uv=uv,uv2=np.c_[np.full(len(V),r),uv[:,1]],ao=False,**kw)
def project_front(T,x,z,off,back=False):
    h=T.ray_cast(Vector((x,.7 if back else -.7,z)),Vector((0,-1 if back else 1,0)))
    return (h[0][1]+(off if back else -off)) if h[0] else None
def patch(T,xs,zs,off,mat,rim=.004,**kw):
    """a piece sewn on the front: placket, pocket; xs[rows,cols], zs[rows,cols]"""
    r,c=xs.shape; G=np.zeros((r,c,3))
    for j in range(r):
        last=None
        for i in range(c):
            y=project_front(T,xs[j,i],zs[j,i],off)
            if y is None: y=last if last is not None else -.12
            last=y; G[j,i]=(xs[j,i],y,zs[j,i])
    V,F=grid(G)
    if normals(V,F)[:,1].mean()>0: F=[f[::-1] for f in F]
    ring=[(0,i) for i in range(c)]+[(j,c-1) for j in range(1,r)]+[(r-1,i) for i in range(c-2,-1,-1)]+[(j,0) for j in range(r-2,0,-1)]; q=[j*c+i for j,i in ring]; B=V[q]+np.array([0,off+.001,0]); n0=len(V); V=np.concatenate([V,B]); m=len(q)
    side=[(q[a],n0+a,n0+(a+1)%m,q[(a+1)%m]) for a in range(m)]
    ctr=G.reshape(-1,3).mean(0)
    if np.sum(normals(V,side)[n0:]*(V[n0:]-ctr))<0: side=[f[::-1] for f in side]
    F=F+side; u=xs-xs.min(); v=zs-zs.min(); d=np.minimum(np.minimum(u,xs.max()-xs),np.minimum(v,zs.max()-zs)).ravel(); part(mat,V,F,uv=np.r_[np.c_[xs.ravel(),zs.ravel()],B[:,[0,2]]],uv2=np.r_[np.c_[d,(xs+zs).ravel()],np.zeros((m,2))],**kw)
# ------------------------------------------------------------------ tops
TOPS=dict(shirt=dict(mat='PC_Shirt',off=.015,sleeve=('up',.78),loose=1.), tee=dict(mat='PC_Tee',off=.010,sleeve=('up',.66),loose=.6),
          blouse=dict(mat='PC_Blouse',off=.0045,sleeve=('up',.55),loose=0.), kameez=dict(mat='PC_Kameez',off=.010,sleeve=('fore',.55),loose=.5), kurti=dict(mat='PC_Kameez',off=.010,sleeve=('up',.82),loose=.5))
def top(kind):
    cf=TOPS[kind]; mat=cf['mat']; tuck=C.get('tuck',False); long_=kind in('kameez','kurti')
    hem={'shirt':WAIST-.035 if tuck else HIP-.035,'tee':HIP-.015,'blouse':UNDERBUST-.035,'kameez':KNEE+.03,'kurti':HIP-.20}[kind]
    N=normals(bV,bF); z=bV[:,2]; a=bArm; off=cf['off']*(1+cf['loose']*.55*sm(UNDERBUST+.08,WAIST-.02,z)*(1-a)); off=np.where(a>.5,cf['off']*.72,off)
    if tuck: off=np.where(z<WAIST+.02,np.minimum(off,.005),off)
    Nh=normals(hV,hF); V1=bV+N*off[:,None]; V2=hV+Nh*np.where(hV[:,2]<NECK[2]+.02,cf['off']*.6,.002)[:,None]
    L=[(V1,bF),(V2,hF)]
    if long_ or (kind in('shirt','tee') and not tuck):
        pts=[]
        for zz in np.linspace(HIP+.09,hem-.02,10):
            c,r=profile(zz,48,cf['off']*(1.15 if not long_ else 1.)+(0 if not long_ else .012*sm(HIP,hem,zz)))
            d=dirs(np.linspace(-math.pi,math.pi,48,endpoint=False)); p=np.c_[d[:,:2]*r[:,None]+c,np.full(48,zz)]; pts.append(p)
        if long_:   # one common skirt: each level at least as wide as the one above it
            for i in range(1,len(pts)):
                c0,c1=pts[i-1][:,:2].mean(0),pts[i][:,:2].mean(0); r0=np.linalg.norm(pts[i-1][:,:2]-c0,axis=1); d=pts[i][:,:2]-c1; r1=np.linalg.norm(d,axis=1); pts[i][:,:2]=c1+d*(np.maximum(r1,r0*.995)/r1)[:,None]
        L.append(hull(np.concatenate(pts)))
    V,F=voxel(L,.010,7); say(kind,'solid',len(V))
    # sleeves
    sl=UPL*cf['sleeve'][1] if cf['sleeve'][0]=='up' else UPL+FOL*cf['sleeve'][1]
    for s,g in(('l',1),('r',-1)):
        def dist(P,s=s,g=g):
            l,q=arm_param(P,s); m=(q<.12)&(P[:,0]*g>SHX*.98)&(l>.06); return np.where(m,l-sl,-1.)
        V,F=cut(V,F,dist)
    V,F=big(V,F); V,F=cut(V,F,lambda P:hem-P[:,2]); V,F=big(V,F)
    # neck opening
    ring=dV[(np.abs(dV[:,2]-(NECK[2]+.032))<.012)&(np.abs(dV[:,0])<.10)]; na=max(ring[:,0].max(),.052); y0,y1=ring[:,1].min(),ring[:,1].max(); yn=(y0+y1)/2; nb=(y1-y0)/2
    aw,bf,dz_f,dz_b={'shirt':(na+.017,nb+.017,.030,-.004),'tee':(na+.020,nb+.020,.055,.008),'blouse':(na+.040,nb+.035,.115,.050),'kameez':(na+.034,nb+.030,.100,.030),'kurti':(na+.030,nb+.028,.090,.022)}[kind]
    def neck(P):
        t=np.clip((P[:,1]-(yn-bf))/(2*bf),0,1); zc=NECK[2]-dz_f+(dz_f-dz_b)*t
        e=1-np.sqrt((P[:,0]/aw)**2+((P[:,1]-yn)/np.where(P[:,1]<yn,bf+.012,bf))**2); d=np.minimum(e*.08,P[:,2]-zc)
        return np.where(P[:,2]>NECK[2]+.055,.05,d)
    V,F=cut(V,F,neck); V,F=big(V,F); ring0=None; zfr=None
    if kind=='shirt':   # the collar line, then the V of the open top button
        q=max((q for q in loops(F) if V[q].mean(0)[2]>CLAV-.08 and abs(V[q].mean(0)[0])<.1),key=len); ring0=V[q].copy(); fr=ring0[(ring0[:,1]<yn)&(np.abs(ring0[:,0])<.02)]; zfr=float(fr[:,2].mean())
        V,F=cut(V,F,lambda P:np.where((P[:,1]<yn-.02)&(P[:,2]<zfr+.03),np.minimum(.019*np.clip((P[:,2]-(zfr-.048))/.048,-1,1.2)-np.abs(P[:,0]),P[:,2]-(zfr-.048)),-1.)); V,F=big(V,F)
    if long_:   # side slits
        sz=HIP+.0
        V,F=cut(V,F,lambda P:np.where(np.abs(P[:,0])>.08,np.minimum(.006-np.abs(P[:,1]-AXY),sz-P[:,2]),-1.))
        V,F=big(V,F)
    for q in loops(F):   # pinholes where arm and side touched
        if len(q)<36 and not(V[q].mean(0)[2]>CLAV-.08 and abs(V[q].mean(0)[0])<.1): F=list(F)+[tuple(q[::-1])]
    V=smooth_edges(V,F,10); E=nbr(len(V),F); LP=loops(F); say(kind,'cut',len(V),'rings',[len(q) for q in LP[:6]])
    pin=np.zeros(len(V))
    for q in LP:
        c=V[q].mean(0)
        if c[2]>CLAV-.06 and abs(c[0])<.1: pin[q]=1.                                  # neck
    l=np.minimum(arm_param(V,'l')[0],99); Nn=normals(V,F)
    pin=np.maximum(pin,sm(CLAV-.035,CLAV+.01,V[:,2])*.6*(np.abs(V[:,0])<SHX+.02))    # lies on the shoulders
    if kind=='blouse': X=V
    else:
        rib=np.zeros(len(V)); aw_=weights(V,3,E)[:,ARMB].sum(1); rib=np.maximum(sm(.2,.6,aw_)*.55,sm(CLAV-.12,CLAV,V[:,2]))
        if tuck: rib=np.maximum(rib,sm(WAIST+.05,WAIST,V[:,2])); pin=np.maximum(pin,(V[:,2]<WAIST-.005)*1.)
        else: pin=np.maximum(pin,.06)
        X=simulate(V,F,pin,rib,34,.036 if cf['loose']>=1 else .03,.35,14,1.2 if kind!='shirt' else 6.,kind,goal=1.)
        X=lap(X,E,7 if kind=='shirt' else 5 if kind!='blouse' else 2,.5,np.concatenate([np.array(q) for q in LP]))
    X=push_out(X,dT,np.where(tuck&(X[:,2]<WAIST+.02),.0035,.005) if kind!='blouse' else .0035)
    return X,F,dict(hem=hem,sl=sl,yn=yn,aw=aw,bf=bf,zf=NECK[2]-dz_f if zfr is None else zfr-.048,mat=mat,kind=kind,ring=ring0,zfr=zfr)
def seams_top(V,F):
    """distance to the nearest sewn line: arm holes, sides, shoulders, open edges"""
    S=edge_dist(V,F); A=V[:,2].copy()
    for s in'lr':
        n=(EL[s]-SH[s])/UPL; l,q=arm_param(V,s); d=np.where(q<.13,np.abs((V-SH[s]-n*.035)@n),9.); k=d<S; S[k]=d[k]; A[k]=(np.arctan2(V[:,1]-SH[s][1],V[:,2]-SH[s][2])*.08)[k]
    side=np.where((V[:,2]<CLAV-.10)&(np.abs(V[:,0])>.07),np.abs(V[:,1]-AXY),9.); k=side<S; S[k]=side[k]; A[k]=V[k,2]
    sho=np.where(V[:,2]>CLAV-.04,np.abs(V[:,1]-.012),9.); k=sho<S; S[k]=sho[k]; A[k]=V[k,0]
    return np.c_[S,A]
def finish_top(X,F,I):
    kind,mat=I['kind'],I['mat']; long_=kind in('kameez','kurti'); budget=dict(shirt=5800 if not C.get('towel') else 5200,tee=7600,blouse=3400,kameez=5800,kurti=6200)[kind]
    V,F2,_=decimate(X,F,budget); V=push_out(V,dT,.0075 if long_ else .004 if kind!='blouse' else .003,mask=V[:,2]>(WAIST+.02 if C.get('tuck') else 0)); V=smooth_edges(V,F2,3); E=nbr(len(V),F2)
    W=weights(V,10,E,skirt=1. if long_ else None)
    part(mat,V,F2,W=W,uv=cloth_uv(V,F2,'top'),uv2=seams_top(V,F2))
    edge=('PC_Border' if kind in('blouse','kameez') else mat)
    for q in loops(F2):
        c=V[q].mean(0); isneck=c[2]>CLAV-.08 and abs(c[0])<.1
        U,Fh=hem_strip(V,F2,q,depth=.011 if not isneck else .008); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V[q],axis=0),axis=1))]; uv=np.array([(t[i],j*.007) for j in range(3) for i in range(len(q))])
        part(mat,U,Fh,W=np.concatenate([W[q]]*3),uv=uv,uv2=np.c_[np.zeros(len(U)),uv[:,0]],ao=False,shade=.9)
        if (edge=='PC_Border' or isneck) and len(q)>10:     # a raised border / neck band along the edge
            N=normals(V,F2)[q]; P=V[q]+N*.0012;
            for _ in range(3): P=(np.roll(P,1,0)+np.roll(P,-1,0)+2*P)/4
            P=even(P,min(len(q),64),True); tube(P,.0042 if edge=='PC_Border' else .0036,edge,4,closed=True,flat=.6,it=2,noarm=False,skirt=1. if long_ and c[2]<HIP else None)
    return surf(V,F2),V,F2
def shirt_details(T,V,F,I):
    mat=I['mat']; yn=I['yn']; zfr=I['zfr']; R=I['ring']; up=np.array([0,0,1.])
    a=np.arctan2(R[:,0],-(R[:,1]-yn)); o=np.argsort(a); a=a[o]; R=R[o]
    m=65; th=np.linspace(.17,2*math.pi-.17,m); P=np.stack([np.interp((th+math.pi)%(2*math.pi)-math.pi,a,R[:,k],period=2*math.pi) for k in range(3)],1)
    for _ in range(8): P[1:-1]=(P[:-2]+P[2:]+2*P[1:-1])/4
    front=np.minimum(th,2*math.pi-th)                                  # angle away from the middle of the front
    P[:,2]-=.016*(1-sm(.17,.85,front))                                  # the open collar drops into the V
    out=P-[0,yn,0]; out[:,2]=0; out/=np.linalg.norm(out,axis=1,keepdims=True)
    rad=np.linalg.norm(P[:,:2]-[0,yn],axis=1); h=np.interp(front,[.17,.9,1.8,math.pi],[.010,.022,.029,.030])
    top=np.zeros((m,3))
    for i in range(m):   # the stand rises to about 1 cm from the neck
        z=P[i,2]+h[i]; o_=Vector((out[i,0]*.3,yn+out[i,1]*.3,z)); hit=dT.ray_cast(o_,Vector((-out[i,0],-out[i,1],0)),.3)
        rs=math.hypot(hit[0][0],hit[0][1]-yn) if hit[0] else rad[i]-.016
        rr=min(max(rs+.008,rad[i]-.022),rad[i]+.002); top[i]=(out[i,0]*rr,yn+out[i,1]*rr,z)
    for _ in range(4): top[1:-1]=(top[:-2]+top[2:]+2*top[1:-1])/4
    fold=top+out*.006+up*.0015
    # the leaf: about 4.5 cm at the back, 7 cm points near the middle of the front
    w=(1-sm(.2,1.35,front))[:,None]; L=np.interp(front,[.17,.5,1.2,2.2,math.pi],[.070,.060,.047,.045,.045])[:,None]
    side=np.sign(P[:,:1])*np.array([[1.,0,0]])
    dr=(out*.72-up*.69)*(1-w)+(side*.30+np.array([0,-.25,0])-up*.92)*w; dr/=np.linalg.norm(dr,axis=1,keepdims=True)
    end=fold+dr*L
    def lay(Q,off,reach):
        Q=Q.copy()
        for i,q in enumerate(Q):
            c,n,f,l=T.find_nearest(Vector(q),reach)
            if c is not None: Q[i]=np.array(c+n*off)
        return Q
    end=lay(end,.0048,.06); mid=push_out((fold+end)/2+out*.004+up*.002,T,.007); end=push_out(end,dT,.006); mid=push_out(mid,dT,.008)
    for q in(mid,end):
        for _ in range(2): q[1:-1]=(q[:-2]+q[2:]+2*q[1:-1])/4
    G=np.stack([P-out*.0008,(P+top)/2,top,fold,mid,end]); Vc,Fc=grid(G)
    n=normals(Vc,Fc)
    if np.sum(n[4*m:5*m]*(out+up))<0: Fc=[f[::-1] for f in Fc]
    n=normals(Vc,Fc); Vu=Vc-n*.0022; nv=len(Vc); V2=np.concatenate([Vc,Vu]); F2=Fc+[tuple(i+nv for i in f[::-1]) for f in Fc]
    rows=len(G); rim=[i for i in range(m)]+[j*m+m-1 for j in range(1,rows)]+[(rows-1)*m+i for i in range(m-2,-1,-1)]+[j*m for j in range(rows-2,0,-1)]
    F2+=[(rim[a_],rim[(a_+1)%len(rim)],rim[(a_+1)%len(rim)]+nv,rim[a_]+nv) for a_ in range(len(rim))]
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; vv=[0,.015,.03,.038,.065,.095]; uv=np.array([(s[i],vv[j]) for j in range(rows) for i in range(m)]); uv=np.concatenate([uv,uv])
    d=np.array([min(min(j,rows-1-j)*.014,min(s[i],s[-1]-s[i])) for j in range(rows) for i in range(m)]); part(mat,V2,F2,uv=uv,uv2=np.c_[np.r_[d,d],uv[:,0]],it=3,ao=True)
    # placket with buttons
    ztop=I['zf']+.004; zbot=(WAIST+.012 if C.get('tuck') else I['hem']+.004); n=40; zs=np.linspace(zbot,ztop,n); xs=np.tile(np.linspace(-.016,.016,3),(n,1)); patch(T,xs,np.repeat(zs[:,None],3,1),.0028,mat,it=8)
    for z in np.arange(ztop-.014,zbot+.03,-.085*K):
        y=project_front(T,0,z,.0028)
        if y is None: continue
        a=np.linspace(0,2*math.pi,9)[:-1]; Vb=np.array([(0,y-.0032,z)]+[(.0062*math.cos(q),y-.0022,z+.0062*math.sin(q)) for q in a]+[(.0064*math.cos(q),y+.0004,z+.0064*math.sin(q)) for q in a])
        Fb=[(0,1+i,1+(i+1)%8) for i in range(8)]+[(1+i,9+i,9+(i+1)%8,1+(i+1)%8) for i in range(8)]
        if normals(Vb,Fb)[0][1]>0: Fb=[f[::-1] for f in Fb]
        W=np.repeat(weights(np.array([[0,y,z]]),0),17,0); part('PC_Button',Vb,Fb,W=W,uv=Vb[:,[0,2]],uv2=np.zeros((17,2)),ao=False)
    # breast pocket on the wearer's left
    r,cc=14,12; u=np.linspace(0,1,cc); v=np.linspace(0,1,r); w=.098*K; z0=UNDERBUST+.035; X=np.tile(.048*K+u*w,(r,1)); Z=z0+v[:,None]*.112*K-(1-v[:,None])**3*(1-np.abs(u*2-1))[None,:]*.014; patch(T,X,Z,.0026,mat,it=8)
# ------------------------------------------------------------------ trousers, jeans, leggings
def trousers(kind,topz):
    mat=dict(trousers='PC_Trousers',jeans='PC_Trousers',leggings='PC_Leggings')[kind]
    N=normals(bV,bF); z=bV[:,2]; Z=[0,ANK,ANK+.17,KNEE,KNEE+.22,HIP-.04,HIP+.15]
    O=dict(trousers=[.022,.022,.019,.016,.011,.009,.007],jeans=[.018,.018,.015,.014,.010,.008,.007],leggings=[.003,.003,.003,.004,.004,.004,.004])[kind]
    off=np.interp(z,Z,O); off=np.where(bArm>.05,.002,off); V1=bV+N*off[:,None]; hem=ANK-.008; straight=kind!='leggings'; LEG={}
    L=[]
    if straight:   # from the knee down the leg is a plain tube, hem about 21 cm when laid flat
        for q,g in(('l',1),('r',-1)):
            def slice_(zz):
                p=bV[(np.abs(bV[:,2]-zz)<.022)&(bV[:,0]*g>0)&(bLeg>.5)]; c=(p.max(0)+p.min(0))[:2]/2; return c,np.percentile(np.linalg.norm(p[:,:2]-c,axis=1),96)
            ck,rk=slice_(KNEE); ca,ra=slice_(ANK+.06); Rk=rk+(.013 if kind=='trousers' else .009); Rh=max(.067 if kind=='trousers' else .064,ra+.012); Rk=max(Rk,Rh+.004)
            axis=lambda zz,ck=ck,ca=ca:ca+(ck-ca)*np.clip((np.asarray(zz)-ANK)/(KNEE-ANK),-.1,1.25)[...,None]; radius=lambda zz,Rk=Rk,Rh=Rh:Rh+(Rk-Rh)*np.clip((np.asarray(zz)-ANK)/(KNEE-ANK),0,1.0)
            LEG[q]=(axis,radius)
            k=(bV[:,2]<KNEE+.01)&(bV[:,0]*g>0)&(bLeg>.5); d=V1[k,:2]-axis(bV[k,2]); l=np.linalg.norm(d,axis=1); lim=radius(bV[k,2])-.004; V1[k,:2]=axis(bV[k,2])+d*(np.minimum(l,lim)/np.maximum(l,1e-6))[:,None]
            a=np.linspace(0,2*math.pi,48,endpoint=False); P=[]
            for zz,sh in((ANK-.07,0),(KNEE-.05,0),(KNEE+.08,.008)): P.append(np.c_[axis(zz)+np.stack([np.cos(a),np.sin(a)],1)*(radius(zz)-sh),np.full(48,zz)])
            L.append(hull(np.concatenate(P)))
    L+=[(V1,bF),(hV,hF)]
    if kind!='leggings':   # bridge the seat and crotch so the cloth does not creep into every hollow
        pts=[]
        for zz in np.linspace(HIP-.03,HIP+.09,5): c,r=profile(zz,32,.006); d=dirs(np.linspace(-math.pi,math.pi,32,endpoint=False)); pts.append(np.c_[d[:,:2]*r[:,None]*[.97,.93]+c,np.full(32,zz)])
        L.append(hull(np.concatenate(pts)))
    V,F=voxel(L,.0095 if kind!='leggings' else .0085,6); V,F=cut(V,F,lambda P:P[:,2]-topz); V,F=big(V,F)
    V,F=cut(V,F,lambda P:hem+(.014*np.clip((P[:,1]-hd('foot_l')[1])/.067,-1,1)*-1 if straight else -.0)-P[:,2]); V,F=big(V,F); V=smooth_edges(V,F,8); E=nbr(len(V),F); LP=loops(F); say(kind,len(V),[len(q) for q in LP[:4]])
    B=np.concatenate([np.array(q) for q in LP])
    if kind!='leggings':
        pin=np.full(len(V),.04); pin[B]=1.; pin=np.maximum(pin,sm(HIP-.02,HIP+.08,V[:,2])*.7); pin=np.maximum(pin,sm(KNEE+.22,KNEE-.04,V[:,2])); rib=np.maximum(np.clip(1-edge_dist(V,F)/.03,0,1),sm(HIP-.2,HIP,V[:,2])*.7); rib=np.maximum(rib,sm(KNEE+.25,KNEE,V[:,2]))
        X=simulate(V,F,pin,rib,32,.028 if kind=='trousers' else .024,.4,30,5.,kind); X=lap(X,E,3,.45,B); ww=(sm(KNEE-.20,KNEE-.04,X[:,2])*sm(KNEE+.30,KNEE+.12,X[:,2]))[:,None]; X=X+(lap(X,E,40,.6,B)-X)*ww; X=push_out(X,dT,.004)
        for q,g in(('l',1),('r',-1)):   # one soft break where the hem rests on the foot
            axis,radius=LEG[q]; k=(X[:,0]*g>0)&(X[:,2]<ANK+.16); d=X[k,:2]-axis(X[k,2]); l=np.maximum(np.linalg.norm(d,axis=1),1e-6); fr=np.clip(-d[:,1]/l,0,1); side=np.arctan2(d[:,0]*g,-d[:,1])
            hh=X[k,2]-ANK-.008*np.sin(side); br=(.008*np.exp(-((hh-.040)/.022)**2)-.006*np.exp(-((hh-.078)/.022)**2))*(.1+.9*fr)
            X[k,:2]+=d/l[:,None]*br[:,None]
    else:
        X=V.copy(); Nn=normals(X,F)
        a=np.arctan2(X[:,0]-np.sign(X[:,0])*abs(hd('foot_l')[0]),-(X[:,1]-hd('foot_l')[1])); h=X[:,2]-ANK; w=np.exp(-((h-.055)/.055)**2)
        X+=Nn*(.0048*w*np.maximum(np.sin(h*2*math.pi/.028+1.6*np.sin(a*2)),-.3))[:,None]
    X=push_out(X,dT,.0032 if kind!='leggings' else .0045)
    V2,F2,_=decimate(X,F,dict(trousers=5000,jeans=5400,leggings=3600)[kind]); V2=smooth_edges(push_out(V2,dT,.0028 if kind!='leggings' else .004),F2,3); E=nbr(len(V2),F2); W=weights(V2,8,E)
    # sewn lines: outer and inner leg seam, middle seam, hems
    S=edge_dist(V2,F2); A=V2[:,2].copy(); s=np.where(V2[:,0]>0,'l','r')
    for q,g in(('l',1),('r',-1)):
        a,b=hd('thigh_'+q),hd('foot_'+q); t=np.clip((V2[:,2]-b[2])/(a[2]-b[2]),0,1); cy=b[1]+(a[1]-b[1])*t; d=np.where((s==q)&(V2[:,2]<HIP+.12),np.abs(V2[:,1]-cy),9.); S=np.minimum(S,d)
    S=np.minimum(S,np.where(V2[:,2]>HIP-.08,np.abs(V2[:,0]),9.))
    if C['top'] in('kameez','kurti'):   # under the long top the cloth lies close, so nothing comes through
        for i,v in enumerate(V2):
            if v[2]>I['hem']+.04:
                c,n,f,l=dT.find_nearest(Vector(v))
                if (Vector(v)-c).dot(n)>.0032: V2[i]=np.array(c+n*.0032)
    part(mat,V2,F2,W=W,uv=cloth_uv(V2,F2,'legs'),uv2=np.c_[S,A])
    hems(mat,V2,F2,W,thick=.0035 if kind!='leggings' else .0022)
    return surf(V2,F2),V2,F2
def belt(T,z):
    th=np.linspace(-math.pi,math.pi,97)[:-1]; R=[]
    for zz,off in((z-.038,.0025),(z-.038,.0065),(z-.003,.0065),(z-.003,.0025)):
        d=dirs(th); ring=[]
        for k,dd in enumerate(d):
            o=Vector((0,AXY,zz)); best=None; p=o
            for _ in range(5):
                h=T.ray_cast(p+Vector(dd)*1e-4,Vector(dd),.5)
                if h[0] is None: break
                best=h[0]; p=h[0]
                if (p-o).length>.28: break
            if best is None: c,r=profile(zz,96,.012); best=Vector((dd[0]*r[k]+c[0],dd[1]*r[k]+c[1],zz))
            ring.append(np.array(best+Vector(dd)*off))
        R.append(np.array(ring))
    V,F=grid(np.stack(R),closed=True); F=facing_out(V,F,lambda P:np.c_[np.zeros(len(P)),np.full(len(P),AXY),P[:,2]])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R[1],axis=0),axis=1))]; uv=np.array([(s[i],j*.012) for j in range(4) for i in range(96)]); part('PC_Belt',V,F,uv=uv,uv2=np.c_[np.tile([0,.004,.004,0],(96,1)).T.ravel(),uv[:,0]],it=4)
    i=48; y=R[1][i][1]-.002; zc=z-.0205; q=[(-.026,zc-.022),(.026,zc-.022),(.026,zc+.022),(-.026,zc+.022)]; q2=[(-.017,zc-.014),(.017,zc-.014),(.017,zc+.014),(-.017,zc+.014)]
    Vb=np.array([(x,y-.004,h) for x,h in q]+[(x,y-.004,h) for x,h in q2]+[(x,y+.003,h) for x,h in q]); Fb=[(k,(k+1)%4,(k+1)%4+4,k+4) for k in range(4)]+[(k,k+8,(k+1)%4+8,(k+1)%4) for k in range(4)]
    if normals(Vb,Fb[:4])[0][1]>0: Fb=[f[::-1] for f in Fb]
    part('PC_Button',Vb,Fb,W=np.repeat(weights(np.array([[0,y,zc]]),0),12,0),uv=Vb[:,[0,2]],uv2=np.zeros((12,2)),ao=False)
# ------------------------------------------------------------------ wrapped skirts: mundu, saree
def wrap(kind):
    """a wrapped cloth from the waist to the ankles"""
    loose=C.get('loose',0.); sar=kind=='saree'; topz=WAIST+.012 if sar else min(WAIST-.035,I['hem']+.07); botz=ANK-.025
    nc,nr=168,44; th=np.linspace(-math.pi,math.pi,nc,endpoint=False); d=dirs(th); zs=np.linspace(topz,botz,nr); G=np.zeros((nr,nc,3)); prev=None
    cen=[]; rad=[]
    for j,z in enumerate(zs):
        t=(topz-z)/(topz-botz); c,r=profile(z,nc,.009+.006*loose+(.004 if not sar else 0))
        c2,rh=profile(HIP-.02,nc,.012+.006*loose)
        cyl=rh*(1-(.13 if not sar else .10-.05*loose)*sm(.2,1,t))              # hangs from the hips, narrows a little
        k=sm(topz-.02,HIP-.02,z) if z>HIP-.02 else 1.
        r=np.maximum(r,cyl*k*(1 if z<HIP+.02 else .9)); c=c*(1-sm(.1,.6,t))+c2*sm(.1,.6,t)
        cen.append(c); rad.append(r)
    rad=np.array(rad); cen=np.array(cen)
    for _ in range(5): rad[1:-1]=np.maximum(rad[1:-1],(rad[:-2]+rad[2:]+2*rad[1:-1])/4)
    for j,z in enumerate(zs):
        t=(topz-z)/(topz-botz); r=rad[j].copy()
        if sar:   # front pleats, a little to the left of the middle
            a=th-.08; win=np.exp(-(a/.42)**4); tri=np.abs(((a*7.2/ .84*.5)%1)*2-1); r+=win*(tri-.3)*(.008+.026*sm(.02,.8,t))
            r+=(1-win)*sm(.15,1,t)*(.006+.004*loose)*np.sin(th*9+1.3*np.sin(th*3))
        else: r+=sm(.1,1,t)*(.0055*np.sin(th*11+2*np.sin(th*2))+.003*np.sin(th*23))
        G[j,:,:2]=cen[j]+d[:,:2]*r[:,None]; G[j,:,2]=z
    V,F=grid(G,closed=True,flip=False); F=facing_out(V,F,lambda P:np.c_[np.zeros(len(P)),np.full(len(P),AXY),P[:,2]])
    pin=np.full(len(V),.035); pin[:nc*3]=1.; pin[nc*3:nc*8]=np.linspace(.6,.06,5).repeat(nc); rib=np.zeros(len(V))
    X=simulate(V,F,pin,rib,30,.015+.02*loose,.4,18,1.5,kind,goal=1.)
    E=nbr(len(V),F); bot=np.arange(nc*(nr-1),nc*nr); X[bot,2]=X[bot,2]*.3+botz*.7; X=lap(X,E,1,.3,np.arange(nc)); X=push_out(X,dT,.006)
    return X,F,nc,nr,th,topz,botz
def finish_wrap(X,F,nc,nr,th,topz,botz,kind):
    mat='PC_Saree' if kind=='saree' else 'PC_Mundu'; G=X.reshape(nr,nc,3); plain=C.get('plain',False)
    def outward(P,dist): q=P.copy(); n=q[...,:2]-[0,AXY]; n/=np.linalg.norm(n,axis=-1,keepdims=True); q[...,:2]+=n*(np.asarray(dist)[...,None] if np.ndim(dist) else dist); return q
    # border: its own rows along the bottom hem, a little proud of the cloth
    zrow=np.linspace(0,1,nr)*(topz-botz); bw=(.028 if plain else .040) if kind=='saree' else .022
    def resample(G,rows_z): s=np.linspace(0,topz-botz,G.shape[0]); return np.stack([np.stack([np.interp(rows_z,s,G[:,i,k]) for k in range(3)],1) for i in range(G.shape[1])],1)
    H=topz-botz; rz=np.r_[np.linspace(0,H-bw-.014,33),H-bw,H-bw+.001,H-.012,H-.0005,H]; R=resample(G,rz); R[-4:-1]=outward(R[-4:-1],.0016)
    U=outward(R[-1:],-.0065); D2=outward(resample(G,np.array([H-.035])),-.008); Q=np.concatenate([R,U,D2])
    V,Fq=grid(Q,closed=True); Fq=facing_out(V[:nc*len(rz)],Fq[:nc*(len(rz)-1)],lambda P:np.c_[np.zeros(len(P)),np.full(len(P),AXY),P[:,2]]) , Fq
    Fa,Fb=Fq; flip=Fa[0]!=Fb[0]; F2=[f[::-1] for f in Fb] if flip else Fb
    nrow=len(Q); mi=np.array([1 if 34<=f//nc<len(rz)-1 else 0 for f in range(len(F2))])
    V2,F3,mi2=decimate(V,F2,5200 if kind=='saree' else 4600,mi); V2=push_out(V2,dT,.004); E=nbr(len(V2),F3); W=weights(V2,8,E,noarm=True,skirt=1.)
    uv=cloth_uv(V2,F3,'wrap'); d=np.minimum(V2[:,2]-botz,topz-V2[:,2]); a=np.arctan2(V2[:,0],-(V2[:,1]-AXY))
    part([mat,'PC_Border'],V2,F3,mi2,W=W,uv=uv,uv2=np.c_[np.maximum(d,0),a*.17])
    top_q=G[0]
    if kind=='saree': tube(outward(top_q,.001),.0035,mat,4,closed=True,flat=1.8,it=4,noarm=True)     # rolled top
    T=surf(V2,F3)
    if kind=='mundu':   # the outer end of the cloth: a flap whose edge falls down the front, to the wearer's right
        i0=int(np.argmin(np.abs(th-(-.42)))); i1=int(np.argmin(np.abs(th-.50)))
        R2=resample(G[:,i0:i1+1],rz[:-1]); ncol=R2.shape[1]; fl=np.linspace(1,0,ncol)**.7
        for i in range(ncol): R2[:,i]=outward(R2[:,i],.0042+.0045*fl[i]+.002*np.sin(np.linspace(0,7,len(R2)))*fl[i])
        R2[:,:,2]=np.minimum(R2[:,:,2],topz)
        for _ in range(2): R2[1:-1]=(R2[:-2]+R2[2:]+2*R2[1:-1])/4
        cols=np.r_[0,.0001+.021/ .9*np.array([0,.5,1.]),np.linspace(.07,1,14)]
        s=np.linspace(0,1,ncol); R3=np.stack([np.stack([np.interp(cols,s,R2[j,:,k]) for k in range(3)],1) for j in range(len(R2))])
        V3,F4=grid(R3); c=R3.shape[1]; F4=facing_out(V3,F4,lambda P:np.c_[np.zeros(len(P)),np.full(len(P),AXY),P[:,2]])
        mi3=np.array([1 if (f%(c-1))<3 or f//(c-1)>=33 else 0 for f in range(len(F4))])
        W3=weights(V3,6,nbr(len(V3),F4),noarm=True,skirt=1.); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R3[len(R3)//2],axis=0),axis=1))]
        uv3=np.array([(u[i]-.07,R3[j,i,2]) for j in range(len(R3)) for i in range(c)]); d3=np.array([min(u[i],R3[j,i,2]-botz) for j in range(len(R3)) for i in range(c)])
        part([mat,'PC_Border'],V3,F4,mi3,W=W3,uv=uv3,uv2=np.c_[np.maximum(d3,0),uv3[:,1]])
        edge=outward(R3[:,0],-.003); Ve,Fe=grid(np.stack([edge,R3[:,0]],1)); part('PC_Border',Ve,Fe+[f[::-1] for f in Fe],noarm=True,skirt=1.,ao=False)
        T=surf(np.concatenate([V2,V3]),list(F3)+[tuple(i+len(V2) for i in f) for f in F4]); return T,np.concatenate([V2,V3]),list(F3)+[tuple(i+len(V2) for i in f) for f in F4]
    return T,V2,list(F3)
# ------------------------------------------------------------------ loose lengths: pallu, dupatta, towel
def ribbon(name,mat,ctrl,width,under,n=70,m=17,pleat=(0,0),side=None,border=.028,pins=(),off=.012,sim=True,frames=26):
    """a length of cloth laid along the control points over the dressed body, then left to fall. width/pleat: values at the control points"""
    ctrl=np.array(ctrl,float); P=spline(ctrl,n); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    cs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ctrl,axis=0),axis=1))]; cs=cs/cs[-1]*s[-1]; wd=np.interp(s,cs,width); pl=np.interp(s,cs,pleat if len(pleat)==len(ctrl) else np.zeros(len(ctrl)))
    UT=surf(np.concatenate([dV]+[v for v,_ in under]),dF+sum([[tuple(i+o for i in f) for f in F] for (_,F),o in zip(under,np.cumsum([len(dV)]+[len(v) for v,_ in under[:-1]]))],[]))
    side=np.array(side,float)          # across direction at each control point
    sd=np.stack([np.interp(s,cs,side[:,k]) for k in range(3)],1)
    u=np.linspace(-.5,.5,m); G=np.zeros((n,m,3))
    for j in range(n):
        t=P[min(j+1,n-1)]-P[max(j-1,0)]; t/=np.linalg.norm(t); a=sd[j]-t*(sd[j]@t); a/=np.linalg.norm(a)
        for i in range(m): G[j,i]=P[j]+a*u[i]*wd[j]
    V,F=grid(G)
    V=push_out(V,UT,off,.12); E=nbr(len(V),F); V=lap(V,E,3,.4); V=push_out(V,UT,off,.12)
    N=normals(V,F)
    centre=np.c_[np.zeros(len(V)),np.full(len(V),AXY),V[:,2]]
    if np.sum(N*(V-centre))<0: F=[f[::-1] for f in F]; N=-N
    fold=np.array([pl[j]*(abs(((u[i]+.5)*5)%1*2-1)-.25) for j in range(n) for i in range(m)]); V=V+N*fold[:,None]
    pin=np.zeros(len(V))
    for j in range(n):
        for a,b,w in pins:
            if a<=s[j]/s[-1]<=b: pin[j*m:(j+1)*m]=w
    pin=np.maximum(pin,.05)
    if sim:
        X=simulate(V,F,pin,np.zeros(len(V)),frames,0.,.25,20,.6,name,goal=.6,extra=(np.concatenate([v for v,_ in under]),sum([[tuple(i+o for i in f) for f in fl] for (_,fl),o in zip(under,np.cumsum([0]+[len(v) for v,_ in under[:-1]]))],[])))
        X=lap(X,E,1,.3)
        far=float(np.abs(X-V).max())
        if far>.16: say('WARNING',name,'sim moved too far (%.2f), kept the laid shape'%far); X=V
    else: X=V
    X=push_out(X,UT,.0085,.05); G=X.reshape(n,m,3)
    # borders as own columns along both long edges, and both faces with a thin edge
    bu=border/np.maximum(wd,.03)
    R=np.zeros((n,13,3))
    for j in range(n):
        b=min(bu[j],.28); q=np.r_[0,b*.5,b,np.linspace(b,1-b,9)[1:-1],1-b,1-b*.5,1]; q=np.r_[0,b*.5,b,np.linspace(b,1-b,9)[1:-1],1-b,1-b*.5,1]
        for k in range(3): R[j,:,k]=np.interp(q,u+.5,G[j,:,k])
    V,Fo=grid(R); c=R.shape[1]
    if np.sum(normals(V,Fo)*(V-np.c_[np.zeros(len(V)),np.full(len(V),AXY),V[:,2]]))<0: Fo=[f[::-1] for f in Fo]
    N=normals(V,Fo); nv=len(V); V2=np.concatenate([V+N*.0018,V-N*.0012]); rim=list(range(c))+[j*c+c-1 for j in range(1,n)]+[(n-1)*c+i for i in range(c-2,-1,-1)]+[j*c for j in range(n-2,0,-1)]
    F2=Fo+[tuple(i+nv for i in f[::-1]) for f in Fo]+[(rim[a],rim[a]+nv,rim[(a+1)%len(rim)]+nv,rim[(a+1)%len(rim)]) for a in range(len(rim))]
    nf=c-1; mb=np.array([1 if (f%nf<2 or f%nf>=nf-2) else 0 for f in range(len(Fo))]); mi=np.r_[mb,mb,np.ones(len(rim),int)]
    W=weights(V,6,nbr(nv,Fo),noarm=True,skirt=1. if V[:,2].min()<HIP else None); W2=np.concatenate([W,W])
    q=np.linspace(0,1,c); uv=np.array([(q[i]*wd[j],s[j]) for j in range(n) for i in range(c)]); d=np.array([min(min(q[i],1-q[i])*wd[j],s[j],s[-1]-s[j]) for j in range(n) for i in range(c)])
    V2d,F3,mi3=(V2,F2,mi)
    part([mat,'PC_Border'],V2d,F3,mi3,W=W2,uv=np.concatenate([uv,uv]),uv2=np.c_[np.r_[d,d],np.r_[uv[:,1],uv[:,1]]]); PARTS[-1]['double']=nv
    return V,Fo
def skin_at(z,x,front=True,off=.015,under=None):
    T=under or dT; h=T.ray_cast(Vector((x,-.7 if front else .7,z)),Vector((0,1 if front else -1,0)))
    y=h[0][1] if h[0] else AXY+(-.12 if front else .12)
    return np.array([x,y+(-off if front else off),z])
def shoulder_top(x,T):
    h=T.ray_cast(Vector((x,.012,CLAV+.2)),Vector((0,0,-1))); return np.array([x,.012,(h[0][2] if h[0] else CLAV+.02)+.012])
def pallu(TT,SK,TOPm):
    st=surf(np.concatenate([dV,SK[0],TOPm[0]]),dF+[tuple(i+len(dV) for i in f) for f in SK[1]]+[tuple(i+len(dV)+len(SK[0]) for i in f) for f in TOPm[1]])
    x=SHX*.66; loose=C.get('loose',0.); z0=WAIST-.04
    c,r=profile(z0,96,.03)
    ctrl=[np.array([-r[24]*.55,c[1]-r[48]*.9,z0-.02]), skin_at(UNDERBUST-.01,-.055,under=st), skin_at(UNDERBUST+.10,.035,under=st), skin_at(CLAV-.055,x*.82,under=st),
          shoulder_top(x,st), skin_at(CLAV-.07,x*.85,False,under=st), skin_at(UNDERBUST,x*.70,False,under=st), skin_at(HIP+.02,x*.62,False,off=.035,under=st), skin_at(KNEE+.20,x*.60,False,off=.06,under=st)]
    side=[(.6,0,-.8),(.65,0,-.76),(.72,0,-.7),(.9,0,-.45),(1,0,0),(1,0,0),(1,0,0),(1,0,0),(1,0,0)]
    wid=[.14,.25+.03*loose,.27+.03*loose,.20,.135,.19,.25,.30,.33]
    ribbon('pallu','PC_Saree',ctrl,wid,[SK,TOPm],n=62,m=21,pleat=(.012,.010,.011,.015,.016,.015,.012,.008,.006),side=side,border=.022 if C.get('plain') else .034,pins=((0,.08,1.),(.08,.44,.55),(.44,.58,.95),(.58,.75,.1)),off=.011)
def dupatta(TOPm):
    st=surf(np.concatenate([dV,TOPm[0]]),dF+[tuple(i+len(dV) for i in f) for f in TOPm[1]]); x=SHX*.70;
    ctrl=[skin_at(HIP+.02,x*.95,False,off=.035,under=st), skin_at(UNDERBUST,x*.9,False,under=st), shoulder_top(x,st), skin_at(CLAV-.08,x*.72,under=st), skin_at(UNDERBUST+.085,.072,off=.016,under=st), skin_at(UNDERBUST+.062,0,off=.018,under=st),
          skin_at(UNDERBUST+.085,-.072,off=.016,under=st), skin_at(CLAV-.08,-x*.72,under=st), shoulder_top(-x,st), skin_at(UNDERBUST,-x*.9,False,under=st), skin_at(HIP+.02,-x*.95,False,off=.035,under=st)]
    side=[(1,0,0),(1,0,0),(1,0,0),(.8,0,-.6),(.45,0,-.9),(0,0,-1),(-.45,0,-.9),(-.8,0,-.6),(-1,0,0),(-1,0,0),(-1,0,0)]    # turns steadily, never flips
    ctrl[5]=np.array([0,min(ctrl[4][1],ctrl[6][1])-.002,ctrl[5][2]])      # spans the hollow instead of dipping into it
    wid=[.19,.155,.12,.14,.17,.17,.17,.14,.12,.155,.19]
    ribbon('dupatta','PC_Dupatta',ctrl,wid,[TOPm],n=70,m=15,pleat=(.014,.012,.012,.011,.009,.008,.009,.011,.012,.012,.014),side=side,border=.012,pins=((.22,.30,.95),(.70,.78,.95),(.31,.42,.3),(.42,.58,.92),(.58,.69,.3)),off=.010)
def towel(TOPm):
    st=surf(np.concatenate([dV,TOPm[0]]),dF+[tuple(i+len(dV) for i in f) for f in TOPm[1]]); x=SHX*.72
    ctrl=[skin_at(WAIST+.04,x*.75,off=.02,under=st), skin_at(UNDERBUST+.06,x*.80,under=st), skin_at(CLAV-.05,x*.90,under=st), shoulder_top(x,st), skin_at(CLAV-.07,x*.90,False,under=st), skin_at(UNDERBUST+.02,x*.80,False,off=.02,under=st)]
    ribbon('towel','PC_Towel',ctrl,[.17,.155,.13,.12,.15,.17],[TOPm],n=44,m=13,pleat=(.004,.005,.008,.009,.006,.004),side=[(1,0,0)]*6,border=.018,pins=((.42,.62,1.),),off=.009,sim=False)
# ------------------------------------------------------------------ feet: skin, chappals, sandals
SOLE=.017
def raise_feet(V):
    """the foot stands ON the sole: everything near the ground is lifted onto it"""
    V=V.copy(); k=(V[:,2]<ANK+.03)&(np.abs(V[:,0])<.35); z=V[k,2]; V[k,2]=np.maximum(z+SOLE*(1-sm(.012,ANK-.016,z)),SOLE+.0005); return V
def footwear(kind,fV,fF):
    T=surf(fV,fF)
    for s,g in(('l',1),('r',-1)):
        P=bV[(bV[:,2]<.035)&(bV[:,0]*g>0)]; an,ba=hd('foot_'+s),hd('ball_'+s); d=ba-an; d[2]=0; d/=np.linalg.norm(d); sd=np.array([d[1],-d[0],0.])
        if sd[0]*g<0: sd=-sd                                                    # sd points to the outer side
        t=(P-an)@d; q=(P-an)@sd; t0,t1=t.min()-.008,t.max()+.008; n=22; ts=np.linspace(t0,t1,n); lo=[]; hi=[]
        for tt in ts:
            m=np.abs(t-tt)<.012
            if not m.any(): m=np.abs(t-tt)<.025
            lo.append(q[m].min()-.006); hi.append(q[m].max()+.006)
        lo,hi=np.array(lo),np.array(hi)
        for a in(lo,hi): a[1:-1]=(a[:-2]+a[2:]+2*a[1:-1])/4
        md=(lo+hi)/2
        for i,f in((0,.45),(1,.82),(n-2,.85),(n-1,.5)): lo[i]=md[i]+(lo[i]-md[i])*f; hi[i]=md[i]+(hi[i]-md[i])*f
        at=lambda tt,qq,z: an*[1,1,0]+d*tt+sd*qq+np.array([0,0,z])
        out=[(ts[i],hi[i]) for i in range(n)]+[(ts[i],lo[i]) for i in range(n-1,-1,-1)]
        rings=[]
        for z,sh in((0.,.0035),(.0025,.0),(SOLE*.55,.0),(SOLE*.6,.0015),(SOLE-.0025,.0),(SOLE,.003)):
            rings.append(np.array([at(tt,qq-(1 if k<n else -1)*sh,z) for k,(tt,qq) in enumerate(out)]))
        V,F=grid(np.array(rings),closed=True); m=len(out); ctr=at((t0+t1)/2,(lo.mean()+hi.mean())/2,SOLE/2)
        if np.sum(normals(V,F)*(V-ctr))<0: F=[f[::-1] for f in F]
        for r_,up_ in((0,-1),(len(rings)-1,1)):
            for i in range(n-1):
                f=(r_*m+i,r_*m+i+1,r_*m+m-2-i,r_*m+m-1-i); nn=np.cross(V[f[2]]-V[f[0]],V[f[3]]-V[f[1]]); F.append(f if nn[2]*up_>0 else f[::-1])
        W=np.zeros((len(V),len(BL)),np.float32); tt=(V-an)@d; fk=np.clip((tt-(ba-an)@d)/.035+.5,0,1); W[:,BI['ball_'+s]]=fk; W[:,BI['foot_'+s]]=1-fk
        uv=np.c_[(V-an)@sd,tt]; part('PC_Sandal',V,F,W=W,uv=uv,uv2=np.c_[np.full(len(V),.005),tt],ao=False,shade=.8)
        def over(t_,q0,q1,num=14):
            """a strap that goes over the foot from one side of the sole to the other"""
            qs=np.linspace(q0,q1,num); pts=[]
            for k,qq in enumerate(qs):
                p=at(t_,qq,0); h=T.ray_cast(Vector((p[0],p[1],SOLE+.14)),Vector((0,0,-1)))
                z=h[0][2]+.0032 if h[0] and h[0][2]<ANK+.06 else SOLE
                if k in(0,num-1): z=SOLE-.001
                pts.append([p[0],p[1],z])
            pts=np.array(pts)
            for _ in range(2): pts[1:-1,2]=np.maximum(pts[1:-1,2],(pts[:-2,2]+pts[2:,2]+2*pts[1:-1,2])/4)
            return pts
        def side_at(t_,outer): return float(np.interp(t_,ts,hi if outer else lo))+(-.004 if outer else .004)
        def strap(pts,w,th=.0028,axis=None):
            pts=even(pts,len(pts)*1); n_=len(pts); G=[]; G0=pts.mean(0)
            for i,p in enumerate(pts):
                tg=pts[min(i+1,n_-1)]-pts[max(i-1,0)]; tg/=np.linalg.norm(tg); a=np.cross(tg,[0,0,1.]) if abs(tg[2])<.95 else sd.copy()
                ax=d if axis is None else axis; a=ax-tg*(ax@tg); a/=np.linalg.norm(a); up=np.cross(a,tg)
                if axis is None:
                    if up[2]<0: up=-up
                elif up@(p-G0)<0: up=-up
                G.append([p+a*w/2,p+a*w*.35+up*th,p-a*w*.35+up*th,p-a*w/2])
            G=np.array(G); V,F=grid(G,closed=True)
            if np.sum(normals(V,F)*(V-np.repeat(G.mean(1),4,0)))<0: F=[f[::-1] for f in F]
            F+=[(0,1,2,3),tuple((n_-1)*4+j for j in(3,2,1,0))]; tt=(V-an)@d; fk=np.clip((tt-(ba-an)@d)/.035+.5,0,1); W=np.zeros((len(V),len(BL)),np.float32); W[:,BI['ball_'+s]]=fk; W[:,BI['foot_'+s]]=1-fk
            part('PC_Sandal',V,F,W=W,uv=np.c_[tt,V[:,2]],uv2=np.c_[np.full(len(V),.003),tt],ao=False)
        toe=(hd('bigtoe_01_'+s)+hd('indextoe_01_'+s))/2; tp=(toe-an)@d+.004; qp=(toe-an)@sd; L=t1-t0
        if kind=='chappal':                       # two straps from the toe post to the sides
            for outer in(True,False):
                tm=t0+L*.50; q1=side_at(tm,outer); num=14; pts=[]
                for k in range(num):
                    f=k/(num-1); t_=tp+(tm-tp)*f; qq=qp+(q1-qp)*f**.9; p=at(t_,qq,0); h=T.ray_cast(Vector((p[0],p[1],SOLE+.12)),Vector((0,0,-1))); z=h[0][2]+.0025 if h[0] else SOLE+.012
                    if k==0: z=SOLE+.018
                    if k==num-1: z=SOLE-.001
                    pts.append([p[0],p[1],z])
                strap(np.array(pts),.013)
            strap(np.array([at(tp,qp,SOLE-.001),at(tp,qp,SOLE+.008),at(tp,qp,SOLE+.019)]),.006,.0022)
        else:                                     # two bands over the foot and one round the heel
            for t_,w in((t0+L*.69,.024),(t0+L*.50,.020)): strap(over(t_,side_at(t_,False),side_at(t_,True)),w)
            zz=ANK*.60; F3=bV[(np.abs(bV[:,2]-zz)<.012)&(bV[:,0]*g>0)]; c=(F3.max(0)+F3.min(0))/2; tb=float(np.clip((c-an)@d+.03,t0+L*.2,t0+L*.45)); ring=[]
            for a in np.linspace(1.15,2*math.pi-1.15,15):          # round the back of the heel, on the skin
                u=d*math.cos(a)+sd*math.sin(a); o=np.array([c[0],c[1],zz]); h=T.ray_cast(Vector(o+u*.14),Vector(-u),.2); rr=min(max(np.linalg.norm(np.array(h[0])-o),.025),.07) if h[0] else .045
                ring.append(o+u*(rr+.0018))
            strap(np.array([at(tb,side_at(tb,True),SOLE-.001)]+ring+[at(tb,side_at(tb,False),SOLE-.001)]),.012,axis=np.array([0,0,1.]))
def skin(keep):
    """the real skin where the clothes leave it open, with its own UV"""
    me=BM.data; uvl=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uvl); uvl=uvl.reshape(-1,2)
    V=raise_feet(bV); m=bpy.data.meshes.new('skin'); polys=[(p,[bU_inv[v] for v in p.vertices]) for p in me.polygons]; sel=[(p,f) for p,f in polys if all(keep[i] for i in f)]
    use=np.unique(np.concatenate([np.array(f) for _,f in sel])); r=-np.ones(len(V),int); r[use]=np.arange(len(use))
    m.from_pydata([tuple(v) for v in V[use]],[],[[int(r[i]) for i in f] for _,f in sel]); l=m.uv_layers.new(name='u'); l.data.foreach_set('uv',np.concatenate([uvl[list(p.loop_indices)] for p,_ in sel]).ravel())
    o=bpy.data.objects.new('skin',m); sc.collection.objects.link(o); used=np.nonzero(bW[use].sum(0)>0)[0]
    groups={int(j):o.vertex_groups.new(name=BL[j]) for j in used}
    for k,i in enumerate(use):
        for j in np.nonzero(bW[i]>.004)[0]: groups[int(j)].add([k],float(bW[i,j]),'REPLACE')
    n=sum(len(f)-2 for _,f in sel); return o,n,groups
bU_inv={int(v):i for i,v in enumerate(bU)}
def finish_skin(keep,budget):
    o,n,groups=skin(keep)
    if n>budget: md=o.modifiers.new('d','DECIMATE'); md.ratio=budget/n; md.use_collapse_triangulate=True
    m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
    V=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',V); V=V.reshape(-1,3); F=[tuple(p.vertices) for p in m.polygons]; lu=np.empty(len(m.loops)*2,np.float32); m.uv_layers[0].data.foreach_get('uv',lu); lu=lu.reshape(-1,2); uv=[lu[list(p.loop_indices)].copy() for p in m.polygons]
    gmap={g.index:int(j) for j,g in groups.items()}; W=np.zeros((len(V),len(BL)),np.float32)
    for i,v in enumerate(m.vertices):
        for e in v.groups: W[i,gmap[e.group]]=e.weight
    W/=np.maximum(W.sum(1,keepdims=True),1e-6); bpy.data.meshes.remove(m); bpy.data.objects.remove(o)
    part('PC_Body',V,F,W=W,uv=uv,uv2=np.zeros((len(V),2)),ao=False)
    return surf(V,F),V,F
# ------------------------------------------------------------------ dress this person
TOPm=LOW=None; I=None; low=C['low']; kind=C['top']
X,F,I=top(kind); TT,TV,TF=finish_top(X,F,I); TOPm=(TV,TF)
if kind=='shirt': shirt_details(TT,TV,TF,I)
say('top ready')
if low in('trousers','jeans','leggings'):
    long_=kind in('kameez','kurti'); over=not C.get('tuck',False) and not long_
    topz=WAIST if C.get('tuck') else (I['hem']+.10 if kind=='kurti' else HIP+.035 if long_ else I['hem']+.04)      # under the kurti only the last 10 cm: more of it came through when the hips turn
    LT,LV,LF=trousers(low,topz); LOW=(LV,LF)
    if C.get('belt'): belt(LT,WAIST)
else:
    X,F,nc,nr,th,topz,botz=wrap(low); LT,LV,LF=finish_wrap(X,F,nc,nr,th,topz,botz,low); LOW=(LV,LF)
say('lower ready')
# the upper cloth stays outside the lower one where they overlap
if not C.get('tuck',False) and kind in('shirt','tee'):
    for p in PARTS:
        if p['mats'][0]==I['mat']:
            p['V']=push_out(p['V'],LT,.009 if p['ao'] else .004,.035,mask=p['V'][:,2]<topz-.012)
if low=='saree': pallu(TT,LOW,TOPm)
if C.get('dupatta'): dupatta(TOPm)
if C.get('towel'): towel(TOPm)
say('lengths ready')
# visible skin
keep=np.zeros(len(bV),bool)
for s,g in(('l',1),('r',-1)):
    l,q=arm_param(bV,s); keep|=(l>I['sl']-.05)&(bArm>.4)&(bV[:,0]*g>0)
footz=ANK+.07 if low in('trousers','jeans') else ANK+.015 if low=='leggings' else ANK+.10
keep|=(bV[:,2]<footz)&(bLeg>.5)
if kind=='blouse': keep|=(bV[:,2]>WAIST-.09)&(bV[:,2]<UNDERBUST+.0)&(bArm<.3)
# chest and neck open inside the neck line
keep|=(bV[:,2]>I['zf']-.045)&(((bV[:,0]/(I['aw']+.035))**2+((bV[:,1]-I['yn'])/(I['bf']+.05))**2)<1)
ST_,SV,SF=finish_skin(keep,9000)
footwear(C['feet'],SV,SF); say('feet ready')
# ------------------------------------------------------------------ triangle budget, shade in the folds, export
def tris(p): return sum(len(f)-2 for f in p['F'])
AV=np.concatenate([p['V'] for p in PARTS]); o_=0; AF=[]
for p in PARTS: AF+=[tuple(i+o_ for i in f) for f in p['F']]; o_+=len(p['V'])
AT=surf(AV,AF); g_=(1+5**.5)/2; DR=np.array([[math.sqrt(1-((i+.5)/20-1)**2)*math.cos(2*math.pi*i/g_),math.sqrt(1-((i+.5)/20-1)**2)*math.sin(2*math.pi*i/g_),(i+.5)/20-1] for i in range(40)])
for p in PARTS:
    if not p['ao']: continue
    V=p['V']; N=normals(V,p['F']); ao=np.ones(len(N)); M=(DR@N.T)>.15
    for i,(v,n) in enumerate(zip(V,N)):
        o=Vector(v+n*.0035); idx=np.nonzero(M[:,i])[0]
        ao[i]=sum(1 for k in idx if AT.ray_cast(o,Vector(DR[k]),.11)[0] is None)/max(len(idx),1)
    ao=lap(ao[:,None],nbr(len(ao),p['F']),6)[:,0]; p['col']=p['col']*(.30+.70*np.clip(ao*1.08,0,1))
    if 'double' in p: p['col'][p['double']:]=p['col'][:p['double']]
say('folds shaded')
VV=[];FF=[];WW=[];MI=[];U1=[];U2=[];CC=[];MN=[];o_=0
for p in PARTS:
    for n in p['mats']:
        if n not in MN and (p['mi']==p['mats'].index(n)).any(): MN.append(n)
    VV.append(p['V']); FF+=[tuple(i+o_ for i in f) for f in p['F']]; MI+=[MN.index(p['mats'][k]) for k in p['mi']]; WW.append(p['W']); U1+=p['uv']; U2+=p['uv2']; CC.append(p['col']); o_+=len(p['V'])
VV,WW,CC=[np.concatenate(q) for q in(VV,WW,CC)]
# jeans are trousers of denim: the slot is PC_Trousers for both
name=PID+'_Clothes'; me=bpy.data.meshes.new(name); inv=BA.matrix_world.inverted(); me.from_pydata([tuple(inv@Vector(v)) for v in VV],[],FF)
if len(me.polygons)!=len(FF): say('WARNING faces dropped')
for n in MN:
    m=bpy.data.materials.new(n); me.materials.append(m)
me.polygons.foreach_set('material_index',MI); me.polygons.foreach_set('use_smooth',[True]*len(FF))
for n,U in(('UV0',U1),('UV1',U2)): l=me.uv_layers.new(name=n); l.data.foreach_set('uv',np.concatenate(U).astype(np.float32).ravel())
lv=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',lv); col=np.ones((len(VV),4),np.float32); col[:,:3]=np.clip(CC,.3,1)[:,None]
ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',col[lv].ravel())
o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); gi=[o.vertex_groups.new(name=b) for b in BL]; topw=np.argsort(-WW,1)[:,:8]
for i in range(len(VV)):
    w=WW[i,topw[i]]; w=w/max(w.sum(),1e-6)
    for j,q in zip(topw[i],w):
        if q>.006: gi[j].add([i],float(q),'REPLACE')
o.parent=BA; m=o.modifiers.new('arm','ARMATURE'); m.object=BA
NT=sum(len(f)-2 for f in FF); per={n:sum(len(f)-2 for f,k in zip(FF,MI) if k==i) for i,n in enumerate(MN)}; say('TRIANGLES',NT,per)
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); BA.select_set(True); bpy.context.view_layer.objects.active=BA
out=(D if BODY==PID else PIC)+'/'+name+'.fbx'; bpy.ops.export_scene.fbx(filepath=out,use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='OFF',colors_type='LINEAR',use_tspace=False); say('written',out)
# ------------------------------------------------------------------ pictures
BM.hide_render=True; BA.hide_render=True; FA.hide_render=True
skin_c=(.36,.20,.12,1); fm=bpy.data.materials.new('f'); fm.diffuse_color=skin_c
bm=bmesh.new(); bm.from_mesh(FM.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index!=HEADMI],context='FACES');
for f in bm.faces: f.material_index=0
bm.to_mesh(FM.data); bm.free(); FM.data.materials.clear(); FM.data.materials.append(fm)
COL=dict(PC_Shirt=(.20,.32,.50,1),PC_Trousers=(.05,.055,.07,1),PC_Mundu=(.82,.80,.74,1),PC_Towel=(.75,.45,.12,1),PC_Tee=(.35,.06,.05,1),PC_Saree=(.03,.22,.20,1),PC_Border=(.65,.45,.08,1),
         PC_Blouse=(.35,.04,.12,1),PC_Kameez=(.45,.10,.22,1),PC_Leggings=(.72,.68,.58,1),PC_Dupatta=(.85,.55,.20,1),PC_Sandal=(.09,.045,.025,1),PC_Button=(.8,.78,.7,1),PC_Belt=(.06,.03,.02,1),PC_Body=skin_c)
COL.update({'P1':dict(PC_Shirt=(.55,.62,.68,1)),'P3':dict(PC_Shirt=(.85,.85,.83,1),PC_Border=(.10,.30,.18,1)),'P4':dict(PC_Trousers=(.04,.09,.20,1)),'P7':dict(PC_Saree=(.30,.16,.30,1),PC_Blouse=(.20,.10,.22,1),PC_Border=(.55,.40,.45,1)),'P8':dict(PC_Trousers=(.04,.09,.20,1),PC_Kameez=(.55,.42,.08,1))}.get(PID,{}))
for m in me.materials: m.diffuse_color=COL[m.name]
# vertex shade visible in the check picture: material colour times shade
vc=np.array([COL[MN[k]] for k in MI]); loopmi=np.repeat(np.arange(len(FF)),[len(f) for f in FF]); show=col[lv]*1.0; show[:,:3]*=vc[loopmi,:3]; cb=me.color_attributes.new('show','FLOAT_COLOR','CORNER'); cb.data.foreach_set('color',show.astype(np.float32).ravel()); me.color_attributes.active_color=cb
for q in(FM,):
    a=q.data.color_attributes.new('show','FLOAT_COLOR','CORNER'); a.data.foreach_set('color',np.tile(np.array(skin_c,np.float32),len(q.data.loops))); q.data.color_attributes.active_color=a
sc.render.engine='BLENDER_WORKBENCH'; s=sc.display.shading; s.light='STUDIO'; s.color_type='VERTEX'; s.show_cavity=True; s.cavity_type='BOTH'; s.show_shadows=False; s.show_backface_culling=False
sc.render.resolution_x=560; sc.render.resolution_y=1000; w=bpy.data.worlds.new('w'); sc.world=w; w.color=(.42,.44,.46); sc.display.render_aa='8'; sc.view_settings.view_transform='Standard'
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; q=bpy.data.objects.new('c',cam); sc.collection.objects.link(q); sc.camera=q
def shot(n,ang,t,scale,res=(560,1000)):
    a=math.radians(ang); l=np.array(t)+np.array([math.sin(a)*4,-math.cos(a)*4,.25]); q.location=tuple(l); q.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler(); cam.ortho_scale=scale; sc.render.resolution_x,sc.render.resolution_y=res; sc.render.filepath=f'{PIC}/{PID}_{n}.png'; bpy.ops.render.render(write_still=True)
H=float(hV[:,2].max())
for n,a in(('front',0),('side',80),('back',180)): shot(n,a,(0,0,H/2),H+.08)
if 'close' in opt: shot('heel',140,(0,.0,.09),.5,(900,520)); shot('side_foot',90,(0,-.04,.08),.45,(900,520)); shot('hem',30,(0,0,I['hem']+.02),.5,(900,700))
shot('chest',-28,(0,0,UNDERBUST+.08),.82,(800,800)); shot('feet',-35,(0,-.04,.10),.62,(800,520))
say('ALLDONE')
