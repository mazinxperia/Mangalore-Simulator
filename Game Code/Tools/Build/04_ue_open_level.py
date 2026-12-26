# Unreal: open the NorthernSky level. If my things were put into the sample level by mistake, take them out again first.
import unreal,json
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); n=0
if 'Lvl_ThirdPerson' in w.get_path_name():
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(('NSC_','SOUND_','PARKED_')): eas.destroy_actor(a); n+=1
    les.save_current_level()
les.load_level('/Game/NorthernSky/Maps/NorthernSky'); w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); json.dumps(dict(taken_out=n,level=w.get_path_name(),actors=len(eas.get_all_level_actors())))
