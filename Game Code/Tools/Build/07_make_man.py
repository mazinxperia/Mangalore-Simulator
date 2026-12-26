"""Blender: a man who is nobody in particular. Neutral Unreal head and hands on Unreal's male walking skeleton, with our own T-shirt, jeans, sneakers and hair.
-- <Player folder> <picture folder>   Colours are stored on the mesh, so Unreal can make many different people from it."""
import bpy,bmesh,sys,os,math,random
import numpy as np
from mathutils import Vector,Matrix,noise
from mathutils.bvhtree import BVHTree
D,PIC=sys.argv[-2],sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; A={}
for n in('Manny','Body','Face'):
    b=set(bpy.data.objects); bpy.ops.wm.fbx_import(filepath=D+f'/{n}.fbx'); N=set(bpy.data.objects)-b; A[n]=(next(o for o in N if o.type=='ARMATURE'),next(o for o in N if o.type=='MESH'))
MA,MM=A['Manny']; BN={b.name for b in MA.data.bones}; wb=lambda a,k:a.matrix_world@a.data.bones[k].matrix_local; hd=lambda k:np.array((MA.matrix_world@MA.data.bones[k].head_local)[:])
def up(a,k):
    b=a.data.bones.get(k)
    while b and b.name not in BN: b=b.parent
    return b.name if b else 'pelvis'
def data(o,a):
    """world points, faces, material per face, weights (points x Manny bones)"""
    me=o.data; V=np.array([(o.matrix_world@v.co)[:] for v in me.vertices]); F=[tuple(p.vertices) for p in me.polygons]; M=[p.material_index for p in me.polygons]; g=[x.name for x in o.vertex_groups]; m=[up(a,k) for k in g]; W=np.zeros((len(V),len(BL)),np.float32)
    for i,v in enumerate(me.vertices):
        for e in v.groups: W[i,BI[m[e.group]]]+=e.weight
    W/=np.maximum(W.sum(1,keepdims=True),1e-6); return V,F,M,W,g
BL=[b.name for b in MA.data.bones]; BI={k:i for i,k in enumerate(BL)}
def refit(V,W,a):
    """give the neutral parts the proportions of the walking skeleton"""
    out=np.zeros_like(V); H=np.c_[V,np.ones(len(V))]
    for k,i in BI.items():
        w=W[:,i]
        if w.max()<=0 or k not in a.data.bones: 
            if w.max()>0: out+=w[:,None]*V
            continue
        T=np.array(wb(MA,k)@wb(a,k).inverted()); T[:3,:3]=(lambda R:R/np.cbrt(np.linalg.det(R)))(T[:3,:3]); src=np.array(wb(a,k).translation); dst=np.array(wb(MA,k).translation); out+=w[:,None]*((V-src)@T[:3,:3].T+dst)
    return out
mv,mf,mm_,mw,_=data(MM,MA); PARTS=[]
def part(name,V,F,W,col,uv=None): PARTS.append((name,np.asarray(V,float),F,np.asarray(W,float),np.asarray(col,float),uv)); print('PART',name,len(V),len(F),flush=True)
lin=lambda *c:np.array([(v/255/12.92 if v<=10 else ((v/255+.055)/1.055)**2.4) for v in c])
def comp(V,F,keep):
    keep=np.asarray(keep); ix=-np.ones(len(V),int); used=sorted({i for f,k in zip(F,keep) if k for i in f}); ix[used]=range(len(used)); return np.array(used),[tuple(ix[i] for i in f) for f,k in zip(F,keep) if k]
def normals(V,F):
    N=np.zeros_like(V)
    for f in F: a=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]); N[list(f)]+=a
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
SKIN=lin(156,108,80); rn=random.Random(4); NZ=lambda p,s:noise.noise(Vector(p)*s)
# ------------------------------------------------------------------ head
o=A['Face'][1]; V,F,M,W,g=data(o,A['Face'][0]); lip=np.zeros(len(V)); 
for i,v in enumerate(o.data.vertices):
    for e in v.groups:
        n=g[e.group]
        if 'Lip' in n and 'Skin' not in n: lip[i]+=e.weight
FB=A['Face'][0]; fp=lambda k:np.array((FB.matrix_world@FB.data.bones[k].head_local)[:]); V2=refit(V,W,FB); off=lambda p:hd('neck_02')+(p+(hd('head')-fp('head'))-hd('neck_02'))*1.045; HC=hd('neck_02')+(hd('head')+np.array([0,.012,.085])-hd('neck_02'))*1.045; mats=[m.name if m else '' for m in o.data.materials]; mn=lambda i:mats[i].split('_shader')[0]
hf=[mn(m)=='head' for m in M]; u,f=comp(V2,F,hf); hv=V2[u]; hw=W[u]; ear0=np.zeros(len(V)); 
for i,v in enumerate(o.data.vertices):
    for e in v.groups:
        if 'Ear' in g[e.group]: ear0[i]+=e.weight
