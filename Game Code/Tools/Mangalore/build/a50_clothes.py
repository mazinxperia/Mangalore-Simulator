"""Blender: clothes for the man, sewn on his real body (SourceFiles/Player/mh): dark grey hoodie with the hood up, jeans, sneakers; a cloth simulation makes the folds. Writes Man_Clothes.fbx (his bones, hands included).
blender -b --factory-startup -P a50_clothes.py -- <mh folder> <picture folder> [nosim] [only=hoodie|jeans]"""
import bpy,bmesh,sys,math,time
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
A_=sys.argv[sys.argv.index('--')+1:]; D,PIC=A_[0],A_[1]; SIM='nosim' not in A_; ONLY=next((a[5:] for a in A_ if a.startswith('only=')),''); T0=time.time(); say=lambda *a:print('[%4.0fs]'%(time.time()-T0),*a,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; R=np.random.default_rng(7)
def load(n):
    b=set(bpy.data.objects); bpy.ops.wm.fbx_import(filepath=f'{D}/{n}.fbx'); N=set(bpy.data.objects)-b; return next(o for o in N if o.type=='ARMATURE'),next(o for o in N if o.type=='MESH')
BA,BM=load('Man_Body'); FA,FM=load('Man_Face'); BL=[b.name for b in BA.data.bones]; BI={k:i for i,k in enumerate(BL)}; hd=lambda k:np.array((BA.matrix_world@BA.data.bones[k].head_local)[:]); par={b.name:(b.parent.name if b.parent else None) for b in FA.data.bones}
def data(o,mats=None):
    me=o.data; M=np.array(o.matrix_world); V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]; F=[tuple(p.vertices) for p in me.polygons if mats is None or p.material_index in mats]; g=[x.name for x in o.vertex_groups]; up=[]
    for n in g:
        while n and n not in BI: n=par.get(n)
        up.append(BI.get(n,BI['head']))
    W=np.zeros((len(V),len(BL)),np.float32)
    for i,v in enumerate(me.vertices):
        for e in v.groups: W[i,up[e.group]]+=e.weight
    W/=np.maximum(W.sum(1,keepdims=True),1e-6); use=np.unique(np.concatenate([np.array(f) for f in F])); q=-np.ones(len(V),int); q[use]=np.arange(len(use)); return V[use],[tuple(q[list(f)]) for f in F],W[use],use
bV,bF,bW,bU=data(BM); _mi=np.empty(len(FM.data.polygons),int); FM.data.polygons.foreach_get('material_index',_mi); hV,hF,hW,_=data(FM,{int(np.bincount(_mi).argmax())}); say('body',len(bV),bV.min(0).round(3),bV.max(0).round(3),'head',len(hV),hV.min(0).round(3),hV.max(0).round(3))
def obj(V,F,n='m'): me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V],[],[tuple(int(i) for i in f) for f in F]); me.update(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
def ev(o):
    m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',V); F=[tuple(p.vertices) for p in m.polygons]; bpy.data.meshes.remove(m); return V.reshape(-1,3),F
def normals(V,F):
    N=np.zeros_like(V)
    for f in F: a,b,c=V[f[0]],V[f[1]],V[f[2]]; n=np.cross(b-a,c-a); N[list(f)]+=n
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def nbr(n,F):
    a=np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]); a=np.unique(np.sort(a,1),axis=0); return a
def lap(X,E,it,k=.5,fix=None):
    X=X.copy(); d=np.zeros(len(X)); np.add.at(d,E[:,0],1); np.add.at(d,E[:,1],1); d=np.maximum(d,1)[:,None]
    for _ in range(it):
        S=np.zeros_like(X); np.add.at(S,E[:,0],X[E[:,1]]); np.add.at(S,E[:,1],X[E[:,0]]); Y=X+(S/d-X)*k
        if fix is not None: Y[fix]=X[fix]
        X=Y
    return X
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
arm=lambda W:W[:,[i for i,k in enumerate(BL) if k.startswith(('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky'))]].sum(1); leg=lambda W:W[:,[i for i,k in enumerate(BL) if k.startswith(('thigh','calf','foot','ball'))]].sum(1)
dV=np.concatenate([bV,hV]); dF=bF+[tuple(i+len(bV) for i in f) for f in hF]; dW=np.concatenate([bW,hW]); dT=BVHTree.FromPolygons([tuple(v) for v in dV],dF)
def weights(V,it,E=None):
    """bone weights of the nearest skin, made soft"""
    O=np.zeros((len(V),len(BL)),np.float32)
    for i,v in enumerate(V):
        c,n,f,d=dT.find_nearest(Vector(v)); q=dF[f]; p=np.array([1/max(np.linalg.norm(dV[j]-np.array(c)),1e-4) for j in q]); O[i]=(dW[list(q)]*(p/p.sum())[:,None]).sum(0)
    if E is not None and it: O=lap(O,E,it)
    return O/np.maximum(O.sum(1,keepdims=True),1e-6)
def voxel(L,size,smooth=6):
    o=obj(np.concatenate([v for v,_ in L]),sum([[tuple(i+s for i in f) for f in F] for (_,F),s in zip(L,np.cumsum([0]+[len(v) for v,_ in L[:-1]]))],[])); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=size; r.adaptivity=0; V,F=ev(o); bpy.data.objects.remove(o); return lap(V,nbr(len(V),F),smooth),F
