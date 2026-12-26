# Unreal: where the game starts (plan metres) and which way he looks. ARGS: x,y,z,direction
import unreal,math,json
x,y,z,d=[float(v) for v in (ARGS[0] if ARGS else '-116.5,38.5,-6.42,-21').split(',')]; C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40)); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); a=next(q for q in eas.get_all_level_actors() if q.get_actor_label()=='GAME_Start'); a.set_actor_location_and_rotation(unreal.Vector((x*C-y*S)*100,-(x*S+y*C)*100,z*100+96),unreal.Rotator(0,0,-(d-40)),False,True)
ps=unreal.get_default_object(unreal.LevelEditorPlaySettings)
try: ps.set_editor_property('last_executed_play_mode_location',unreal.PlayModeLocations.PLAY_LOCATION_DEFAULT_PLAYER_START)
except Exception as e: print(e)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); str(a.get_actor_location())
