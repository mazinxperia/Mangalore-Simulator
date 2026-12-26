# Unreal: puts meshes side by side in the open level for a picture (nothing is saved). ARGS: mesh paths; off = take them away
import unreal,json
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); eal=unreal.EditorAssetLibrary; [eas.destroy_actor(a) for a in list(eas.get_all_level_actors()) if a.get_actor_label().startswith('SHOW_')]; o=[]
L=[a for a in ARGS if a.startswith('/')]; OO=dict(a.split('=') for a in ARGS if '=' in a and a[0]!='/'); GAP=float(OO.get('gap','110')); YAW=float(OO.get('yaw','0'))
for i,p in enumerate(L):
    m=eal.load_asset(p)
    if not m: o.append('no '+p); continue
    a=eas.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector((i-(len(L)-1)/2)*GAP,3000,0),unreal.Rotator(0,0,YAW)); a.set_actor_label(f'SHOW_{i}'); a.static_mesh_component.set_static_mesh(m); o.append(m.get_name())
if L and not any(isinstance(a,unreal.DirectionalLight) for a in eas.get_all_level_actors()):
    s=eas.spawn_actor_from_class(unreal.DirectionalLight,unreal.Vector(0,0,300),unreal.Rotator(0,-38,-125)); s.set_actor_label('SHOW_sun'); s.light_component.set_mobility(unreal.ComponentMobility.MOVABLE); s.light_component.set_editor_property('intensity',5.); k=eas.spawn_actor_from_class(unreal.SkyLight,unreal.Vector(0,0,300)); k.set_actor_label('SHOW_sky'); k.light_component.set_mobility(unreal.ComponentMobility.MOVABLE); k.light_component.set_editor_property('source_type',unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP); k.light_component.set_editor_property('cubemap',eal.load_asset('/Game/Mangalore/Textures/T_MG_Sky_Clouds')); k.light_component.set_editor_property('intensity',1.5)
    f=eas.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,3000,-1)); f.set_actor_label('SHOW_floor'); f.static_mesh_component.set_static_mesh(eal.load_asset('/Engine/BasicShapes/Plane')); f.set_actor_scale3d(unreal.Vector(30,30,1))
json.dumps(o)
