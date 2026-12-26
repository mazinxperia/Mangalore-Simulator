# Unreal: BP_Town = a moving person (body with clothes, face, hair, brows, beard), BP_PeopleGroup = all copies of one person in one pose: when you come near, the nearest copies are taken away and moving people stand there with a recorded movement.
import unreal,json
B='/Game/Mangalore/Player'; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]; sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary
def bp(n):
    p=f'{B}/{n}'
    if not eal.does_asset_exist(p): f=unreal.BlueprintFactory(); f.set_editor_property('parent_class',unreal.Actor); at.create_asset(n,B,unreal.Blueprint,f)
    return eal.load_asset(p)
async def var(x,edit=(),**k):
    for n,t in k.items():
        try: await call_tool(BT+'AddVariable',blueprint=x,variableName=n,typeName=t)
        except Exception as e: 'already' in str(e) or 'exist' in str(e) or log.append(str(e)[:200])
        if n in edit:
            try: await call_tool(BT+'SetVariableInstanceEditable',blueprint=x,variableName=n,bInstanceEditable=True)
            except Exception as e: log.append(str(e)[:120])
async def write(x,d):
    try: await call_tool(DS+'Write',assetPath=x.get_path_name(),dsl=d)
    except Exception as e: log.append(x.get_name()+' write '+str(e)[:1500])
    try: await call_tool(BT+'CompileBlueprint',blueprint=x)
    except Exception as e: log.append(x.get_name()+' compile '+str(e)[:700])
    eal.save_loaded_asset(x,False)
T=bp('BP_Town')
def comps(): return {str(SF.get_variable_name(SF.get_data(h))):h for h in sds.k2_gather_subobject_data_for_blueprint(T)}
C=comps(); root=sds.k2_gather_subobject_data_for_blueprint(T)[0]
for n,cl,pa in(('Body',unreal.SkeletalMeshComponent,None),('Face',unreal.SkeletalMeshComponent,'Body'),('Hair',unreal.GroomComponent,'Face'),('Brows',unreal.GroomComponent,'Face'),('Beard',unreal.GroomComponent,'Face'),('Must',unreal.GroomComponent,'Face')):
    if n in C: continue
    p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',C[pa] if pa else root); p.set_editor_property('new_class',cl); p.set_editor_property('blueprint_context',T); h,e=sds.add_new_subobject(p); sds.rename_subobject(h,unreal.Text(n)); C=comps()
for n in('Body','Face'):
    o=SF.get_object(SF.get_data(C[n])); o.set_collision_profile_name('NoCollision'); o.set_editor_property('visibility_based_anim_tick_option',unreal.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED); o.set_editor_property('disable_post_process_blueprint',True)
    if n=='Body': o.set_editor_property('animation_mode',unreal.AnimationMode.ANIMATION_SINGLE_NODE); o.set_editor_property('relative_rotation',unreal.Rotator(0,0,0))