def ell(c,r,n=40):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=n//2,radius=1); V=np.array([v.co[:] for v in bm.verts])*r+c; F=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return V,F
def hull(P):
    bm=bmesh.new(); [bm.verts.new(tuple(p)) for p in P]; r=bmesh.ops.convex_hull(bm,input=bm.verts); [bm.verts.remove(v) for v in list(bm.verts) if not v.link_faces]; bm.verts.index_update(); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); V=np.array([v.co[:] for v in bm.verts]); F=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return V,F
def cutplane(V,F,p,n,sel=None):
    """cuts a sheet with a plane and throws away the side the arrow n points to (only where sel is true)"""
    bm=bmesh.new(); vs=[bm.verts.new(tuple(v)) for v in V]; [bm.faces.new([vs[i] for i in f]) for f in F]; bm.verts.index_update(); g=[f for f in bm.faces if sel is None or sel(np.array(f.calc_center_median()))]; ge=g+list({e for f in g for e in f.edges})+list({v for f in g for v in f.verts}); bmesh.ops.bisect_plane(bm,geom=ge,dist=1e-6,plane_co=tuple(p),plane_no=tuple(n),clear_outer=False)
    k=[f for f in bm.faces if (sel is None or sel(np.array(f.calc_center_median()))) and (np.array(f.calc_center_median())-p)@n>1e-7]; bmesh.ops.delete(bm,geom=k,context='FACES'); [bm.verts.remove(v) for v in list(bm.verts) if not v.link_faces]; bm.verts.index_update(); V=np.array([v.co[:] for v in bm.verts]); F=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return V,F
def cutprism(V,F,out,y0,y1):
    """cuts a hole: outline (x,z) pushed along y"""
    o=obj(V,F); n=len(out); P=[(x,y0,z) for x,z in out]+[(x,y1,z) for x,z in out]; c=obj(P,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]); bm=bmesh.new(); bm.from_mesh(c.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(c.data); bm.free()
    a,b=bpy.data.materials.new('a'),bpy.data.materials.new('CUT'); o.data.materials.append(a); c.data.materials.append(b); m=o.modifiers.new('b','BOOLEAN'); m.operation='DIFFERENCE'; m.object=c; m.solver='EXACT'; m.material_mode='TRANSFER'; q=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); X=np.array([v.co[:] for v in q.vertices]); cu={i for i,mm in enumerate(q.materials) if mm and mm.name.startswith('CUT')}; G=[tuple(p.vertices) for p in q.polygons if p.material_index not in cu]; bpy.data.objects.remove(o); bpy.data.objects.remove(c); use=np.unique(np.concatenate([np.array(f) for f in G])); r=-np.ones(len(X),int); r[use]=np.arange(len(use)); return X[use],[tuple(r[list(f)]) for f in G]
def big(V,F):
    """only the biggest connected piece"""
    E=nbr(len(V),F); p=np.arange(len(V))
    while True:
        q=p.copy(); np.minimum.at(q,E[:,0],p[E[:,1]]); np.minimum.at(q,E[:,1],p[E[:,0]]); q=q[q]
        if (q==p).all(): break
        p=q
    u,c=np.unique(p,return_counts=True); k=p==u[c.argmax()]; r=-np.ones(len(V),int); r[k]=np.arange(k.sum()); return V[k],[tuple(r[list(f)]) for f in F if k[f[0]]]
def loops(F):
    """rings of open edges"""
    c={}
    for f in F:
        for i in range(len(f)): a,b=f[i],f[(i+1)%len(f)]; c[(a,b)]=1
    nx={a:b for a,b in c if (b,a) not in c}; O=[]
    while nx:
        a=next(iter(nx)); L=[a]; b=nx.pop(a)
        while b!=a and b in nx: L.append(b); b=nx.pop(b)
        O.append(L)
    return sorted(O,key=len,reverse=True)
def even(P,n,closed=True):
    Q=np.concatenate([P,P[:1]]) if closed else P; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; t=np.linspace(0,s[-1],n+(1 if closed else 0)); O=np.stack([np.interp(t,s,Q[:,k]) for k in range(3)],1); return O[:-1] if closed else O
def ringsm(P,it):
    for _ in range(it): P=(np.roll(P,1,0)+np.roll(P,-1,0)+2*P)/4
    return P
