"""Light copy for flying around on the screen.  blender -b --factory-startup NorthernSky_City_Real.blend -P scripts/build_walk.py"""
import bpy,os,re,math,random,time
import numpy as np
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/'); T0=time.time(); say=lambda *a:print('>>',*a,f'({time.time()-T0:.0f} s)',flush=True); D=bpy.data
def scat(o): return next((m for m in o.modifiers if m.type=='NODES'),None)
def lib(o): m=scat(o); n=next((n for n in m.node_group.nodes if n.type=='COLLECTION_INFO'),None) if m else None; return n.inputs['Collection'].default_value if n else None
# ---- one plain surface: many materials share it, so it starts fast
def plainmat(m,col,rough=.8,metal=0.,alpha=1.,emit=None):
    t=m.node_tree
    if hasattr(col,'is_output'):
        keep=set(); st=[col.node]
        while st:
            n=st.pop()
            if n.name in keep: continue
            keep.add(n.name); st+=[l.from_node for i in n.inputs for l in i.links]
        for n in list(t.nodes):
            if n.name not in keep: t.nodes.remove(n)
    else: t.nodes.clear()
    b=t.nodes.new('ShaderNodeBsdfPrincipled'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(b.outputs[0],o.inputs[0]); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Alpha'].default_value=alpha; b.inputs['Specular IOR Level'].default_value=.3
    if hasattr(col,'is_output'): t.links.new(col,b.inputs['Base Color'])
    else: c=(*[float(min(max(v,0),1)) for v in col[:3]],1.); b.inputs['Base Color'].default_value=c; m.diffuse_color=c
    if emit: b.inputs['Emission Color'].default_value=(*emit[0],1); b.inputs['Emission Strength'].default_value=emit[1]
    if alpha<1: m.surface_render_method='BLENDED'
IM={}
def imean(i):
    if i.name not in IM:
        try:
            a=np.empty(i.size[0]*i.size[1]*i.channels,np.float32); i.pixels.foreach_get(a); a=a.reshape(-1,i.channels)[::97]; w=a[:,3]>.4 if i.channels==4 else np.ones(len(a),bool); a=a[w][:,:3] if w.any() else a[:,:3]; IM[i.name]=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).mean(0)
        except Exception: IM[i.name]=np.array((.4,.4,.38))
    return IM[i.name]
def up(n,typ,d=0): return n.type==typ or (d<8 and any(up(l.from_node,typ,d+1) for i in n.inputs for l in i.links))
def res(s,keepimg,d=0):
    """plain colour of a socket, or the socket itself where the picture matters"""
    if not s.links: v=s.default_value; return np.array(v[:3]) if hasattr(v,'__len__') else np.array((v,)*3)
    n=s.links[0].from_node; o=s.links[0].from_socket
    if d>14: return np.array((.4,.4,.4))
    if n.type=='TEX_IMAGE' and n.image: return o if keepimg else imean(n.image)
    if n.type=='ATTRIBUTE' and n.attribute_type!='VIEW_LAYER': return o
    if n.type=='VALTORGB':
        if up(n,'OBJECT_INFO'): return o
        return np.array(n.color_ramp.evaluate(.5)[:3])
    q=[i for i in n.inputs if i.enabled and i.type in('RGBA','VECTOR') and i.name not in('Vector','Normal')]
    if n.type=='MIX' and len(q)>=2:
        a,b=res(q[0],keepimg,d+1),res(q[1],keepimg,d+1); f=n.inputs[0].default_value if not n.inputs[0].links else .25
        if hasattr(a,'is_output'): return a
        if hasattr(b,'is_output'): return b
        return a*(1-f)+b*f
    if n.type=='VECT_MATH':
        a=res(n.inputs[0],keepimg,d+1)
        if hasattr(a,'is_output'): return a
        if n.operation=='SCALE': k=n.inputs['Scale']; return a*(k.default_value if not k.links else 1.)
        if n.operation=='MULTIPLY': b=res(n.inputs[1],keepimg,d+1); return b if hasattr(b,'is_output') else a*b
        return a
    return res(q[0],keepimg,d+1) if q else np.array((.4,.4,.4))
