# Unreal: lets the man fall on a plain floor for some seconds (Play inside the Empty level) and reads which state his animation is in, where his hands are and how he moves. ARGS: [class path of another animation program]
import unreal,json,asyncio,math
eal=unreal.EditorAssetLibrary; V=unreal.Vector; les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); G=unreal.GameplayStatics; EM='/Game/Mangalore/Maps/Empty'; o={}
if ues.get_editor_world().get_path_name().split('.')[0]!=EM: les.load_level(EM)
f=eas.spawn_actor_from_class(unreal.StaticMeshActor,V(0,0,-50)); f.static_mesh_component.set_static_mesh(eal.load_asset('/Engine/BasicShapes/Cube')); f.set_actor_scale3d(V(200,200,1)); s=eas.spawn_actor_from_class(unreal.PlayerStart,V(0,0,260)); ws=ues.get_editor_world().get_world_settings(); old=ws.get_editor_property('default_game_mode'); ws.set_editor_property('default_game_mode',eal.load_asset('/Game/NorthernSky/Player/BP_Game').generated_class()); L=[]
try:
    les.editor_request_begin_play(); P=None
    for _ in range(60):
        await asyncio.sleep(.25); w=ues.get_game_world(); P=G.get_player_pawn(w,0) if w else None
        if P: break
    if not P: o['play']='did not start'
    else:
        m=P.get_editor_property('mesh'); A=[a for a in ARGS if a.startswith('/')]
        if A: m.set_anim_instance_class(eal.load_asset(A[0]).generated_class())
        mv=P.get_component_by_class(unreal.CharacterMovementComponent)
        def look(t):
            a=m.get_anim_instance(); st=[]
            for i in range(3):
                try: st.append(str(a.get_current_state_name(i)))
                except Exception as e: st.append('?')
            z=P.get_actor_location().z; h=lambda b:round(m.get_socket_location(b).z-z+91); vv=P.get_velocity(); fw=P.get_actor_forward_vector(); L.append([t,'t %.1f'%G.get_time_seconds(w),str(mv.get_editor_property('movement_mode')).split('.')[-1][:12],'speed %d'%math.hypot(vv.x,vv.y),st,'falling '+str(a.get_editor_property('IsFalling')),'head %d hands %d %d feet %d %d'%tuple(h(b) for b in('head','hand_l','hand_r','foot_l','foot_r'))])
        o['anim']=m.get_anim_instance().get_class().get_name()
        for t in('start','','landed',''): look(t); await asyncio.sleep(.8)
        for k in range(26): P.add_movement_input(P.get_actor_forward_vector(),1.,False); await asyncio.sleep(.05)
        look('walking'); [None for _ in ()]
        for k in range(10): P.add_movement_input(P.get_actor_forward_vector(),1.,False); await asyncio.sleep(.05)
        look('walking'); await asyncio.sleep(1.2); look('stopped'); P.jump(); await asyncio.sleep(.35); look('jump'); await asyncio.sleep(1.6); look('after jump')
finally:
    les.editor_request_end_play(); await asyncio.sleep(1.); eas.destroy_actor(f); eas.destroy_actor(s); ws.set_editor_property('default_game_mode',old)
o['log']=L; json.dumps(o)
