# Unreal: thin wires throw no hard shadow (a real wire 8 m up leaves only a faint soft line); trees sway only near you, the shadows of far trees are kept
import unreal,json,collections
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); n=collections.Counter()
for a in eas.get_all_level_actors():
    l=a.get_actor_label()
    if 'ire' in l and l.startswith('MG_'):
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if c.get_editor_property('cast_shadow'): c.set_editor_property('cast_shadow',False); n[l.split('_')[1]+' no shadow']+=1
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m=c.get_editor_property('static_mesh')
        if not m: continue
        k=m.get_name()
        if '/Free/' in m.get_path_name() or k.startswith(('SM_T_','SM_Tree','SM_Part_ba','SM_Vine')):
            try: c.set_editor_property('world_position_offset_disable_distance',7000); n['sway near only']+=1
            except Exception as e: n[str(e)[:60]]+=1
            try: c.set_editor_property('shadow_cache_invalidation_behavior',unreal.ShadowCacheInvalidationBehavior.STATIC if False else unreal.ShadowCacheInvalidationBehavior.AUTO)
            except Exception as e: n[str(e)[:60]]+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(n))
