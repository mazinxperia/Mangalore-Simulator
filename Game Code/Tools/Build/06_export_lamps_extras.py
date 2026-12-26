"""Blender -> Unreal: (1) place, direction and size of every lamp -> Layout/lamps.json  (2) a few simple extra shapes -> Models/Extras.glb  (3) cameras, car and people places"""
import bpy,sys,os,re,json,math
import numpy as np
from mathutils import Vector,Matrix
ROOT=sys.argv[sys.argv.index('--')+1]; par={}
def walk(c,p):
    for k in c.children: par.setdefault(k.name,p+'/'+k.name); walk(k,p+'/'+k.name)
walk(bpy.context.scene.collection,'')
def wm(o): return (wm(o.parent)@o.matrix_parent_inverse@o.matrix_basis) if o.parent else o.matrix_basis.copy()
LM=['Corridor Lamp','Tunnel Lamp','Lift Lamp','Shop LED','Garden Lamp','Pool Lamp','Parking Lamp','Club Light Panel','Club Spot','Gold Cove','Home Cove','Home LED','Home Spot','Bulb Amber','Table Lamp Light','Exit Lamp','LED Hexagon','Stair Lamp']; OUT=[]
def lampfaces(me):
    ix={i:m.name for i,m in enumerate(me.materials) if m and m.name in LM}; r=[]
    if not ix: return r
    F=[p for p in me.polygons if p.material_index in ix]; cells={}
    for p in F:                                                     # faces that touch belong to one lamp
        k=tuple(sorted(tuple(round(c,2) for c in me.vertices[v].co) for v in p.vertices)); cells[p.index]=set(k)
    left=set(cells); 
    while left:
        a=left.pop(); grp=[a]; pts=set(cells[a]); again=True
        while again:
            again=False
            for b in list(left):
                if cells[b]&pts: left.discard(b); grp.append(b); pts|=cells[b]; again=True
        P=np.array(list(pts)); lo,hi=P.min(0),P.max(0); n=Vector((0,0,0)); ar=0
        for b in grp: q=me.polygons[b]; n+=q.normal*q.area; ar+=q.area
        d=hi-lo; r.append((ix[me.polygons[a].material_index],(lo+hi)/2,(n.normalized() if n.length>1e-4*ar and ar>0 else Vector((0,0,0))),d,ar))
    return r
C={}
for o in bpy.data.objects:
    if o.type not in('MESH','LIGHT') or not o.users_collection: continue
    p=par.get(o.users_collection[0].name,'')
    if '/TOWER' not in p and '/2 COMPOUND' not in p: continue
    if o.type=='LIGHT':
        if o.data.type=='SPOT': M=wm(o); d=M.to_3x3()@Vector((0,0,-1)); t=M.translation; OUT.append(dict(k='Wall Lamp',p=[t.x*100,-t.y*100,t.z*100],d=[d.x,-d.y,d.z],s=[.1,.1,.1],w=o.data.energy,o=o.name))
        continue
    if any(m.type=='NODES' for m in o.modifiers):
        md=next(m for m in o.modifiers if m.type=='NODES'); lib=next(x.inputs['Collection'].default_value for x in md.node_group.nodes if x.type=='COLLECTION_INFO')
        if 'Lamps' not in lib.name: continue
        L=sorted(lib.objects,key=lambda x:x.name); n=o.data; N=len(n.vertices)
        for i in range(N):
            me=L[n.attributes['kind'].data[i].value%len(L)].data; C.setdefault(me.name,lampfaces(me)); r=n.attributes['rot'].data[i].vector if 'VECTOR' in n.attributes['rot'].data_type else (0,0,0); M=wm(o)@Matrix.Translation(n.vertices[i].co)@Matrix.Rotation(r[2],4,'Z')
            for k,c,d,s,a in C[me.name]: t=M@Vector(c); e=M.to_3x3()@d; OUT.append(dict(k=k,p=[t.x*100,-t.y*100,t.z*100],d=[e.x,-e.y,e.z],s=[float(v) for v in s],o=o.name))
        continue
    fl=re.search(r'Floor (\d+) - Lift Hall',o.name)
    if fl and not (int(fl[1])==14 and 'Tower' not in o.name): continue
    if o.data.name.startswith('Floor ') or 'Lights' in p.split('/')[-1]: continue
    if o.data.name not in C: C[o.data.name]=lampfaces(o.data)
    M=wm(o)
    for k,c,d,s,a in C[o.data.name]: t=M@Vector([float(v) for v in c]); e=M.to_3x3()@d; OUT.append(dict(k=k,p=[t.x*100,-t.y*100,t.z*100],d=[e.x,-e.y,e.z],s=[float(v) for v in s],o=o.name))
