import bpy,sys,os,math; from mathutils import Matrix,Vector
A=r'C:\Users\YOUR-NAME\Documents\Mangalore simulator\Blender Models\assets'; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; x=0
L=[('lib/ac1.blend',),('blenderkit/kit_air_conditioner_2610',),('polyhaven/models/exterior_aircon_unit',),('lib/tank_black.blend',),('lib/tank_blue.blend',),('blenderkit/kit_watertank_eea2',),('lib/dish1.blend',),('blenderkit/kit_3_6kw_solar_panels_structure_1b40',),('blenderkit/kit_rooftop_vent_01_e448',),('polyhaven/models/utility_box_02',),('blenderkit/kit_double_glass_doors_f4c5',),('polyhaven/models/security_camera_01',),('blenderkit/kit_window_al_double_short_2951',),('blenderkit/kit_sliding_window_669d',),('blenderkit/kit_metal_window_grille_8a27',),('polyhaven/models/rollershutter_window_01',)]
import glob
for (p,) in L:
    f=os.path.join(A,p); f=f if f.endswith('.blend') else glob.glob(f+'/*.blend')[0]
    with bpy.data.libraries.load(f) as (a,b): b.objects=a.objects
    O=[o for o in b.objects if o and o.type=='MESH']; [sc.collection.objects.link(o) for o in b.objects if o]; bpy.context.view_layer.update()
    P=[o.matrix_world@Vector(c) for o in O for c in o.bound_box]; lo=[min(v[i] for v in P) for i in range(3)]; hi=[max(v[i] for v in P) for i in range(3)]; k=1.6/max(hi[i]-lo[i] for i in range(3)); T=Matrix.Translation((x,0,0))@Matrix.Scale(k,4)@Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2]))
    for o in b.objects:
        if o and not o.parent: o.matrix_world=T@o.matrix_world
        if o and o.type!='MESH': o.hide_render=True
    print('OK',p,[round(hi[i]-lo[i],2) for i in range(3)],sum(len(o.data.polygons) for o in O)); x+=2
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.7,.8,1,1)
s=bpy.data.lights.new('s','SUN'); s.energy=3; so=bpy.data.objects.new('s',s); so.rotation_euler=(.8,0,-.5); sc.collection.objects.link(so)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=17; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=10; sc.cycles.use_denoising=True; sc.render.threads_mode='FIXED'; sc.render.threads=12; sc.render.resolution_x=1700; sc.render.resolution_y=230
for i,cx in enumerate((7,23)):
    v=Vector((-.35,-1,.35)).normalized(); co.location=Vector((cx,0,.8))+v*30; co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=os.environ['OUT']+f'{i}.png'; bpy.ops.render.render(write_still=True)
