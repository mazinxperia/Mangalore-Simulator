# Unreal: the real man runs the whole tour (Saved/Shots/tour.json) by himself. ARGS: first leg, last leg, time speed. Reports every place where he gets stuck.
import unreal,asyncio,json,math
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); T=json.load(open(R+'Saved/Shots/tour.json')); A,B,SP=int(ARGS[0]),int(ARGS[1]),float(ARGS[2]) if len(ARGS)>2 else 3.; ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40)); ps=unreal.get_default_object(unreal.LevelEditorPlaySettings); ps.set_editor_property('new_window_width',640); ps.set_editor_property('new_window_height',360)
W=lambda x,y,z=0.: unreal.Vector((x*C-y*S)*100,-(x*S+y*C)*100,z*100); PL=lambda v:(round((v.x*C-v.y*S)/100,1),round((-v.x*S-v.y*C)/100,1),round(v.z/100-.91,2))
if not ues.get_game_world(): await call_tool('EditorToolset.EditorAppToolset.StartPIE',options={'playMode':'PlayMode_InEditorFloating','warmupSeconds':2})
w=ues.get_game_world(); p=unreal.GameplayStatics.get_player_pawn(w,0); pc=unreal.GameplayStatics.get_player_controller(w,0); now=lambda:unreal.GameplayStatics.get_real_time_seconds(w); p.set_editor_property('Running',True); stuck=[]; done=[]; t00=now(); unreal.SystemLibrary.execute_console_command(w,'t.MaxFPS 120')
first=next(t for t in T[A:] if t['pts'])['pts'][0]; p.set_actor_location(W(*first[:2],first[2]+.95),False,True); await asyncio.sleep(.6); unreal.GameplayStatics.set_global_time_dilation(w,SP)
try:
    for k in range(A,min(B,len(T))):
        t=T[k]
        if not t['pts']: done.append((t['name'],'no way')); p.set_actor_location(W(*t['to'][:2],t['to'][2]+.95),False,True); continue
        ns=len(stuck); i=0; Q=t['pts']; best=1e9; tb=now()
        while i<len(Q):
            a=p.get_actor_location(); b=W(*Q[i]); dx,dy=b.x-a.x,b.y-a.y; L=math.hypot(dx,dy); dz=abs(a.z-91-b.z)
            if L<(34 if i<len(Q)-1 else 40) and dz<120: i+=1; best=1e9; tb=now(); continue
            if L<best-6: best=L; tb=now()
            if now()-tb>1.1:
                stuck.append((t['name'],'at',PL(a),'wanted',Q[i])); i=min(i+2,len(Q)); best=1e9; tb=now()
                if i<len(Q): p.set_actor_location(W(*Q[i][:2],Q[i][2]+.95),False,True)
                continue
            pc.set_control_rotation(unreal.Rotator(0,-8,math.degrees(math.atan2(dy,dx)))); p.add_movement_input(unreal.Vector(dx/L,dy/L,0),1.); await asyncio.sleep(0)
        done.append((t['name'],'ok' if len(stuck)==ns else f'{len(stuck)-ns} stuck',PL(p.get_actor_location())[2]))
finally:
    unreal.GameplayStatics.set_global_time_dilation(w,1.); await call_tool('EditorToolset.EditorAppToolset.StopPIE')
json.dumps(dict(seconds=round(now()-t00) if ues.get_game_world() else None,legs=done,stuck=stuck))
