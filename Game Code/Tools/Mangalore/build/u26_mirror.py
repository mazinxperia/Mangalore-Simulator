# Unreal: test only: a mirror ball in front of the camera, to see that the sun in the mirrors (sky light) stands where the real sun stands. ARGS: off = take it away
import unreal,json,math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); [eas.destroy_actor(a) for a in list(eas.get_all_level_actors()) if a.get_actor_label()=='TEST_Mirror']; eal=unreal.EditorAssetLibrary; out={}
if 'off' not in ARGS:
    x,y,z=[float(q) for q in ARGS[0].split(',')]; p='/Game/Mangalore/Materials/M_TestMirror'; mel=unreal.MaterialEditingLibrary
    if not eal.does_asset_exist(p):
        m=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_TestMirror','/Game/Mangalore/Materials',unreal.Material,unreal.MaterialFactoryNew()); c=mel.create_material_expression(m,unreal.MaterialExpressionConstant); c.set_editor_property('r',1.); mel.connect_material_property(c,'',unreal.MaterialProperty.MP_METALLIC); c2=mel.create_material_expression(m,unreal.MaterialExpressionConstant); c2.set_editor_property('r',.02); mel.connect_material_property(c2,'',unreal.MaterialProperty.MP_ROUGHNESS); c3=mel.create_material_expression(m,unreal.MaterialExpressionConstant3Vector); c3.set_editor_property('constant',unreal.LinearColor(.9,.9,.9,1)); mel.connect_material_property(c3,'',unreal.MaterialProperty.MP_BASE_COLOR); mel.recompile_material(m)
    a=eas.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(x*100,-y*100,z*100)); a.set_actor_label('TEST_Mirror'); a.static_mesh_component.set_static_mesh(eal.load_asset('/Engine/BasicShapes/Sphere')); a.static_mesh_component.set_material(0,eal.load_asset(p)); a.set_actor_scale3d(unreal.Vector(3,3,3)); out=dict(ball=[x,y,z])
json.dumps(out)
