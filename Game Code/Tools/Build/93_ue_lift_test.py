# Unreal: he walks to the lift, rides up, opens flat A, walks in. Says where he is after every step and takes pictures.
import unreal,asyncio,json,math,os
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); D=R+'Saved/Shots/'; ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40)); K=math.sqrt(.5); ps=unreal.get_default_object(unreal.LevelEditorPlaySettings); ps.set_editor_property('new_window_width',1280); ps.set_editor_property('new_window_height',720)
W=lambda x,y,z=0.: unreal.Vector((x*C-y*S)*100,-(x*S+y*C)*100,z*100); PL=lambda v:(round((v.x*C-v.y*S)/100,2),round((-v.x*S-v.y*C)/100,2),round(v.z/100-.91,2))
if not ues.get_game_world(): await call_tool('EditorToolset.EditorAppToolset.StartPIE',options={'playMode':'PlayMode_InEditorFloating','warmupSeconds':2})
w=ues.get_game_world(); p=unreal.GameplayStatics.get_player_pawn(w,0); pc=unreal.GameplayStatics.get_player_controller(w,0); now=lambda:unreal.GameplayStatics.get_real_time_seconds(w); log=[]
def look(a,b,pitch=-5): d=b-a; y=math.degrees(math.atan2(d.y,d.x)); pc.set_control_rotation(unreal.Rotator(0,pitch,y)); return y
async def go(x,y,t=6.,tol=25.):
    t0=now()
    while now()-t0<t:
        a=p.get_actor_location(); b=W(x,y); d=unreal.Vector(b.x-a.x,b.y-a.y,0)
        if d.length()<tol: break
        look(a,b); p.add_movement_input(d.normal(),1.); await asyncio.sleep(0)
    log.append(('go',x,y,'at',PL(p.get_actor_location()),'ok' if d.length()<tol+5 else 'STOPPED')); 
async def shot(n):
    fn=D+n+'.png'; os.path.exists(fn) and os.remove(fn); unreal.SystemLibrary.execute_console_command(w,f'HighResShot 1280x720 filename="{fn}"')
    for _ in range(40):
        await asyncio.sleep(.05)
        if os.path.exists(fn) and os.path.getsize(fn)>1000: break
def use():
    n=p.get_editor_property('Near'); log.append(('E',n.get_editor_property('Hint') if n else 'nothing near')); n and n.call_method('Use')
p.set_actor_location(W(-1.4,-1.2,1.0),False,True); look(W(-1.4,-1.2),W(2.4,2.4)); await asyncio.sleep(1.2); await shot('l1'); await go(1.35,1.35); await go(2.45,2.45); await asyncio.sleep(.4); look(W(3,3),W(1,1)); await asyncio.sleep(.5); use(); await asyncio.sleep(3.2); await shot('l2'); t0=now()
while now()-t0<17:
    await asyncio.sleep(.25)
    if p.get_actor_location().z/100>43.4: break
log.append(('ride seconds',round(now()-t0+3.2,1),'height',PL(p.get_actor_location()))); await asyncio.sleep(1.8); await go(1.2,1.2); await go(1.,0.1); await go(6.,0.); await go(10.3,.62); look(W(10,.62),W(12,.62)); await asyncio.sleep(.5); await shot('l3'); use(); await asyncio.sleep(1.6); await go(12.9,.72); await go(14.6,1.6); await asyncio.sleep(.6); look(W(14.,1.2),W(20,2.4)); await asyncio.sleep(.8); await shot('l4')
if 'keep' not in ARGS: await call_tool('EditorToolset.EditorAppToolset.StopPIE')
json.dumps(log)
