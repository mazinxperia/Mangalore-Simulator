# Unreal: a few people. Security guards, people walking round the podium, people standing. All use our own man (not a real person) with other clothes, hair and size.
import unreal,json,math,asyncio,sys,importlib,os
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Build')
import nsc_lib
importlib.reload(nsc_lib)
from nsc_lib import R,B,MM,mel,eal,at,V_,S_,LC,inst
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary; BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]; C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40)); V=unreal.Vector; W=lambda x,y,z=0.: V((x*C-y*S)*100,-(x*S+y*C)*100,z*100); w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
lin=lambda c:[(v/255/12.92 if v<=10 else ((v/255+.055)/1.055)**2.4) for v in c]; man=eal.load_asset(B+'/Player/SK_Man')
# cheaper copies of him for far away
SE=unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
if SE.get_lod_count(man)<4: log.append('lods '+str(SE.regenerate_lod(man,4,False,False))); eal.save_loaded_asset(man,False)
# cap
CAP=B+'/People/SM_Guard_Cap'
if not eal.does_asset_exist(CAP) or 'cap' in ARGS:
    pipe=unreal.InterchangeGenericAssetsPipeline(); mp=pipe.get_editor_property('mesh_pipeline'); pipe.get_editor_property('material_pipeline').set_editor_property('import_materials',False)
    for a,b in(('combine_static_meshes',False),('build_nanite',False),('collision',False),('generate_lightmap_u_vs',False)):
        try: mp.set_editor_property(a,b)
        except Exception: pass
    mgr=unreal.InterchangeManager.get_interchange_manager_scripted(); p=unreal.ImportAssetParameters(); p.set_editor_property('is_automated',True); p.set_editor_property('replace_existing',True); p.set_editor_property('override_pipelines',[unreal.SoftObjectPath(pipe.get_path_name())]); mgr.import_asset(B+'/People',mgr.create_source_data(R+'SourceFiles/Models/PeopleParts.glb'),p)
    for a in eal.list_assets(B+'/People',recursive=True):
        if isinstance(eal.load_asset(a),unreal.StaticMesh) and a.split('.')[0]!=CAP: eal.does_asset_exist(CAP) and eal.delete_asset(CAP); eal.rename_asset(a.split('.')[0],CAP)          # a file with one shape is named after the file
cap=eal.load_asset(CAP); CL,PL,SK,HA=[eal.load_asset(f'{MM}/{n}') for n in('M_NSC_Clothes','M_NSC_PersonPlain','M_NSC_Skin','M_NSC_Hair')]; ASM=eal.load_asset(MM+'/M_NSC_Asset')
def mat(n,p,c,**s): i=inst(n,p,'Assets'); V_(i,'Tint',LC(lin(c))); [S_(i,a,float(b)) for a,b in s.items()]; mel.update_material_instance(i); eal.save_loaded_asset(i,False); return i
CM={'MP_Cap':mat('MP_Guard_Cap',ASM,(20,27,50),Roughness=.85),'MP_CapPeak':mat('MP_Guard_CapPeak',ASM,(12,13,18),Roughness=.35),'MP_Badge':mat('MP_Guard_Badge',ASM,(206,170,84),Roughness=.3,Metal=1)}
for i,s in enumerate(cap.get_editor_property('static_materials')): str(s.material_slot_name) in CM and cap.set_material(i,CM[str(s.material_slot_name)])
eal.save_loaded_asset(cap,False)
# the walking person
P=B+'/Blueprints/BP_Person'
if not eal.does_asset_exist(P): f=unreal.BlueprintFactory(); f.set_editor_property('parent_class',unreal.Character); at.create_asset('BP_Person',B+'/Blueprints',unreal.Blueprint,f)
X=eal.load_asset(P)
for n,t in dict(Route='Array of Vector Structure',Idx='Integer',Wait='Float',Pause='Float',StepDist='Float',HasCap='Boolean',Steps='Array of SoundBase Object Reference').items():
    try: await call_tool(BT+'AddVariable',blueprint=X,variableName=n,typeName=t)
    except Exception as e: 'already' in str(e) or 'exist' in str(e) or log.append(str(e)[:150])
    try: await call_tool(BT+'SetVariableInstanceEditable',blueprint=X,variableName=n,bInstanceEditable=True)
    except Exception: pass
