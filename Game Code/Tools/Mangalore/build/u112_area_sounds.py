# Unreal: every area sounds different: surf at the sea, small waves and knocking boats at the river, engines and kites at Bunder harbour, bells at the temples, birds on the green hills (day), frogs in the fields (night). Loops from a45_sounds.py. Needs the Mangalore level.
import unreal,json,array,os
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); SD='/Game/Mangalore/Sounds'; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V=unreal.Vector; I=json.load(open(R+'SourceFiles/Mangalore/inst/index.json'))
N=dict(Sea_Surf=(9000,26000,.85),River_Lap=(900,4200,.55),Harbour_Air=(6000,22000,.8),Temple_Bells=(1500,11000,.6),Hill_Birds=(3000,14000,.6),Field_Frogs=(2500,12000,.6),Roof_Rain=None); T=[]
for n in N: t=unreal.AssetImportTask(); t.filename=R+f'SourceFiles/Mangalore/sounds/{n}.wav'; t.destination_path=SD; t.destination_name=n; t.automated=True; t.replace_existing=True; t.save=True; T.append(t)
at.import_asset_tasks(T); ref=eal.load_asset(f'{SD}/City_Evening')
for n,v in N.items():
    s=eal.load_asset(f'{SD}/{n}'); s.set_editor_property('looping',True); s.set_editor_property('virtualization_mode',unreal.VirtualizationMode.PLAY_WHEN_SILENT); s.set_editor_property('sound_class_object',ref.get_editor_property('sound_class_object'))
    if v:
        p=f'{SD}/Heard_{n}'; a=eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset('Heard_'+n,SD,unreal.SoundAttenuation,unreal.SoundAttenuationFactory()); q=a.get_editor_property('attenuation')
        for k,x in dict(attenuate=True,spatialize=True,distance_algorithm=unreal.AttenuationDistanceModel.NATURAL_SOUND,attenuation_shape_extents=V(v[0],0,0),falloff_distance=float(v[1])).items(): q.set_editor_property(k,x)
        a.set_editor_property('attenuation',q); eal.save_loaded_asset(a,False); s.set_editor_property('attenuation_settings',a)
    eal.save_loaded_asset(s,False)
[eas.destroy_actor(a) for a in list(eas.get_all_level_actors()) if a.get_actor_label().startswith('MG_Area_')]; cnt={}
def rows(q):
    b=array.array('f'); b.frombytes(open(R+f"SourceFiles/Mangalore/inst/{q['file']}.bin",'rb').read()); w=10+q['cd']; return [(b[o]/100,-b[o+1]/100,b[o+2]/100) for o in range(0,len(b),w)]
def put(s,x,y,z,tag=None):
    a=eas.spawn_actor_from_class(unreal.AmbientSound,V(x*100,-y*100,z*100)); cnt[s]=cnt.get(s,0)+1; a.set_actor_label(f'MG_Area_{s}_{cnt[s]}'); a.set_folder_path('Mangalore/Sounds'); c=a.get_editor_property('audio_component'); c.set_sound(eal.load_asset(f'{SD}/{s}')); c.set_editor_property('volume_multiplier',N[s][2])
    if tag: a.set_editor_property('tags',[tag])
C={}
for q in I['Shore']:
    if any(k in q['file'] for k in('rock','sand','canoe')):
        for x,y,z in rows(q): C.setdefault((int(x//240),int(y//240)),[]).append((x,y,z))
riv=[]
for k,L in sorted(C.items(),key=lambda q:-len(q[1])):
    if len(L)<5: continue
    x,y,z=[sum(v[i] for v in L)/len(L) for i in range(3)]
    if x<-4550: put('Sea_Surf',x,y,z+1)
    elif len(riv)<46 and all((x-a)**2+(y-b)**2>330**2 for a,b in riv): riv.append((x,y)); put('River_Lap',x,y,z+1)
for x,y,z in((-3930,-420,-9.),(-3990,-900,-9.),(-3860,-1040,-9.)): put('Harbour_Air',x,y,z)
L=[p for q in I['Landmarks'] if 'Gopuram' in q['file'] for p in rows(q)]; keep=[]
for p in L[:3]+L[3:]:
    if all((p[0]-e[0])**2+(p[1]-e[1])**2>420**2 for e in keep) and len(keep)<26: keep.append(p)
for x,y,z in keep: put('Temple_Bells',x,y,z+4)
for x,y in((-1500,2480),(-1250,2650),(-1700,2250),(1289,2363),(1700,2100),(2340,1300),(2600,900),(-309,2723),(300,1500),(900,-300),(-100,-250),(1500,-1200),(-2464,-1750),(-3300,2600),(-1900,1700)): put('Hill_Birds',x,y,18.,'DaySound')
for x,y in((2500,1150),(2900,700),(1700,1500),(1900,-600),(900,-1500),(-300,-1700),(-1500,-1900),(200,-900),(150,300),(2200,2500),(-400,3200),(-2300,3300),(700,900)): put('Field_Frogs',x,y,6.,'NightSound')
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(cnt)