ear=ear0[u]; sk=1+.045*hw[:,BI['head']]; hv=hd('neck_02')+(hv-hd('neck_02'))*sk[:,None]; neckz=hd('neck_01')[2]; keep=[min(hv[i][2] for i in q)>neckz-.105 and max(abs(hv[i][0]) for i in q)<.112 for q in f]; u2,hfaces=comp(hv,f,keep); hv=hv[u2]; hw=hw[u2]; ear=ear[u2]; hl=np.clip((lip[u][u2]-.45)/.40,0,1); hn=normals(hv,hfaces)
face_z=off(fp('FACIAL_C_LipUpper'))[2] if 'FACIAL_C_LipUpper' in FB.data.bones else HC[2]-.07; col=np.tile(SKIN,(len(hv),1)); x,y,z=hv.T; rel=hv-HC
col*=(1+.05*np.array([NZ(p,45) for p in hv])+.05*np.array([NZ(p,130) for p in hv]))[:,None]; front=np.clip((-rel[:,1]-.02)/.05,0,1); red=np.exp(-((np.abs(x)-.043)**2/.0004+(z-(HC[2]-.045))**2/.0005))*front+np.exp(-(x**2/.0002+(z-(HC[2]-.045))**2/.0003))*front*.8+np.clip((np.abs(x)-.072)/.01,0,1)*.6; col*=1+red[:,None]*np.array([.16,-.03,-.06]); col=col*(1-.62*hl[:,None])+lin(132,78,68)*.62*hl[:,None]
jaw=np.clip((face_z+.020-z)/.02,0,1)*np.clip((z-(face_z-.075))/.02,0,1)*np.clip((.05-rel[:,1])/.03,0,1); mou=np.exp(-((z-(face_z+.012))**2/.00008))*(np.abs(x)<.032)*front; beard=np.clip(jaw+mou*.8,0,1)*(hl<.3)*np.clip(.85+.35*np.array([NZ(p,260) for p in hv]),.5,1); col=col*(1-beard[:,None]*np.array([.30,.28,.24]))
# scalp: darker below the hair
th=np.arctan2(np.abs(rel[:,0]),-rel[:,1]); hl_z=np.interp(th,[0,.45,.80,1.05,1.30,1.60,1.85,2.4,3.14],[.057,.054,.040,.010,-.022,-.006,-.040,-.082,-.090])+.006*np.array([NZ(p,38) for p in hv]); scalp=np.clip((rel[:,2]-hl_z)/.014,0,1)*(ear<.12); col=col*(1-scalp[:,None]*.80); part('Skin',hv,hfaces,hw,col)
for k,c,nm in(('teeth',(206,196,178),'Skin'),('eyeEdge',(70,40,34),'Skin'),('cartilage',(170,110,96),'Skin')):
    u,f=comp(V2,F,[mn(m).startswith(k) for m in M]); len(u) and part(nm,hd('neck_02')+(V2[u]-hd('neck_02'))*1.045,f,W[u],np.tile(lin(*c),(len(u),1)))
for s in('eyeLeft','eyeRight'):
    u,f=comp(V2,F,[mn(m).startswith(s) for m in M]); e=V2[u]; ce=(e.min(0)+e.max(0))/2; d=(e-ce); r=np.linalg.norm(d,axis=1); d/=r[:,None]; fw=np.array([0,-1,0]); an=np.degrees(np.arccos(np.clip(d@fw,-1,1))); iris=lin(74,44,26)*(1+.35*np.array([NZ(p,900) for p in e]))[:,None]; c=np.where(an[:,None]<9.5,lin(8,6,6),np.where(an[:,None]<24,iris,np.where(an[:,None]<27,lin(30,20,16),lin(214,204,196)))); e2=hd('neck_02')+(e-hd('neck_02'))*1.045; part('Eye',e2,f,W[u],c)
# ------------------------------------------------------------------ arms and hands
o=A['Body'][1]; V,F,M,W,g=data(o,A['Body'][0]); V2=refit(V,W,A['Body'][0]); n=normals(V2,F); arm=[BI[k] for k in BL if k.startswith(('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky'))]; low=[BI[k] for k in BL if k.startswith('lowerarm')]; hnd=[BI[k] for k in BL if k.startswith(('hand','thumb','index','middle','ring','pinky'))]; V2=V2+n*(W[:,arm].sum(1)*.0045+W[:,low].sum(1)*.0030)[:,None]
def along(P,s): a,b=hd('upperarm_'+s),hd('lowerarm_'+s); return ((P-a)@(b-a))/((b-a)@(b-a))
wa=W[:,arm].sum(1); ts=np.where(V2[:,0]>0,along(V2,'l'),along(V2,'r')); u,f=comp(V2,F,[min(wa[i] for i in q)>.55 and min(ts[i] for i in q)>.38 for q in F]); av=V2[u]; ah=W[u][:,hnd].sum(1); c=np.tile(SKIN,(len(av),1))*(1+.05*np.array([NZ(p,60) for p in av])+.05*np.array([NZ(p,16) for p in av]))[:,None]; c*=1-ah[:,None]*np.array([.04,.07,.08]); part('Skin',av,f,W[u],c)
# ------------------------------------------------------------------ cloth: smooth body volume first, then cut and hang
def obj(V,F,n='t'): m=bpy.data.meshes.new(n); m.from_pydata([tuple(v) for v in V],[],[tuple(int(i) for i in f) for f in F]); m.update(); q=bpy.data.objects.new(n,m); sc.collection.objects.link(q); return q
def volume(size,grow,it):
    q=obj(mv,mf); d=q.modifiers.new('d','DISPLACE'); d.strength=grow; d.mid_level=0; r=q.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=size; s=q.modifiers.new('s','SMOOTH'); s.iterations=it; s.factor=.5; e=q.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=bpy.data.meshes.new_from_object(e); bpy.data.objects.remove(q); bm=bmesh.new(); bm.from_mesh(m); return bm