def simulate(V,F,pin,rib,frames,grow,mass,ten,bend,name,goal=1.,extra=None,puff=0.):
    o=obj(V,F,name); g=o.vertex_groups.new(name='pin'); [g.add([int(i)],float(w),'REPLACE') for i,w in enumerate(pin) if w>0]; h=o.vertex_groups.new(name='rib'); [h.add([int(i)],float(w),'REPLACE') for i,w in enumerate(rib) if w>0]
    c=obj(dV,dF,'col'); dm=c.modifiers.new('d','DECIMATE'); dm.ratio=.35; v,f=ev(c); bpy.data.objects.remove(c); c=obj(v,f,'col') if extra is None else obj(np.concatenate([v,extra[0]]),f+[tuple(i+len(v) for i in q) for q in extra[1]],'col'); c.modifiers.new('c','COLLISION'); c.collision.thickness_outer=.004; c.collision.cloth_friction=12; m=o.modifiers.new('cl','CLOTH'); s=m.settings; s.quality=7; s.mass=mass; s.tension_stiffness=ten; s.compression_stiffness=ten*.7; s.shear_stiffness=ten*.4; s.bending_stiffness=bend; s.tension_damping=8; s.compression_damping=8; s.bending_damping=1.; s.air_damping=2.; s.vertex_group_mass='pin'; s.pin_stiffness=goal; s.shrink_min=-grow; s.shrink_max=.0; s.vertex_group_shrink='rib'; s.use_pressure=puff>0; s.uniform_pressure_force=puff; m.collision_settings.collision_quality=3; m.collision_settings.distance_min=.003; m.collision_settings.use_self_collision=False; m.point_cache.frame_start=1; m.point_cache.frame_end=frames; sc.frame_start=1; sc.frame_end=frames
    for i in range(1,frames+1):
        sc.frame_set(i)
        if i%20==0: say(name,'frame',i)
    X,_=ev(o); bpy.data.objects.remove(o); bpy.data.objects.remove(c); return X
PARTS=[]          # name of surface, points, faces, weights, uv (2 sets), colour
def part(mat,V,F,W=None,uv=None,uv2=None,col=None,it=6): E=nbr(len(V),F); PARTS.append(dict(mat=mat,V=V,F=F,W=weights(V,it,E) if W is None else W,uv=np.zeros((len(V),2))+.5 if uv is None else uv,uv2=np.zeros((len(V),2)) if uv2 is None else uv2,col=np.ones((len(V),3)) if col is None else col))
def band(ring,ax,length,r_in,mat,n=200,m=7,thick=.005,inner=True):
    """ribbed band that starts at a ring and goes down along ax; r_in(k 0..1)=how far it is pulled towards the middle line"""
    P=ringsm(even(ring,n),6); c=P.mean(0); G=[]; UV=[]; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.concatenate([P,P[:1]]),axis=0),axis=1))][:n]
    prof=[(0.,-.002),(0.,.0045)]+[(k,.0055+.0015*math.sin(math.pi*k)) for k in np.linspace(.04,.96,m)]+[(1.,.0045),(1.,-.001),(.8,-.0015),(.35,-.0015)]
    for k,o_ in prof:
        for i in range(n): q=P[i]+ax*length*k; mid=c+ax*((P[i]-c)@ax+length*k); d=q-mid; l=np.linalg.norm(d); G.append(mid+d/l*(l*r_in(k)+o_)); UV.append((t[i],k*length))
    F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]; V=np.array(G); N=normals(V,F); mid=(V-c)-((V-c)@ax)[:,None]*ax; F=F if (N[n*4:n*5]*mid[n*4:n*5]).sum()>0 else [f[::-1] for f in F]; part(mat,V,F,uv=np.array(UV),it=2); return V,F
