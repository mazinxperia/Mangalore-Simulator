# Unreal: make cars and bikes solid, and park some above ground. Reads Layout/parked.json: [type, x, y, z guess (plan metres), direction]
import unreal,json,math,asyncio
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); B='/Game/NorthernSky'; eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary; SM=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40)); V=unreal.Vector; W=lambda x,y,z=0.: V((x*C-y*S)*100,-(x*S+y*C)*100,z*100); w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); IX={a.split('.')[-1]:a.split('.')[0] for a in eal.list_assets(B+'/Vehicles',recursive=True)}; solid=0; size={}; log=[]
for n,p in IX.items():
    if not n.startswith('SM_'): continue
    m=eal.load_asset(p); b=m.get_bounding_box(); size[n]=[round((b.max.x-b.min.x)/100,2),round((b.max.y-b.min.y)/100,2),round((b.max.z-b.min.z)/100,2),round(b.min.z/100,2)]
    if SM.get_simple_collision_count(m)==0: SM.add_simple_collisions(m,unreal.ScriptCollisionShapeType.NDOP26); eal.save_loaded_asset(m,False); solid+=1; await asyncio.sleep(0)
[eas.destroy_actor(a) for a in eas.get_all_level_actors() if a.get_actor_label().startswith('PARKED_')]
def ground(x,y,z): h=unreal.SystemLibrary.line_trace_single(w,W(x,y,z+1.6),W(x,y,z-3),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],unreal.DrawDebugTrace.NONE,True); return h.to_tuple()[4].z/100 if h else None
G={}; f=R+'SourceFiles/Layout/parked.json'; import os
for t,x,y,z,d in (json.load(open(f)) if os.path.exists(f) else []):
    n='SM_Part_'+t; g=ground(x,y,z)
    if n not in IX or g is None: log.append((t,x,y,'no '+('car' if n not in IX else 'ground'))); continue
    G.setdefault(n,[]).append(unreal.Transform(W(x,y,g-size[n][3]),unreal.Rotator(0,0,-(d-40.)),V(1,1,1)))
for n,T in G.items():
    a=eas.spawn_actor_from_class(unreal.Actor,V(0,0,0)); a.set_actor_label('PARKED_'+n[8:]); a.set_folder_path('NorthernSky/Vehicles'); h=sds.k2_gather_subobject_data_for_instance(a)[0]; p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',h); p.set_editor_property('new_class',unreal.InstancedStaticMeshComponent); nh,_=sds.add_new_subobject(p); c=SF.get_object(SF.get_data(nh)); c.set_mobility(unreal.ComponentMobility.STATIC); c.set_static_mesh(eal.load_asset(IX[n])); c.add_instances(T,False,True)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(solid=solid,parked={k:len(v) for k,v in G.items()},size=size,problems=log))