BV=BVHTree.FromPolygons([tuple(v) for v in mv],[tuple(f) for f in mf])
def wfrom(P,smooth=6,F=None):
    W=np.zeros((len(P),len(BL)))
    for i,p in enumerate(P):
        h=BV.find_nearest(Vector(p)); q=mf[h[2]]; d=np.array([1/max(np.linalg.norm(mv[j]-np.array(h[0])),1e-4) for j in q]); d/=d.sum(); W[i]=sum(a*mw[j] for a,j in zip(d,q))
    if F:
        n=len(P); a=np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]); a=np.r_[a,a[:,::-1]]
        for _ in range(smooth): S=np.zeros_like(W); np.add.at(S,a[:,0],W[a[:,1]]); c=np.bincount(a[:,0],minlength=n)[:,None]; W=.4*W+.6*S/np.maximum(c,1)
    return W/np.maximum(W.sum(1,keepdims=True),1e-6)
def arrays(bm):
    bm.verts.ensure_lookup_table(); bm.verts.index_update(); return np.array([v.co[:] for v in bm.verts]),[tuple(v.index for v in f.verts) for f in bm.faces]
def big(bm):
    """keep only the largest connected piece"""
    left=set(bm.faces); best=[]
    while left:
        s=[left.pop()]; g=[s[0]]
        while s:
            f=s.pop()
            for e in f.edges:
                for q in e.link_faces:
                    if q in left: left.discard(q); s.append(q); g.append(q)
        if len(g)>len(best): best=g
    k=set(best); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f not in k],context='FACES')
def cut(bm,faces,co,no):
    fs=set(faces); g=list(fs)+list({e for f in fs for e in f.edges})+list({v for f in fs for v in f.verts}); bmesh.ops.bisect_plane(bm,geom=g,dist=1e-5,plane_co=Vector(co),plane_no=Vector(no),clear_outer=True)
def isocut(bm,S):
    """cut the cloth exactly where S = 0 and keep the side where S > 0"""
    val={v:S(v.co) for v in bm.verts}; new=[]
    for e in list(bm.edges):
        a,b=e.verts; x,y=val[a],val[b]
        if x*y<0: ne,nv=bmesh.utils.edge_split(e,a,min(max(x/(x-y),.03),.97)); val[nv]=0.; new.append(nv)
    bmesh.ops.connect_verts(bm,verts=new); bmesh.ops.delete(bm,geom=[f for f in bm.faces if sum(val.get(v,0.) for v in f.verts)<0],context='FACES')
def ribbon(name,L,N,w,lift,col,W=None,close=False):
    """thin sewn band that follows a line on the cloth"""
    L=np.asarray(L); N=np.asarray(N); n=len(L); T=np.roll(L,-1,0)-np.roll(L,1,0)
    if not close: T[0]=L[1]-L[0]; T[-1]=L[-1]-L[-2]
    B=np.cross(T,N); B/=np.maximum(np.linalg.norm(B,axis=1,keepdims=True),1e-9); V=np.concatenate([L-B*w/2+N*lift*.2,L-B*w*.32+N*lift,L+B*w*.32+N*lift,L+B*w/2+N*lift*.2]); F=[]
    for i in range(n if close else n-1): j=(i+1)%n; F+=[(k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i) for k in range(3)]
    part(name,V,F,wfrom(V) if W is None else W,np.ones((len(V),3))*col)
def hemturn(bm,depth=.012,inn=.0035):
    """cloth edge turned inside, so it looks thick"""
    be=[e for e in bm.edges if e.is_boundary]; r=bmesh.ops.extrude_edge_only(bm,edges=be); vs=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]; bm.normal_update(); mid={v:next((e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in vs),None) for v in vs}
    for v in vs:
        o=mid[v]
        if o: v.co=o.co-o.normal*inn
    r=bmesh.ops.extrude_edge_only(bm,edges=[e for e in bm.edges if e.is_boundary]); vs2=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]
    for v in vs2:
        o=next((e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in vs2),None); q=mid.get(o)
        if q:
            far=[e.other_vert(q) for e in q.link_edges if e.other_vert(q) not in vs and not any(e.other_vert(q).co==w.co for w in vs)]; dr=sum(((w.co-q.co) for w in far),Vector()); v.co=o.co+(dr.normalized()*depth if dr.length>1e-6 else Vector())
