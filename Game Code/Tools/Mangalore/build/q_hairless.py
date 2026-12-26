# Unreal (only looks): which hair every walker has
import unreal,json,collections
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); o=collections.defaultdict(list)
for a in eas.get_all_level_actors():
    if 'BP_Person' not in a.get_class().get_name(): continue
    m=next((c.get_editor_property('skeletal_mesh_asset') for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()!='Face'),None); g=[(c.get_name(),(c.get_editor_property('groom_asset').get_name() if c.get_editor_property('groom_asset') else None),(c.get_editor_property('binding_asset').get_name() if c.get_editor_property('binding_asset') else None),c.is_visible()) for c in a.get_components_by_class(unreal.GroomComponent) if c.get_name() in('Hair',)]
    o[str((m.get_name() if m else None,g))].append(a.get_actor_label())
json.dumps({k:[len(v),v[:2]] for k,v in o.items()})