def tube(P,r,mat,n=8,W=None,closed=False,knot=None):
    G=[]; UV=[]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; up=np.array([0,1,0.])
    for i,p in enumerate(P): t=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; t/=np.linalg.norm(t); a=np.cross(t,up); a/=np.linalg.norm(a); b=np.cross(t,a); rr=r if np.isscalar(r) else r[i]; G+=[p+(a*math.cos(2*math.pi*j/n)+b*math.sin(2*math.pi*j/n))*rr for j in range(n)]; UV+=[(j/n*.02,L[i]) for j in range(n)]
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P)-1) for j in range(n)]+[tuple(range(n))[::-1],tuple((len(P)-1)*n+j for j in range(n))]; V=np.array(G); F=F if (normals(V,F)[n:2*n]*(V[n:2*n]-P[1])).sum()>0 else [f[::-1] for f in F]; part(mat,V,F,uv=np.array(UV),it=0,W=W)
# ------------------------------------------------------------------ hoodie
sh,el,wr={},{},{}
for s in'lr': sh[s],el[s],wr[s]=hd('upperarm_'+s),hd('lowerarm_'+s),hd('hand_'+s)
HEM,BAND=.895,.066
def hoodie():
    N=normals(bV,bF); a=arm(bW); fa=bW[:,[BI[k] for k in BL if k.startswith(('lowerarm','hand'))]].sum(1); z=bV[:,2]; off=.020+.012*sm(1.36,1.05,z)*(1-a)+.006*a+.006*fa; off=np.where(z<.86,.030,off); V1=bV+N*off[:,None]
    Nh=normals(hV,hF); k=hV[:,2]<1.52; V2=hV+Nh*np.where(k,.018,.004)[:,None]; H=hV[(hV[:,2]>1.53)]; c=np.array([0,-.012,1.65]); d=H-c; l=np.linalg.norm(d,axis=1,keepdims=True); u=d/l; pu=.021+.022*np.clip(u[:,1],0,1)+.006*np.clip(u[:,2],0,1)+.004*np.abs(u[:,0]); P=H+u*pu[:,None]; P=np.concatenate([P,np.array([[0,.105,1.735],[.0,.128,1.66],[.03,.12,1.70],[-.03,.12,1.70]])]); HU=hull(P); global INNER; INNER=hull(np.concatenate([H+u*np.maximum(pu-.0115,.004)[:,None],np.array([[0,.093,1.728],[.0,.115,1.66]])])); say('hull')
    L=[(V1,bF),(V2,hF),HU,ell(np.array([0,.028,1.485]),np.array([.108,.098,.075])),ell(np.array([0,-.02,.87]),np.array([.178,.128,.15]))]; V,F=voxel(L,.0085,9); say('hoodie solid',len(V))
    O=[(0,1.742),(.030,1.738),(.055,1.722),(.073,1.692),(.081,1.650),(.080,1.605),(.071,1.560),(.054,1.522),(.031,1.492),(.010,1.474)]; O=O+[(-x,z) for x,z in O[:0:-1]]; th=np.array(O); th=even(np.c_[th,np.zeros(len(th))],64)[:,:2]; V,F=cutprism(V,F,[tuple(q) for q in th],-.40,-.035); V,F=big(V,F); say('face opening',len(V))
    V,F=cutplane(V,F,np.array([0,0,HEM]),np.array([0,0,-1.]))
    for s in'lr': ax=(wr[s]-el[s])/np.linalg.norm(wr[s]-el[s]); g=1 if s=='l' else -1; V,F=cutplane(V,F,wr[s]-ax*.050,ax,lambda p,g=g:p[0]*g>.27)
    V,F=big(V,F); E=nbr(len(V),F); LP=loops(F); say('cut',len(V),'rings',[len(q) for q in LP[:6]],[V[q].mean(0).round(2).tolist() for q in LP[:4]]); B=np.concatenate([np.array(q) for q in LP]); V[B]=lap(V,E,3)[B] if False else V[B]
    pin=np.zeros(len(V)); rib=np.zeros(len(V)); rings={}
    for q in LP:
        c=V[q].mean(0); k='hood' if c[2]>1.45 else 'hem' if abs(c[0])<.1 and c[2]<1. else 'cl' if c[0]>.2 else 'cr' if c[0]<-.2 else None
        if k: rings[k]=np.array(q); pin[q]=1.
    # rib rings pull the cloth in
    c=V[rings['hem']].mean(0); dd=V[rings['hem']]-c; V[rings['hem'],:2]=c[:2]+dd[:,:2]*.950
    for s in'lr': q=rings['c'+s]; ax=(wr[s]-el[s])/np.linalg.norm(wr[s]-el[s]); c=V[q].mean(0); dd=V[q]-c; dd-=(dd@ax)[:,None]*ax; V[q]=c+dd/np.linalg.norm(dd,axis=1,keepdims=True)*.036
    dist=np.full(len(V),9.)
    for q in rings.values(): dist[q]=0
    for _ in range(12): np.minimum.at(dist,E[:,0],dist[E[:,1]]+np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1)); np.minimum.at(dist,E[:,1],dist[E[:,0]]+np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1))
    rib=np.clip(1-dist/.03,0,1); rest=V.copy(); hood=sm(1.52,1.60,V[:,2]); aw0=arm(weights(V,4,E)); rib=np.maximum(np.maximum(rib,hood*.85),(1-sm(.2,.5,aw0))*.42); pin=np.maximum(pin,hood*.05)
    X=simulate(V,F,pin,rib,64,.085,.40,16,2.0,'hoodie',extra=INNER,puff=.55) if SIM else V
    X=lap(X,E,2,.5,B); k=(arm(weights(X,2,E))<.3)&(X[:,2]<HEM+.085); H_=np.maximum(X[:,2]-HEM,0.)          # the cloth falls a little over the waistband
    q=X[rings['hem']]; c=q.mean(0); th=np.arctan2(q[:,1]-c[1],q[:,0]-c[0]); r=np.hypot(q[:,0]-c[0],q[:,1]-c[1]); o=np.argsort(th); th,r=th[o],r[o]; t=np.arctan2(X[:,1]-c[1],X[:,0]-c[0]); rb=np.interp(t,np.r_[th-2*np.pi,th,th+2*np.pi],np.r_[r,r,r])*.985+.0055; r0=np.hypot(X[:,0]-c[0],X[:,1]-c[1]); rt=rb+.0085*np.sin(np.pi*np.clip(H_/.045,0,1))-.006*(H_<.0025); rn=rt+(np.maximum(r0,rt)-rt)*sm(.010,.05,H_); w=1-sm(.030,.080,H_); rn=np.maximum(r0,rn)*w+r0*(1-w); rn=np.where(H_<.0025,rb-.006,rn); X[k,:2]=(c[:2]+(X[:,:2]-c[:2])*(rn/np.maximum(r0,1e-6))[:,None])[k]; X[k,2]=np.maximum(X[k,2],HEM-.001)
    X=np.where(((X[:,2]<HEM+.12)&(X[:,2]>HEM+.004)&(np.abs(X[:,0])<.24))[:,None],lap(X,E,2,.5,B),X)
    return X,F,E,rings,rest
