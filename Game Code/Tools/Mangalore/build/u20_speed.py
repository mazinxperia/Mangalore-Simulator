# Unreal: Play at 1280x720, stand at places of SourceFiles/Mangalore/spots.json, report frames per second and a picture. ARGS: console commands to try first, only=a,b keep pic
import unreal,asyncio,json,math,os
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); SP=json.load(open(R+'SourceFiles/Mangalore/spots.json')); ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); ps=unreal.get_default_object(unreal.LevelEditorPlaySettings)
for k,v in(('new_window_width',1280),('new_window_height',720)): ps.set_editor_property(k,v)
if not ues.get_game_world(): await call_tool('EditorToolset.EditorAppToolset.StartPIE',options={'playMode':'PlayMode_InEditorFloating','warmupSeconds':4})
w=ues.get_game_world(); pw=unreal.GameplayStatics.get_player_pawn(w,0); pc=unreal.GameplayStatics.get_player_controller(w,0); X=lambda c:unreal.SystemLibrary.execute_console_command(w,c)
for c in('t.MaxFPS 400','r.VSync 0')+tuple(a for a in ARGS if a not in('keep','pic') and '=' not in a): X(c)
only=next((a[5:].split(',') for a in ARGS if a.startswith('only=')),None); out={}; fc=lambda:unreal.SystemLibrary.get_frame_count(); rt=lambda:unreal.GameplayStatics.get_real_time_seconds(w)
for s in SP:
    if only and s['name'] not in only: continue
    pw.set_actor_location(unreal.Vector(s['x']*100,-s['y']*100,s['z']*100+110),False,True); pc.set_control_rotation(unreal.Rotator(0,-4,-s['yaw'])); await asyncio.sleep(4.5); f0,t0=fc(),rt(); await asyncio.sleep(2.); f1,t1=fc(),rt(); l=pw.get_actor_location(); out[s['name']]=(round((f1-f0)/max(t1-t0,.01)),round(l.z/100-s['z'],2))
    if 'pic' in ARGS: fn=R+f"Saved/Shots/g_{s['name']}.png"; os.path.exists(fn) and os.remove(fn); X(f'HighResShot 1280x720 filename="{fn}"'); await asyncio.sleep(1.2)
if 'keep' not in ARGS: await call_tool('EditorToolset.EditorAppToolset.StopPIE')
json.dumps(out)
