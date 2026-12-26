# Unreal: real grass on the lawns at home (gate lawn, roof lawns): short pieces of a67_grass_patches on every surface called Lawn, found by rays from above; nothing on paths, beds and walls. -> actor MG_HomeLawn. ARGS: look = only list the lawns
import unreal,json,math,random,asyncio
eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V=unreal.Vector; sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary; o={}; rnd=random.Random(116); L=[]
for a in eas.get_all_level_actors():
    n=a.get_actor_label()
    if not n.startswith('NSC'): continue
    M=[m.get_name() if m else '' for c in a.get_components_by_class(unreal.StaticMeshComponent) for m in c.get_materials()]
    if any('Lawn' in m for m in M): L.append((n,a,a.get_actor_bounds(False),M))
o['lawns']=[(n,[round(v/100,1) for v in b[0].to_tuple()],[round(v/100,1) for v in b[1].to_tuple()],M[:4]) for n,a,b,M in L][:40]
if 'look' not in ARGS:
    [eas.destroy_actor(a) for a in list(eas.get_all_level_actors()) if a.get_actor_label()=='MG_HomeLawn']; KM=['SM_G_Short_0','SM_G_Short_1']; P={k:[] for k in KM}; n=0; seen=set(); step=92.
    for lab,a,b,M in L:
        if not any('Lawn' in m for m in M): continue
        cx,cy,cz=b[0].to_tuple(); ex,ey,ez=b[1].to_tuple()
        if ex*ey>9e7: continue
        for i in range(int(-ex//step)-1,int(ex//step)+2):
            for j in range(int(-ey//step)-1,int(ey//step)+2):
                x,y=cx+i*step+rnd.uniform(-34,34),cy+j*step+rnd.uniform(-34,34); r=unreal.SystemLibrary.line_trace_single(W,V(x,y,cz+ez+60),V(x,y,cz-ez-30),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],unreal.DrawDebugTrace.NONE,True)
                if not r: continue
                t=r.to_tuple(); h=t[9]; k=(round(x/45),round(y/45))
                if not h or h.get_actor_label()!=lab or t[6].z<.94 or k in seen or not any('Lawn' in (m.get_name() if m else '') for m in t[10].get_materials()): continue
                seen.add(k); P[KM[rnd.random()<.5]].append(unreal.Transform(t[4],unreal.Rotator(yaw=rnd.uniform(0,360)),V(*[rnd.uniform(.72,.98)]*2,rnd.uniform(.55,.80)))); n+=1
            if i%12==0: await asyncio.sleep(0)
    act=eas.spawn_actor_from_class(unreal.Actor,V(0,0,0)); act.set_actor_label('MG_HomeLawn'); act.set_folder_path('Mangalore/Home')
    for k,T in P.items():
        h=sds.k2_gather_subobject_data_for_instance(act)[0]; p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',h); p.set_editor_property('new_class',unreal.InstancedStaticMeshComponent); nh,_=sds.add_new_subobject(p); c=SF.get_object(SF.get_data(nh)); c.set_mobility(unreal.ComponentMobility.STATIC); c.set_static_mesh(eal.load_asset('/Game/Mangalore/Meshes/Grass/'+k)); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_cast_shadow(False); c.set_editor_property('affect_distance_field_lighting',False); c.set_cull_distances(5200,6500); c.set_editor_property('world_position_offset_disable_distance',2500); c.add_instances(T,False,True)
    o['pieces']=n; unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
json.dumps(o)