def surf(X,F): return BVHTree.FromPolygons([tuple(v) for v in X],F)
def finish_hoodie(X,F,E,rings,rest):
    N=normals(X,F); T=surf(X,F); aw=np.zeros(len(X)); W=weights(X,14,E); aw=arm(W)
    # distance to the nearest seam in the uncut cloth: arm hole, side, hood middle, hood neck
    S=np.full(len(X),.2); A=np.zeros(len(X))
    def seam(d,al): k=d<S; S[k]=d[k]; A[k]=al[k]
    for s,g in(('l',1),('r',-1)): n=(el[s]-sh[s])/np.linalg.norm(el[s]-sh[s]); d=np.abs((rest-(sh[s]+n*.040))@n)+np.clip(.30-aw,0,1)*.6+(rest[:,0]*g<0)*.2; seam(d,np.arctan2(rest[:,1]-sh[s][1],rest[:,2]-sh[s][2])*.09)
    sd=np.abs(rest[:,1]-.0)+np.clip(rest[:,2]-1.30,0,1)*2+np.clip(aw-.2,0,1)*.5+(np.abs(rest[:,0])<.10)*.2; seam(sd,rest[:,2])
    hc=np.abs(rest[:,0])+np.clip(1.50-rest[:,2],0,1)*3+(rest[:,1]<-.05)*np.clip(1.70-rest[:,2],0,1)*3; seam(hc,rest[:,1]+rest[:,2]); hn=np.abs(rest[:,2]-1.462-.02*np.clip(rest[:,1]*8,-1,1))+(np.abs(rest[:,0])>.13)*.2; seam(hn,np.arctan2(rest[:,0],rest[:,1])*.1)
    part('Hoodie',X,F,W=W,uv=np.c_[S,A]); ax=np.array([0,0,-1.]); band(X[rings['hem']],ax,BAND,lambda k:.985-.030*k,'Rib',260)
    for s in'lr': a=(wr[s]-el[s])/np.linalg.norm(wr[s]-el[s]); band(X[rings['c'+s]],a,.058,lambda k:1-.16*k,'Rib',110)
    # seam band round the hood opening: a folded edge
    q=ringsm(even(X[rings['hood']],220),4); G=[]; UV=[]; c=q.mean(0); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    for i in range(220):
        t=q[(i+1)%220]-q[i-1]; t/=np.linalg.norm(t); hit=T.find_nearest(Vector(q[i])); n=np.array(hit[1]); b=np.cross(t,n); b=b if b@(q[i]-c)>0 else -b; b/=np.linalg.norm(b)          # b points away from the face
        for u,v in((.024,.0010),(.022,.0050),(.012,.0066),(.002,.0062),(-.0035,.0030),(-.0035,-.0010),(.004,-.0040),(.022,-.0040)): G.append(q[i]+b*u+n*v); UV.append((max(abs(u-.012)-.006,0)+.004 if u>0 else .02,L[i]))
    n=8; Fb=[(i*n+j,((i+1)%220)*n+j,((i+1)%220)*n+j+1,i*n+j+1) for i in range(220) for j in range(n-1)]; Vb=np.array(G); nb=normals(Vb,Fb); mid=np.arange(220)*n+2; Fb=Fb if sum(np.array(T.find_nearest(Vector(Vb[i]))[1])@nb[i] for i in mid[::20])>0 else [f[::-1] for f in Fb]; part('Hoodie',Vb,Fb,uv=np.array(UV),it=1)
    # inside of the hood (seen from the front)
    zc=np.array([X[list(f)].mean(0) for f in F]); k=[f for f,c_ in zip(F,zc) if c_[2]>1.46 and abs(c_[0])<.16]; use=np.unique(np.concatenate([np.array(f) for f in k])); r=-np.ones(len(X),int); r[use]=np.arange(len(use)); part('Hoodie',X[use]-N[use]*.004,[tuple(r[list(f)])[::-1] for f in k],W=W[use],uv=np.zeros((len(use),2))+.2,col=np.ones((len(use),3))*.8)
    # front pocket
    nx,nz=64,40; P=np.zeros((nz,nx,3)); hit=np.zeros((nz,nx))
    for j in range(nz):
        v=j/(nz-1); z=HEM+.004+v*.170; hw=.150 if v<.34 else .150-(v-.34)/.66*.052
        for i in range(nx): x=(i/(nx-1)*2-1)*hw; h=T.ray_cast(Vector((x,-.6,z)),Vector((0,1,0))); P[j,i]=(x,h[0][1] if h[0] else -.1,z)
    Y=P[...,1].copy()
    for _ in range(14): Yp=np.pad(Y,1,'edge'); Y=(Yp[:-2,1:-1]+Yp[2:,1:-1]+Yp[1:-1,:-2]+Yp[1:-1,2:])/4
    Y=np.minimum(Y,P[...,1])-.0055; Q=P.copy(); Q[...,1]=Y; V=[Q.reshape(-1,3)]; Fp=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(nz-1) for i in range(nx-1)]; rim=[(0,i) for i in range(nx)]+[(j,nx-1) for j in range(1,nz)]+[(nz-1,i) for i in range(nx-2,-1,-1)]+[(j,0) for j in range(nz-2,0,-1)]; b0=nx*nz; V.append(np.array([[Q[j,i,0]*.997,P[j,i,1]+.004,Q[j,i,2]] for j,i in rim])); m=len(rim); Fp+=[(rim[a][0]*nx+rim[a][1],b0+a,b0+(a+1)%m,rim[(a+1)%m][0]*nx+rim[(a+1)%m][1]) for a in range(m)]; V=np.concatenate(V); uu=np.array([[min(i,nx-1-i)/(nx-1)*2*.14,min(j,nz-1-j)/(nz-1)*.17] for j in range(nz) for i in range(nx)]); S2=np.r_[np.maximum(uu.min(1)-.010,0)+.0015,np.zeros(m)+.05]; nn=normals(V,Fp); Fp=Fp if nn[nx*20+30][1]<0 else [f[::-1] for f in Fp]; part('Hoodie',V,Fp,uv=np.c_[S2,np.r_[Q.reshape(-1,3)[:,0]+Q.reshape(-1,3)[:,2],np.zeros(m)]],it=2)
    # cords with knots
    for g in(1,-1):
        z=np.linspace(1.474,1.265 if g>0 else 1.282,30); C=[]
        for i,zz in enumerate(z): t=i/29; x=g*(.030+.018*t+.006*math.sin(t*5+g)); h=T.ray_cast(Vector((x,-.6,zz)),Vector((0,1,0))); C.append([x,(h[0][1] if h[0] else -.1)-.0042,zz])
        C=np.array(C); C[:,1]=np.minimum.accumulate(C[:,1][::-1])[::-1]*.35+C[:,1]*.65; r=np.full(30,.0026); r[24]=.0048; r[25]=.0062; r[26]=.0046; tube(C,r,'Cord',8)
    return T
