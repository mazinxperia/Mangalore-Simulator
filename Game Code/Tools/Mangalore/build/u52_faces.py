# Unreal: lines up MetaHuman base people (front view, in the Empty level) to choose faces for the people of the town. ARGS: names. Camera: name|x,-2.2,1.62 ...
import unreal,json,asyncio
LS=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); LS.load_level('/Game/Mangalore/Maps/Empty'); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); eal=unreal.EditorAssetLibrary; sub=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); V=unreal.Vector; o={}
s=eas.spawn_actor_from_class(unreal.DirectionalLight,V(0,0,300),unreal.Rotator(0,-30,-125)); s.light_component.set_mobility(unreal.ComponentMobility.MOVABLE); s.light_component.set_editor_property('intensity',5.); k=eas.spawn_actor_from_class(unreal.SkyLight,V(0,0,300)); k.light_component.set_mobility(unreal.ComponentMobility.MOVABLE); k.light_component.set_editor_property('source_type',unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP); k.light_component.set_editor_property('cubemap',eal.load_asset('/Game/Mangalore/Textures/T_MG_Sky_Clouds')); k.light_component.set_editor_property('intensity',1.4)
N=[a for a in ARGS if a!='anylevel']
for i,n in enumerate(N):
    d='/Game/Mangalore/People/MHC_'+n
    if not eal.does_asset_exist(d): eal.duplicate_asset('/MetaHumanCharacter/Optional/Presets/'+n,d)
    c=eal.load_asset(d)
    try:
        if not sub.is_object_added_for_editing(c): sub.try_add_object_to_edit(c)
        a=sub.spawn_meta_human_actor(c); a.set_actor_location(V((i-(len(N)-1)/2)*34,0,0),False,True); b=a.get_actor_bounds(False)[1]; k=c.skin_settings.skin; o[n]=[round(b.z*2),round(k.u,2),round(k.v,2)]
    except Exception as e: o[n]=str(e)[:150]
    await asyncio.sleep(.1)
json.dumps(o)
