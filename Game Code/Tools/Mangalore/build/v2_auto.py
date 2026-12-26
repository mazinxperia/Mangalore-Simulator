"""Blender: the yellow auto (iGauravRajput, CC BY 4.0; one textured piece) becomes a real vehicle: lighter mesh, parts found by colour and place, own glass mesh, plates and sticker places. Front looks to +x, ground at 0.
blender -b --factory-startup -P v2_auto.py -- <glb> <check picture folder> [green]   -> SourceFiles/Mangalore/glb/v2_auto.glb, tex/T_MG_V2_auto_D.png
Part numbers (UV1.x): 0 paint 1 canvas 2 rubber 3 rim 4 black plastic 5 head lamp 6 orange lamp 7 red lamp 8 seat 9 floor 10 bare metal 11 inside of glass frame"""
import sys,os; A_=sys.argv[sys.argv.index('--')+1:]; D_=os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])).replace('\\','/'); OUT=D_+'/../../../SourceFiles/Mangalore/'; GRN='green' in A_; NAME='auto_green' if GRN else 'auto'
import bpy,math,struct,json,numpy as np; from mathutils import Vector,Matrix
src=open(D_+'/mlib.py',encoding='utf-8').read(); i=src.index('class GLB:'); e=min(x for x in(src.find('\nclass ',i+10),src.find('\ndef ',i+10),len(src)) if x>0); exec(src[i:e])
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=A_[0]); obs=[q for q in bpy.data.objects if q.type=='MESH']; ob=max(obs,key=lambda q:len(q.data.polygons)); m=ob.data; m.transform(ob.matrix_world); ob.parent=None; ob.matrix_world=Matrix(); [bpy.data.objects.remove(q) for q in obs if q!=ob]
im=max((q for q in bpy.data.images if q.size[0]),key=lambda q:q.size[0]); w,h=im.size; px=np.empty(w*h*4,np.float32); im.pixels.foreach_get(px); px=px.reshape(h,w,4)[...,:3]
me=m; me.calc_loop_triangles()      # the whole original with its own normals: Nanite takes what it needs, a thinned copy had torn edges
nv,nl=len(me.vertices),len(me.loops); V=np.empty(nv*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); L=np.empty(nl,int); me.loops.foreach_get('vertex_index',L); U=np.empty(nl*2,np.float32); me.uv_layers[0].data.foreach_get('uv',U); U=U.reshape(-1,2); NN=np.empty(nl*3,np.float32); me.corner_normals.foreach_get('vector',NN); NN=NN.reshape(-1,3); T=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',T); T=T.reshape(-1,3)
lo,hi=V.min(0),V.max(0); k=2.64/(hi[0]-lo[0]); V=(V-[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])*k; S=(hi-lo)*k
def geo():
    global F,P,N
    F=L[T]; P=V[F].mean(1); N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
