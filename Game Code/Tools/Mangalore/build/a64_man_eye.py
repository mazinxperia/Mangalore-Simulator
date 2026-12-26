"""Blender: the man's own body for the eye view: the same clothes and hands without hood, neck and head, so nothing covers the eyes. Reads Man_Clothes.fbx, writes Man_Eye.fbx and two test pictures.
blender -b --factory-startup -P a64_man_eye.py -- <mh folder> <picture folder> [cut height in m]"""
import bpy,sys,math,bmesh
from mathutils import Vector
D,PIC=sys.argv[sys.argv.index('--')+1:][:2]; CUT=float(sys.argv[sys.argv.index('--')+3]) if len(sys.argv)>sys.argv.index('--')+3 else 1.455
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
bpy.ops.wm.fbx_import(filepath=D+'/Man_Clothes.fbx'); A=next(o for o in bpy.data.objects if o.type=='ARMATURE'); M=next(o for o in bpy.data.objects if o.type=='MESH'); W=M.matrix_world; B=[W@v.co for v in M.data.vertices]
print('EYE size',[round(min(b[i] for b in B),3) for i in range(3)],[round(max(b[i] for b in B),3) for i in range(3)],'scale',tuple(round(s,3) for s in A.scale),'mats',[m.name for m in M.data.materials])
hd=A.matrix_world@A.data.bones['head'].head_local; nk=A.matrix_world@A.data.bones['neck_01'].head_local; bl=A.matrix_world@A.data.bones['ball_l'].head_local; ft=A.matrix_world@A.data.bones['foot_l'].head_local; fwd=(bl-ft); fwd.z=0; fwd.normalize(); print('EYE head',tuple(round(q,3) for q in hd),'neck',tuple(round(q,3) for q in nk),'forward',tuple(round(q,2) for q in fwd))
bm=bmesh.new(); bm.from_mesh(M.data); n0=len(bm.faces); I=W; k=[]
for f in bm.faces:
    c=I@f.calc_center_median(); r=math.hypot(c.x-nk.x,c.y-nk.y)
    # a sloping cut: lower in front of the neck, higher on the shoulders
    if c.z>CUT+max(0.,r-.10)*.35: k.append(f)
bmesh.ops.delete(bm,geom=k,context='FACES'); bm.to_mesh(M.data); bm.free(); print('EYE faces',n0,'->',len(M.data.polygons))
bpy.ops.object.select_all(action='DESELECT'); M.select_set(True); A.select_set(True); bpy.context.view_layer.objects.active=A
bpy.ops.export_scene.fbx(filepath=D+'/Man_Eye.fbx',use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='OFF',colors_type='LINEAR',use_tspace=False)
S=bpy.context.scene; S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='STUDIO'; S.display.shading.show_cavity=True; S.render.resolution_x,S.render.resolution_y=960,600; c=bpy.data.cameras.new('c'); c.clip_start=.03; c.lens_unit='FOV'; c.angle=math.radians(85); co=bpy.data.objects.new('c',c); S.collection.objects.link(co); S.camera=co
for p in(-35,-70):
    q=math.radians(p); e=hd+fwd*(.095*math.cos(q)-.085*math.sin(q))+Vector((0,0,.095*math.sin(q)+.085*math.cos(q))); d=fwd*math.cos(q)+Vector((0,0,math.sin(q))); co.location=e; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); S.render.filepath=f'{PIC}/eye{-p}.png'; bpy.ops.render.render(write_still=True)
