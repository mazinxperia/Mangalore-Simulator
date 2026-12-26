"""Render pictures in the background.
blender -b FILE -P scripts/render.py -- LOOK camera width height samples out.png [name=value ...] [+ next job]
LOOK is SUNSET, DAY or NIGHT.  name=value can be exp=0.5 or a light slider, e.g. window_lights=0"""
import bpy,sys,os,time
a=sys.argv[sys.argv.index('--')+1:]; jobs=[[]]
for x in a:
    if x=='+': jobs.append([])
    else: jobs[-1].append(x)
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices_for_type('OPTIX')
for d in p.devices: d.use=(d.type=='OPTIX')
for j in jobs:
    s=next(x for x in bpy.data.scenes if j[0].upper() in x.name); s.camera=next(o for o in bpy.data.objects if o.type=='CAMERA' and j[1].lower() in o.name.lower())
    s.render.resolution_x,s.render.resolution_y=int(j[2]),int(j[3]); s.render.resolution_percentage=100; s.cycles.samples=int(j[4]); s.cycles.denoising_use_gpu=True; s.render.use_persistent_data=True
    s.render.image_settings.file_format='PNG'; s.render.filepath=os.path.abspath(j[5])
    for kv in j[6:]:
        k,v=kv.split('=')
        if k=='exp': s.view_settings.exposure=float(v)
        else: s[k]=float(v)
    t=time.time(); bpy.ops.render.render(write_still=True,scene=s.name); print('RENDERED',j[0],j[1],round(time.time()-t,1),'s',flush=True)
if os.environ.get('NSC_QUICK'): print('ALLDONE',flush=True); os._exit(0)                       # leave at once, nothing to save