# ------------------------------------------------------------------ jeans
def jeans():
    N=normals(bV,bF); z=bV[:,2]; off=np.interp(z,[0,.06,.25,.48,.70,.86,1.05],[.024,.023,.019,.015,.012,.009,.007]); ft=bW[:,[BI[k] for k in BL if k.startswith(('foot','ball'))]].sum(1); off=np.where((z>1.08)|(arm(bW)>.05),.002,off); F0=bF; V1=bV+N*off[:,None]; V1[:,1]=np.where((V1[:,2]<.09)&(V1[:,1]<-.05),-.05,V1[:,1]); L=[(V1,F0),(hV,hF),ell(np.array([0,.0,1.45]),np.array([.12,.10,.09])),ell(np.array([0,-.02,.98]),np.array([.150,.105,.10]))]
    for s in'lr': c=hd('foot_'+s); L.append(ell(np.array([c[0],c[1]+.008,.075]),np.array([.056,.067,.075])))
    V,F=voxel(L,.0085,8); V,F=cutplane(V,F,np.array([0,0,.880]),np.array([0,0,1.])); V,F=cutplane(V,F,np.array([0,0,.034]),np.array([0,0,-1.])); V,F=big(V,F); E=nbr(len(V),F); LP=loops(F); say('jeans',len(V),[len(q) for q in LP[:5]]); pin=np.zeros(len(V)); [pin.__setitem__(np.array(q),1.) for q in LP[:3]]; rest=V.copy(); dist=np.full(len(V),9.); B=np.concatenate([np.array(q) for q in LP]); dist[B]=0
    for _ in range(6): np.minimum.at(dist,E[:,0],dist[E[:,1]]+.008); np.minimum.at(dist,E[:,1],dist[E[:,0]]+.008)
    rib=np.maximum(np.clip(1-dist/.03,0,1),sm(.72,.84,V[:,2])*.6); X=simulate(V,F,pin,rib,54,.055,.5,30,3.,'jeans') if SIM else V; X=lap(X,E,2,.5,B); X=X-normals(X,F)*(.013*sm(.795,.850,X[:,2]))[:,None]; S=np.full(len(X),.2); A=rest[:,2].copy()
    for s,g in(('l',1),('r',-1)):
        k=rest[:,0]*g>0; z=rest[:,2]; cx=np.interp(z,[.0,.08,.48,.90],[hd('foot_'+s)[0],hd('foot_'+s)[0],hd('calf_'+s)[0],hd('thigh_'+s)[0]]); d=np.where(k,np.abs(rest[:,1]-.004-np.interp(z,[0,.5,1],[.012,-.02,-.02])),.2); S=np.minimum(S,d)
    S=np.minimum(S,np.abs(dist*0+np.abs(rest[:,2]-.055))); z=X[:,2]; f=np.clip(-normals(X,F)[:,1],0,1); w=1+.34*f*np.exp(-((z-.66)/.13)**2)+.24*f*np.exp(-((z-.47)/.05)**2); part('Jeans',X,F,uv=np.c_[S,A],col=np.repeat(w[:,None],3,1)*.7,it=10)
    for q in LP[:3]:
        if V[q].mean(0)[2]<.2: band(X[q],np.array([0,0,1.]),.012,lambda k:.93,'Jeans',90,3)
