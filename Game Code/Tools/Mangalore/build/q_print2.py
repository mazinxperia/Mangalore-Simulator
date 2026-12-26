# Unreal: puts the copies made by q_print.py on a Nanite model in the open level, so that their Nanite shaders are compiled too (nothing is saved)
import unreal,json,asyncio
eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); T='/Game/Mangalore/Temp_Print'; me=eal.load_asset('/Game/Mangalore/Meshes/Cars/SM_Car_duster'); o=[]; L=[eal.load_asset(a) for a in eal.list_assets(T)]; n=len(me.static_materials)
for i in range(0,len(L),n):
    a=eas.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(i*60,2500,0)); a.set_actor_label('SHOW_print%d'%i); c=a.static_mesh_component; c.set_static_mesh(me)
    for k,m in enumerate(L[i:i+n]): c.set_material(k,m); o.append(m.get_name())
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(unreal.Vector(0,1700,250),unreal.Rotator(0,-10,90)); await asyncio.sleep(40); json.dumps(o)