# ---- T-shirt
UA={s:(hd('upperarm_'+s),hd('lowerarm_'+s)) for s in 'lr'}; bm=volume(.0095,.012,9); big(bm); P,F=arrays(bm); w=wfrom(P); wa=w[:,arm].sum(1); wn=w[:,[BI['neck_01'],BI['neck_02'],BI['head']]].sum(1)
SL=.66
def Ssleeve(co):
    p=np.array(co)
    for s,sg in(('l',1),('r',-1)):
        a,b=UA[s]
        if p[0]*sg>.17:
            u=((p-a)@(b-a))/((b-a)@(b-a)); d=np.linalg.norm((p-a)-(b-a)*u)
            if u>.30 and (d<.125 or (u>1.0 and p[0]*sg>.245)): return SL-u
    return 1.
isocut(bm,Ssleeve); big(bm); isocut(bm,lambda c:c.z-.872); big(bm); nz=hd('neck_01'); NC=np.array([0,nz[1]-.012]); isocut(bm,lambda c:nz[2]+.045-c.z); big(bm); RYF,RYB=.119,.088; isocut(bm,lambda c:(math.sqrt((c.x/.082)**2+((c.y-NC[1])/(RYF if c.y<NC[1] else RYB))**2)-1) if c.z>1.38 else 1.); big(bm)
P,F=arrays(bm); N=normals(P,F); wa=wfrom(P)[:,arm].sum(1); cy=np.array([np.interp(p[2],[.88,1.0,1.15,1.3,1.45],[.0,-.01,-.02,-.02,.0]) for p in P]); q=np.stack([P[:,0],P[:,1]-cy],1); R=np.linalg.norm(q,axis=1); TH=np.arctan2(q[:,0],-q[:,1]); body=np.clip(1-wa*1.6,0,1); bins=np.linspace(-math.pi,math.pi,49); ch=(P[:,2]>1.24)&(P[:,2]<1.36)&(wa<.25); prof=np.array([R[ch&(np.abs((TH-b+math.pi)%(2*math.pi)-math.pi)<.14)].max() if (ch&(np.abs((TH-b+math.pi)%(2*math.pi)-math.pi)<.14)).any() else .16 for b in bins]); prof=np.convolve(np.r_[prof[-4:-1],prof,prof[1:4]],np.ones(7)/7,'valid'); tgt=np.interp(TH,bins,prof); hang=np.clip((1.30-P[:,2])/.10,0,1)*body; newR=np.maximum(R,R+(tgt*.97-R)*.46*hang); fold=np.array([noise.noise(Vector((math.sin(t)*2.6+z*1.1,math.cos(t)*2.6,z*2.0+3))) for t,z in zip(TH,P[:,2])]); fold2=np.array([noise.noise(Vector((p[0]*9+p[2]*7,p[1]*9,p[2]*5))) for p in P]); dn=np.clip((1.36-P[:,2])/.42,0,1); sidef=np.exp(-((np.abs(np.abs(TH)-1.57))/.45)**2); newR=newR+(fold*.012*dn+fold2*.0060*(.35+dn)+sidef*.0045*np.sin(P[:,2]*62+np.abs(TH)*5)*np.clip((1.28-P[:,2])/.1,0,1)*np.clip((P[:,2]-.95)/.1,0,1))*body; newR=np.maximum(newR,R+.0055+.004*dn); k=newR/np.maximum(R,1e-6); P2=P.copy(); P2[:,0]=q[:,0]*k; P2[:,1]=q[:,1]*k+cy; sl=np.clip(wa*1.6-.2,0,1); 
for s,sg in(('l',1),('r',-1)):
    a,b=UA[s]; ax=(b-a)/np.linalg.norm(b-a); u=((P2-a)@(b-a))/((b-a)@(b-a)); q3=(P2-a)-np.outer((P2-a)@ax,ax); d3=np.linalg.norm(q3,axis=1); m_=(P2[:,0]*sg>.16)*np.clip((u+.05)/.30,0,1)*sl; goal=np.interp(u,[-.1,.15,.40,.66],[.083,.074,.070,.0735])+.0055*np.array([NZ(p,24) for p in P])+.0025*np.sin(u*30+np.array([NZ(p,9) for p in P])*4); P2+= (q3/np.maximum(d3,1e-6)[:,None])*((np.minimum(d3,goal*1.02)-d3)*m_+np.maximum(goal*.94-np.minimum(d3,goal),0)*m_)[:,None]
P2+=N*(.002*np.array([NZ(p,60) for p in P]))[:,None]
for v,p in zip(bm.verts,P2): v.co=p
for _ in range(2): bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.35,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if v.is_boundary],factor=.0,use_axis_x=True,use_axis_y=True,use_axis_z=True); bm.normal_update(); hemturn(bm); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); P,F=arrays(bm); W=wfrom(P,14,F); d=P[:,2]; c=np.ones((len(P),3))*(1-.05*np.array([max(0,-NZ(p,14)) for p in P]))[:,None]; part('Shirt',P,F,W,c); TEE=(P,F)
hb0=BVHTree.FromPolygons([tuple(v) for v in P],[tuple(f) for f in F]); th_=np.linspace(0,2*math.pi,73)[:-1]; CL=[];CN=[]
for a in th_:
    d=np.array([math.sin(a)*.082,-math.cos(a)*(RYF if math.cos(a)>0 else RYB)]); e=np.array([NC[0]+d[0],NC[1]+d[1]]); h=hb0.ray_cast(Vector((e[0]+d[0]*.07,e[1]+d[1]*.07,1.75)),Vector((0,0,-1))); CL.append(np.array(h[0]) if h[0] is not None else (CL[-1] if CL else np.array([e[0],e[1],1.5])))
