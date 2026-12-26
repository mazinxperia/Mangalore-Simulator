# Living ground close to the walking-level cameras: turf on lawns, meadow, ferns, leaf litter
say('ground plants')
from mathutils.bvhtree import BVHTree
KIND={'Lawn':('Lawn A','Lawn B','Lawn C'),'Green Roof':('Meadow A','Lawn C'),'Embankment Grass':('Meadow A','Meadow B','Meadow A','Lawn C'),'Road Shoulder':('Meadow A','Meadow B','Lawn C','Meadow A','Leaf Litter B',None),'Land':('Meadow A','Meadow B','Meadow C','Meadow A','Wild A','Wild B','Leaf Litter A'),'Planter Soil':(None,),'Grass Block Paving':(None,)}
_mk=pic(MD+'real/land_mask.png',True); _ms=_mk.size[0]; _mp=np.empty(_ms*_mk.size[1]*4,np.float32); _mk.pixels.foreach_get(_mp); _mp=_mp.reshape(_mk.size[1],_ms,4)[:,:,:3].copy()
def ground_kind(x,y):
    """forest, bare soil or house yard, read from the satellite map"""
    i=min(max(int((x/13600.+.5)*_ms),0),_ms-1); j=min(max(int((y/13600.+.5)*_mp.shape[0]),0),_mp.shape[0]-1); return _mp[j,i]
def tree_objects(c,out):
    for o in c.objects:
        if o.type=='MESH' and not o.hide_render and len(o.data.polygons) and not any(m.type=='NODES' for m in o.modifiers) and not o.name.startswith(('Name -','Service','Power')): out[o.name]=o
    for k in c.children:
        if not k.name.startswith(('9 ','3.8','TOWER ')): tree_objects(k,out)   # nothing grows inside the towers
    return out
bpy.context.view_layer.update(); GOB=list(tree_objects(SC['DAY'].collection,{}).values()); BBX=np.array([[(o.matrix_world@Vector(b))[:] for b in o.bound_box] for o in GOB]); BLO=BBX.min(1); BHI=BBX.max(1); _MA={}
def arr(me):
    """mesh as plain number arrays (kept, because many objects share one mesh)"""
    if me.name not in _MA:
        n=len(me.vertices); m=len(me.polygons); P=np.empty(n*3,np.float32); me.vertices.foreach_get('co',P); ls=np.empty(m,np.int32); me.polygons.foreach_get('loop_start',ls); lt=np.empty(m,np.int32); me.polygons.foreach_get('loop_total',lt); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); mi=np.empty(m,np.int32); me.polygons.foreach_get('material_index',mi); N=np.empty(m*3,np.float32); me.polygons.foreach_get('normal',N); _MA[me.name]=(P.reshape(-1,3),ls,lt,vi,mi,N.reshape(-1,3))
    return _MA[me.name]
def near_tree(c,rad):
    """only the surfaces a falling leaf could land on, only around this camera"""
    top=c[2]+9.; V=[];F=[];K=[];nv=0; k=(BLO[:,0]<c[0]+rad)&(BHI[:,0]>c[0]-rad)&(BLO[:,1]<c[1]+rad)&(BHI[:,1]>c[1]-rad)&(BLO[:,2]<top)&(BHI[:,2]>c[2]-40)
    for oi in np.where(k)[0]:
        o=GOB[oi]; P,ls,lt,vi,mi,N=arr(o.data); M=np.array(o.matrix_world,np.float32); f=np.where(np.abs(N@M[2,:3])>.2)[0]
        if not len(f): continue
        W=P@M[:3,:3].T+M[:3,3]; q=W[vi]; lo=np.minimum.reduceat(q,ls,axis=0)[f]; hi=np.maximum.reduceat(q,ls,axis=0)[f]; f=f[(lo[:,0]<c[0]+rad)&(hi[:,0]>c[0]-rad)&(lo[:,1]<c[1]+rad)&(hi[:,1]>c[1]-rad)&(lo[:,2]<top)]
        if not len(f): continue
        ix=np.concatenate([np.arange(a,a+n) for a,n in zip(ls[f],lt[f])]); u,inv=np.unique(vi[ix],return_inverse=True); V.append(W[u]); inv=(inv.ravel()+nv).tolist(); s=0
        nm=[m.name if m else '' for m in o.data.materials] or ['']
        for a,n in zip(f,lt[f]): F.append(inv[s:s+n]); s+=n; K.append(nm[min(mi[a],len(nm)-1)])
        nv+=len(u)
    return (BVHTree.FromPolygons(np.vstack(V).tolist(),F),K,len(F)) if F else (None,K,0)
GP_=[];GR2=[];GS=[];GK=[]; rgx=random.Random(31); used=set()
def cover(cam,rad):
    """put ground plants where this camera can see them"""
    p=cam.location.copy(); f=cam.rotation_euler.to_quaternion()@Vector((0,0,-1)); a0=math.atan2(f.y,f.x); half=math.atan(18/cam.data.lens)+.16; c=np.array(p); T,K,nf=near_tree(c,rad); n0=len(GP_); st=.98
    if T is None: print('   nothing near',cam.name); return
    for ix in range(int((c[0]-rad)//st),int((c[0]+rad)//st)+1):
        for iy in range(int((c[1]-rad)//st),int((c[1]+rad)//st)+1):
            if (ix,iy) in used: continue
            x=(ix+.5)*st+rgx.uniform(-.3,.3); y=(iy+.5)*st+rgx.uniform(-.3,.3); d=math.hypot(x-c[0],y-c[1])
            if d>rad or (d>4 and abs((math.atan2(y-c[1],x-c[0])-a0+math.pi)%(2*math.pi)-math.pi)>half): continue
            h,nr,i,_=T.ray_cast(Vector((x,y,p.z+9.)),Vector((0,0,-1)))
            if h is None: continue
            if nr.z<0: nr=-nr
            k=KIND.get(K[i])
            if not k or nr.z<.35: continue
            if K[i]=='Land':
                gk=ground_kind(x,y)
                if gk[2]>.55: k=('Leaf Litter A','Leaf Litter B','Leaf Litter B','Lawn C','Meadow A',None,None)
                elif gk[1]>.6: k=('Leaf Litter B','Meadow A','Lawn C','Leaf Litter A',None,None)
            q=rgx.choice(k)
            if q is None or (d>rad*.6 and rgx.random()<.25): continue
            used.add((ix,iy)); GP_.append(tuple(h)); GR2.append(tuple((nr.to_track_quat('Z','Y')@Euler((0,0,rgx.uniform(0,6.283))).to_quaternion()).to_euler())); s_=rgx.uniform(.92,1.2); GS.append((s_,s_,s_*rgx.uniform(.8,1.25))); GK.append(GC[q])
    print('   ',cam.name[:34],'surfaces',nf,'patches',len(GP_)-n0,flush=True)
for o in sorted([o for o in bpy.data.objects if o.type=='CAMERA' and re.search(r'Camera (03|04|10|11|12|14|15|16|18|19|20|21|24|50|51|52|53|54|55|56|57|58|67|68|69|70|73)\b',o.name)],key=lambda o:o.name): cover(o,38. if '04' not in o.name else 30.)
_MA.clear(); scatter('Ground Plants (near cameras)',GP_,GR2,GS,GK,LGC,newcol('2.9 Grass and Ground Plants',CITY,'COLOR_04')); print('   ground patches',len(GP_),flush=True)
