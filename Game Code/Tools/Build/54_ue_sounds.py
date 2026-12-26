# Unreal: bring in the sounds, make loops go round, say how far each is heard, put water and shop sounds in place
import unreal,json,os,math,asyncio
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); B='/Game/NorthernSky'; SD=B+'/Sounds'; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); F=sorted(f[:-4] for f in os.listdir(R+'SourceFiles/Sounds') if f.endswith('.wav')); T=[]; C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40))
for f in F:
    if eal.does_asset_exist(f'{SD}/{f}') and 'again' not in ARGS: continue
    t=unreal.AssetImportTask(); t.filename=f'{R}SourceFiles/Sounds/{f}.wav'; t.destination_path=SD; t.destination_name=f; t.automated=True; t.replace_existing=True; t.save=False; T.append(t)
T and at.import_asset_tasks(T); await asyncio.sleep(0)
def att(name,inner,fall,lpf=0):
    p=f'{SD}/{name}'; a=eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(name,SD,unreal.SoundAttenuation,unreal.SoundAttenuationFactory()); s=a.get_editor_property('attenuation')
    for k,v in dict(attenuate=True,spatialize=True,distance_algorithm=unreal.AttenuationDistanceModel.NATURAL_SOUND,attenuation_shape_extents=unreal.Vector(inner,0,0),falloff_distance=float(fall),enable_occlusion=lpf>0,occlusion_low_pass_filter_frequency=float(lpf or 20000),occlusion_volume_attenuation=.45 if lpf else 1.).items():
        try: s.set_editor_property(k,v)
        except Exception as e: print(k,str(e)[:80])
    a.set_editor_property('attenuation',s); eal.save_loaded_asset(a,False); return a
A={'Step':att('Heard_Steps',160,1500),'Lift':att('Heard_Lift',180,1400,1400),'Flat':att('Heard_Lift',180,1400,1400),'Pool':att('Heard_Pool',500,2600),'Shop':att('Heard_Shop',350,1100,900)}
for f in F:
    s=eal.load_asset(f'{SD}/{f}'); s.set_editor_property('looping','Loop' in f); k=f.split('_')[0]; k in A and s.set_editor_property('attenuation_settings',A[k]); eal.save_loaded_asset(s,False)
[eas.destroy_actor(a) for a in eas.get_all_level_actors() if a.get_actor_label().startswith('SOUND_')]
def put(n,s,loc,vol): a=eas.spawn_actor_from_class(unreal.AmbientSound,loc); a.set_actor_label('SOUND_'+n); a.set_folder_path('Game/Sounds'); c=a.get_editor_property('audio_component'); c.set_sound(eal.load_asset(f'{SD}/{s}')); c.set_editor_property('volume_multiplier',vol); return a
W=[]
for a in eas.get_all_level_actors():
    if a.get_actor_label() in('NSC_Pool_Pool Water Surface','NSC_Pool_Kids Pool Water'):
        c=a.get_component_by_class(unreal.InstancedStaticMeshComponent); o,e,_=unreal.SystemLibrary.get_component_bounds(c); W.append((a.get_actor_label(),o,e))
for n,o,e in W:
    L=[o] if max(e.x,e.y)<900 else [o+unreal.Vector(q*e.x*.5 if e.x>e.y else 0,q*e.y*.5 if e.y>=e.x else 0,0) for q in(-1,1)]
    for i,p in enumerate(L): put(n[9:]+f' {i+1}','Pool_Water_Loop',p+unreal.Vector(0,0,40),.55)
sx,sy=5.8,-12.5; put('Supermarket','Shop_Loop',unreal.Vector((sx*C-sy*S)*100,-(sx*S+sy*C)*100,170),.5)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(sounds=len(F),new=len(T),water=[(n,round(o.x),round(o.y),round(e.x),round(e.y)) for n,o,e in W],loops=[f for f in F if eal.load_asset(f'{SD}/{f}').get_editor_property('looping')]))
