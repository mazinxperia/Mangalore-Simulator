# Unreal: crows, kites, pigeons and egrets (SourceFiles/Mangalore/birds.json). They fly in circles by their surface (u39_helper_mats.py), at night they are gone.
import unreal,json,random
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary; J=json.load(open(R+'SourceFiles/Mangalore/birds.json')); V=unreal.Vector; rg=random.Random(5); n={}
def add(a,cls): h=sds.k2_gather_subobject_data_for_instance(a)[0]; p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',h); p.set_editor_property('new_class',cls); nh,_=sds.add_new_subobject(p); return SF.get_object(SF.get_data(nh))
[eas.destroy_actor(a) for a in list(eas.get_all_level_actors()) if a.get_actor_label()=='MG_Birds']; A=eas.spawn_actor_from_class(unreal.Actor,V(0,0,0)); A.set_actor_label('MG_Birds'); A.set_folder_path('Mangalore/Life'); L={}
for q in J['loops']:
    for i in range(q['count']): r=q['radius']*rg.uniform(.75,1.25); L.setdefault(q['mesh'],[]).append((unreal.Transform(V(q['x']*100,-q['y']*100,(q['z']+rg.uniform(-4,5))*100),unreal.Rotator(0,0,0),V(1,1,1)),(q['x']*100,-q['y']*100,None,r*100,q['speed']*q['dir']*-100*rg.uniform(.85,1.15),(q['phase']+i/q['count']+rg.uniform(-.04,.04))%1)))
for q in J['standing']: L.setdefault(q['mesh'],[]).append((unreal.Transform(V(q['x']*100,-q['y']*100,q['z']*100),unreal.Rotator(0,0,-q['yaw']),V(q['scale'],q['scale'],q['scale'])),(0,0,0,0,0,0)))
for k,T in L.items():
    m=eal.load_asset('/Game/Mangalore/Meshes/Birds/'+k); fly=T[0][1][3]>0
    if fly: m.set_editor_property('positive_bounds_extension',V(9000,9000,3000)); m.set_editor_property('negative_bounds_extension',V(9000,9000,62000)); eal.save_loaded_asset(m,False)
    c=add(A,unreal.InstancedStaticMeshComponent); c.set_static_mesh(m); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_cast_shadow(not fly); c.set_editor_property('num_custom_data_floats',6); c.set_cull_distances(40000 if fly else 16000,55000 if fly else 20000); c.set_editor_property('affect_distance_field_lighting',False); c.add_instances([t for t,_ in T],False,True)
    for i,(t,d) in enumerate(T):
        for e,v in enumerate(d): c.set_custom_data_value(i,e,float(t.translation.z if v is None else v),i==len(T)-1 and e==5)
    n[k]=len(T)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(n)
