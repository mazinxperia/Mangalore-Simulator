# Unreal: the finer gate, booth, football table and gym machines take the place of the old simple ones (only in the Mangalore level). SourceFiles/Mangalore/home_objects.json. Old parts are only hidden from this level's actors, the mesh files stay.
import unreal,json,math
eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); J=json.load(open(R+'SourceFiles/Mangalore/home_objects.json')); H='/Game/Mangalore/Meshes/Home/'; log=dict(swapped=[],off=[],placed=0)
swap={o:H+k for k,v in J.items() if isinstance(v,dict) and v.get('group')=='rest' for o in v['replaces']}; gone=set(J['_remove_only'])|{'SM_Gate_S5_Open'}
for a in list(eas.get_all_level_actors()):
    l=a.get_actor_label()
    if l.startswith('MG_Home_'): eas.destroy_actor(a); continue
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        m=c.static_mesh; n=m.get_name() if m else ''
        if n in swap: c.set_static_mesh(eal.load_asset(swap[n])); log['swapped'].append(n)
        elif n in gone: c.set_static_mesh(None); log['off'].append(l+' '+n)
for k,v in J.items():
    if not isinstance(v,dict) or v.get('group')=='rest' or 'places' not in v: continue
    m=eal.load_asset(H+k)
    for i,(x,y,z,yaw) in enumerate(v['places']):
        a=eas.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(x*100,-y*100,z*100),unreal.Rotator(0,0,-yaw)); a.set_actor_label(f'MG_Home_{k[3:]}_{i}'); a.set_folder_path('Mangalore/Home'); c=a.static_mesh_component; c.set_static_mesh(m); log['placed']+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(log)