def comps(bp): return {str(SF.get_variable_name(SF.get_data(h))):h for h in sds.k2_gather_subobject_data_for_blueprint(bp)}
H=comps(X); mh=next(h for h in H.values() if isinstance(SF.get_object(SF.get_data(h)),unreal.SkeletalMeshComponent))
if 'Cap' not in H: p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',mh); p.set_editor_property('new_class',unreal.StaticMeshComponent); p.set_editor_property('blueprint_context',X); h,_=sds.add_new_subobject(p); sds.rename_subobject(h,unreal.Text('Cap')); H=comps(X)
c=SF.get_object(SF.get_data(H['Cap'])); c.set_static_mesh(cap); c.set_collision_profile_name('NoCollision'); c.set_editor_property('visible',False)
t=eas.spawn_actor_from_class(unreal.SkeletalMeshActor,V(0,0,60000)); t.skeletal_mesh_component.set_skeletal_mesh_asset(man); hd=t.skeletal_mesh_component.get_socket_transform('head',unreal.RelativeTransformSpace.RTS_COMPONENT); eas.destroy_actor(t); inv=hd.inverse(); c.set_editor_property('relative_location',inv.translation); c.set_editor_property('relative_rotation',inv.rotation.rotator())
await call_tool(BT+'CompileBlueprint',blueprint=X); gc=X.generated_class(); d=unreal.get_default_object(gc); me=d.get_editor_property('mesh'); me.set_editor_property('skeletal_mesh_asset',man); me.set_editor_property('relative_location',V(0,0,-91)); me.set_editor_property('relative_rotation',unreal.Rotator(0,0,-90)); me.set_editor_property('anim_class',eal.load_asset('/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed').generated_class()); me.set_editor_property('visibility_based_anim_tick_option',unreal.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED); me.set_editor_property('enable_update_rate_optimizations',True)
q=d.get_editor_property('capsule_component'); q.set_editor_property('capsule_half_height',91.); q.set_editor_property('capsule_radius',28.); d.set_editor_property('use_controller_rotation_yaw',False); d.set_editor_property('auto_possess_ai',unreal.AutoPossessAI.DISABLED); mv=d.get_editor_property('character_movement')
for k,v in dict(run_physics_with_no_controller=True,orient_rotation_to_movement=True,rotation_rate=unreal.Rotator(0,0,200.),max_walk_speed=128.,max_acceleration=500.,braking_deceleration_walking=600.,max_step_height=42.).items(): mv.set_editor_property(k,v)
SN=[eal.load_asset(f'{B}/Sounds/Step_Stone_{i}') for i in range(1,7) if eal.does_asset_exist(f'{B}/Sounds/Step_Stone_{i}')]; d.set_editor_property('Steps',SN)
try: await call_tool(DS+'Write',assetPath=X.get_path_name(),dsl='''
(event `self.ReceiveBeginPlay`
  (`SceneComponent.K2_AttachToComponent` :`self` (`self.Cap`) :`Parent` (`self.Mesh`) :`SocketName` "head" :`LocationRule` "KeepRelative" :`RotationRule` "KeepRelative" :`ScaleRule` "KeepRelative")
  (`SceneComponent.SetVisibility` :`self` (`self.Cap`) :`bNewVisibility` (`self.HasCap`)))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (if (> (`KismetArrayLibrary.Array_Length` (`self.Route`)) 1)
    (if (> (`self.Wait`) 0.0)
      (set `self.Wait` (- (`self.Wait`) DeltaSeconds))
      (else
        (bind Way (- (`KismetArrayLibrary.Array_Get` (`self.Route`) (`self.Idx`)) (`self.K2_GetActorLocation`)))
        (bind You (- (`Actor.K2_GetActorLocation` (`GameplayStatics.GetPlayerPawn` 0)) (`self.K2_GetActorLocation`)))
        (if (< (`KismetMathLibrary.VSizeXY` Way) 45.0)
          (set `self.Idx` (mod (+ (`self.Idx`) 1) (`KismetArrayLibrary.Array_Length` (`self.Route`))))
          (set `self.Wait` (`KismetMathLibrary.RandomFloatInRange` 0.0 (`self.Pause`)))
          (else
            (if (or (> (`KismetMathLibrary.VSize` You) 125.0) (< (`KismetMathLibrary.Dot_VectorVector` You Way) 0.0))
              (`self.AddMovementInput` (`KismetMathLibrary.Normal` (`KismetMathLibrary.Multiply_VectorVector` Way (1 1 0))) 1.0 true)))))))
  (set `self.StepDist` (+ (`self.StepDist`) (* (`KismetMathLibrary.VSizeXY` (`self.GetVelocity`)) DeltaSeconds)))
  (if (and (> (`self.StepDist`) 70.0) (> (`KismetArrayLibrary.Array_Length` (`self.Steps`)) 0))
    (set `self.StepDist` 0.0)
    (`GameplayStatics.PlaySoundAtLocation` :`Sound` (`KismetArrayLibrary.Array_Get` (`self.Steps`) (`KismetMathLibrary.RandomIntegerInRange` 0 (- (`KismetArrayLibrary.Array_Length` (`self.Steps`)) 1))) :`Location` (- (`self.K2_GetActorLocation`) (0 0 88)) :`VolumeMultiplier` 0.22 :`PitchMultiplier` (`KismetMathLibrary.RandomFloatInRange` 0.86 1.02))))
''')
except Exception as e: log.append('write '+str(e)[:900])
try: await call_tool(BT+'CompileBlueprint',blueprint=X)
except Exception as e: log.append('compile '+str(e)[:600])
eal.save_loaded_asset(X,False)
# who is where (plan metres). route = he walks it round and round; one point = he stands, looking at yaw
NAVY=dict(Shirt=(28,38,70),Jeans=(24,30,50),Shoe=(16,16,18),Sole=(20,20,22),Lace=(16,16,18)); J=json.load(open(R+'SourceFiles/Layout/people_ready.json')); SL=['Skin','Eye','Shirt','Jeans','Shoe','Sole','Lace','Hair']
[eas.destroy_actor(a) for a in eas.get_all_level_actors() if a.get_actor_label().startswith('PEOPLE_')]; rep={}
def ground(x,y,z):
    h=unreal.SystemLibrary.line_trace_single(w,W(x,y,z+1.2),W(x,y,z-4),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],unreal.DrawDebugTrace.NONE,True); return h.to_tuple()[4].z/100 if h else None