json.dump(OUT,open(ROOT+'/SourceFiles/Layout/lamps.json','w')); import collections; print('LAMPS',len(OUT),dict(collections.Counter(x['k'] for x in OUT)))
# ------------------------------------------------------------------ extra shapes: far canopy clump, plain concrete pole
sc=bpy.data.scenes.new('X'); bpy.context.window.scene=sc; rr=np.random.default_rng(5)
def obj(n,V,F,mats,mi=None,smooth=True):
    m=bpy.data.meshes.new(n); m.from_pydata([tuple(v) for v in V],[],F); [m.materials.append(bpy.data.materials.get(x) or bpy.data.materials.new(x)) for x in mats]; mi and m.polygons.foreach_set('material_index',mi); m.uv_layers.new(name='UVMap'); m.polygons.foreach_set('use_smooth',[smooth]*len(F)); m.update(); sc.collection.objects.link(bpy.data.objects.new(n,m))
import bmesh
def blob(cx,cy,cz,r,h,sub=2):
    b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1.); V=[]; ph=rr.uniform(0,6,6)
    for v in b.verts: x,y,z=v.co; k=1+.20*math.sin(x*4+ph[0])*math.sin(y*4+ph[1])+.16*math.sin(z*6+ph[2]+x*3); V.append((cx+x*r*k,cy+y*r*k,cz+z*h*k))
    F=[[v.index for v in f.verts] for f in b.faces]; b.free(); return V,F
for q in range(3):
    V=[];F=[]
    for i in range(16): v,f=blob(rr.uniform(-15,15),rr.uniform(-15,15),rr.uniform(4.5,8.5),rr.uniform(3.2,5.4),rr.uniform(2.8,4.6)); n=len(V); V+=v; F+=[[a+n for a in p] for p in f]
    obj(f'SM_Canopy_Clump_{q+1}',V,F,['MI_Canopy_Far'])
def cyl(x,y,z0,z1,r0,r1,n=12): A=[(math.cos(i*2*math.pi/n),math.sin(i*2*math.pi/n)) for i in range(n)]; V=[(x+a*r0,y+b*r0,z0) for a,b in A]+[(x+a*r1,y+b*r1,z1) for a,b in A]; return V,[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[list(range(n,2*n))]
V,F=cyl(0,0,-.5,8.2,.15,.10); mi=[0]*len(F)
def box(x0,x1,y0,y1,z0,z1,m):
    n=len(V); V.extend([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]); F.extend([[n+a for a in q] for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(2,3,7,6),(3,0,4,7),(1,2,6,5))]); mi.extend([m]*6)
box(-.95,.95,-.05,.05,7.5,7.6,0); [box(x-.04,x+.04,-.04,.04,7.6,7.78,1) for x in(-.85,-.3,.3,.85)]; obj('SM_Power_Pole',V,F,['MI_Concrete_Plain','MI_Gloss_White'],mi,False)
bpy.ops.export_scene.gltf(filepath=ROOT+'/SourceFiles/Models/Extras.glb',export_format='GLB',use_active_scene=True,export_materials='EXPORT',export_yup=True)
print('CAM',[(o.name[:28],[round(v,1) for v in o.location],round(math.degrees(o.data.angle))) for o in bpy.data.objects if o.type=='CAMERA' and re.search(r'Camera (01|02|10|11|14|20|21|23|46|57) ',o.name)]); print('ALLDONE',flush=True); os._exit(0)
