# Unreal: the handmade highway of the first map goes out of the Mangalore level, its corrected copy (a25_old_highway.py, folder OldHW) stands there instead. Only the two round pictures of the circle stay.
import unreal,json
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); gone=0; kept=[]
new=[a for a in eas.get_all_level_actors() if a.get_actor_label().startswith('MG_OldHW')]
if len(new)<90: raise RuntimeError('the new pieces are not placed yet')
else:
    for a in list(eas.get_all_level_actors()):
        n=a.get_actor_label()
        if n.startswith('NSC_City_Highway'):
            if 'Mahaveera' in n or 'Warli' in n: kept.append(n); continue
            eas.destroy_actor(a); gone+=1
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
json.dumps(dict(new=len(new),old_removed=gone,kept=kept))
