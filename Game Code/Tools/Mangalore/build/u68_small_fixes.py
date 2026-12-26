# Unreal: small corrections in the Mangalore level: the bridge that is no longer needed because the railway near Padil was lifted (a55_raise_track.py)
import unreal,json
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); n=[]
for a in list(eas.get_all_level_actors()):
    if a.get_actor_label().endswith('Rail_Bridge_13'): n.append(a.get_actor_label()); eas.destroy_actor(a)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(n)
