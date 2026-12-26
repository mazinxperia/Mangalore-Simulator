"""20 pictures of the glowing sunset (into renders/Sunset).
blender -b NorthernSky_City_Real.blend -P scripts/sunset_pictures.py -- [test] [numbers]"""
import bpy,sys,os,time,math,runpy
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE).replace('\\','/'); K=runpy.run_path(HERE+'/sunset_sky.py'); a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; test=next((x[5:] for x in a if x.startswith('test=')),None); only=[x for x in a if x.isdigit()]
W=(.40,.20,.11); E=(.22,.18,.23); C=lambda n:n
# name, camera (old one, or place+target+lens), colour of the air
P=[('01 Three Towers against the Sun','01',W),('02 Balcony View from the 14th Floor','46',W),('03 Swimming Pool','20',E),('04 Netravati River Sunset',((-300,-2480,2.),(-2300,-2010,60.),26),W),('05 Towers and the Sun up Close',((235,-128,30.),(20,-45,62.),24),W),
('06 Golden Towers from the West','09',E),('07 Towers from the Garden Below',((118,-70,6.),(8,-52,46.),20),W),('08 Pumpwell Flyover','03',W),('09 NH66 Highway','04',E),('10 Main Gate','10',E),
('11 City and the Sea from High Up',((420,-190,215.),(-900,190,20.),26),W),('12 Entrance Road','55',E),('13 River and Both Bridges','05',W),('14 Pool Facing the Sun',((-32.8,85.2,1.75),(-60.,91.6,3.6),20),W),('15 River Bridges from the Air',((520,-2350,130.),(-1500,-2100,10.),28),W),
('16 Open Sea like Your Photo',((-9500,1500,-12.2),(-10500,1728,140.),24),W),('17 Rooftop View',((60,-20,118.),(-600,150,40.),22),W),('18 Pumpwell from Above',((-300,560,34.),(-700,650,0.),24),W),('19 Coconut Trees and Sun',((150,-10,10.),(-40,40,22.),32),W),('20 Sun between the Towers',((172.,-64.,38.),(0.,-23.,50.),24),W)]
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices_for_type('OPTIX')
for d in p.devices: d.use=(d.type=='OPTIX')
s=next(x for x in bpy.data.scenes if 'SUNSET' in x.name); hz=K['glowing'](s,ROOT); r=s.render; r.image_settings.file_format='PNG'; r.resolution_percentage=100; s.cycles.denoising_use_gpu=bool(test); r.use_persistent_data=bool(test); s.cycles.use_auto_tile=True; s.cycles.tile_size=1280
r.resolution_x,r.resolution_y=(800,450) if test else (2560,1440); s.cycles.samples=24 if test else 112
for n,c,air in P:
    if only and n[:2] not in only: continue
    if isinstance(c,str): s.camera=next(o for o in bpy.data.objects if o.type=='CAMERA' and f'Camera {c} ' in o.name)
    else:
        q=bpy.data.cameras.new(n); q.lens=c[2]; q.clip_end=120000; q.clip_start=.05; o=bpy.data.objects.new(n,q); u,v=Vector(c[0]),Vector(c[1]); o.location=u; o.rotation_euler=(v-u).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o); s.camera=o
    if hz: hz.inputs[7].default_value=(*air,1); s['haze_color']=list(air)
    r.filepath=f'{test}/t{n[:2]}.png' if test else f'{ROOT}/renders/Sunset/{n}.png'; t=time.time(); bpy.ops.render.render(write_still=True,scene=s.name); print('PICTURE',n,round(time.time()-t),'s',flush=True)
print('ALLDONE',flush=True)
if os.environ.get('NSC_QUICK'): os._exit(0)
