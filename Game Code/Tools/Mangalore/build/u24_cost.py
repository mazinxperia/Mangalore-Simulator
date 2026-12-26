# Unreal: what costs how much? Play, stand at a place, hide one group after the other, read frames per second and the times of the graphics card
import unreal,asyncio,json
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); SP={s['name']:s for s in json.load(open(R+'SourceFiles/Mangalore/spots.json'))}; ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); ps=unreal.get_default_object(unreal.LevelEditorPlaySettings); [ps.set_editor_property(k,v) for k,v in(('new_window_width',1280),('new_window_height',720))]
if not ues.get_game_world(): await call_tool('EditorToolset.EditorAppToolset.StartPIE',options={'playMode':'PlayMode_InEditorFloating','warmupSeconds':4})
w=ues.get_game_world(); pw=unreal.GameplayStatics.get_player_pawn(w,0); pc=unreal.GameplayStatics.get_player_controller(w,0); X=lambda c:unreal.SystemLibrary.execute_console_command(w,c); X('t.MaxFPS 400'); X('r.VSync 0'); fc=lambda:unreal.SystemLibrary.get_frame_count(); rt=lambda:unreal.GameplayStatics.get_real_time_seconds(w); out={}
A=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Actor); G={}
for a in A:
    n=a.get_actor_label(); k=next((q for q in('MG_Wire','MG_I_Extras','MG_I_Green','MG_I_Trees','MG_I_Far','MG_I_Houses','MG_Wall','MG_I_Vehicles','MG_I_Life','MG_I_Potholes','MG_Poster','MG_I_Gates','MG_I_Poles','PEOPLE_MG','MG_Water') if n.startswith(q)),None)
    if k: G.setdefault(k,[]).append(a)
async def fps(t=1.6): await asyncio.sleep(1.2); f0,t0=fc(),rt(); await asyncio.sleep(t); return round((fc()-f0)/max(rt()-t0,.01),1)
for nm in ARGS or ['bunder','kank']:
    s=SP[nm]; pw.set_actor_location(unreal.Vector(s['x']*100,-s['y']*100,s['z']*100+110),False,True); pc.set_control_rotation(unreal.Rotator(0,-4,-s['yaw'])); await asyncio.sleep(5); o=dict(all=await fps())
    for k,L in G.items():
        for a in L: a.set_actor_hidden_in_game(True); k=='PEOPLE_MG' and a.set_actor_tick_enabled(False)
        if k=='PEOPLE_MG': [a.get_component_by_class(unreal.CharacterMovementComponent).set_component_tick_enabled(False) for a in L]
        o['no '+k.replace('MG_','').replace('I_','')]=await fps()
        for a in L: a.set_actor_hidden_in_game(False); k=='PEOPLE_MG' and a.set_actor_tick_enabled(True)
        if k=='PEOPLE_MG': [a.get_component_by_class(unreal.CharacterMovementComponent).set_component_tick_enabled(True) for a in L]
    o['again']=await fps(); out[nm]=o
await call_tool('EditorToolset.EditorAppToolset.StopPIE'); json.dumps(out)
