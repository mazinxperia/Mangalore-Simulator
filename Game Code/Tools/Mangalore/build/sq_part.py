# shared by u132_squares.py and c2_city_squares.py (read with exec): one kind of thing as one static part with many copies
import unreal,array
eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary
V,Q,T=unreal.Vector,unreal.Quat,unreal.Transform; CE=unreal.CollisionEnabled; ST=unreal.ComponentMobility.STATIC; INV=unreal.ShadowCacheInvalidationBehavior; ISM=unreal.InstancedStaticMeshComponent; cache={}; err=[]
def say(*a): print('MGX',*a,flush=True)
def mesh(p):
    if p not in cache: cache[p]=unreal.load_asset(p)
    return cache[p]
def group(label,folder=None):
    """empty static actor; its parent object must be static first, else Unreal makes every part movable"""
    a=eas.spawn_actor_from_class(unreal.Actor,V(0,0,0)); a.set_actor_label(label); folder and a.set_folder_path(folder); a.root_component.set_mobility(ST); return a,sds.k2_gather_subobject_data_for_instance(a)[0]
def kind(k):
    """P = plant, R = vehicle (their drawing distance follows the settings of the player), X = the rest. The name lists are the ones of u86c_apply.py"""
    global TREES,CARS,NOT
    if 'TREES' not in globals():
        import re,ast; q=open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build/u86c_apply.py',encoding='utf-8').read(); g={}; exec(q[q.index('TREES=('):q.index('MOUSE=')],g); TREES,CARS,NOT=g['TREES'],g['CARS'],g['NOT']
    if k.get('hide'): return 'H'      # solid but not drawn (houses)
    n=k['mesh'].split('.')[-1]
    if n.endswith('_Glass'): return 'X'      # clear panes always end at 62 m, where the far ones begin
    return 'X' if n.startswith(NOT) else 'P' if n.startswith(TREES) else 'R' if k['g'] in('Vehicles','HomeCars') and n.startswith(CARS) else 'X'
def part(h,k,a,seed):
    """k = row of kinds.json / stay.json, a = floats of its copies"""
    M=mesh(k['mesh'])
    if not M: err.append(k['mesh']); return None
    p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',h); p.set_editor_property('new_class',ISM); nh,_=sds.add_new_subobject(p); c=SF.get_object(SF.get_data(nh)); w=10+k['cd']
    c.set_mobility(ST); c.set_static_mesh(M); c.set_collision_enabled(CE.QUERY_AND_PHYSICS if k['coll'] else CE.NO_COLLISION); c.set_editor_property('generate_overlap_events',False); c.set_editor_property('can_ever_affect_navigation',False)
    c.set_cast_shadow(bool(k['shadow'])); c.set_editor_property('affect_distance_field_lighting',bool(k['df'])); c.set_cull_distances(k['a'],k['b']); c.set_editor_property('instancing_random_seed',seed%2147483647)
    if k['mind']: c.set_editor_property('instance_min_draw_distance',k['mind'])
    if k['wind']: c.set_editor_property('world_position_offset_disable_distance',k['wind'])
    c.set_editor_property('shadow_cache_invalidation_behavior',getattr(INV,k['inv']))
    for e,mm in enumerate(k['mats']): mm and c.set_material(e,mesh(mm))
    if k['cd']: c.set_editor_property('num_custom_data_floats',k['cd'])
    c.add_instances([T(V(a[o],a[o+1],a[o+2]),Q(a[o+3],a[o+4],a[o+5],a[o+6]).rotator(),V(a[o+7],a[o+8],a[o+9])) for o in range(0,len(a),w)],False,True)
    if k['cd']: c.set_editor_property('per_instance_sm_custom_data',[x for o in range(0,len(a),w) for x in a[o+10:o+w]])
    if k.get('hide'): c.set_editor_property('visible',False); c.set_editor_property('hidden_in_game',True)
    if kind(k) in 'PR': c.set_editor_property('component_tags',[str(int(k['a'])),str(int(k['b']))])
    return c
