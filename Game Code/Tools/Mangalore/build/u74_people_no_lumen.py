# Unreal: the standing town people never take part in Lumen's photo step (card capture). Their skin uses virtual textures, and in that step Unreal has no place for the feedback of such textures: the graphics card stopped ("Shader Instruction Error", twice on 23 Dec 2026). Two safeties: the meshes get no cards at all, and the copies are kept out of the Lumen scene. ARGS: meshes | level
import unreal,json,asyncio
eal=unreal.EditorAssetLibrary; o={}
if 'meshes' in ARGS:
    S=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); n=0
    for p in eal.list_assets('/Game/Mangalore/Meshes/People',recursive=True):
        m=eal.load_asset(p)
        if not isinstance(m,unreal.StaticMesh): continue
        b=S.get_lod_build_settings(m,0); o.setdefault('before',b.get_editor_property('max_lumen_mesh_cards'))
        if b.get_editor_property('max_lumen_mesh_cards')!=0: b.set_editor_property('max_lumen_mesh_cards',0); S.set_lod_build_settings(m,0,b); n+=1
        eal.save_loaded_asset(m,False); await asyncio.sleep(0)
    o['meshes']=n
if 'level' in ARGS:
    eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); c0=c1=0; df=[]
    for a in eas.get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m=c.get_editor_property('static_mesh')
            if m and '/Meshes/People/' in m.get_path_name():
                c0+=1; v=(c.get_editor_property('affect_distance_field_lighting'),c.get_editor_property('affect_dynamic_indirect_lighting')); df.append(v)
                if v!=(False,False): c.set_editor_property('affect_distance_field_lighting',False); c.set_editor_property('affect_dynamic_indirect_lighting',False); c1+=1
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); o.update(copies=c0,changed=c1,was=sorted({str(v) for v in df}))
json.dumps(o)