# ------------------------------------------------------------------ sneakers (shape of the first man, on these feet)
NZ=lambda p,k:math.sin(p[0]*k*7.1+1.3)*math.sin(p[1]*k*5.3+.7)*math.sin(p[2]*k*6.7+2.1)
def shoe(s,sg):
    an,ba=hd('foot_'+s),hd('ball_'+s); d=ba-an; d[2]=0; d/=np.linalg.norm(d); sd=np.array([-d[1],d[0],0])*sg*-1; heel=an-d*.066; heel[2]=0.; L=.288; nS,nR=56,30; S=.5-.5*np.cos(np.linspace(0,math.pi,nS)); q=[0,.012,.05,.12,.3,.5,.68,.84,.93,.975,.993,1]; wO=np.interp(S,q,[.004,.016,.029,.036,.038,.043,.052,.050,.041,.027,.013,.003]); wI=np.interp(S,q,[.004,.016,.029,.036,.034,.036,.045,.046,.036,.023,.011,.003]); top=np.interp(S,[0,.03,.10,.20,.30,.42,.55,.70,.85,.95,1],[.060,.078,.092,.096,.099,.090,.074,.060,.051,.040,.024]); sole=np.interp(S,[0,.1,.5,.8,1],[.034,.033,.028,.025,.027]); UP=[]; SO=[]; uvU=[]; uvS=[]
    for i,t in enumerate(S):
        c=heel+d*(L*t)
        for j in range(nR):
            a=math.pi*j/(nR-1); x_,y_=math.cos(a),math.sin(a); w=(wO if x_>0 else wI)[i]; e=.62 if t<.45 else .74; X=np.sign(x_)*abs(x_)**e*w; Z=sole[i]+(top[i]-sole[i])*y_**.80; UP.append(c+sd*X+np.array([0,0,Z])); uvU.append((t*L,a*.06))
        for z,g_ in((0.,.90),(.004,1.0),(sole[i]*.5,1.045),(sole[i]*.94,1.05),(sole[i]*1.02,1.00)):
            for x in(1,-1): SO.append(c+sd*(x*(wO if x>0 else wI)[i]*g_+x*.0015)+np.array([0,0,z])); uvS.append((t*L,z))
    FU=[(i*nR+j,(i+1)*nR+j,(i+1)*nR+j+1,i*nR+j+1) for i in range(nS-1) for j in range(nR-1)]; FS=[]; m=10
    for i in range(nS-1):
        for k in range(4):
            for x in(0,1): a,b=i*m+k*2+x,i*m+(k+1)*2+x; FS.append((a,b,b+m,a+m) if x else (a,a+m,b+m,b))
        FS.append((i*m,i*m+1,i*m+m+1,i*m+m))
    FS+=[(0,2,4,6,8,9,7,5,3,1),tuple((nS-1)*m+q for q in(1,3,5,7,9,8,6,4,2,0))]; FU+=[tuple(range(nR)),tuple((nS-1)*nR+q for q in range(nR-1,-1,-1))]
    UP,SO=np.array(UP),np.array(SO); n=normals(UP,FU); ctr=heel+d*L*.5+np.array([0,0,.03]); FU=FU if (n*(UP-ctr)).sum()>0 else [f[::-1] for f in FU]; n=normals(SO,FS); FS=FS if (n*(SO-ctr))[:, :2].sum()>0 else [f[::-1] for f in FS]
    def w(P): f=np.clip((P-ba)@d/.03+.5,0,1); o=np.zeros((len(P),len(BL)),np.float32); o[:,BI['ball_'+s]]=f; o[:,BI['foot_'+s]]=1-f; return o
    part('Shoe',UP,FU,W=w(UP),uv=np.array(uvU)); part('Sole',SO,FS,W=w(SO),uv=np.array(uvS)); LV=[]; LF=[]
    for r_ in range(7):
        t=.36+.045*r_; i=int(np.argmin(abs(S-t))); c=heel+d*(L*t); b0=len(LV)
        for h in range(11):
            b=math.pi*(.28+.44*h/10); w_=(wO+wI)[i]/2; X=math.cos(b)*w_*.92; Z=sole[i]+(top[i]-sole[i])*math.sin(b)**.80+.003; slant=d*(.010*(h/10-.5)*(1 if r_%2 else -1)); LV+=[c+slant+sd*X+np.array([0,0,Z])-d*.0036,c+slant+sd*X+np.array([0,0,Z+.0024]),c+slant+sd*X+np.array([0,0,Z])+d*.0036]
        LF+=[(b0+h*3+k,b0+h*3+3+k,b0+h*3+4+k,b0+h*3+1+k) for h in range(10) for k in(0,1)]
    LV=np.array(LV); n=normals(LV,LF); LF=LF if n[:,2].sum()>0 else [f[::-1] for f in LF]; W=np.zeros((len(LV),len(BL)),np.float32); W[:,BI['foot_'+s]]=1; part('Lace',LV,LF,W=W); tg=[]
    # tongue and collar
    for h in range(14): t=h/13; c=heel+d*(L*(.40-.06*t))+np.array([0,0,.086+.042*t]); tg.append(c)
if ONLY in('','hoodie'): r=hoodie(); finish_hoodie(*r); say('hoodie ready')
if ONLY in('','jeans'): jeans(); say('jeans ready')
if not ONLY: shoe('l',1); shoe('r',-1)
# hands: skin of the real body from 10 cm above the wrist on
if not ONLY:
    k=np.zeros(len(bV),bool)
    for s in'lr': ax=(wr[s]-el[s])/np.linalg.norm(wr[s]-el[s]); k|=((bV-(wr[s]-ax*.085))@ax>0)&(np.sign(bV[:,0])==np.sign(wr[s][0]))&(arm(bW)>.5)
    r=-np.ones(len(bV),int); r[k]=np.arange(k.sum()); F=[tuple(r[list(f)]) for f in bF if k[list(f)].all()]; me=BM.data; uvl=me.uv_layers[0].data; uv=np.zeros((len(me.vertices),2)); 
    for p in me.polygons:
        for li in p.loop_indices: uv[me.loops[li].vertex_index]=uvl[li].uv[:]
    part('Body',bV[k],F,W=bW[k],uv=uv[bU][k])
