# Unreal: copies from SourceFiles/Mangalore/inst. ARGS: group names (index.json). One actor per group part, one instanced mesh per kind.
import unreal,json,asyncio,struct,array,time
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); D=R+'SourceFiles/Mangalore/inst/'; J=json.load(open(D+'index.json')); eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary; LOG=R+'Saved/mg_import.log'; out={}; t0=time.time(); V,Q,T=unreal.Vector,unreal.Quat,unreal.Transform; CE=unreal.CollisionEnabled
def add(a,cls):
    h=sds.k2_gather_subobject_data_for_instance(a)[0]; p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',h); p.set_editor_property('new_class',cls); nh,_=sds.add_new_subobject(p); return SF.get_object(SF.get_data(nh))
for g in [a for a in ARGS if a!='anylevel']:
    lab='MG_I_'+g; [eas.destroy_actor(a) for a in list(eas.get_all_level_actors()) if a.get_actor_label().startswith(lab+'_')]; n=0; miss=[]; act=None
    for i,q in enumerate(J.get(g,[])):
        p='/Game/Mangalore/Meshes/'+q['mesh'] if not q['mesh'].startswith('/') else q['mesh']; m=eal.load_asset(p) if eal.does_asset_exist(p) else None
        if not m: miss.append(q['mesh']); continue
        if act is None or i%20==0: act=eas.spawn_actor_from_class(unreal.Actor,V(0,0,0)); act.set_actor_label(f'{lab}_{i//20:03d}'); act.set_folder_path('Mangalore/'+g); act.set_editor_property('tags',[dict(PeopleRain='RainOnly',PeopleDry='DryOnly')[g]] if g in('PeopleRain','PeopleDry') else [])
        c=add(act,unreal.InstancedStaticMeshComponent); c.set_mobility(unreal.ComponentMobility.STATIC); c.set_static_mesh(m); g in('Vehicles','MyCars','HomeCars') and c.set_editor_property('instancing_random_seed',{'my_etios': 2, 'my_duster': 8, 'my_swift': 20}.get(q['file'].replace('_g',''),sum((i+1)*ord(ch)*131 for i,ch in enumerate(q['file'].replace('_g','')))%999983+1)); w=10+q['cd']; a=array.array('f'); a.fromfile(open(D+q['file']+'.bin','rb'),q['n']*w)
        c.set_collision_enabled(CE.QUERY_AND_PHYSICS if q.get('coll') else CE.NO_COLLISION); c.set_cast_shadow(bool(q.get('shadow',1))); c.set_editor_property('affect_distance_field_lighting',bool(q.get('df',0)))
        if q.get('far'): c.set_cull_distances(int(q['far']*80),int(q['far']*100))
        if q.get('mind'): c.set_editor_property('instance_min_draw_distance',int(q['mind']*100))
        if q.get('wind'): c.set_editor_property('world_position_offset_disable_distance',int(q['wind']*100))
        [c.set_material_by_name(k_,eal.load_asset(mm)) for k_,mm in q.get('slot',{}).items()]
        if q.get('still') or not q.get('wind'): c.set_editor_property('shadow_cache_invalidation_behavior',unreal.ShadowCacheInvalidationBehavior.STATIC)
        if q.get('mat'): [c.set_material(k_,eal.load_asset(mm)) for k_,mm in enumerate(q['mat']) if mm]
        if q['cd']: c.set_editor_property('num_custom_data_floats',q['cd'])
        tr=[T(V(a[o],a[o+1],a[o+2]),Q(a[o+3],a[o+4],a[o+5],a[o+6]).rotator(),V(a[o+7],a[o+8],a[o+9])) for o in range(0,len(a),w)]; 
        c.add_instances(tr,False,True)
        if q['cd']:
            sv=c.set_custom_data_value; cn=q['cd']; ln=q['n']*cn-1; j=0
            for k in range(q['n']):
                b=k*w+10
                for e in range(cn): sv(k,e,a[b+e],j==ln); j+=1
                if k%4000==3999: await asyncio.sleep(0)
        n+=q['n']
        if i%4==0: await asyncio.sleep(0)
    out[g]=dict(copies=n,missing=miss[:6],nmiss=len(miss)); open(LOG,'a').write(f'INST {g} {n} {time.time()-t0:.0f}s\n')
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(out=out,secs=round(time.time()-t0)))
