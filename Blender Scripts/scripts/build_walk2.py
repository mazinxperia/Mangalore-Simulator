"""Second step: join thousands of small copies into a few big meshes, so flying is smooth.
blender -b --factory-startup NorthernSky_City_Walk.blend -P scripts/build_walk2.py"""
import bpy,os,re,math,random,time
import numpy as np
D=bpy.data; T0=time.time(); say=lambda *a:print('>>',*a,f'({time.time()-T0:.0f} s)',flush=True); rg=np.random.default_rng(5); S=next(s for s in D.scenes if 'DAY' in s.name)
def arr(me):
    n,m,l=len(me.vertices),len(me.polygons),len(me.loops); V=np.empty(n*3,np.float32); me.vertices.foreach_get('co',V); L=np.empty(l,np.int32); me.loops.foreach_get('vertex_index',L); C=np.empty(m,np.int32); me.polygons.foreach_get('loop_total',C); M=np.empty(m,np.int32); me.polygons.foreach_get('material_index',M); U=np.zeros(l*2,np.float32)
    if me.uv_layers.active: me.uv_layers.active.data.foreach_get('uv',U)
    return V.reshape(-1,3),L,C,M,U.reshape(-1,2),list(me.materials)
def join(name,jobs,smooth=False):
    """jobs: (mesh arrays, (k,3,3) matrices, (k,3) places)"""
    mats=[];ix={};O=[[] for _ in range(6)]; nv=0
    for (V,L,C,M,U,ms),R,P in jobs:
        k=len(P)
        if not k or not len(C): continue
        mp=[]
        for m in ms or [None]:
            key=m.name if m else ''
            if key not in ix: ix[key]=len(mats); mats.append(m)
            mp.append(ix[key])
        n=len(V); W=np.einsum('kij,nj->kni',R,V)+P[:,None]; O[0].append(W.reshape(-1,3).astype(np.float32)); O[1].append((L[None]+nv+np.arange(k)[:,None]*n).ravel()); O[2].append(np.tile(C,k)); O[3].append(np.tile(np.array(mp,np.int32)[np.clip(M,0,len(mp)-1)],k)); O[4].append(np.tile(U,(k,1))); O[5].append(np.repeat(rg.random(k,np.float32),n)); nv+=n*k
    if not O[0]: return
    V,L,C,M,U,Q=[np.concatenate(a) for a in O]; me=D.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L.astype(np.int32)); me.polygons.add(len(C)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(C)[:-1]].astype(np.int32)); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index',M.astype(np.int32)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',U.ravel()); me.attributes.new('rnd','FLOAT','POINT').data.foreach_set('value',Q)
    me.polygons.foreach_set('use_smooth',np.full(len(C),smooth)); me.update(calc_edges=True); o=D.objects.new(name,me); S.collection.objects.link(o); SU.collection.objects.link(o); say(name,'faces',len(C)); return o
SU=next(s for s in D.scenes if 'SUNSET' in s.name)
for m in D.materials:                                                      # colour per car, also after joining
    for n in (list(m.node_tree.nodes) if m.node_tree else []):
        if n.type=='OBJECT_INFO':
            for l in list(n.outputs['Random'].links): a=m.node_tree.nodes.new('ShaderNodeAttribute'); a.attribute_name='rnd'; m.node_tree.links.new(a.outputs['Fac'],l.to_socket)
def euler(r):
    a,b,c=np.cos(r).T; x,y,z=np.sin(r).T; return np.stack([np.stack([b*c,x*y*c-a*z,a*y*c+x*z],-1),np.stack([b*z,x*y*z+a*c,a*y*z-x*c],-1),np.stack([-y,x*b,a*b],-1)],1)
def pts(o):
    me=o.data; n=len(me.vertices); g=lambda nm,w,t:None
    P=np.empty(n*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3)
    def at(k,d):
        a=me.attributes.get(k)
        if not a: return np.full((n,3),d,np.float32)
        w=3 if 'VECTOR' in a.data_type else 1; v=np.empty(n*w,np.int32 if a.data_type=='INT' else np.float32); a.data.foreach_get('vector' if w==3 else 'value',v); return v.reshape(n,w)
    r=at('rot',0.); r=np.c_[np.zeros((n,2)),r] if r.shape[1]==1 else r; s=at('scl',1.); s=np.repeat(s,3,1) if s.shape[1]==1 else s; k=at('kind',0)[:,0].astype(int); W=np.array(o.matrix_world); R=np.einsum('ij,kjl->kil',W[:3,:3],euler(r)*s[:,None,:]); return R,P@W[:3,:3].T+W[:3,3],k
def libm(o):
    m=next((m for m in o.modifiers if m.type=='NODES'),None); n=next((n for n in m.node_group.nodes if n.type=='COLLECTION_INFO'),None) if m else None; return [q.data for q in sorted(n.inputs['Collection'].default_value.objects,key=lambda q:q.name)] if n else None
def fewer(me,f):
    if len(me.polygons)<=f: return me
    o=D.objects.new('t',me); S.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=f/len(me.polygons); v=S.view_layers[0]; v.update(); q=D.meshes.new_from_object(o.evaluated_get(v.depsgraph),preserve_all_data_layers=True,depsgraph=v.depsgraph); D.objects.remove(o); return q