geo()
def col(u): return px[np.clip(((u[:,1]%1)*h).astype(int),0,h-1),np.clip(((u[:,0]%1)*w).astype(int),0,w-1)]
FIX={}
def once(k_,f_): return FIX.setdefault(k_,f_())      # places of wheels and lamps: found once, then the same for the finer triangles
def classify():
    global K,glass,cf,cb
    C=(col(U[T].mean(1))*2+col(U[T[:,0]])+col(U[T[:,1]])+col(U[T[:,2]]))/5; mx,mn=C.max(1),C.min(1); sat=(mx-mn)/np.maximum(mx,.01); lum=C@[.3,.55,.15]; x,y,z=P.T; X=x/S[0]+.5; Z=z/S[2]; Y=np.abs(y)/S[1]*2; K=np.full(len(F),4)
    yel=(sat>.42)&(C[:,0]>C[:,2]*1.7)&(lum>.10); K[yel]=0; K[(sat>.45)&(lum<=.27)&(X>.33)&(X<.80)&(Z<.36)&(Y<.80)&(C[:,0]>C[:,2])]=9
    hood=(sat<.33)&(lum<.42)&(((Z>.74)&(X<HX))|((X<.36)&(Z>.50)&~((X>.12)&(Y<.86)&(Z<.62)))); K[hood]=1
    low=(Z<.016)&(sat<.35); mid=lambda q:float(np.median(x[q])); cf=once('cf',lambda:mid(low&(X>.6)&(Y<.35))); cb=once('cb',lambda:mid(low&(X<.4))); r=.212
    for cx,q in((cf,Y<.30),(cb,(Y>.62)&(Y<1.02))): rr=np.sqrt((x-cx)**2+(z-r)**2)/r; W=q&(rr<1.06)&(sat<.40); K[W]=2; K[W&(rr<.62)&(lum>=.16)]=3
    front=(X>.78); glass=(sat<.22)&(lum>.40)&(X>.70)&(Z>.50)&(Z<.88); lc=(sat<.22)&(lum>.40)&front&(Z>.32)&(Z<.56); K[lc]=4; K[lc&(Y<.22)]=11; K[(sat>.60)&(C[:,0]>C[:,1]*1.95)&(lum<.34)&(X>.72)&(Z>.40)&(Z<.58)&(Y>.30)]=6; K[(sat>.62)&(C[:,0]>C[:,1]*2.4)&(X<.1)&(Z<.5)]=7
    seat=(X>.14)&(X<np.where(Z<.50,.71,.66))&(Y<.84)&(Z>.33)&(Z<.62)&(((K==4)&(X>.30))|((X<.36)&(Z>.36)))&~((np.abs(X-.478)<.020)&(Y>.50)); K[seat&~hood]=8; K[(X<.24)&(Z>.50)&(Z<.74)&(N[:,2]>.45)&(Y<.86)&~seat]=4; K[(sat<.25)&(lum>.34)&(K==4)]=10
    K[(K==10)&front&(Z>.32)&(Z<.512)&(Y>.22)]=4; K[(X>.80)&(((Y-LY)/.100)**2+((Z-LZ)/.0395)**2<1)]=5; K[(K==10)&(X>.80)&(Z>.50)&(Z<.64)&(Y>.40)]=5      # head lamps: one clean circle each side instead of the ragged light patch of the photo; the white half of the indicator
    fl=np.isin(K,(0,9))&(((X>.50)&(X<.745)&(Z<.345)&(Y<.66))|((X>.34)&(X<=.50)&(Z<.22)&(N[:,2]>.3)&(Y<.80))); K[fl]=9      # floor and foot space: one brown, no patches
    mi=(X>.722)&(Y>.715)&(Z>.66)&(Z<.95)&~yel; K[mi]=4; K[mi&(sat<.25)&(lum>.40)]=11; glass&=~mi; K[glass]=20      # mirrors: black housing, mirror inside
HX,MY,LY,LZ=.775,.735,.468,.470      # front edge of the hood, mirrors outside of this, middle of the head lamps
_,CID=np.unique(np.round(V,5),axis=0,return_inverse=True); CID=CID.ravel()
def near():      # the three neighbours of every triangle (also over the seams of the picture)
    c=CID[L[T]]; e=np.sort(np.concatenate([c[:,[0,1]],c[:,[1,2]],c[:,[2,0]]]),1); t_=np.tile(np.arange(len(T)),3); s_=np.repeat([0,1,2],len(T)); ky=e[:,0].astype(np.int64)*(c.max()+1)+e[:,1]; o=np.argsort(ky,kind='stable'); q=ky[o]; a=np.nonzero(q[1:]==q[:-1])[0]; NB=np.tile(np.arange(len(T))[:,None],(1,3)); NB[t_[o[a]],s_[o[a]]]=t_[o[a+1]]; NB[t_[o[a+1]],s_[o[a+1]]]=t_[o[a]]; return NB
def calm(n):      # single wrong triangles take the kind of what is around them
    global K
    for _ in range(n): k3=K[NB]; a=k3[:,0]; b=k3[:,1]; c=k3[:,2]; w=np.where((a==b)|(a==c),a,np.where(b==c,b,K)); K=w
