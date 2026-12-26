# Unreal: the open barriers go into the gate (only in the Mangalore level)
import unreal,json
eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); n=0
for a in eas.get_all_level_actors():
    if a.get_actor_label()=='NSC_Gate_Main Gate':
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m=c.static_mesh; k={'SM_Main_Gate_S3':'SM_Gate_S3_Open','SM_Main_Gate_S5':'SM_Gate_S5_Open'}.get(m.get_name() if m else '')
            if k: c.set_static_mesh(eal.load_asset('/Game/Mangalore/Meshes/Props/'+k)); n+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(changed=n))