# shade in the folds: how much sky a point sees
AV=np.concatenate([p['V'] for p in PARTS]); o_=0; AF=[]
for p in PARTS: AF+=[tuple(i+o_ for i in f) for f in p['F']]; o_+=len(p['V'])
AT=BVHTree.FromPolygons([tuple(v) for v in AV],AF); g=(1+5**.5)/2; DR_=np.array([[math.sqrt(1-((i+.5)/40*2-1)**2)*math.cos(2*math.pi*i/g),math.sqrt(1-((i+.5)/40*2-1)**2)*math.sin(2*math.pi*i/g),(i+.5)/40*2-1] for i in range(40)])
for p in PARTS:
    if p['mat'] in('Body','Lace','Sole'): continue
    N=normals(p['V'],p['F']); ao=np.zeros(len(N))
    for i,(v,n) in enumerate(zip(p['V'],N)):
        dd=DR_[DR_@n>.12]; ao[i]=sum(1 for q in dd if AT.ray_cast(Vector(v+n*.0025),Vector(q),.16)[0] is None)/max(len(dd),1)
    ao=lap(ao[:,None],nbr(len(ao),p['F']),2)[:,0]; p['col']=p['col']*(.30+.70*ao)[:,None]
say('folds shaded'); VV=[];FF=[];WW=[];MI=[];U1=[];U2=[];CC=[];MN=[];o_=0
for p in PARTS:
    if p['mat'] not in MN: MN.append(p['mat'])
    VV.append(p['V']); FF+=[tuple(int(i)+o_ for i in f) for f in p['F']]; MI+=[MN.index(p['mat'])]*len(p['F']); WW.append(p['W']); U1.append(p['uv']); U2.append(p['uv2']); CC.append(p['col']); o_+=len(p['V'])
VV,WW,U1,U2,CC=[np.concatenate(q) for q in(VV,WW,U1,U2,CC)]; me=bpy.data.meshes.new('Man_Clothes'); inv=BA.matrix_world.inverted(); me.from_pydata([tuple(inv@Vector(v)) for v in VV],[],FF); me.polygons.foreach_set('material_index',MI); me.polygons.foreach_set('use_smooth',[True]*len(FF)); lv=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',lv)
for n,U in(('UV0',U1),('UV1',U2)): l=me.uv_layers.new(name=n); l.data.foreach_set('uv',U[lv].astype(np.float32).ravel())
ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.c_[np.clip(CC,0,1),np.ones(len(CC))][lv].astype(np.float32).ravel())
for n in MN: m=bpy.data.materials.new('MC_'+n); m.diffuse_color=dict(Hoodie=(.10,.10,.11,1),Rib=(.085,.085,.09,1),Cord=(.5,.5,.5,1),Jeans=(.05,.08,.16,1),Shoe=(.7,.7,.68,1),Sole=(.8,.8,.78,1),Lace=(.8,.8,.8,1),Body=(.42,.24,.15,1))[n]; me.materials.append(m)
o=bpy.data.objects.new('Man_Clothes',me); sc.collection.objects.link(o); gi=[o.vertex_groups.new(name=b) for b in BL]; top=np.argsort(-WW,1)[:,:8]
for i in range(len(VV)):
    w=WW[i,top[i]]; w=w/w.sum()
    for j,q in zip(top[i],w):
        if q>.006: gi[j].add([i],float(q),'REPLACE')
o.parent=BA; m=o.modifiers.new('arm','ARMATURE'); m.object=BA; say('points',len(VV),'faces',len(FF),{n:MI.count(i) for i,n in enumerate(MN)})
if not ONLY: bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); BA.select_set(True); bpy.context.view_layer.objects.active=BA; bpy.ops.export_scene.fbx(filepath=D+'/Man_Clothes.fbx',use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='OFF',colors_type='LINEAR',use_tspace=False); say('written')
# pictures
BM.hide_render=True; BA.hide_render=True; FA.hide_render=True; fm=bpy.data.materials.new('f'); fm.diffuse_color=(.42,.25,.16,1); FM.data.materials.clear(); FM.data.materials.append(fm); FM.data.polygons.foreach_set('material_index',[0]*len(FM.data.polygons)); sc.render.engine='BLENDER_WORKBENCH'; s=sc.display.shading; s.light='STUDIO'; s.color_type='MATERIAL'; s.show_cavity=True; s.cavity_type='BOTH'; s.show_shadows=True; sc.render.resolution_x=700; sc.render.resolution_y=1000; w=bpy.data.worlds.new('w'); sc.world=w; w.color=(.5,.5,.5); sc.display.render_aa='8'
for n,l,t,le in(('front',(0,-3.4,1.15),(0,0,.90),48),('side',(3.0,-1.6,1.3),(0,0,.90),48),('back',(-1.0,3.3,1.6),(0,0,.92),48),('head',(.55,-1.05,1.72),(0,0,1.58),50)):
    c=bpy.data.cameras.new(n); c.lens=le; q=bpy.data.objects.new(n,c); sc.collection.objects.link(q); q.location=l; q.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler(); sc.camera=q; sc.render.filepath=f'{PIC}/cl_{n}.png'; bpy.ops.render.render(write_still=True)
say('ALLDONE')