def low(me,far):
    """very simple tree for the distance"""
    V,L,C,M,U,ms=arr(me); h=float(V[:,2].max()); w=float(max(np.ptp(V[:,0]),np.ptp(V[:,1])))*.5; v=[];f=[];mi=[]
    if any('Palm' in m.name for m in ms):
        i0=0; v+=[(-.14,0,0),(.14,0,0),(.3,.1,h*.8),(.1,.1,h*.8)]; f.append((0,1,2,3)); mi.append(0)
        for a in range(5 if far else 8): t=a*6.283/(5 if far else 8)+.3; c,s=math.cos(t),math.sin(t); z=h*(.86+.12*(a%2)); i=len(v); v+=[(.2,.1,h*.8),(c*w*.5-s*w*.2,s*w*.5+c*w*.2,z),(c*w*.95,s*w*.95,h*.68),(c*w*.5+s*w*.2,s*w*.5-c*w*.2,z)]; f.append((i,i+1,i+2,i+3)); mi.append(len(ms)-1)
    else:
        for b in range(1 if far else 3):
            t=b*2.1; ox,oy=(0,0) if far else (math.cos(t)*w*.35,math.sin(t)*w*.35); r=w*(.9 if far else .62); z=h*(.55 if far else .56+.1*b); i=len(v); v+=[(ox,oy,z+h*.40)]+[(ox+math.cos(a*1.257+b)*r,oy+math.sin(a*1.257+b)*r,z) for a in range(5)]+[(ox,oy,z-h*.36)]; f+=[(i,i+1+a,i+1+(a+1)%5) for a in range(5)]+[(i+6,i+1+(a+1)%5,i+1+a) for a in range(5)]; mi+=[min(len(ms)-1,1+b%2)]*10
    q=D.meshes.new('low'); q.from_pydata(v,[],f); [q.materials.append(m) for m in ms]; q.polygons.foreach_set('material_index',mi); q.update(); return q
for o in [o for o in D.objects if o.name.startswith(('Name -','Windows, Balconies, Shops (900','Vehicle Lamps')) or any(c.name.startswith('3.8') for c in o.users_collection)]: D.objects.remove(o)
for o in [o for o in D.objects if o.type=='MESH' and any(m.type=='NODES' for m in o.modifiers)]:
    ms=libm(o)
    if not ms: continue
    nm=o.name; R,P,k=pts(o); keep=np.ones(len(P),bool); d=np.hypot(P[:,0],P[:,1]); sm=False
    if nm.startswith('Windows'): keep=(d<620)|(np.hypot(P[:,0]+490,P[:,1]-612)<260)
    if nm.startswith('Trees 400'): ms=[low(m,False) for m in ms]; sm=True
    elif nm.startswith('Trees 1.3'): ms=[low(m,True) for m in ms]; sm=True
    elif nm.startswith(('Trees','Garden Trees','Garden Shrubs')): sm=True
    elif re.search('Vehicles|Traffic|Parked',nm): ms=[fewer(m,1500) for m in ms]
    elif 'People' in nm: ms=[fewer(m,500) for m in ms]
    elif nm.startswith('Tanks'): ms=[fewer(m,150) for m in ms]
    elif 'Street Lights' in nm or 'Highway Lights' in nm: ms=[fewer(m,250) for m in ms]
    elif 'Goods' in nm: ms=[fewer(m,400) for m in ms]
    J=[(arr(ms[i]),R[(k==i)&keep],P[(k==i)&keep]) for i in np.unique(k) if 0<=i<len(ms)]; D.objects.remove(o); join(nm,J,sm)
# towers: thousands of floors, rails and pots become one mesh each
def walk(c,o):
    o+=list(c.objects); [walk(q,o) for q in c.children]; return o
for c in [c for c in D.collections if re.match(r'(\d+ )?TOWER [ABC]',c.name)]:
    G={}
    for o in {q for q in walk(c,[]) if q.type=='MESH' and len(q.data.polygons) and not q.hide_viewport}: G.setdefault(o.data,[]).append(o)
    J=[]
    for me,os_ in G.items():
        if re.search('furnished',me.name) and 'A' not in c.name: continue
        W=np.array([np.array(o.matrix_world) for o in os_]); J.append((arr(me),W[:,:3,:3],W[:,:3,3]))
    al={o for os_ in G.values() for o in os_}; [D.objects.remove(o) for o in al]; join(c.name+' joined',J)
L=next((c for c in D.collections if c.name.startswith('9 PARTS')),None)
if L: [D.objects.remove(o) for o in walk(L,[])]
D.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True); n=len([o for o in S.objects if o.type=='MESH']); print('objects',n,'faces M',round(sum(len(o.data.polygons) for o in S.objects if o.type=='MESH' and not o.hide_viewport)/1e6,1)); f=D.filepath; bpy.context.window.scene=S; bpy.ops.wm.save_as_mainfile(filepath=f,compress=True); say('saved'); print('ALLDONE',flush=True); os._exit(0)
