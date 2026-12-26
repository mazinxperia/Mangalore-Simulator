# Unreal: he rides the clubhouse lift from table tennis level to the gym floor and back
import unreal,asyncio,json,math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40)); W=lambda x,y,z: unreal.Vector((x*C-y*S)*100,-(x*S+y*C)*100,z*100)
if not ues.get_game_world(): await call_tool('EditorToolset.EditorAppToolset.StartPIE',options={'playMode':'PlayMode_InEditorFloating','warmupSeconds':2})
w=ues.get_game_world(); p=unreal.GameplayStatics.get_player_pawn(w,0); r=[]; now=lambda:unreal.GameplayStatics.get_real_time_seconds(w); PL=lambda v:(round((v.x*C-v.y*S)/100,2),round((-v.x*S-v.y*C)/100,2),round(v.z/100-.91,2))
async def go(x,y,t=4.):
    t0=now()
    while now()-t0<t:
        a=p.get_actor_location(); b=W(x,y,0); d=unreal.Vector(b.x-a.x,b.y-a.y,0)
        if d.length()<22: break
        p.add_movement_input(d.normal(),1.); await asyncio.sleep(0)
    r.append(('at',PL(p.get_actor_location())))
def use(): n=p.get_editor_property('Near'); r.append(('E',n.get_editor_property('Hint') if n else 'nothing near')); n and n.call_method('Use')
try:
    p.set_actor_location(W(-50.2,32.0,-5.4),False,True); await asyncio.sleep(1.); await go(-46.9,32.0); await asyncio.sleep(.4); use(); await asyncio.sleep(8.5); r.append(('up',PL(p.get_actor_location()))); await go(-49.6,32.6); await go(-46.9,32.0); await asyncio.sleep(.4); use(); await asyncio.sleep(8.5); await go(-49.8,32.4)
finally: await call_tool('EditorToolset.EditorAppToolset.StopPIE')
json.dumps(r)
