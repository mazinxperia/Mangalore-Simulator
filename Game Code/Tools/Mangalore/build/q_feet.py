# Unreal, while Play is running in the editor: moves the man straight on and notes feet, hips, head and speed in every picture. ARGS: <out.json> <seconds> [speed cm/s] [yaw]. Works for our man and for Jesse.
import unreal,json,math
W=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(); G=unreal.GameplayStatics; P=G.get_player_pawn(W,0); OUT=ARGS[0]; SEC=float(ARGS[1]); V=float(ARGS[2]) if len(ARGS)>2 else 0.; YAW=math.radians(float(ARGS[3])) if len(ARGS)>3 else None
C=[c for c in P.get_components_by_class(unreal.SkeletalMeshComponent) if c.skeletal_mesh_asset and c.does_socket_exist('foot_l') and c.does_socket_exist('head')]; C=sorted(C,key=lambda c:('body' not in c.get_name().lower() and 'body' not in c.skeletal_mesh_asset.get_name().lower())); c=C[0]; R=[]; mv=P.get_component_by_class(unreal.CharacterMovementComponent); d=unreal.Vector(math.cos(YAW),math.sin(YAW),0) if YAW is not None else P.get_actor_forward_vector(); T0=G.get_time_seconds(W); B=('foot_l','foot_r','ball_l','ball_r','pelvis','head','hand_l','hand_r')
if V: mv.set_editor_property('max_walk_speed',V)
def tick(dt):
    global H
    t=G.get_time_seconds(W)-T0
    if t<SEC*.8: P.add_movement_input(d,1.,False)
    v=P.get_velocity(); R.append([round(t,4),round(math.hypot(v.x,v.y),1)]+[round(q,2) for p in [P.get_actor_location()]+[c.get_socket_location(b) for b in B] for q in(p.x,p.y,p.z)])
    if t>SEC: unreal.unregister_slate_post_tick_callback(H); json.dump(dict(mesh=c.skeletal_mesh_asset.get_name(),comp=c.get_name(),bones=B,rows=R),open(OUT,'w'))
H=unreal.register_slate_post_tick_callback(tick); json.dumps(dict(pawn=P.get_name(),comp=c.get_name(),mesh=c.skeletal_mesh_asset.get_name(),others=[x.get_name() for x in C],acc=mv.get_editor_property('max_acceleration'),brake=mv.get_editor_property('braking_deceleration_walking'),friction=mv.get_editor_property('ground_friction'),speed=mv.get_editor_property('max_walk_speed')))