CL=np.array(CL); 
for _ in range(5): CL=.5*CL+.25*(np.roll(CL,1,0)+np.roll(CL,-1,0))
dc=np.stack([CL[:,0]-NC[0],CL[:,1]-NC[1],np.zeros(len(CL))],1); dc/=np.linalg.norm(dc,axis=1,keepdims=True); prof=[(.004,.000),(.0015,.0045),(-.006,.0085),(-.0125,.0115),(-.0150,.0100),(-.0135,.0070),(-.004,.0005)]; V=np.concatenate([CL+dc*a+np.array([0,0,b]) for a,b in prof]); n=len(CL); FF_=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(prof)-1) for i in range(n)]; w=wfrom(V,4,FF_); part('Shirt',V,FF_,w,np.ones((len(V),3))*.90)
def ring(cz,name,w,lift,col,src,rad=.30,n=90,cx=0.,cy_=0.):
    hb=BVHTree.FromPolygons([tuple(v) for v in src[0]],[tuple(f) for f in src[1]]); L=[];N_=[]
    for a in np.linspace(0,2*math.pi,n+1)[:-1]:
        d=np.array([math.sin(a),-math.cos(a),0]); h=hb.ray_cast(Vector((cx+d[0]*rad,cy_+d[1]*rad,cz)),Vector((-d[0],-d[1],0)))
        if h[0] is not None: L.append(h[0][:]); N_.append(d)
    len(L)>8 and ribbon(name,L,N_,w,lift,col,None,True)
ring(.897,'Shirt',.0045,.0011,.80,TEE)
# ---- jeans
bm=volume(.0095,.004,8); big(bm); P,F=arrays(bm); wa=wfrom(P)[:,arm].sum(1); bmesh.ops.delete(bm,geom=[v for v,k in zip(bm.verts,wa) if k>.35],context='VERTS'); cut(bm,list(bm.faces),(0,0,.985),(0,0,1)); cut(bm,list(bm.faces),(0,0,.062),(0,0,-1)); big(bm); P,F=arrays(bm); N=normals(P,F); P2=P.copy()
for s,sg in(('l',1),('r',-1)):
    a,b,c_=hd('thigh_'+s),hd('calf_'+s),hd('foot_'+s); zz=[c_[2],b[2],a[2]]; ax_=lambda z:np.array([np.interp(z,zz,[c_[0],b[0],a[0]]),np.interp(z,zz,[c_[1]+.012,b[1]+.006,a[1]])]); side=(P[:,0]*sg>0)
    for i in np.where(side)[0]:
        p=P[i]; cxy=ax_(p[2]); v=p[:2]-cxy; r=max(np.linalg.norm(v),1e-5); lo=np.interp(p[2],[.06,.12,.30,.50,.70,.80,.98],[.014,.012,.009,.009,.008,.007,.005]); ang=math.atan2(v[0],-v[1]); rmin=np.interp(p[2],[.06,.14,.30,.50,.72],[.0645,.0610,.0640,.0700,.0]); r2=max(r+lo,rmin) if p[2]<.72 else r+lo; r2=min(r2,np.interp(p[2],[.06,.10,.16,.24],[.068,.066,.070,.30])); st=np.interp(p[2],[.06,.10,.17,.26,.42,.50,.58,.75,.95],[.9,1.3,1.0,.35,.5,1.,.6,.45,.4]); wr=noise.noise(Vector((math.sin(ang)*1.5,math.cos(ang)*1.5+sg*5,p[2]*30+math.sin(ang*1.0+sg)*1.6)))*.0085*st+noise.noise(Vector((p[0]*24,p[1]*24,p[2]*13)))*.0050+.0030*st*math.sin(p[2]*70+3*math.sin(ang+sg)+4*noise.noise(Vector((p[0]*8,p[1]*8,p[2]*6)))); r2+=wr; P2[i,:2]=cxy+v/r*r2
for v,p in zip(bm.verts,P2): v.co=p
bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.3,use_axis_x=True,use_axis_y=True,use_axis_z=True); bm.normal_update(); hemturn(bm,.02,.004); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); P,F=arrays(bm); N=normals(P,F); W=wfrom(P,10,F); fade=np.array([np.interp(p[2],[.1,.35,.5,.62,.9],[0,.12,.40,.45,.15]) for p in P])*np.clip(-N[:,1],0,1); c=np.ones((len(P),3))*(1+.55*fade-.10*np.array([NZ(p,20) for p in P]))[:,None]; part('Jeans',P,F,W,c); JP,JF,JN,JW=P,F,N,W
for sg in(1,-1):                                                                   # back pockets
    k=[all(.030<JP[i][0]*sg<.128 and .775+abs(JP[i][0]*sg-.079)*.28<JP[i][2]<.902 for i in f) and np.mean([JN[i][1] for i in f])>.35 for f in JF]; u,f=comp(JP,JF,k)
    if len(u): part('Jeans',JP[u]+JN[u]*.0032,f,JW[u],np.ones((len(u),3))*.80)
