# Unreal: the sound of the town: three beds (evening, afternoon, night) that follow key T and get quiet indoors (in BP_DayTime, u44), and loops at their places: markets, petrol pumps, stations, leaves. Files: SourceFiles/Mangalore/sounds
import unreal,json,os
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); SD='/Game/Mangalore/Sounds'; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V=unreal.Vector; T=[]; F=[f[:-4] for f in sorted(os.listdir(R+'SourceFiles/Mangalore/sounds')) if f.endswith('.wav') and not f.startswith('Step_')]
for f in F:
    if not eal.does_asset_exist(f'{SD}/{f}') or 'again' in ARGS: t=unreal.AssetImportTask(); t.filename=f'{R}SourceFiles/Mangalore/sounds/{f}.wav'; t.destination_path=SD; t.destination_name=f; t.automated=True; t.replace_existing=True; t.save=True; T.append(t)
T and at.import_asset_tasks(T)
def att(name,inner,fall):
    p=f'{SD}/{name}'; a=eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(name,SD,unreal.SoundAttenuation,unreal.SoundAttenuationFactory()); s=a.get_editor_property('attenuation')
    for k,v in dict(attenuate=True,spatialize=True,distance_algorithm=unreal.AttenuationDistanceModel.NATURAL_SOUND,attenuation_shape_extents=V(inner,0,0),falloff_distance=float(fall)).items(): s.set_editor_property(k,v)
    a.set_editor_property('attenuation',s); eal.save_loaded_asset(a,False); return a
A=dict(Market_Murmur=att('Heard_Market',1800,9000),Petrol_Pump=att('Heard_Pump',700,3800),Station_Air=att('Heard_Station',3500,14000),Tube_Light_Buzz=att('Heard_Small',40,420),Fridge_Hum=att('Heard_Small',40,420))
for f in F:
    s=eal.load_asset(f'{SD}/{f}'); s.set_editor_property('looping',True); s.set_editor_property('virtualization_mode',unreal.VirtualizationMode.PLAY_WHEN_SILENT)
    if f in A: s.set_editor_property('attenuation_settings',A[f])
    eal.save_loaded_asset(s,False)
[eas.destroy_actor(a) for a in list(eas.get_all_level_actors()) if a.get_actor_label().startswith('MG_Sound_')]; n=0
def put(l,s,x,y,z,vol):
    global n
    a=eas.spawn_actor_from_class(unreal.AmbientSound,V(x*100,-y*100,z*100)); a.set_actor_label(f'MG_Sound_{l}_{n}'); a.set_folder_path('Mangalore/Sounds'); c=a.get_editor_property('audio_component'); c.set_sound(eal.load_asset(f'{SD}/{s}')); c.set_editor_property('volume_multiplier',vol); n+=1
J=json.load(open(R+'SourceFiles/Mangalore/birds.json')); M={}
for q in J['loops']:
    if any(k in q['near'] for k in('Market','Bunder','Hampankatta','State Bank','Kankanady')): M.setdefault(q['near'],[]).append((q['x'],q['y'],q['z']-q['height']))
for k,L in M.items(): put('Market','Market_Murmur',sum(a for a,_,_ in L)/len(L),sum(b for _,b,_ in L)/len(L),sum(c for _,_,c in L)/len(L)+2,.75)
import array
I=json.load(open(R+'SourceFiles/Mangalore/inst/index.json'))
for q in I['Pumps']:
    b=array.array('f'); b.frombytes(open(R+f"SourceFiles/Mangalore/inst/{q['file']}.bin",'rb').read()); w=10+q['cd']; [put('Pump','Petrol_Pump',b[o]/100,-b[o+1]/100,b[o+2]/100+1.5,.7) for o in range(0,len(b),w)]
H=((-480,640),(-1290,170),(-2850,640),(-3350,150),(-150,150)); k=0          # humming fridges and buzzing tube lights in the busy streets
q=next(q for q in I['Details'] if q['file']=='dt_Fridge'); b=array.array('f'); b.frombytes(open(R+f"SourceFiles/Mangalore/inst/{q['file']}.bin",'rb').read()); w=10+q['cd']
for o in range(0,len(b),w):
    x,y=b[o]/100,-b[o+1]/100
    if k<130 and any((x-a)**2+(y-c)**2<260**2 for a,c in H): put('Hum','Fridge_Hum' if k%3 else 'Tube_Light_Buzz',x,y,b[o+2]/100+1.,.22); k+=1
for x,y,z in((-2715,-200,2.),(1265,300,9.),(2792,1273,18.)): put('Station','Station_Air',x,y,z,.8)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(sounds=F,placed=n))
