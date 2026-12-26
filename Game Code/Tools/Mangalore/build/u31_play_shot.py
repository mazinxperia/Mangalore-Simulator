# Unreal: Play, stand at a place, hold a key, take a picture of the game screen with the map. ARGS: x,y,z,yaw name [key=M]
import unreal,asyncio,json
O=dict(a.split('=') for a in ARGS if '=' in a); x,y,z,yaw=[float(v) for v in ARGS[0].split(',')]; ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); ps=unreal.get_default_object(unreal.LevelEditorPlaySettings); [ps.set_editor_property(k,v) for k,v in(('new_window_width',1280),('new_window_height',800))]
if not ues.get_game_world(): await call_tool('EditorToolset.EditorAppToolset.StartPIE',options={'playMode':'PlayMode_InEditorFloating','warmupSeconds':4})
w=ues.get_game_world(); pw=unreal.GameplayStatics.get_player_pawn(w,0); pc=unreal.GameplayStatics.get_player_controller(w,0); pw.set_actor_location(unreal.Vector(x*100,-y*100,z*100+110),False,True); pc.set_control_rotation(unreal.Rotator(0,-4,-yaw)); await asyncio.sleep(5); l=pw.get_actor_location(); R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); fn=R+f'Saved/Shots/{ARGS[1]}.png'
unreal.SystemLibrary.execute_console_command(w,f'Shot showui filename="{fn}"'); await asyncio.sleep(1.5)
if 'keep' not in ARGS: await call_tool('EditorToolset.EditorAppToolset.StopPIE')
json.dumps(dict(at=[round(l.x/100,1),round(-l.y/100,1),round(l.z/100,1)]))