for e in J:
    rt=e['route']; g=ground(*rt[0])
    if g is None: log.append('no ground '+e['name']); continue
    a=eas.spawn_actor_from_class(gc,W(rt[0][0],rt[0][1],g+.95),unreal.Rotator(0,0,-(e.get('look',0)-40.))); a.set_actor_label('PEOPLE_'+e['name']); a.set_folder_path('Game/People'); s=e.get('size',[1,1,1]); m=a.get_editor_property('mesh'); m.set_editor_property('relative_scale3d',V(*s)); m.set_editor_property('relative_location',V(0,0,-91))
    if len(rt)>1: a.set_editor_property('Route',[W(q[0],q[1],q[2]) for q in rt]); a.set_editor_property('Idx',1); a.set_editor_property('Pause',float(e.get('pause',3)))
    col=dict(NAVY if e.get('guard') else {}); col.update({k:tuple(v) for k,v in e.get('colours',{}).items()}); a.set_editor_property('HasCap',bool(e.get('guard')))
    for k,v in col.items(): par={'Skin':SK,'Hair':HA,'Shirt':CL,'Jeans':CL}.get(k,PL); i=mat(f"MP_{e['name'].replace(' ','_')}_{k}",par,v); m.set_material(SL.index(k),i)
    if 'speed' in e: a.get_editor_property('character_movement').set_editor_property('max_walk_speed',float(e['speed']))
    rep[e['name']]=round(g,2)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(people=rep,lods=SE.get_lod_count(man),tri=[SE.get_num_verts(man,i) for i in range(SE.get_lod_count(man))],problems=log))
