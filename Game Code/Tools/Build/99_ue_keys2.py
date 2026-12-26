# Unreal: E in the lift, E at the call button, E at the flat door, and mouse wheel, all with real key presses
import unreal,asyncio,json,math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40)); W=lambda x,y,z: unreal.Vector((x*C-y*S)*100,-(x*S+y*C)*100,z*100)
if not ues.get_game_world(): await call_tool('EditorToolset.EditorAppToolset.StartPIE',options={'playMode':'PlayMode_InEditorFloating','warmupSeconds':2})
w=ues.get_game_world(); p=unreal.GameplayStatics.get_player_pawn(w,0); pc=unreal.GameplayStatics.get_player_controller(w,0); r={}
async def key(k,t=.12): unreal.SystemLibrary.execute_console_command(w,'Input.+key '+k+' 1',pc); await asyncio.sleep(t); unreal.SystemLibrary.execute_console_command(w,'Input.-key '+k,pc); await asyncio.sleep(.25)
hint=lambda: (lambda n:n.get_editor_property('Hint') if n else None)(p.get_editor_property('Near')); z=lambda:round(p.get_actor_location().z/100-.91,1)
a=p.get_editor_property('Zoom'); await key('MouseScrollDown'); await key('MouseScrollDown'); r['wheel']=(a,p.get_editor_property('Zoom'));
p.set_actor_location(W(2.45,2.45,1.),False,True); await asyncio.sleep(.6); r['lift hint']=hint(); await key('E'); await asyncio.sleep(15.5); r['height after E']=z(); r['hint up']=hint()
p.set_actor_location(W(10.2,.62,43.7),False,True); await asyncio.sleep(.5); r['door hint']=hint(); await key('E'); await asyncio.sleep(1.6); r['door hint after']=hint(); p.set_actor_location(W(1.2,1.6,43.7),False,True); await asyncio.sleep(.5); r['near button']=hint()
await call_tool('EditorToolset.EditorAppToolset.StopPIE'); json.dumps(r)
