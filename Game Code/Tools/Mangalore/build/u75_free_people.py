# Unreal: takes away the few vehicles in which a standing person would be stuck (SourceFiles/Mangalore/veh_drop.json)
import unreal,json,math
P=json.load(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'SourceFiles/Mangalore/veh_drop.json')); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); o=[]
for a in eas.get_all_level_actors():
    if not a.get_actor_label().startswith('MG_I_Vehicles'): continue
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        for x,y in P:
            for i in sorted(c.get_instances_overlapping_sphere(unreal.Vector(x*100,-y*100,0),30000.,True) or [],reverse=True):
                t=c.get_instance_transform(i,True); l=t.translation
                if math.hypot(l.x/100-x,-l.y/100-y)<2.7: c.remove_instance(i); o.append([c.get_editor_property('static_mesh').get_name(),x,y])
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(o)