hbj=BVHTree.FromPolygons([tuple(v) for v in JP],[tuple(f) for f in JF])
for s,sg in(('l',1),('r',-1)):                                                    # side seams and turned-up edge
    L=[];N_=[]
    for z in np.linspace(.92,.075,70):
        c_=np.array([np.interp(z,[hd('foot_'+s)[2],hd('calf_'+s)[2],hd('thigh_'+s)[2]],[hd('foot_'+s)[0],hd('calf_'+s)[0],hd('thigh_'+s)[0]]),np.interp(z,[.08,.5,.93],[hd('foot_'+s)[1]+.012,hd('calf_'+s)[1]+.004,hd('thigh_'+s)[1]])]); h=hbj.ray_cast(Vector((sg*.45,c_[1],z)),Vector((-sg,0,0)))
        if h[0] is not None: L.append(h[0][:]); N_.append([sg,0,0])
    ribbon('Jeans',L,N_,.0085,.0016,.66)
    ring(.082,'Jeans',.0050,.0012,.62,(JP,JF),.12,48,hd('foot_'+s)[0],hd('foot_'+s)[1]+.012)
# ---- sneakers
def shoe(s,sg):
    an,ba=hd('foot_'+s),hd('ball_'+s); d=ba-an; d[2]=0; d/=np.linalg.norm(d); sd=np.array([-d[1],d[0],0])*sg*-1; heel=an-d*.062; heel[2]=0.; L=.292; nS,nR=46,26; S=.5-.5*np.cos(np.linspace(0,math.pi,nS)); wO=np.interp(S,[0,.012,.05,.12,.3,.5,.68,.84,.93,.975,.993,1],[.004,.016,.029,.036,.038,.043,.052,.050,.041,.027,.013,.003]); wI=np.interp(S,[0,.012,.05,.12,.3,.5,.68,.84,.93,.975,.993,1],[.004,.016,.029,.036,.034,.036,.047,.047,.040,.027,.013,.003]); top=np.interp(S,[0,.03,.10,.20,.32,.44,.60,.78,.90,.97,1],[.060,.084,.098,.102,.102,.096,.078,.064,.057,.047,.032]); sole=np.interp(S,[0,.3,.7,1],[.030,.028,.024,.026]); UP=[];SO=[]
    for i,t in enumerate(S):
        c=heel+d*(t*L); 
        for j in range(nR):
            a=math.pi*j/(nR-1); x_=math.cos(a); y_=math.sin(a); w=(wO if x_>0 else wI)[i]; e=.62 if t<.45 else .74; X=np.sign(x_)*abs(x_)**e*w; Z=sole[i]+(top[i]-sole[i])*y_**(.80); UP.append(c+sd*X+np.array([0,0,Z]))
        for z,g_ in((0.,.90),(.004,1.0),(sole[i]*.5,1.045),(sole[i]*.94,1.05),(sole[i]*1.02,1.00)):
            for q in(-1,1): SO.append(c+sd*(q*((wO if q>0 else wI)[i]*g_+.0015))+np.array([0,0,z]))
    UP=np.array(UP); SO=np.array(SO); FU=[(i*nR+j,(i+1)*nR+j,(i+1)*nR+j+1,i*nR+j+1) for i in range(nS-1) for j in range(nR-1)]; k=10; FS=[]
    ring=[0,2,4,6,8,9,7,5,3,1]
    for i in range(nS-1):
        for a,b in zip(ring,ring[1:]+ring[:1]): FS.append((i*k+a,(i+1)*k+a,(i+1)*k+b,i*k+b))
    FS+= [tuple(ring),tuple((nS-1)*k+r for r in ring[::-1])]
    if sg<0: pass
    fw=np.clip((UP-ba)@d/.03+.5,0,1); w=np.zeros((len(UP),len(BL))); w[:,BI['ball_'+s]]=fw; w[:,BI['foot_'+s]]=1-fw; fs=np.clip((SO-ba)@d/.03+.5,0,1); w2=np.zeros((len(SO),len(BL))); w2[:,BI['ball_'+s]]=fs; w2[:,BI['foot_'+s]]=1-fs; part('Shoe',UP,FU,w,np.ones((len(UP),3))*(1+.04*np.array([NZ(p,90) for p in UP]))[:,None]); part('Sole',SO,FS,w2,np.ones((len(SO),3)))
    LV=[];LF=[]
    for m in range(6):                                                              # laces
        t=.37+m*.052; i=int(np.argmin(abs(S-t))); c=heel+d*(t*L); n=len(LV)
        for h in range(9): b=math.pi*(.30+.40*h/8); w_=(wO+wI)[i]/2; X=math.cos(b)*w_*.92; Z=sole[i]+(top[i]-sole[i])*math.sin(b)**.80+.0035; LV+= [c+sd*X+np.array([0,0,Z])-d*.0035,c+sd*X+np.array([0,0,Z+.0022]),c+sd*X+np.array([0,0,Z])+d*.0035]
        for h in range(8): q=n+h*3; LF+=[(q,q+3,q+4,q+1),(q+1,q+4,q+5,q+2)]
    w=np.zeros((len(LV),len(BL))); w[:,BI['foot_'+s]]=1; part('Lace',LV,LF,w,np.ones((len(LV),3)))
