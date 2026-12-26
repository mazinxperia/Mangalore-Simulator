"""Blender: colour map of a car file: every surface gets its own colour, so that I can say which one is paint, glass, chrome ... -- <file> <name> <out folder>"""
import bpy,sys,math,json,colorsys,os
from mathutils import Vector
f,name,out=sys.argv[sys.argv.index('--')+1:][:3]; bpy.ops.wm.open_mainfile(filepath=f) if f.endswith('.blend') else (bpy.ops.wm.read_factory_settings(use_empty=True),bpy.ops.import_scene.gltf(filepath=f) if f.endswith('.glb') else bpy.ops.wm.fbx_import(filepath=f))
sc=bpy.context.scene
if not any(o.type=='MESH' for o in sc.objects): [sc.collection.objects.link(o) for o in bpy.data.objects if o.name not in sc.objects]
bpy.context.view_layer.update(); T={}; lo=Vector((1e9,)*3); hi=-lo
for o in sc.objects:
    if o.type!='MESH' or o.hide_render: 
        if o.type!='MESH': o.hide_render=o.type in('LIGHT',)
        continue
    for c in o.bound_box: w=o.matrix_world@Vector(c); lo=Vector(map(min,lo,w)); hi=Vector(map(max,hi,w))
    o.data.calc_loop_triangles(); L=[0]*max(1,len(o.data.materials))
    for t in o.data.loop_triangles: L[min(t.material_index,len(L)-1)]+=1
    for i,n in enumerate(L):
        m=o.data.materials[i] if i<len(o.data.materials) else None
        if m and n: T[m.name]=T.get(m.name,0)+n
N=sorted(T,key=lambda k:-T[k]); C={}
for i,n in enumerate(N): h=(i*.618034)%1; c=colorsys.hsv_to_rgb(h,(1.,.55,.85)[i%3],(1.,.95,.6)[(i//3)%3]); bpy.data.materials[n].diffuse_color=(*[x**2.2 for x in c],1); C[n]=[round(x*255) for x in c]
mid=(lo+hi)/2; r=(hi-lo).length; sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=False; sh.show_backface_culling=False; sc.render.resolution_x=900; sc.render.resolution_y=560; sc.render.film_transparent=False; sc.view_settings.view_transform='Standard'
cam=bpy.data.cameras.new('c'); ob=bpy.data.objects.new('c',cam); sc.collection.objects.link(ob); sc.camera=ob; cam.lens=50; cam.clip_end=r*10; cam.clip_start=r*.01
for k,(a,e) in enumerate(((-125,16),(50,22))):
    d=Vector((math.cos(math.radians(a))*math.cos(math.radians(e)),math.sin(math.radians(a))*math.cos(math.radians(e)),math.sin(math.radians(e)))); ob.location=mid+d*r*1.32; ob.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{out}/id_{name}_{k}.png'; bpy.ops.render.render(write_still=True)
json.dump(dict(size=[round(v,3) for v in hi-lo],mats=[(n,T[n],C[n]) for n in N]),open(f'{out}/id_{name}.json','w')); print('IDDONE',name,len(N),sum(T.values()))
