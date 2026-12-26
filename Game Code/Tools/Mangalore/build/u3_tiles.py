# Unreal: put ready-made tile meshes (made at their real place) in the level. ARGS: folder=Roads label=MG_Road [shadow=0] [coll=1] [df=0] [far=metres]
import unreal,json,asyncio
O=dict(a.split('=',1) for a in ARGS if '=' in a); eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); F='/Game/Mangalore/Meshes/'+O['folder']; lab=O['label']; pre=O.get('pre','')
[eas.destroy_actor(a) for a in list(eas.get_all_level_actors()) if a.get_actor_label().startswith(lab+'_')]; n=0; TJ=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'SourceFiles/Mangalore/tiles.json'; ok=set(json.load(open(TJ)).get(O['folder'],[])); old=0
for p in eal.list_assets(F,recursive=False):
    nm=p.split('.')[-1]
    if ok and nm not in ok: eal.delete_asset(p.split('.')[0]); old+=1; continue
    if pre and not nm.startswith(pre): continue
    m=eal.load_asset(p)
    if not isinstance(m,unreal.StaticMesh): continue
    a=eas.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,0,0)); a.set_actor_label(lab+'_'+nm.replace('SM_','')); a.set_folder_path('Mangalore/'+O['folder']); c=a.static_mesh_component; c.set_static_mesh(m); c.set_cast_shadow(O.get('shadow','1')=='1'); c.set_editor_property('affect_distance_field_lighting',O.get('df','0')=='1')
    if O.get('coll','1')!='1': c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    if O.get('hide')=='1': c.set_editor_property('visible',False); a.set_actor_hidden_in_game(True); c.set_collision_profile_name('BlockAll'); c.set_editor_property('can_ever_affect_navigation',False)
    if 'far' in O: c.set_editor_property('ld_max_draw_distance',float(O['far'])*100)
    n+=1
    if n%25==0: await asyncio.sleep(0)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(placed=n,old_removed=old))