def cheapcolor(m):
    o=next((n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
    if not o or not o.inputs[0].links: return None
    x=o.inputs[0].links[0].from_node
    if x.type!='MIX_SHADER' or not x.inputs[0].links or x.inputs[0].links[0].from_node.type!='MATH' or not up(x.inputs[0].links[0].from_node,'LIGHT_PATH'): return None
    st=[x.inputs[1]]
    while st:
        s=st.pop()
        if not s.links: continue
        n=s.links[0].from_node
        if n.type=='BSDF_DIFFUSE': c=n.inputs['Color']; return c.links[0].from_socket if c.links else tuple(c.default_value)
        if n.type=='MIX_SHADER': st+=[n.inputs[1],n.inputs[2]]
    return None
SPECIAL={'Pool Water':((.03,.20,.42),.04,0,.62),'River Water':((.045,.085,.10),.09,0,1.),'Rail Glass':((.45,.60,.60),.05,0,.35),'Frosted Glass':((.55,.65,.63),.3,0,.6),'Window Glass':((.10,.14,.17),.06,0,.75),'Cabinet Glass':((.5,.6,.6),.05,0,.4),'Shower Glass':((.6,.7,.7),.05,0,.3),'R Glass':((.035,.045,.055),.08,0,1.),'Fence Mesh':((.10,.22,.12),.6,0,.30),'Sheer Curtain':((.9,.88,.82),.9,0,.55)}
use={}
for o in D.objects:
    if o.type=='MESH':
        for m in o.data.materials:
            if m: use.setdefault(m.name,set()).add(o.data.name)
nk=0
for m in list(D.materials):
    if not m.node_tree or not m.users: continue
    if m.name in SPECIAL: c,r,me,a=SPECIAL[m.name]; plainmat(m,c,r,me,a); continue
    if m.name in('Head Lamp','Tail Lamp','Light on the Road'): continue
    try:
        c=cheapcolor(m); pr=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None); em=next((n for n in m.node_tree.nodes if n.type=='EMISSION'),None); person=any(re.search('man|girl|woman',u) for u in use.get(m.name,()) if u.startswith('Part')); board=m.name.startswith(('Hoarding','R Board','R Goods','Showroom'))
        if c is None and pr: c=res(pr.inputs['Base Color'],person or board)
        elif board and pr: c=res(pr.inputs['Base Color'],True)
        elif c is None and em: c=res(em.inputs['Color'],board)
        elif c is None: x=next((n for n in m.node_tree.nodes if n.type=='BSDF_DIFFUSE'),None); g=any(n.type=='BSDF_TRANSPARENT' for n in m.node_tree.nodes); c=res(x.inputs['Color'],False) if x else ((.10,.13,.15) if g else (.4,.4,.4))
        paint=bool(re.search(r'swift_pe|carpaint|varnish|car paint|- body|material_(6|9)$',m.name,re.I)); plainmat(m,c,.25 if paint else .8); nk+=1
    except Exception as e: print('  material',m.name,e); plainmat(m,(.4,.4,.38))
say('plain materials',nk)
# ---- simple trees with the size of the real ones
def mk(n,c,r=.85): m=D.materials.new(n); m.use_nodes=True; plainmat(m,c,r); return m
BK=mk('Walk Bark',(.13,.095,.065)); PT=mk('Walk Palm Trunk',(.22,.18,.13)); LF=[mk(f'Walk Leaf {i}',c) for i,c in enumerate(((.055,.115,.028),(.075,.145,.032),(.040,.090,.024),(.095,.165,.040)))]; PL=mk('Walk Palm Leaf',(.075,.135,.032)); RD=mk('Walk Red Plant',(.16,.02,.03)); PK=mk('Walk Pink Flowers',(.42,.06,.18))
def mesh(n,V,F,MI,ms):
    me=D.meshes.new(n); me.from_pydata(V,[],F); [me.materials.append(m) for m in ms]; me.polygons.foreach_set('material_index',MI); me.update(); return me
def tube(V,F,M,p,q,r0,r1,mi,k=5):
    i=len(V)
    for c,r in((p,r0),(q,r1)): V+=[(c[0]+math.cos(a*6.283/k)*r,c[1]+math.sin(a*6.283/k)*r,c[2]) for a in range(k)]
    for a in range(k): F.append((i+a,i+(a+1)%k,i+k+(a+1)%k,i+k+a)); M.append(mi)
def blob(V,F,M,c,r,rz,mi,rr):
    i=len(V); R=[(0,0,1)]+[(math.cos(a*1.047+b*.52)*s,math.sin(a*1.047+b*.52)*s,z) for b,(s,z) in enumerate(((.80,.60),(1.,.0),(.78,-.62))) for a in range(6)]+[(0,0,-.95)]
    for x,y,z in R: k=rr.uniform(.80,1.16); V.append((c[0]+x*r*k,c[1]+y*r*k,c[2]+z*rz*k))
    for a in range(6): b=(a+1)%6; F.append((i,i+1+a,i+1+b)); F.append((i+19,i+13+b,i+13+a)); [F.append((i+1+6*l+a,i+7+6*l+a,i+7+6*l+b,i+1+6*l+b)) for l in(0,1)]
    M+=[mi]*24
def palm(n,h,w,seed):
    rr=random.Random(seed); V,F,M=[],[],[]; tube(V,F,M,(0,0,-.3),(.25,.1,h*.80),.17,.12,0); top=(.25,.1,h*.80)
    for k in range(15):
        a=k*2.4+rr.uniform(-.2,.2); e=rr.uniform(-.35,1.05); L=w*rr.uniform(.85,1.05); P=[]; p=Vector(top); d=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))
        for j in range(5): P.append(p.copy()); p=p+d*L/4; d=(d+Vector((0,0,-.36))).normalized()
        s=Vector((-math.sin(a),math.cos(a),0)); i=len(V)
        for j,q in enumerate(P): wd=(.12,.62,.70,.46,.04)[j]*L*.26; V+=[tuple(q-s*wd-Vector((0,0,wd*.55))),tuple(q),tuple(q+s*wd-Vector((0,0,wd*.55)))]
        for j in range(4): b=i+j*3; F+=[(b,b+1,b+4,b+3),(b+1,b+2,b+5,b+4)]; M+=[1,1]
    return mesh(n,V,F,M,[PT,PL])
