"""Your own three cars: takes a downloaded model, turns it the right way, gives it the real size, sorts its surfaces, makes it lighter.
blender -b -P 08b_my_cars.py -- <project> <etios|brv|kwid> <model file> [look]      'look' only lists what is inside and makes four small pictures
Writes Models/MyCar_<car>.glb and Layout/mycar_<car>.json. Real sizes (length, width without mirrors, height in metres) from the makers' data sheets."""
import bpy,bmesh,sys,os,json,math,re
import numpy as np
from mathutils import Matrix,Vector
A=sys.argv[sys.argv.index('--')+1:]; ROOT,CAR,SRC=A[:3]; LOOK='look' in A; RULES=ROOT+f'/SourceFiles/MyCars/{CAR}.json'; R=json.load(open(RULES)) if os.path.exists(RULES) else {}
SIZE=dict(etios=(4.265,1.695,1.510),brv=(4.456,1.735,1.666),kwid=(3.679,1.579,1.478))[CAR]
bpy.ops.wm.read_factory_settings(use_empty=True); e=os.path.splitext(SRC)[1].lower()
if e in('.glb','.gltf'): bpy.ops.import_scene.gltf(filepath=SRC)
elif e=='.fbx': bpy.ops.wm.fbx_import(filepath=SRC)
elif e=='.obj': bpy.ops.wm.obj_import(filepath=SRC)
else: print('CAR cannot read',e); print('ALLDONE',flush=True); os._exit(0)
bpy.context.view_layer.update(); obs=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.polygons) and not re.search(R.get('drop','^$'),o.name,re.I)]
for o in obs: o.data=o.data.copy(); o.data.transform(o.matrix_world); o.parent=None; o.matrix_world=Matrix.Identity(4)
V=np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in obs]); lo,hi=np.percentile(V,.05,0),np.percentile(V,99.95,0); d=hi-lo; print('CAR size in file',d.round(3),'parts',len(obs),'triangles',sum(len(p.vertices)-2 for o in obs for p in o.data.polygons))
turn=Matrix.Identity(4)
if d[1]>d[0]: turn=Matrix.Rotation(math.radians(-90),4,'Z')
turn=Matrix.Rotation(math.radians(R.get('turn',0)),4,'Z')@turn; k=SIZE[0]/max(d[0],d[1]); W=np.c_[V,np.ones(len(V))]@np.array(turn).T; W=W[:,:3]*k; lo,hi=np.percentile(W,.05,0),np.percentile(W,99.95,0); c=(lo+hi)/2; fz=W[:,2].min(); M=Matrix.Translation((-c[0],-c[1],-fz))@Matrix.Scale(k,4)@turn
for o in obs: o.data.transform(M)
print('CAR real size now',((hi-lo)).round(3),'wanted',SIZE)
areas={}
for o in obs:
    for p in o.data.polygons: m=o.data.materials[p.material_index] if len(o.data.materials) else None; a=areas.setdefault(m.name if m else 'none',[0,[9,9,9],[-9,-9,-9],None]); a[0]+=p.area; c=p.center; a[1]=[min(x,y) for x,y in zip(a[1],c)]; a[2]=[max(x,y) for x,y in zip(a[2],c)]
def info(m):
    if not m or not m.node_tree: return None
    b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not b: return None
    i=b.inputs; return dict(col=[round(v,3) for v in i['Base Color'].default_value[:3]],tex=i['Base Color'].is_linked,rough=round(i['Roughness'].default_value,2),metal=round(i['Metallic'].default_value,2),alpha=round(i['Alpha'].default_value,2),trans=round(i['Transmission Weight'].default_value,2))
for n,a in sorted(areas.items(),key=lambda q:-q[1][0]): print('MAT',n,'area',round(a[0],2),'box',[round(v,2) for v in a[1]],[round(v,2) for v in a[2]],info(bpy.data.materials.get(n)))
def shoot(name,eye,to=(0,0,.65),fov=38):
    s=bpy.context.scene; cd=bpy.data.cameras.new('c'); cd.angle=math.radians(fov); co=bpy.data.objects.new('c',cd); s.collection.objects.link(co); co.location=eye; co.rotation_euler=(Vector(to)-Vector(eye)).to_track_quat('-Z','Y').to_euler(); s.camera=co; s.render.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO'; s.display.shading.color_type='MATERIAL'; s.render.resolution_x,s.render.resolution_y=750,460; s.render.filepath=name; bpy.ops.render.render(write_still=True)
if LOOK:
    for o in obs:
        for m in o.data.materials:
            q=info(m)
            if q: m.diffuse_color=(*q['col'],1)
    D=ROOT+'/Saved/Shots/'; shoot(D+'car1.png',(5.2,-3.6,1.7)); shoot(D+'car2.png',(-5.2,3.6,1.7)); shoot(D+'car3.png',(0.01,-7.5,1.1)); shoot(D+'car4.png',(7.,0,1.1)); print('ALLDONE',flush=True); os._exit(0)
