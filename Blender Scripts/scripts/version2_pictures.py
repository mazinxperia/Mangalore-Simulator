"""Pictures of the corrected and new parts (into renders/Version 2).
blender -b NorthernSky_City_Real_2.blend -P scripts/version2_pictures.py            all pictures
blender -b NorthernSky_City_Real_2.blend -P scripts/version2_pictures.py -- 01 07   only these numbers"""
import bpy,sys,os,time
P=[('01 Entrance Tunnel','ROOMS','58',{}),('02 Visitors Lobby','ROOMS','59',{}),('03 Round Lift Hall','ROOMS','60',{}),('04 Slat Wall and Art','ROOMS','61',{}),('05 Light Well Looking Up','ROOMS','62',{}),('06 Corridor and Flat Doors','ROOMS','63',{}),('07 Lift Hall on the 10th Floor','ROOMS','64',{}),('08 Stairs','ROOMS','65',{}),('09 Supermarket in Tower A','ROOMS','66',{}),
 ('10 Second Play Area','AFTERNOON','68',{}),('11 Basketball Court','AFTERNOON','69',{}),('12 Football with Net Roof','AFTERNOON','70',{}),('13 Courts from Above','DAY','71',{}),('14 Roof Garden','AFTERNOON','72',{}),('15 Red Sky Gardens','DAY','74',{}),('16 Name Sign at Night','NIGHT','73',{})]
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; only=[x for x in a if x.isdigit()]; W,H,N=1920,1080,120
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices_for_type('OPTIX')
for d in p.devices: d.use=(d.type=='OPTIX')
for n,sc,cam,kw in P:
    if only and n[:2] not in only: continue
    s=next(x for x in bpy.data.scenes if sc in x.name); s.camera=next(o for o in bpy.data.objects if o.type=='CAMERA' and f'Camera {cam} ' in o.name); r=s.render; r.resolution_x,r.resolution_y=W,H; r.resolution_percentage=100; s.cycles.samples=N if sc!='ROOMS' else 170; s.cycles.denoising_use_gpu=False; r.use_persistent_data=False; s.cycles.use_auto_tile=True; s.cycles.tile_size=1280; s.view_layers[0].use_pass_mist=False;                       # keeps 8 GB of graphics memory from overflowing
    r.image_settings.file_format='PNG'; r.filepath=os.path.join(R,'renders','Version 2',n+'.png'); hz=next((q for q in s.compositing_node_group.nodes if q.name.startswith('DISTANCE HAZE')),None); hc=tuple(hz.inputs[7].default_value) if hz else None; kw=dict(kw); c=kw.pop('haze',None)      # hills opposite the sun look blue, not gold
    hs=list(s['haze_color'][:])
    if hz and c: hz.inputs[7].default_value=(*c,1); s['haze_color']=[float(q) for q in c]
    old={k:s.get(k) for k in kw}
    for k,v in kw.items(): s[k]=float(v)
    t=time.time(); bpy.ops.render.render(write_still=True,scene=s.name); print('PICTURE',n,round(time.time()-t),'s',flush=True)
    for k,v in old.items(): s[k]=v
    if hz: hz.inputs[7].default_value=hc; s['haze_color']=hs
print('ALLDONE',flush=True)
if os.environ.get('NSC_QUICK'): os._exit(0)