shoe('l',1); shoe('r',-1)
# ---- hair: thousands of short tapered strands over the scalp
tri=[(f[0],f[i],f[i+1]) for f in hfaces for i in range(1,len(f)-1)]; T3=np.array(tri); sm=scalp[T3].mean(1); ar=np.linalg.norm(np.cross(hv[T3[:,1]]-hv[T3[:,0]],hv[T3[:,2]]-hv[T3[:,0]]),axis=1)*np.clip(sm*1.2-.1,0,1); pr=ar/ar.sum(); r=np.random.default_rng(7); ns=15000; pick=r.choice(len(T3),ns,p=pr); b1=np.sqrt(r.random(ns)); b2=r.random(ns); bc=np.stack([1-b1,b1*(1-b2),b1*b2],1); root=(hv[T3[pick]]*bc[:,:,None]).sum(1); nr=(hn[T3[pick]]*bc[:,:,None]).sum(1); nr/=np.linalg.norm(nr,axis=1,keepdims=True); wh=HC+np.array([.012,.055,.085]); H=[];HF=[];HCc=[]
for i in range(ns):
    p=root[i]; n=nr[i]; rl=p-HC; topk=np.clip((rl[2]-.045)/.045,0,1); f=p-wh; f=f-n*(f@n); f/=max(np.linalg.norm(f),1e-6); dn=np.array([0,0,-1.])-n*(-n[2]); dn/=max(np.linalg.norm(dn),1e-6); fr=np.array([.35,-1,0.]); fr=fr-n*(fr@n); fr/=max(np.linalg.norm(fr),1e-6); g_=f*.60+fr*topk*.70+dn*(1-topk)*1.0+r.normal(size=3)*.17; g_-=n*(g_@n); g_/=max(np.linalg.norm(g_),1e-6); L=(.0095+.036*topk)*r.uniform(.75,1.25)*np.clip(scalp[T3[pick[i]]].mean()+.2,.35,1); lift=.20+.36*topk; w=.00125*r.uniform(.7,1.3); sd=np.cross(g_,n); a=p-n*.001; q1=p+(g_*.45+n*lift*.42)*L; q2=p+(g_*1.0+n*lift*.48)*L; k=len(H); H+=[a-sd*w,a+sd*w,q1-sd*w*.9,q1+sd*w*.9,q2]; HF+=[(k,k+1,k+3,k+2),(k+2,k+3,k+4)]; cc=r.uniform(.70,1.45); HCc+=[[cc*.7]*3]*2+[[cc]*3]*2+[[cc*1.15]*3]
w=np.zeros((len(H),len(BL))); w[:,BI['head']]=1; part('Hair',H,HF,w,HCc)
B_=[];BF=[]
for s,sg in(('L',1),('R',-1)):                                                     # eyebrows
    ks=[f'FACIAL_{s}_ForeheadIn',f'FACIAL_{s}_ForeheadMid',f'FACIAL_{s}_ForeheadOut']; pt=[off(fp(k)) for k in ks if k in FB.data.bones]; ey=V2 if False else None
    ez=np.mean([PARTS[j][1].mean(0)[2] for j in range(len(PARTS)) if PARTS[j][0]=='Eye']); ex=abs(np.mean([PARTS[j][1].mean(0)[0] for j in range(len(PARTS)) if PARTS[j][0]=='Eye' and PARTS[j][1].mean(0)[0]*sg>0]))
    hb=BVHTree.FromPolygons([tuple(v) for v in hv],[tuple(f) for f in hfaces])
    for i in range(210):
        t=r.random(); X=sg*(ex-.017+.043*t); Z=ez+.0205+.0055*math.sin(min(t,.68)/.68*1.57)-.0075*max(0,t-.68)/.32+r.normal()*.0021*(1-.55*t); h=hb.ray_cast(Vector((X,HC[1]-.25,Z)),Vector((0,1,0)))
        if h[0] is None: continue
        p=np.array(h[0]); n=np.array(h[1]); n=n if n[1]<0 else -n; g_=np.array([sg*1.,0,.35-.75*t]); g_-=n*(g_@n); g_/=np.linalg.norm(g_); sd=np.cross(g_,n); L=.0070*r.uniform(.7,1.2); w=.00036; k=len(B_); B_+=[p-sd*w,p+sd*w,p+g_*L+n*.0012]; BF+=[(k,k+1,k+2)]