def finer():      # triangles on a border between two kinds are divided (edge middles, neighbours always together, so nothing opens)
    global T,L,U,NN,V,CID
    bd=(K[NB]!=K[:,None]).any(1); c=CID[L[T]]; e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); ce=np.sort(np.concatenate([c[:,[0,1]],c[:,[1,2]],c[:,[2,0]]]),1); ln=np.linalg.norm(V[L[e[:,0]]]-V[L[e[:,1]]],axis=1); ky=ce[:,0].astype(np.int64)*(c.max()+1)+ce[:,1]; uk,iv=np.unique(ky,return_inverse=True); iv=iv.ravel(); cut=np.zeros(len(uk),bool); cut[iv[np.tile(bd,3)&(ln>.0028)]]=True
    nid=np.full(len(uk),-1); nid[cut]=np.arange(cut.sum())+CID.max()+1; se=np.sort(e,1); on=cut[iv]; lk=se[:,0].astype(np.int64)*len(L)+se[:,1]; ul,fi,il=np.unique(lk[on],return_index=True,return_inverse=True); il=il.ravel(); p=se[on][fi]; vn_=len(V); V=np.r_[V,((V[L[p[:,0]]]+V[L[p[:,1]]])/2).astype(V.dtype)]; CID=np.r_[CID,nid[iv[on][fi]]]; l0=len(L); L=np.r_[L,vn_+np.arange(len(p))]; U=np.r_[U,(U[p[:,0]]+U[p[:,1]])/2]; q=NN[p[:,0]]+NN[p[:,1]]; NN=np.r_[NN,q/(np.linalg.norm(q,axis=1)[:,None]+1e-9)]
    M=np.full(len(e),-1); M[on]=l0+il; M=M.reshape(3,-1).T; n=(M>=0).sum(1); out=[T[n==0]]
    a,b,c_=T[n==3].T; x_,y_,z_=M[n==3].T; out+=[np.c_[a,x_,z_],np.c_[x_,b,y_],np.c_[z_,y_,c_],np.c_[x_,y_,z_]]
    for s_ in range(3):
        o=[s_,(s_+1)%3,(s_+2)%3]; q=(n==1)&(M[:,s_]>=0); a,b,c_=T[q][:,o].T; x_=M[q][:,s_]; out+=[np.c_[a,x_,c_],np.c_[x_,b,c_]]
        q=(n==2)&(M[:,s_]<0); a,b,c_=T[q][:,o].T; y_=M[q][:,o[1]]; z_=M[q][:,o[2]]; out+=[np.c_[a,b,y_],np.c_[a,y_,z_],np.c_[z_,y_,c_]]
    T=np.concatenate(out); geo()
print('@@ size',np.round(S,2),'triangles',len(F)); classify(); NB=near(); calm(3)
for _ in range(2): finer(); classify(); NB=near(); calm(3); print('@@ finer borders',len(T))
glass=K==20; K=np.where(glass,4,K); nv=len(V); x,y,z=P.T; X=x/S[0]+.5; Z=z/S[2]; Y=np.abs(y)/S[1]*2
print('@@ parts',{int(a):int((K==a).sum()) for a in np.unique(K)},'glass',int(glass.sum()),'wheels at',round(cf,3),round(cb,3))
# ---- shade in corners (seen sky from every point, coarse): darkens under the hood, wheel arches, floor
from mathutils.bvhtree import BVHTree
bt=BVHTree.FromPolygons([tuple(v) for v in V],[tuple(int(a) for a in f) for f in F]); rg=np.random.default_rng(1); D=rg.normal(size=(28,3)); D/=np.linalg.norm(D,axis=1)[:,None]; g=np.round(V/.045).astype(int); uq,inv=np.unique(g,axis=0,return_inverse=True); vn=np.zeros((nv,3)); np.add.at(vn,L,NN); vn/=np.linalg.norm(vn,axis=1)[:,None]+1e-9; cn=np.zeros((len(uq),3)); np.add.at(cn,inv,vn); cc=np.zeros((len(uq),3)); np.add.at(cc,inv,V); ct=np.bincount(inv,minlength=len(uq))[:,None]; cc/=ct; cn/=np.linalg.norm(cn,axis=1)[:,None]+1e-9; ao=np.zeros(len(uq))
for a in range(len(uq)):
    o=Vector(cc[a]+cn[a]*.03); s=0.; wt=0.
    for dd in D:
        c=float(dd@cn[a]); q=dd if c>0 else -dd; c=abs(c); wt+=c; s+=c if bt.ray_cast(o,Vector(q),1.4)[0] is None else 0.
    ao[a]=s/max(wt,1e-6) if wt else 1.
