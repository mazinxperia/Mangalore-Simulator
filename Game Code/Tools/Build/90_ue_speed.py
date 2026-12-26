# Unreal: Play at 1280x720, stand at known places, report frames per second. ARGS: optional console commands to try first, e.g. "r.X 1"
import unreal,asyncio,json,math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40))
SPOTS=dict(club_entrance=((-41.5,29.5,1.2),(-48.3,31.8,1.5)),pool_door=((-56.0,31.1,1.2),(-60,34,1.5)),podium_sunset=((46,-8,1.2),(20,30,6)),garden=((41,-7.5,1.2),(20,-24,2)),towers_up=((60,8,1.2),(20,0,45)),gate=((-90,2,-6.),(-60,0,-4)),pool=((-70,28,1.5),(-60,38,1)),lobby=((13.6,-.5,1.2),(2,.3,1.4)),lift_hall=((-2.2,-.6,1.2),(3,.6,1.5)),shop=((5.9,-16.3,1.2),(5.7,-10.4,1.2)),courts=((84,-50,1.2),(95,-64,2)),gate_out=((-113,8,-5.1),(-100,24,-3)),club_door=((-64,24,-5.2),(-66,33,-5)),gym=((-69.5,50.5,-1.7),(-60,46,-2)),parking=((-41,19,-2.3),(20,0,-3)))
def P(t): x,y,z=t; return unreal.Vector((x*C-y*S)*100,-(x*S+y*C)*100,z*100)
ps=unreal.get_default_object(unreal.LevelEditorPlaySettings)
for k,v in(('new_window_width',1280),('new_window_height',720)): ps.set_editor_property(k,v)
if not [a for a in eas.get_all_level_actors() if isinstance(a,unreal.PlayerStart)]: a=eas.spawn_actor_from_class(unreal.PlayerStart,P((46,-8,1.1)),unreal.Rotator(0,0,0)); a.set_actor_label('GAME_Start'); a.set_folder_path('Game')
if not ues.get_game_world(): await call_tool('EditorToolset.EditorAppToolset.StartPIE',options={'playMode':'PlayMode_InEditorFloating','warmupSeconds':3})
w=ues.get_game_world(); pw=unreal.GameplayStatics.get_player_pawn(w,0); pc=unreal.GameplayStatics.get_player_controller(w,0); X=lambda c:unreal.SystemLibrary.execute_console_command(w,c)
for c in('t.MaxFPS 400','r.VSync 0')+tuple(a for a in ARGS if a!='keep' and not a.startswith('only=')): X(c)
only=next((a[5:].split(',') for a in ARGS if a.startswith('only=')),None); out={}
for n,(e,t) in SPOTS.items():
    if only and n not in only: continue
    e,t=P(e),P(t); r=unreal.MathLibrary.find_look_at_rotation(e,t); pw.set_actor_location(e,False,True); pc.set_control_rotation(r); await asyncio.sleep(1.9); f0,t0=unreal.SystemLibrary.get_frame_count(),unreal.GameplayStatics.get_real_time_seconds(w); await asyncio.sleep(1.6); f1,t1=unreal.SystemLibrary.get_frame_count(),unreal.GameplayStatics.get_real_time_seconds(w); z=pw.get_actor_location().z/100; out[n]=(round((f1-f0)/max(t1-t0,.01)),round(z,1))
if 'keep' not in ARGS: await call_tool('EditorToolset.EditorAppToolset.StopPIE')
json.dumps(out)
