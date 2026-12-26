# Unreal: things that never move keep their shadows (they are drawn once and stay). The cables had a surface that depends on the camera distance, so every shadow of the city was drawn again in every frame: 5 ms. Safe to run again.
import unreal,json,collections
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); S=unreal.ShadowCacheInvalidationBehavior.STATIC; n=collections.Counter()
ST=('MG_Wire','MG_Fly','MG_Road','MG_OldHW','MG_Sign','MG_HW','MG_Bridge','MG_I_Vehicles','MG_I_Poles','MG_I_Stations','MG_I_Life','MG_I_Houses','MG_I_Gates','MG_I_Rails','MG_I_Piers','MG_I_Pumps','MG_I_Litter','MG_I_Details','MG_I_Far','MG_I_Potholes','MG_I_Green')
for a in eas.get_all_level_actors():
    l=a.get_actor_label()
    if not l.startswith(ST): continue
    for c in a.get_components_by_class(unreal.PrimitiveComponent):
        if c.get_editor_property('cast_shadow') and c.get_editor_property('shadow_cache_invalidation_behavior')!=S: c.set_editor_property('shadow_cache_invalidation_behavior',S); n[l[:12]]+=1
for a in eas.get_all_level_actors():     # plants without a limit sway only near you
    if a.get_actor_label().startswith(('NSC_Plants','MG_I_Median','MG_I_Extras')):
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            if c.get_editor_property('world_position_offset_disable_distance')==0: c.set_editor_property('world_position_offset_disable_distance',2500); n['wind limit']+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(n)
