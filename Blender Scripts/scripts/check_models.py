"""Opens downloaded .blend models (scripts inside them stay switched off), measures them and takes a small picture of each.
blender -b --factory-startup -P scripts/check_models.py -- <list.txt> <out folder>      list: one .blend path per line"""
import bpy,sys,os,json,math,time
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; L=[l.strip() for l in open(a[0],encoding='utf-8') if l.strip()]; OUT=a[1]; os.makedirs(OUT,exist_ok=True); bpy.context.preferences.filepaths.use_scripts_auto_execute=False; R={}; res=os.path.join(OUT,'info_%s.json'%os.path.splitext(os.path.basename(a[0]))[0])
if os.path.exists(res): R=json.load(open(res))
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine=next(e for e in('BLENDER_EEVEE_NEXT','BLENDER_EEVEE') if e in {i.identifier for i in type(s.render).bl_rna.properties['engine'].enum_items} or True) if False else s.render.engine; s.render.resolution_x=s.render.resolution_y=300; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=88; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.62,.70,.80,1); b.inputs[1].default_value=.9; l=bpy.data.lights.new('sun','SUN'); l.energy=4.; l.color=(1,.95,.88); l.angle=.02; o=bpy.data.objects.new('sun',l); o.rotation_euler=(math.radians(48),0,math.radians(38)); s.collection.objects.link(o); c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera=c; s.view_settings.view_transform='AgX'; return s,c
for p in L:
    k=os.path.basename(os.path.dirname(p)); jpg=os.path.join(OUT,k+'.jpg')
    if k in R and os.path.exists(jpg): continue
    t=time.time(); s,cam=setup()
    try:
        with bpy.data.libraries.load(p,link=False) as (src,dst): dst.collections=list(src.collections); dst.objects=list(src.objects); sc_names=list(src.scenes)
        O=[o for o in dst.objects if o]; have=set()
        for o in O:
            if o.name not in s.collection.objects and o.type in('MESH','CURVE','EMPTY','SURFACE','FONT','ARMATURE','CURVES','META'): s.collection.objects.link(o); have.add(o)
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); lo=Vector((1e9,)*3); hi=-lo; tri=0; n=0; mats=set()
        for i in dg.object_instances:
            o=i.object
            if o.type not in('MESH','CURVE','SURFACE','META','FONT') or (i.parent and i.parent.original.hide_render) or o.original.hide_render: continue
            try: m=o.to_mesh()
            except Exception: m=None
            if not m or not len(m.polygons): continue
            n+=1; tri+=sum(max(len(q.vertices)-2,0) for q in m.polygons) if len(m.polygons)<20000 else len(m.loops)-2*len(m.polygons); mats|={x.name for x in m.materials if x}
            for c in o.bound_box:
                v=i.matrix_world@Vector(c); lo=Vector(map(min,lo,v)); hi=Vector(map(max,hi,v))
            o.to_mesh_clear()
        d=hi-lo; im=[(i.name,i.size[0]) for i in bpy.data.images if i.size[0]>0]; miss=[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath,library=i.library)) and not os.path.exists(os.path.join(os.path.dirname(p),i.filepath.replace('//','').replace('\\','/')))]; R[k]=dict(path=p,size=[round(v,3) for v in d],tris=tri,parts=n,mats=len(mats),images=len(im),maxpx=max([x[1] for x in im],default=0),missing=miss[:4],texts=len(bpy.data.texts))
        for i in bpy.data.images:                    # pictures lie next to the .blend
            if i.source=='FILE' and not i.packed_file: 
                q=os.path.join(os.path.dirname(p),i.filepath.replace('//','').replace('\\','/'))
                if os.path.exists(q): i.filepath=q
        mid=(lo+hi)/2; r=max(d.length/2,.001); cd=cam.data; cd.lens=60; v=Vector((.62,-1.,.46)).normalized(); cam.location=mid+v*r*3.55; cam.rotation_euler=v.to_track_quat('Z','Y').to_euler(); cd.clip_start=r*.01; cd.clip_end=r*30; s.render.filepath=jpg; bpy.ops.render.render(write_still=True); print('OK',k,R[k]['size'],tri,round(time.time()-t,1),'s',flush=True)
    except Exception as e: R[k]=dict(path=p,error=str(e)[:200]); print('BAD',k,str(e)[:120],flush=True)
    json.dump(R,open(res,'w'))
print('ALL DONE',len(R))