def tree(n,h,w,seed,bl=6,low=.30):
    rr=random.Random(seed); V,F,M=[],[],[]; tube(V,F,M,(0,0,-.3),(0,0,h*.5),max(.1,h*.022),max(.06,h*.012),0); ms=[BK]+rr.sample(LF,2)
    for k in range(bl): a=k*2.4; q=0 if k==0 else w*rr.uniform(.18,.30); r=w*rr.uniform(.25,.34); blob(V,F,M,(math.cos(a)*q,math.sin(a)*q,h*(low+(1-low)*rr.uniform(.35,.80)) if k else h*.78),r,min(r*.85,h*.24),1+k%2,rr)
    return mesh(n,V,F,M,ms)
def bush(n,h,w,seed,m=None): rr=random.Random(seed); V,F,M=[],[],[]; [blob(V,F,M,(math.cos(k*2.1)*w*.16,math.sin(k*2.1)*w*.16,h*.5),w*.36,h*.52,k%2,rr) for k in range(3)]; return mesh(n,V,F,M,[m or LF[seed%4],LF[(seed+1)%4]])
def spikes(n,h,w,seed,m):
    rr=random.Random(seed); V,F,M=[],[],[]
    for k in range(26): a=rr.uniform(0,6.28); r=w*rr.uniform(.2,.5); z=h*rr.uniform(.6,1.); s=(-math.sin(a)*.05*h,math.cos(a)*.05*h); i=len(V); V+=[(math.cos(a)*.05-s[0],math.sin(a)*.05-s[1],0),(math.cos(a)*.05+s[0],math.sin(a)*.05+s[1],0),(math.cos(a)*r*.6+s[0],math.sin(a)*r*.6+s[1],z*.7),(math.cos(a)*r,math.sin(a)*r,z),(math.cos(a)*r*.6-s[0],math.sin(a)*r*.6-s[1],z*.7)]; F.append((i,i+1,i+2,i+3,i+4)); M.append(0)
    return mesh(n,V,F,M,[m])
def dims(me): v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); return float(v[:,2].max()),float(max(np.ptp(v[:,0]),np.ptp(v[:,1])))
def simple(me,seed):
    h,w=dims(me); n=me.name.lower(); nm='Walk '+me.name
    if re.search('palm|areca',n): return palm(nm,h,max(w*.5,1.),seed)
    if re.search('banana',n): return spikes(nm,h,w,seed,LF[3])
    if 'cordyline' in n: return spikes(nm,h,w,seed,RD)
    if 'bougain' in n: return bush(nm,h,w,seed,PK)
    if re.search('casuarina',n): V,F,M=[],[],[]; rr=random.Random(seed); tube(V,F,M,(0,0,0),(0,0,h),.12,.02,0); [blob(V,F,M,(0,0,h*(.25+.14*k)),w*.42*(1-k*.17),h*.12,1,rr) for k in range(5)]; return mesh(nm,V,F,M,[BK,LF[2]])
    if 'almond' in n: V,F,M=[],[],[]; rr=random.Random(seed); tube(V,F,M,(0,0,0),(0,0,h*.95),.07,.02,0); [blob(V,F,M,(0,0,h*(.36+.12*k)),w*.5*(1-k*.13),.09,1,rr) for k in range(6)]; return mesh(nm,V,F,M,[BK,LF[3]])
    return tree(nm,h,w,seed) if h>2.6 else bush(nm,h,w,seed)