SM='SkeletalMesh Object Reference'; GA='GroomAsset Object Reference'; GB='GroomBindingAsset Object Reference'; AN='AnimationAsset Object Reference'
await write(T,f'''
(event `self.ReceiveBeginPlay`
  (`SkinnedMeshComponent.SetLeaderPoseComponent` :`self` (`self.Face`) :`NewLeaderBoneComponent` (`self.Body`) :`bForceUpdate` true))
(event `Dress`
  (params (BodyM :type "{SM}") (FaceM :type "{SM}") (H1 :type "{GA}") (H2 :type "{GB}") (R1 :type "{GA}") (R2 :type "{GB}") (D1 :type "{GA}") (D2 :type "{GB}") (M1 :type "{GA}") (M2 :type "{GB}"))
  (`SkeletalMeshComponent.SetSkeletalMeshAsset` :`self` (`self.Body`) :`NewMesh` BodyM)
  (`SkeletalMeshComponent.SetSkeletalMeshAsset` :`self` (`self.Face`) :`NewMesh` FaceM)
  (`GroomComponent.SetGroomAsset` :`self` (`self.Hair`) :`Asset` H1)
  (`GroomComponent.SetBindingAsset` :`self` (`self.Hair`) :`InBinding` H2)
  (`GroomComponent.SetGroomAsset` :`self` (`self.Brows`) :`Asset` R1)
  (`GroomComponent.SetBindingAsset` :`self` (`self.Brows`) :`InBinding` R2)
  (`GroomComponent.SetGroomAsset` :`self` (`self.Beard`) :`Asset` D1)
  (`GroomComponent.SetBindingAsset` :`self` (`self.Beard`) :`InBinding` D2)
  (`GroomComponent.SetGroomAsset` :`self` (`self.Must`) :`Asset` M1)
  (`GroomComponent.SetBindingAsset` :`self` (`self.Must`) :`InBinding` M2)
  (`SkinnedMeshComponent.SetLeaderPoseComponent` :`self` (`self.Face`) :`NewLeaderBoneComponent` (`self.Body`) :`bForceUpdate` true))
(event `Act`
  (params (Anim :type "{AN}") (S :type Float) (From :type Float))
  (`PrimitiveComponent.SetCustomPrimitiveDataFloat` :`self` (`self.Body`) :`DataIndex` 0 :`Value` S)
  (`SkeletalMeshComponent.PlayAnimation` :`self` (`self.Body`) :`NewAnimToPlay` Anim :`bLooping` true)
  (`SkeletalMeshComponent.SetPosition` :`self` (`self.Body`) :`InPos` From :`bFireNotifies` false))
''')
X=bp('BP_PeopleGroup'); E=('Radius','Many','Anim','BodyM','FaceM','H1','H2','R1','R2','D1','D2','M1','M2','Acc')
await var(X,E,Radius='Float',Many='Integer',Acc='Float',Anim=AN,BodyM=SM,FaceM=SM,H1=GA,H2=GB,R1=GA,R2=GB,D1=GA,D2=GB,M1=GA,M2=GB,Places='InstancedStaticMeshComponent Object Reference',Town=f'Array of {B}/BP_Town Object Reference',Slots='Array of Integer',Home='Array of Transform Structure')
await write(X,f'''
(event `self.ReceiveBeginPlay`
  (set `self.Places` (`self.GetComponentByClass` "/Script/Engine.InstancedStaticMeshComponent"))
  (for i (range (`self.Many`))
    (bind New (`|SpawnActorFromClass` :`Class` "{B}/BP_Town.BP_Town_C" :`SpawnTransform` (`self.GetTransform`) :`CollisionHandlingOverride` "AlwaysSpawn"))
    (`{B}/BP_Town.Dress` New (`self.BodyM`) (`self.FaceM`) (`self.H1`) (`self.H2`) (`self.R1`) (`self.R2`) (`self.D1`) (`self.D2`) (`self.M1`) (`self.M2`))
    (`Actor.SetActorHiddenInGame` :`self` New :`bNewHidden` true)
    (`KismetArrayLibrary.Array_Add` (`self.Town`) New)
    (`KismetArrayLibrary.Array_Add` (`self.Slots`) -1)
    (`KismetArrayLibrary.Array_Add` (`self.Home`) (`self.GetTransform`))))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (set `self.Acc` (+ (`self.Acc`) DeltaSeconds))
  (if (> (`self.Acc`) 0.4)
    (set `self.Acc` 0.0)
    (bind Eye (`Actor.K2_GetActorLocation` (`GameplayStatics.GetPlayerPawn` 0)))
    (for (s j) (`self.Slots`)
      (if (>= s 0)
        (if (> (`KismetMathLibrary.Vector_Distance` Eye (.location (`KismetArrayLibrary.Array_Get` (`self.Home`) j))) (+ (`self.Radius`) 350.0))
          (`InstancedStaticMeshComponent.UpdateInstanceTransform` :`self` (`self.Places`) :`InstanceIndex` s :`NewInstanceTransform` (`KismetArrayLibrary.Array_Get` (`self.Home`) j) :`bWorldSpace` true :`bMarkRenderStateDirty` true :`bTeleport` true)
          (`Actor.SetActorHiddenInGame` :`self` (`KismetArrayLibrary.Array_Get` (`self.Town`) j) :`bNewHidden` true)
          (`KismetArrayLibrary.Array_Set` (`self.Slots`) j -1 false))))
    (bind Found (`InstancedStaticMeshComponent.GetInstancesOverlappingSphere` :`self` (`self.Places`) :`Center` Eye :`Radius` (`self.Radius`) :`bSphereInWorldSpace` true :!pure false))
    (for k Found
      (bind F (`KismetArrayLibrary.Array_Find` (`self.Slots`) -1 :!pure false))
      (if (>= F 0)
        (bind (Tr Ok) (`InstancedStaticMeshComponent.GetInstanceTransform` :`self` (`self.Places`) :`InstanceIndex` k :`bWorldSpace` true :!pure false))
        (`KismetArrayLibrary.Array_Set` (`self.Home`) F Tr false)
        (`KismetArrayLibrary.Array_Set` (`self.Slots`) F k false)
        (`Actor.K2_SetActorTransform` :`self` (`KismetArrayLibrary.Array_Get` (`self.Town`) F) :`NewTransform` Tr :`bSweep` false :`bTeleport` true)
        (`Actor.SetActorHiddenInGame` :`self` (`KismetArrayLibrary.Array_Get` (`self.Town`) F) :`bNewHidden` false)
        (`{B}/BP_Town.Act` (`KismetArrayLibrary.Array_Get` (`self.Town`) F) (`self.Anim`) (mod (* (`KismetMathLibrary.Conv_IntToDouble` k) 0.6180339) 1.0) (* (mod (* (`KismetMathLibrary.Conv_IntToDouble` k) 0.37) 1.0) 3.0))
        (`InstancedStaticMeshComponent.UpdateInstanceTransform` :`self` (`self.Places`) :`InstanceIndex` k :`NewInstanceTransform` (`KismetMathLibrary.MakeTransform` (- (.location Tr) (0 0 100000)) (.rotation Tr) (1 1 1)) :`bWorldSpace` true :`bMarkRenderStateDirty` true :`bTeleport` true)))))
''')
json.dumps(log)
