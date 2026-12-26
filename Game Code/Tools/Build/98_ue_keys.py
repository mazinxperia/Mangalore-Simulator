# Unreal: press real keys in the running game and see whether he reacts; are the sounds playing?
import unreal,asyncio,json,os
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); ps=unreal.get_default_object(unreal.LevelEditorPlaySettings); ps.set_editor_property('new_window_width',1280); ps.set_editor_property('new_window_height',720)
if not ues.get_game_world(): await call_tool('EditorToolset.EditorAppToolset.StartPIE',options={'playMode':'PlayMode_InEditorFloating','warmupSeconds':2})
w=ues.get_game_world(); p=unreal.GameplayStatics.get_player_pawn(w,0); pc=unreal.GameplayStatics.get_player_controller(w,0); X=lambda c:unreal.SystemLibrary.execute_console_command(w,c,pc); r=dict(controller=pc.get_class().get_name(),man=p.get_class().get_name(),start=[round(v) for v in p.get_actor_location().to_tuple()])
fn=R+'Saved/Shots/start.png'; os.path.exists(fn) and os.remove(fn); await asyncio.sleep(1.); X(f'HighResShot 1280x720 filename="{fn}"'); await asyncio.sleep(1.)
async def hold(k,t,also=None):
    a=p.get_actor_location(); X('Input.+key '+k+' 1'); also and X('Input.+key '+also+' 1'); await asyncio.sleep(t); v=p.get_velocity().length(); X('Input.-key '+k); also and X('Input.-key '+also); await asyncio.sleep(.3); return round((p.get_actor_location()-a).length()/100,2),round(v)
r['W']=await hold('W',1.2); r['S']=await hold('S',.8); r['D']=await hold('D',.8); r['W+shift']=await hold('W',1.2,'LeftShift'); z=p.get_actor_location().z; X('Input.+key SpaceBar 1'); await asyncio.sleep(.35); r['jump cm']=round(p.get_actor_location().z-z); X('Input.-key SpaceBar'); await asyncio.sleep(.8)
A=[c for c in p.get_components_by_class(unreal.AudioComponent)]; r['sounds']=[(c.get_name(),c.is_playing(),c.sound.get_name() if c.sound else None) for c in A]; r['steps']=len(p.get_editor_property('Steps')); r['inside']=round(p.get_editor_property('Inside'),2)
await call_tool('EditorToolset.EditorAppToolset.StopPIE'); json.dumps(r)