def deci(me,faces):
    r=faces/max(1,len(me.polygons))
    if r>=1: return me
    s=D.scenes[0]; o=D.objects.new('tmp',me); s.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=r; vl=s.view_layers[0]; vl.update(); dg=vl.depsgraph; q=D.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q.name='Walk '+me.name; D.objects.remove(o); return q
NEW={}
def swap(o,fn):
    if o.data not in NEW: NEW[o.data]=fn(o.data)
    o.data=NEW[o.data]
for n in('Real Trees','Garden Plants','Tree Groups (far)','Tower Small Parts','Real Vehicles','People','Street Things','Things on Roofs','Lights and Poles'):
    c=D.collections.get(n)
    if not c: continue
    for i,o in enumerate(sorted(c.objects,key=lambda q:q.name)):
        f=len(o.data.polygons)
        if n in('Real Trees','Garden Plants') and f>300: swap(o,lambda me:simple(me,i+1))
        elif n=='Tower Small Parts' and f>4600: swap(o,lambda me:simple(me,i+1))
        elif n=='Real Vehicles': swap(o,lambda me:deci(me,3200))
        elif n=='People': swap(o,lambda me:deci(me,900))
        elif f>1500: swap(o,lambda me:deci(me,1200 if n!='Lights and Poles' else 700))
    say('light parts',n)
for o in D.objects:
    if o.type=='MESH' and not scat(o) and len(o.data.polygons)>4500 and o.data.name.startswith('Real '): swap(o,lambda me:simple(me,3)); o.hide_viewport=False
for o in [o for o in D.objects if re.match(r'Ground Plants|Trees 3\.2|Windows \(1\.9|Manhole|Tower [BC] - (Room|Curtains|Balcony Lights)',o.name)]: D.objects.remove(o)
for o in D.objects:
    m=scat(o)
    if m: m.show_viewport=True
# far trees: one of four is enough on the screen
for o in [o for o in D.objects if o.name.startswith('Trees 1.3 to 3.2')]:
    me=o.data; n=len(me.vertices); k=np.arange(0,n,5); q=D.meshes.new(me.name+' light'); q.vertices.add(len(k)); v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); q.vertices.foreach_set('co',v.reshape(-1,3)[k].ravel())
    for a in me.attributes:
        if a.name in('rot','scl','kind'):
            w=3 if 'VECTOR' in a.data_type else 1; key='vector' if w==3 else 'value'; z=np.empty(n*w,np.int32 if a.data_type=='INT' else np.float32); a.data.foreach_get(key,z); z=z.reshape(n,w)[k]; z=z*np.float32(1.25) if a.name=='scl' else z; b=q.attributes.new(a.name,a.data_type,a.domain); b.data.foreach_set(key,z.ravel())
    q.update(); o.data=q
# ---- light: EEVEE, small sky, sun with shadow
def sc(k): return next(s for s in D.scenes if k in s.name)
for k in('NIGHT','ROOMS','AFTERNOON'): D.scenes.remove(sc(k))
for s in D.scenes:
    s.render.engine='BLENDER_EEVEE'; s.compositing_node_group=None; s.view_settings.exposure=.35; e=s.eevee
    for a,b in(('use_raytracing',False),('taa_samples',4),('use_shadows',True),('shadow_resolution_scale',.5),('use_volumetric_shadows',False),('shadow_ray_count',1),('shadow_step_count',2)):
        if hasattr(e,a): setattr(e,a,b)
    for n in s.world.node_tree.nodes:
        if n.type=='TEX_ENVIRONMENT':
            f=f'{ROOT}/assets/polyhaven/hdri/kloofendal_48d_partly_cloudy_puresky_4k.hdr'
            if 'kloofendal' in n.image.name: n.image=D.images.load(f,check_existing=True)
D.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
t=D.texts.get('READ ME FIRST'); t.clear(); t.write('WALK-THROUGH COPY\nSimple trees and colours, so you can fly smoothly.\nOpen it with "Walk Through NorthernSky.bat". For beautiful pictures use NorthernSky_City_Real.blend.\n')
bpy.context.window.scene=sc('DAY'); f=ROOT+'/NorthernSky_City_Walk.blend'; bpy.ops.wm.save_as_mainfile(filepath=f,compress=True,relative_remap=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_as_mainfile(filepath=f,compress=True)
print('images',len(D.images),[i.name for i in D.images][:30]); say('saved'); print('ALLDONE',flush=True); os._exit(0)
