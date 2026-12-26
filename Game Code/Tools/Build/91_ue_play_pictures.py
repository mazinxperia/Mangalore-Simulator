# Unreal: Play, put the man at places, let him walk or run, take pictures through his camera. ARGS: name|x,y,z plan|direction degrees plan|walk/run/stand|seconds
import unreal,asyncio,json,math,os
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); D=R+'Saved/Shots/'; os.makedirs(D,exist_ok=True); ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40)); ps=unreal.get_default_object(unreal.LevelEditorPlaySettings)
for k,v in(('new_window_width',1280),('new_window_height',720)): ps.set_editor_property(k,v)
if not ues.get_game_world(): await call_tool('EditorToolset.EditorAppToolset.StartPIE',options={'playMode':'PlayMode_InEditorFloating','warmupSeconds':3})
w=ues.get_game_world(); p=unreal.GameplayStatics.get_player_pawn(w,0); pc=unreal.GameplayStatics.get_player_controller(w,0); out={}
for a in ARGS:
    n,e,d,m,s=a.split('|'); x,y,z=[float(v) for v in e.split(',')]; yaw=-(float(d)-40.); p.set_actor_location_and_rotation(unreal.Vector((x*C-y*S)*100,-(x*S+y*C)*100,z*100+100),unreal.Rotator(0,0,yaw),False,True); pc.set_control_rotation(unreal.Rotator(0,-6,yaw)); await asyncio.sleep(1.2)
    p.set_editor_property('Running',m=='run'); a0=p.get_actor_location(); t0=unreal.GameplayStatics.get_real_time_seconds(w); f0=unreal.SystemLibrary.get_frame_count()
    while unreal.GameplayStatics.get_real_time_seconds(w)-t0<float(s):
        if m!='stand': p.add_movement_input(unreal.MathLibrary.get_forward_vector(unreal.Rotator(0,0,yaw)),1.)
        await asyncio.sleep(0)
    dt=unreal.GameplayStatics.get_real_time_seconds(w)-t0; fn=D+n+'.png'; os.path.exists(fn) and os.remove(fn); unreal.SystemLibrary.execute_console_command(w,f'HighResShot 1280x720 filename="{fn}"')
    for _ in range(50):
        if m!='stand': p.add_movement_input(unreal.MathLibrary.get_forward_vector(unreal.Rotator(0,0,yaw)),1.)
        await asyncio.sleep(.05)
        if os.path.exists(fn) and os.path.getsize(fn)>1000: break
    b=p.get_actor_location(); out[n]=dict(moved=round((b-a0).length()/100,1),height=round(b.z/100-.91,2),fps=round((unreal.SystemLibrary.get_frame_count()-f0)/max(unreal.GameplayStatics.get_real_time_seconds(w)-t0,.01)),shot=os.path.exists(fn))
await call_tool('EditorToolset.EditorAppToolset.StopPIE'); json.dumps(out)
