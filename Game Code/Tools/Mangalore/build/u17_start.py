# Unreal: opens the way out of the compound (barrier across the road goes away, only in the Mangalore level) and says where the start point is
import unreal,json
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); gone=[]; st=[]
for a in list(eas.get_all_level_actors()):
    n=a.get_actor_label()
    if 'Road Barrier' in n or n=='GAME_Invisible Walls' or n.startswith('TMP_'): gone.append(n); eas.destroy_actor(a); continue
    if isinstance(a,unreal.PlayerStart): YAW=163.; a.set_actor_location(unreal.Vector(-6350,-10300,a.get_actor_location().z),False,True); a.set_actor_rotation(unreal.Rotator(0,0,YAW),False); l=a.get_actor_location(); st.append((n,round(l.x/100,1),round(-l.y/100,1),round(l.z/100,1),round(a.get_actor_rotation().yaw)))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(removed=gone,start=st))
