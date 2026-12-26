# Unreal: marks roads and soil, so the steps of the man sound right (BP_Man reads the marks). Run again after u3_tiles.py folder=Roads
import unreal,json
n={}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    l=a.get_actor_label(); t='Road' if l.startswith(('MG_Road_','MG_OldHW','MG_Entrance')) else 'Soil' if l=='MG_Ground' else None
    if t: a.set_editor_property('tags',[t]); n[t]=n.get(t,0)+1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(n)
