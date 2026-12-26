"""Makes the set of realistic pictures again (into renders/Realistic).
blender -b NorthernSky_City_Real.blend -P scripts/final_pictures.py            all pictures
blender -b NorthernSky_City_Real.blend -P scripts/final_pictures.py -- 01 07   only these numbers"""
import bpy,sys,os,time
P=[('01 Sunset - Three Towers','SUNSET','01',{}),('02 Golden Light - Towers from the West','SUNSET','09',{'haze':(.30,.32,.42)}),('03 Golden Light - Towers and Western Ghats Mountains','SUNSET','52',{'haze':(.30,.32,.42)}),('10 Swimming Pool - Sunset','SUNSET','20',{}),('23 Netravati River and Bridges - Sunset','SUNSET','05',{}),('24 Sunset from the 14th Floor Balcony','SUNSET','46',{}),
 ('07 Main Gate','AFTERNOON','10',{}),('08 Entrance Road with Palms','AFTERNOON','55',{}),('11 Clubhouse from Above','AFTERNOON','22',{}),('14 Football Court','AFTERNOON','56',{}),('16 NH66 Highway - Afternoon','AFTERNOON','04',{}),('18 Entrance from the Highway','AFTERNOON','51',{}),('19 Shops on the Highway','AFTERNOON','50',{}),('21 Pumpwell from Above','AFTERNOON','07',{}),('22 Lane near Home','AFTERNOON','53',{}),
 ('05 Day - Same as the Real Drone Photo','DAY','17',{}),('06 Day - Whole Compound from Drone','DAY','02',{}),('09 Swimming Pool - Day','DAY','20',{}),('12 Podium Garden and Play Area','DAY','11',{}),('13 Tower Close Up','DAY','16',{}),('15 Tree Court','DAY','14',{}),('20 Pumpwell Flyover','DAY','03',{}),
 ('04 Evening - Towers and City Lights','NIGHT','01',{}),('17 NH66 Highway - Evening','NIGHT','04',{}),
 ('29 NH66 Highway - Evening after Rain','NIGHT','04',{'wet_roads':1.}),('30 Pumpwell from Above - Evening after Rain','NIGHT','07',{'wet_roads':1.}),
 ('25 Living Room','ROOMS','40',{}),('26 Bedroom','ROOMS','43',{}),('27 Gym','ROOMS','23',{}),('28 Parking','ROOMS','13',{'inside_lights':.45})]
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; only=[x for x in a if x.isdigit()]; W,H,N=2560,1440,160
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices_for_type('OPTIX')
for d in p.devices: d.use=(d.type=='OPTIX')
for n,sc,cam,kw in P:
    if only and n[:2] not in only: continue
    s=next(x for x in bpy.data.scenes if sc in x.name); s.camera=next(o for o in bpy.data.objects if o.type=='CAMERA' and f'Camera {cam} ' in o.name); r=s.render; r.resolution_x,r.resolution_y=W,H; r.resolution_percentage=100; s.cycles.samples=N if sc!='ROOMS' else 260; s.cycles.denoising_use_gpu=False; r.use_persistent_data=False; s.cycles.use_auto_tile=True; s.cycles.tile_size=1280; s.view_layers[0].use_pass_mist=False;                       # keeps 8 GB of graphics memory from overflowing
    r.image_settings.file_format='PNG'; r.filepath=os.path.join(R,'renders','Realistic',n+'.png'); hz=next((q for q in s.compositing_node_group.nodes if q.name.startswith('DISTANCE HAZE')),None); hc=tuple(hz.inputs[7].default_value) if hz else None; kw=dict(kw); c=kw.pop('haze',None)      # hills opposite the sun look blue, not gold
    hs=list(s['haze_color'][:])
    if hz and c: hz.inputs[7].default_value=(*c,1); s['haze_color']=[float(q) for q in c]
    old={k:s.get(k) for k in kw}
    for k,v in kw.items(): s[k]=float(v)
    t=time.time(); bpy.ops.render.render(write_still=True,scene=s.name); print('PICTURE',n,round(time.time()-t),'s',flush=True)
    for k,v in old.items(): s[k]=v
    if hz: hz.inputs[7].default_value=hc; s['haze_color']=hs
print('ALLDONE',flush=True)
if os.environ.get('NSC_QUICK'): os._exit(0)