AO=(ao[inv]*.9+.1)
tp_=(V[:,2]>1.40)&(vn[:,2]>.15); AO[tp_]=np.maximum(AO[tp_],.97); sd_=(V[:,2]>1.02)&((np.abs(V[:,1])>.56)|(V[:,0]<V[:,0].min()+.16)); AO[sd_]=np.maximum(AO[sd_],.90)      # the hood has two layers: its outside is open sky
def part(mat,sel,cl):
    t=T[sel]; key=np.c_[L[t].ravel(),np.repeat(cl[sel],3)]; ke=np.round(np.c_[key,NN[t].reshape(-1,3),U[t].reshape(-1,2)],4); _,fi,iv=np.unique(ke,axis=0,return_index=True,return_inverse=True); q=t.ravel()[fi]; c=np.repeat(cl[sel],3)[fi]; a=AO[L[q]]
    return dict(mat=mat,P=V[L[q]],F=iv.reshape(-1,3),N=NN[q],UV=[np.c_[U[q][:,0],1-U[q][:,1]],np.c_[c+.5,np.zeros(len(q))]],C=np.c_[a,a,a,np.ones(len(q))])
def quad(mat,c,u,v,off=0.): c,u,v=[np.array(q,float) for q in(c,u,v)]; n=np.cross(u,v); n/=np.linalg.norm(n); p=np.array([c-u-v,c+u-v,c+u+v,c-u+v])+n*off; return dict(mat=mat,P=p,F=np.array([[0,1,2],[0,2,3]]),N=np.tile(n,(4,1)),UV=[np.array([[0,1],[1,1],[1,0],[0,0]],float)]*2,C=np.ones((4,4)))
def hit(o,dr): q=bt.ray_cast(Vector(o),Vector(dr).normalized(),6.); return np.array(q[0]),np.array(q[1])
E=[]; pr=[]
# plates: front under the windscreen, back in the middle; stickers: back of the hood below the window, over the windscreen, both front doors
for nm,o,dr,hw,hh in(('V2_PlateY',(4,0,.80*1.0),(-1,0,0),.17,.050),('V2_PlateY',(-4,0,.60),(1,0,0),.17,.050),('V2_Sticker',(-4,0,1.015),(1,0,0),.36,.085),('V2_Sticker2',(4,0,1.53),(-1,0,0),.30,.050)):
    p,n=hit(o,dr); up=np.array([0,0,1.]); u=np.cross(up,n); u/=np.linalg.norm(u); v=np.cross(n,u); pr.append(quad(nm,p,u*hw,v*hh,.008 if 'Plate' in nm else .006))
G=GLB(); G.add('SM_V2_'+NAME,[part('V2_'+NAME,~glass,K)]+pr); gg=part('V2_Glass',glass&((N[:,0]>.0)|(np.abs(N[:,1])>.5)),K); G.add('SM_V2_'+NAME+'_Glass',[gg]); fg=dict(gg,mat='V2_GlassFar'); G.add('SM_V2_'+NAME+'_GlassFar',[fg]); G.save(OUT+f'glb/v2_{NAME}.glb')
i2=im.copy(); i2.scale(4096,4096); i2.filepath_raw=OUT+f'tex/T_MG_V2_{NAME}_D.png'; i2.file_format='PNG'; i2.save(); print('@@ written',len(F),'glass',len(gg['F']))
# ---- check picture: parts in colours
pal=np.array([(.9,.6,.05),(.25,.25,.30),(.05,.05,.05),(.7,.7,.75),(.35,.2,.45),(1,1,.7),(1,.4,0),(1,0,0),(.2,.6,.3),(.5,.3,.15),(.3,.7,.9),(.9,.2,.7)]); q=bpy.data.meshes.new('q'); q.from_pydata(V.tolist(),[],F.tolist()); a=q.color_attributes.new('Col','FLOAT_COLOR','CORNER'); cc=np.c_[pal[K],np.ones(len(K))]; cc[glass]=(.4,.8,1,1); a.data.foreach_set('color',np.repeat(cc,3,0).ravel()); o2=bpy.data.objects.new('q',q); bpy.context.scene.collection.objects.link(o2); bpy.data.objects.remove(ob)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='VERTEX'; sc.render.resolution_x=1000; sc.render.resolution_y=760; c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.angle=.5
for j,(a_,e_) in enumerate(((35,.3),(90,.1),(215,.3),(0,.1))): v=Vector((math.cos(math.radians(a_)),math.sin(math.radians(a_)),e_)).normalized(); c.location=Vector((0,0,.85))+v*6.2; c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{A_[1]}/c_{j}.png'; bpy.ops.render.render(write_still=True)
