# Unreal without a window (commandlet): reads what really stands in the city level, without starting the world (little memory). -> SourceFiles/Mangalore/city_now.json
import unreal,json,time,sys,os
t0=time.time(); R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); MAP='/Game/'+os.environ.get('MG_MAP','Mangalore/Maps/Mangalore'); OUT=R+'SourceFiles/Mangalore/'+os.environ.get('MG_OUT','city_now.json')
w=unreal.load_object(None,MAP+'.'+MAP.rsplit('/',1)[1]); print('MGX loaded',w,round(time.time()-t0)); L=w.get_path_name()+':PersistentLevel.'
PR='cast_shadow,cast_static_shadow,cast_dynamic_shadow,cast_contact_shadow,cast_far_shadow,cast_hidden_shadow,affect_distance_field_lighting,affect_dynamic_indirect_lighting,affect_indirect_lighting_while_hidden,receives_decals,visible,hidden_in_game,instance_start_cull_distance,instance_end_cull_distance,instance_min_draw_distance,num_custom_data_floats,instancing_random_seed,world_position_offset_disable_distance,evaluate_world_position_offset,world_position_offset_writes_velocity,shadow_cache_invalidation_behavior,mobility,render_custom_depth,bounds_scale,min_draw_distance,ld_max_draw_distance,visible_in_ray_tracing,disallow_nanite,force_disable_nanite,forced_lod_model,overlay_material,use_default_collision,generate_overlap_events,can_ever_affect_navigation,render_in_main_pass,render_in_depth_pass,visible_in_reflection_captures,visible_in_real_time_sky_captures,translucency_sort_priority,indirect_lighting_cache_quality,component_tags,cached_max_draw_distance,treat_as_background_for_occlusion,use_as_occluder,distance_field_self_shadow_bias,world_position_offset_disable_distance'.split(',')
def val(v):
    if v is None or isinstance(v,(bool,int,float,str)): return v
    if isinstance(v,unreal.EnumBase): return str(v).split('.')[-1].split(':')[0]
    if isinstance(v,unreal.Object): return v.get_path_name()
    if isinstance(v,(list,tuple,unreal.Array)): return [val(q) for q in v]
    return str(v)
A={}; bad={}; n=0
def row(c):
    d=dict(name=c.get_name(),cls=c.get_class().get_name())
    for p in PR:
        try: d[p]=val(c.get_editor_property(p))
        except Exception as e: bad[p]=str(e)[:90]
    m=None
    try: m=c.get_editor_property('static_mesh')
    except Exception: pass
    if m:
        d['mesh']=m.get_path_name(); d['mats']=[val(q) for q in c.get_editor_property('override_materials')]
        b=c.get_editor_property('body_instance'); d['prof']=str(c.get_collision_profile_name()); d['coll']=val(c.get_collision_enabled())
    q=c.get_editor_property('relative_location'); d['loc']=[q.x,q.y,q.z]
    if isinstance(c,unreal.InstancedStaticMeshComponent):
        k=c.get_instance_count(); d['n']=k; d['s']=[]
        for i in sorted({0,k//3,k//2,k-1}) if k else []:
            t=c.get_instance_transform(i,False); d['s'].append([i,round(t.translation.x,2),round(t.translation.y,2),round(t.translation.z,2),round(t.scale3d.x,4)])
        cd=c.get_editor_property('per_instance_sm_custom_data'); d['ncd']=len(cd); d['cd0']=[round(cd[i],4) for i in range(min(8,len(cd)))]; d['cd9']=[round(cd[len(cd)-1-i],4) for i in range(min(8,len(cd)))]
    return d
for a in unreal.ObjectIterator(unreal.Actor):
    if not a.get_path_name().startswith(L): continue
    r=dict(label=a.get_actor_label(),cls=a.get_class().get_name(),tags=[str(t) for t in a.get_editor_property('tags')],hidden=a.get_editor_property('hidden'),folder=str(a.get_folder_path()),comps=[])
    q=a.get_editor_property('root_component'); 
    if q: v=q.get_editor_property('relative_location'); r['loc']=[v.x,v.y,v.z]
    I=[c for c in a.get_components_by_class(unreal.PrimitiveComponent)]
    r['comps']=[row(c) for c in I] if r['label'].startswith(('MG_I_','SQ_')) else [dict(name=c.get_name(),cls=c.get_class().get_name(),mesh=val(c.get_editor_property('static_mesh')) if isinstance(c,unreal.StaticMeshComponent) else None,n=c.get_instance_count() if isinstance(c,unreal.InstancedStaticMeshComponent) else None,coll=val(c.get_collision_enabled())) for c in I]; A[a.get_name()]=r; n+=1
json.dump(dict(actors=A,bad=bad),open(OUT,'w',encoding='utf-8')); print('MGX actors',n,'bad',bad,'secs',round(time.time()-t0)); print('MGX DONE')