if B_: w=np.zeros((len(B_),len(BL))); w[:,BI['head']]=1; part('Hair',B_,BF,w,np.ones((len(B_),3))*.8)
# ------------------------------------------------------------------ join
VV=[];FF=[];MI=[];WW=[];CC=[];mt=[];n=0
for name,V,F,W,c,_ in PARTS:
    if name not in mt: mt.append(name)
    VV.append(V); FF+=[tuple(int(i)+n for i in f) for f in F]; MI+=[mt.index(name)]*len(F); WW.append(W); CC.append(c); n+=len(V)
VV=np.concatenate(VV); WW=np.concatenate(WW); CC=np.clip(np.concatenate(CC),0,1.6); me=bpy.data.meshes.new('SK_Man'); inv=MA.matrix_world.inverted(); me.from_pydata([tuple(inv@Vector(v)) for v in VV],[],FF); me.polygons.foreach_set('material_index',MI); me.polygons.foreach_set('use_smooth',[True]*len(FF)); pv={'Skin':(1,1,1),'Eye':(1,1,1),'Shirt':lin(116,132,146),'Jeans':lin(48,60,84),'Shoe':lin(222,220,214),'Sole':lin(232,230,224),'Lace':lin(236,234,228),'Hair':lin(26,19,16)}
for m in mt: x=bpy.data.materials.new('MP_'+m); x.use_nodes=True; me.materials.append(x); b=next(q for q in x.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); a=x.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; mx=x.node_tree.nodes.new('ShaderNodeVectorMath'); mx.operation='MULTIPLY'; mx.inputs[1].default_value=tuple(pv[m]); x.node_tree.links.new(a.outputs[0],mx.inputs[0]); x.node_tree.links.new(mx.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value={'Eye':.08,'Skin':.5,'Hair':.62}.get(m,.85)
ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.c_[CC,np.ones(len(CC))].astype(np.float32).ravel()); uv=me.uv_layers.new(name='UVMap'); me.update(); NN=np.array([p.normal[:] for p in me.polygons]); L=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',L); lp=np.repeat(np.arange(len(FF)),[len(f) for f in FF]); nn=np.abs(NN[lp]); q=VV[L]; U=np.where((nn[:,2]>np.maximum(nn[:,0],nn[:,1]))[:,None],q[:,:2],np.where((nn[:,0]>nn[:,1])[:,None],q[:,[1,2]],q[:,[0,2]])); uv.data.foreach_set('uv',U.astype(np.float32).ravel())
ob=bpy.data.objects.new('SK_Man',me); sc.collection.objects.link(ob); ob.parent=MA; md=ob.modifiers.new('Armature','ARMATURE'); md.object=MA; gi=[ob.vertex_groups.new(name=k) if WW[:,i].max()>0 else None for i,k in enumerate(BL)]
top=np.argsort(-WW,axis=1)[:,:6]
for i in range(len(VV)):
    s=WW[i,top[i]].sum()
    for j in top[i]:
        w=WW[i,j]/s
        if w>.008: gi[j].add([i],float(w),'REPLACE')
keepm=MA.matrix_world.copy(); MA.parent=None; MA.matrix_world=keepm; bpy.context.view_layer.update()
for o in list(bpy.data.objects):
    if o not in(ob,MA): bpy.data.objects.remove(o)
MA.name='root'; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); MA.select_set(True); bpy.context.view_layer.objects.active=MA
print('MAN points',len(VV),'faces',len(FF),'z',VV.min(0).round(3),VV.max(0).round(3),mt)
# ------------------------------------------------------------------ pictures
def cam(loc,tgt,l): c=bpy.data.cameras.new('c'); c.lens=l; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
l=bpy.data.lights.new('l','SUN'); l.energy=3; lo=bpy.data.objects.new('l',l); sc.collection.objects.link(lo); lo.rotation_euler=(.9,.2,.5); l2=bpy.data.lights.new('l2','SUN'); l2.energy=1.4; lo2=bpy.data.objects.new('l2',l2); sc.collection.objects.link(lo2); lo2.rotation_euler=(-1.,-.3,.2); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.47,.52,1)
sc.render.engine='CYCLES'; sc.cycles.samples=20; sc.cycles.device='CPU'; sc.render.resolution_x=520; sc.render.resolution_y=900
for i,(a,b,c) in enumerate((((-1.2,-3.0,1.25),(0,0,.93),50),((1.4,2.9,1.35),(0,0,.95),50),((.40,-.95,1.72),(0,-.02,1.62),58))): sc.camera=cam(a,b,c); sc.render.filepath=f'{PIC}/man{i}.png'; bpy.ops.render.render(write_still=True)
# Unreal wants centimetres and no scale on the root bone
print('ARM',[round(v,4) for v in MA.matrix_world.to_scale()],[round(v,3) for v in MA.matrix_world.to_euler()]); MA.matrix_world=Matrix.Identity(4); sc.unit_settings.scale_length=.01; bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); MA.select_set(True); bpy.context.view_layer.objects.active=MA
bpy.ops.export_scene.fbx(filepath=D+'/SK_Man.fbx',use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='OFF',colors_type='LINEAR',use_tspace=False)
print('ALLDONE',flush=True); os._exit(0)
