# Unreal: the man of the eye view. Epic's template moves (walk and jog in 8 directions) in the blend space of ABP_Man, quick start and stop like a real person, steps sound exactly when a foot lands; a camera at his real eyes with his own body below it (SK_ManEye from a64_man_eye.py), the full man only as shadow. GTA view stays, chosen by ViewMode (settings).
# ARGS: moves (blend space again), body (import SK_ManEye again)
import unreal,json,math,asyncio
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); B='/Game/Mangalore/People'; P=B+'/Anims'; R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]; o={}
# ---- 1. body without hood and head
if 'body' in ARGS or not eal.does_asset_exist(B+'/Clothes/SK_ManEye'):
    f=unreal.FbxImportUI(); [f.set_editor_property(k,v) for k,v in dict(import_mesh=True,import_as_skeletal=True,mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH,import_animations=False,import_materials=False,import_textures=False,create_physics_asset=False,skeleton=eal.load_asset(B+'/Common/Female/Medium/NormalWeight/Body/metahuman_base_skel')).items()]; d=f.get_editor_property('skeletal_mesh_import_data')
    for k,v in dict(vertex_color_import_option=unreal.VertexColorImportOption.REPLACE,normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS,update_skeleton_reference_pose=False,use_t0_as_ref_pose=False,import_meshes_in_bone_hierarchy=False).items(): d.set_editor_property(k,v)
    t=unreal.AssetImportTask(); t.filename=R+'SourceFiles/Player/mh/Man_Eye.fbx'; t.destination_path=B+'/Clothes'; t.destination_name='SK_ManEye'; t.automated=True; t.replace_existing=True; t.save=True; t.options=f; at.import_asset_tasks([t]); await asyncio.sleep(0)
    e=eal.load_asset(B+'/Clothes/SK_ManEye'); src={str(s.material_slot_name):s.material_interface for s in eal.load_asset(B+'/Clothes/SK_ManClothes').get_editor_property('materials')}; L=[]
    for s in e.get_editor_property('materials'): n=unreal.SkeletalMaterial(); k=str(s.material_slot_name); n.set_editor_property('material_slot_name',k); n.set_editor_property('material_interface',src.get(k) or s.material_interface); L.append(n); src.get(k) or log.append('no surface for '+k)
    e.set_editor_property('materials',L); eal.save_loaded_asset(e,False)
# ---- 2. true speed of every move = how fast the standing foot goes back under the body; the blend space gets exactly these speeds, so no foot slides
X=unreal.AnimPoseExtensions; op=unreal.AnimPoseEvaluationOptions(); op.set_editor_property('optional_skeletal_mesh',eal.load_asset(B+'/Clothes/SK_ManClothes')); WS=unreal.AnimPoseSpaces.WORLD
# Epic's standing pose was merged into the old recording in u56: bring it over again
if not eal.does_asset_exist(P+'/EP_Idle'):
    ar=unreal.AssetRegistryHelpers.get_asset_registry(); r=unreal.IKRetargetBatchOperation.duplicate_and_retarget([ar.get_asset_by_object_path('/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle.MM_Idle')],eal.load_asset('/Game/NorthernSky/Player/SK_Man'),eal.load_asset(B+'/Clothes/SK_ManClothes'),eal.load_asset(P+'/RTG_Manny_to_MH'),search='',replace='',prefix='',suffix='_EP',include_referenced_assets=False); o['idle']=[str(x.package_name) for x in r]
    for x in r: eal.rename_asset(str(x.package_name),P+'/EP_Idle')
    eal.save_asset(P+'/EP_Idle',False)
def true_speed(s):
    T=s.get_play_length(); N=48; F={'l':[],'r':[]}; Q=[]
    for i in range(N+1):
        p=X.get_anim_pose_at_time(s,min(T*i/N,T-1e-4),op); Q.append(X.get_bone_pose(p,'root',WS).translation)
        for k in 'lr': F[k].append(X.get_bone_pose(p,'ball_'+k,WS).translation)
    v=[]
    for k in 'lr':
        z0=min(q.z for q in F[k]); v+=[math.hypot((b.x-rb.x)-(a.x-ra.x),(b.y-rb.y)-(a.y-ra.y))/(T/N) for a,b,ra,rb in zip(F[k],F[k][1:],Q,Q[1:]) if a.z<z0+2 and b.z<z0+2]
    v.sort(); return v[len(v)//2] if v else 0.,T
DIR=(('Fwd',0.),('Fwd_Right',45.),('Right',90.),('Bwd_Right',135.),('Bwd',180.),('Bwd',-180.),('Bwd_Left',-135.),('Left',-90.),('Fwd_Left',-45.)); SPD={}
for g in('Walk','Jog'):
    for n in{d[0] for d in DIR}: SPD[g,n]=true_speed(eal.load_asset(f'{P}/MF_Unarmed_{g}_{n}_MH'))
WALK,JOG=SPD['Walk','Fwd'][0],SPD['Jog','Fwd'][0]; GO=140.; CL={}      # a real person walks 1.4 m/s
for n_ in('AN_Walk','AN_N_Back','AN_N_SideL','AN_N_SideR','AN_N_Idle'): CL[n_]=true_speed(eal.load_asset(f'{P}/{n_}')) if eal.does_asset_exist(f'{P}/{n_}') else None
o['recorded']={k:[round(v[0]),round(v[1],2)] if v else None for k,v in CL.items()}; IDLE=f'{P}/AN_N_Idle' if CL['AN_N_Idle'] else P+'/EP_Idle'; GO=round(CL['AN_Walk'][0]) if CL['AN_Walk'] else 140.      # exactly the speed of the recording: the feet never slide
o['speeds']={f'{a} {b}':[round(v[0]),round(v[1],2)] for (a,b),v in SPD.items()}
b=eal.load_asset(P+'/BS_Idle_Walk_Run_MH'); c=b.get_controller(); c.clear_samples()
ax=b.get_axis_parameter(0); ax.set_editor_property('min',-180.); ax.set_editor_property('max',180.); ax.set_editor_property('grid_num',8); c.set_axis_parameter(0,ax); ay=b.get_axis_parameter(1); ay.set_editor_property('min',0.); ay.set_editor_property('max',round(JOG)*1.); ay.set_editor_property('grid_num',8); ay.set_editor_property('snap_to_grid',False); c.set_axis_parameter(1,ay); r=[]
for n_,a_,v_ in(('AN_Walk',0.,None),('AN_N_Back',180.,None),('AN_N_Back',-180.,None),('AN_N_SideR',90.,None),('AN_N_SideL',-90.,None)):
    if CL[n_]: r.append(c.add_animation_sample(eal.load_asset(f'{P}/{n_}'),unreal.Vector(a_,v_ or max(35.,round(CL[n_][0])),0)))
for n,a in DIR: r+=[c.add_animation_sample(eal.load_asset(IDLE),unreal.Vector(a,0,0)),c.add_animation_sample(eal.load_asset(f'{P}/MF_Unarmed_Walk_{n}_MH'),unreal.Vector(a,round(WALK),0)),c.add_animation_sample(eal.load_asset(f'{P}/MF_Unarmed_Jog_{n}_MH'),unreal.Vector(a,round(JOG),0))]
o['samples']=sum(map(bool,r)); [b.set_editor_property(k,v) for k,v in dict(target_weight_interpolation_speed_per_sec=5.,target_weight_interpolation_ease_in_out=True,interpolate_using_grid=False).items()]; eal.save_loaded_asset(b,False)
# ABP_Man kept a second copy of one switch after compiling (falling -> landing was never asked again): the man uses a clean copy of it, which is compiled once
if 'abp' in ARGS or not eal.does_asset_exist(P+'/ABP_ManEye'):
    eal.does_asset_exist(P+'/ABP_ManEye') and eal.delete_asset(P+'/ABP_ManEye'); n_=eal.duplicate_asset(P+'/ABP_Man',P+'/ABP_ManEye')
    try: await call_tool(BT+'CompileBlueprint',blueprint=n_)
    except Exception as e: log.append('abp '+str(e)[:400])
    eal.save_loaded_asset(n_,False); pre=n_.get_path_name(); o['old_switches']=[x.get_name()[:70] for x in unreal.ObjectIterator(unreal.EdGraph) if x.get_path_name().startswith(pre) and x.get_name().startswith('Evaluate')]
# ---- 3. parts of the man
M=eal.load_asset('/Game/NorthernSky/Player/BP_Man'); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary
def comps(): return {str(SF.get_variable_name(SF.get_data(h))):h for h in sds.k2_gather_subobject_data_for_blueprint(M)}
C=comps(); ob=lambda k:SF.get_object(SF.get_data(C[k])); body=next(k for k in C if isinstance(ob(k),unreal.SkeletalMeshComponent) and k not in('Face','EyeBody')); cap=next(k for k in C if isinstance(ob(k),unreal.CapsuleComponent))
def add(name,cls,parent):
    global C
    if name not in C: p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',C[parent]); p.set_editor_property('new_class',cls); p.set_editor_property('blueprint_context',M); h,e=sds.add_new_subobject(p); sds.rename_subobject(h,unreal.Text(name)); C=comps()
    return ob(name)
ob(body).set_editor_property('anim_class',eal.load_asset(P+'/ABP_ManEye' if 'epic' not in ARGS else '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed').generated_class()); ob(body).set_editor_property('global_anim_rate_scale',1.0 if 'epic' not in ARGS else 1.10)      # Epic's untouched program: every copy that this script compiled got stuck in the falling pose in the started game (not inside the editor); 1.10 = his longer legs, feet stay on their place
for k_ in(body,): ob(k_).set_editor_property('visibility_based_anim_tick_option',unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)      # in the eye view the full man is only a shadow; without this Unreal stops his moves
q=add('EyeBody',unreal.SkeletalMeshComponent,body); q.set_editor_property('skeletal_mesh_asset',eal.load_asset(B+'/Clothes/SK_ManEye')); q.set_collision_profile_name('NoCollision')
for k,v in dict(only_owner_see=True,cast_shadow=False,visible=False,affect_distance_field_lighting=False,relative_location=unreal.Vector(0,0,0),bounds_scale=2.,disable_post_process_blueprint=True).items():
    try: q.set_editor_property(k,v)
    except Exception as e: log.append(k+' '+str(e)[:60])
y=add('EyeCam',unreal.CameraComponent,cap); [y.set_editor_property(k,v) for k,v in dict(use_pawn_control_rotation=True,field_of_view=85.,auto_activate=False,relative_location=unreal.Vector(12,0,76)).items()]
F_,I_,L_,V_='Float','Integer','Boolean','Vector'
for n,t in dict(ViewMode=I_,CamDist=F_,ViewWidth=F_,HeadMove=F_,ShowBody=L_,WalkFast=L_,RunToggle=L_,MouseSpeed=F_,InvertY=L_,VolSteps=F_,LastView=I_,HeadAvg=V_,Dip=F_,LowL=F_,LowR=F_,UpL=L_,UpR=L_,StepAt=F_,FallV=F_,OwnMenu=L_,SeekT=F_,RoofGoal=F_,Uses='Array of Actor Object Reference').items():
    try: await call_tool(BT+'AddVariable',blueprint=M,variableName=n,typeName=t)
    except Exception as e: 'already' in str(e) or 'exist' in str(e) or log.append(n+' '+str(e)[:150])
FI='`KismetMathLibrary.FInterpTo`'; MV='(`self.CharacterMovement`)'; H=[k for k in('Face','Beard','Mustache','Brows','Lashes') if k in C]
see='\n    '.join(f'(`PrimitiveComponent.SetOwnerNoSee` :`self` (`self.{k}`) :`bNewOwnerNoSee` Eye)' for k in [('Mesh')]+H)
foot=lambda s:f'''
  (bind Z{s} (.z (`KismetMathLibrary.InverseTransformLocation` (`self.GetTransform`) (`SceneComponent.GetSocketLocation` :`self` (`self.Mesh`) :`InSocketName` "ball_{s.lower()}"))))
  (set `self.Low{s}` (`KismetMathLibrary.FMin` Z{s} (+ (`self.Low{s}`) (* DeltaSeconds 9.0))))
  (if (> Z{s} (+ (`self.Low{s}`) 5.0))
    (set `self.Up{s}` true))
  (if (and (`self.Up{s}`) (< Z{s} (+ (`self.Low{s}`) 1.6)))
    (set `self.Up{s}` false)
    (set `self.StepDist` 1.0))'''
D=f'''
(event `Key|LeftShift`
  (params (Key))
  (:`Pressed`
    (if (`self.RunToggle`)
      (set `self.Running` (not (`self.Running`)))
      (else
        (set `self.Running` true))))
  (:`Released`
    (if (not (`self.RunToggle`))
      (set `self.Running` false))))
(event `Key|E`
  (params (Key))
  (:`Pressed`
    (if (`KismetSystemLibrary.IsValid` (`self.Near`))
      (`/Game/NorthernSky/Blueprints/BP_Usable.Use` (`self.Near`)))))
(event `Key|MouseScrollUp`
  (params (Key))
  (:`Pressed`
    (set `self.CamDist` (`KismetMathLibrary.FClamp` (- (`self.CamDist`) 40.0) 150.0 620.0))))
(event `Key|MouseScrollDown`
  (params (Key))
  (:`Pressed`
    (set `self.CamDist` (`KismetMathLibrary.FClamp` (+ (`self.CamDist`) 40.0) 150.0 620.0))))
(event `self.ReceiveBeginPlay`
  (`KismetSystemLibrary.ExecuteConsoleCommand` :`Command` "sg.ShadowQuality 3")
  (`SkinnedMeshComponent.SetLeaderPoseComponent` :`self` (`self.Face`) :`NewLeaderBoneComponent` (`self.Mesh`) :`bForceUpdate` true)
  (`SkinnedMeshComponent.SetLeaderPoseComponent` :`self` (`self.EyeBody`) :`NewLeaderBoneComponent` (`self.Mesh`) :`bForceUpdate` true)
  (set `self.LastView` -1)
  (set `self.HeadAvg` (`KismetMathLibrary.MakeVector` 3.0 0.0 67.0))
  (set `self.StartAt` (`self.K2_GetActorLocation`))
  (`KismetSystemLibrary.Delay` 1.0)
  (set `self.Uses` (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "/Game/NorthernSky/Blueprints/BP_Usable.BP_Usable_C")))
(event `self.OnLanded`
  (params (Hit))
  (set `self.Dip` (`KismetMathLibrary.FClamp` (* (`self.FallV`) 0.016) 0.0 11.0))
  (set `self.StepDist` 1.0))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind (HereX HereY HereZ) (`KismetMathLibrary.BreakVector` (`self.K2_GetActorLocation`)))
  (if (< HereZ -1555.0)
    (`self.K2_TeleportTo` (`self.StartAt`) (`self.K2_GetActorRotation`))
    (else
      (if (`NavMovementComponent.IsMovingOnGround` {MV})
        (set `self.StartAt` (`self.K2_GetActorLocation`)))))
  (bind Eye (== (`self.ViewMode`) 0))
  (if (!= (`self.LastView`) (`self.ViewMode`))
    (set `self.LastView` (`self.ViewMode`))
    (`ActorComponent.SetActive` :`self` (`self.EyeCam`) :`bNewActive` Eye)
    (`ActorComponent.SetActive` :`self` (`self.FollowCamera`) :`bNewActive` (not Eye))
    {see}
    (`PrimitiveComponent.SetCastHiddenShadow` :`self` (`self.Mesh`) :`NewCastHiddenShadow` true)
    (`PrimitiveComponent.SetCastHiddenShadow` :`self` (`self.Face`) :`NewCastHiddenShadow` true)
    (set `CharacterMovementComponent.bOrientRotationToMovement` {MV} (not Eye))
    (set `self.bUseControllerRotationYaw` Eye)
    (set `PlayerCameraManager.ViewPitchMin` (`GameplayStatics.GetPlayerCameraManager` 0) (`KismetMathLibrary.SelectFloat` -78.0 -70.0 Eye))
    (set `PlayerCameraManager.ViewPitchMax` (`GameplayStatics.GetPlayerCameraManager` 0) (`KismetMathLibrary.SelectFloat` 82.0 60.0 Eye)))
  (`SceneComponent.SetVisibility` :`self` (`self.EyeBody`) :`bNewVisibility` (and Eye (`self.ShowBody`)))
  (bind Vel (`self.GetVelocity`))
  (bind Speed (`KismetMathLibrary.VSizeXY` Vel))
  (set `self.FallV` (`KismetMathLibrary.FMax` 0.0 (- 0.0 (.z Vel))))
  (bind HeadL (`KismetMathLibrary.InverseTransformLocation` (`self.GetTransform`) (`SceneComponent.GetSocketLocation` :`self` (`self.Mesh`) :`InSocketName` "head")))
  (set `self.HeadAvg` (`KismetMathLibrary.VInterpTo` (`self.HeadAvg`) HeadL DeltaSeconds 2.6))
  (set `self.Dip` ({FI} (`self.Dip`) 0.0 DeltaSeconds 7.0))
  (if Eye
    (bind (Roll0 Pitch0 Yaw0) (`KismetMathLibrary.BreakRotator` (`self.GetControlRotation`)))
    (bind Pit (`KismetMathLibrary.NormalizeAxis` Pitch0))
    (bind Bob (`KismetMathLibrary.Multiply_VectorFloat` (- HeadL (`self.HeadAvg`)) (* 0.7 (`self.HeadMove`))))
    (bind Cp (`KismetMathLibrary.DegCos` Pit))
    (bind Sp (`KismetMathLibrary.DegSin` Pit))
    (bind Air (* 0.35 (`KismetMathLibrary.Sin` (* 1.5 (`KismetSystemLibrary.GetGameTimeInSeconds`)))))
    (bind Ex (`KismetMathLibrary.FMin` 27.0 (+ (+ (.x (`self.HeadAvg`)) (.x Bob)) (- (* 9.5 Cp) (* 8.5 Sp)))))
    (bind Ez (- (+ (+ (.z (`self.HeadAvg`)) (.z Bob)) (+ (+ (* 9.5 Sp) (* 8.5 Cp)) Air)) (`self.Dip`)))
    (`SceneComponent.K2_SetRelativeLocation` :`self` (`self.EyeCam`) :`NewLocation` (`KismetMathLibrary.MakeVector` Ex (+ (* 0.4 (.y (`self.HeadAvg`))) (.y Bob)) Ez) :`bSweep` false :`bTeleport` false)
    (`CameraComponent.SetFieldOfView` :`self` (`self.EyeCam`) :`InFieldOfView` ({FI} (`CameraComponent.FieldOfView` (`self.EyeCam`)) (+ (`self.ViewWidth`) (`KismetMathLibrary.MapRangeClamped` Speed 250.0 500.0 0.0 2.5)) DeltaSeconds 5.0))
    (else
      (set `SpringArmComponent.TargetArmLength` (`self.CameraBoom`) ({FI} (`SpringArmComponent.TargetArmLength` (`self.CameraBoom`)) (`self.CamDist`) DeltaSeconds 6.0))))
  (set `self.SeekT` (+ (`self.SeekT`) DeltaSeconds))
  (if (> (`self.SeekT`) 0.125)
    (set `self.SeekT` 0.0)
    (bind (Up Roof) (`KismetSystemLibrary.LineTraceSingle` :`Start` (`self.K2_GetActorLocation`) :`End` (+ (`self.K2_GetActorLocation`) (0 0 650)) :`TraceChannel` "TraceTypeQuery1" :`bTraceComplex` true :`bIgnoreSelf` true))
    (set `self.RoofGoal` 0.0)
    (if Roof
      (bind (h1 w1) (`KismetSystemLibrary.LineTraceSingle` :`Start` (`self.K2_GetActorLocation`) :`End` (+ (`self.K2_GetActorLocation`) (* (`self.GetActorRightVector`) 900.0)) :`TraceChannel` "TraceTypeQuery1" :`bTraceComplex` true :`bIgnoreSelf` true))
      (bind (h2 w2) (`KismetSystemLibrary.LineTraceSingle` :`Start` (`self.K2_GetActorLocation`) :`End` (+ (`self.K2_GetActorLocation`) (* (`self.GetActorRightVector`) -900.0)) :`TraceChannel` "TraceTypeQuery1" :`bTraceComplex` true :`bIgnoreSelf` true))
      (set `self.RoofGoal` (`KismetMathLibrary.SelectFloat` 1.0 (`KismetMathLibrary.SelectFloat` 0.55 0.25 (or w1 w2)) (and w1 w2))))
    (set `self.Near` null)
    (set `self.BestD` 99999.0)
    (for a (`self.Uses`)
      (bind To (- (`Actor.K2_GetActorLocation` a) (`self.K2_GetActorLocation`)))
      (bind Dd (`KismetMathLibrary.VSize` To))
      (bind (Ub Uk) (cast `/Game/NorthernSky/Blueprints/BP_Usable` a :!pure true))
      (if (and Uk (< Dd (`/Game/NorthernSky/Blueprints/BP_Usable.Reach` Ub)))
        (bind Score (- Dd (* 70.0 (`KismetMathLibrary.Dot_VectorVector` (`KismetMathLibrary.Normal` To) (`KismetMathLibrary.GetForwardVector` (`self.GetControlRotation`))))))
        (if (< Score (`self.BestD`))
          (set `self.BestD` Score)
          (set `self.Near` Ub)))))
  (set `self.Inside` ({FI} (`self.Inside`) (`self.RoofGoal`) DeltaSeconds 1.6))
  (`AudioComponent.SetVolumeMultiplier` (`self.AirOutside`) (- 0.9 (* 0.74 (`self.Inside`))))
  (`AudioComponent.SetVolumeMultiplier` (`self.AirInside`) (+ 0.01 (* 0.55 (`self.Inside`))))
  (bind Ahead (`KismetMathLibrary.Dot_VectorVector` (`KismetMathLibrary.Normal` Vel) (`self.GetActorForwardVector`)))
  (bind Back (`KismetMathLibrary.MapRangeClamped` Ahead -0.7 0.75 (`KismetMathLibrary.SelectFloat` 0.70 0.60 (`self.Running`)) 1.0))
  (bind Goal (* Back (`KismetMathLibrary.SelectFloat` {JOG:.1f} (`KismetMathLibrary.SelectFloat` 200.0 {GO:.1f} (`self.WalkFast`)) (`self.Running`))))
  (set `CharacterMovementComponent.MaxWalkSpeed` {MV} ({FI} (`CharacterMovementComponent.MaxWalkSpeed` {MV}) Goal DeltaSeconds 4.5))
  (set `CharacterMovementComponent.MaxAcceleration` {MV} (`KismetMathLibrary.SelectFloat` 1150.0 620.0 (`self.Running`))){foot('L')}{foot('R')}
  (if (and (and (> (`self.StepDist`) 0.5) (> (+ Speed (* 30.0 (`self.Dip`))) 45.0)) (> (- (`KismetSystemLibrary.GetGameTimeInSeconds`) (`self.StepAt`)) 0.17))
    (set `self.StepAt` (`KismetSystemLibrary.GetGameTimeInSeconds`))
    (bind (Hit Down) (`KismetSystemLibrary.LineTraceSingle` :`Start` (`self.K2_GetActorLocation`) :`End` (- (`self.K2_GetActorLocation`) (0 0 150)) :`TraceChannel` "TraceTypeQuery1" :`bTraceComplex` true :`bIgnoreSelf` true))
    (if Down
      (bind (b1 b2 b3 b4 b5 b6 b7 b8 b9 On) (`GameplayStatics.BreakHitResult` Hit))
      (bind Rn (`KismetMathLibrary.RandomIntegerInRange` 0 5))
      (bind Wet (> (`KismetMaterialLibrary.GetScalarParameterValue` :`Collection` "/Game/Mangalore/Materials/MPC_MG.MPC_MG" :`ParameterName` "Wet") 0.5))
      (`GameplayStatics.PlaySoundAtLocation` :`Sound` (select `bool` (`Actor.ActorHasTag` On "Road")
          :`true` (select `bool` Wet :`true` (`KismetArrayLibrary.Array_Get` (`self.StepsWet`) Rn) :`false` (`KismetArrayLibrary.Array_Get` (`self.StepsDry`) Rn))
          :`false` (select `bool` (`Actor.ActorHasTag` On "Soil")
            :`true` (`KismetArrayLibrary.Array_Get` (`self.StepsSoil`) Rn)
            :`false` (select `bool` (> (`self.Inside`) 0.5) :`true` (`KismetArrayLibrary.Array_Get` (`self.StepsIn`) Rn) :`false` (`KismetArrayLibrary.Array_Get` (`self.Steps`) Rn))))
        :`Location` (- (`self.K2_GetActorLocation`) (0 0 88)) :`VolumeMultiplier` (* (`self.VolSteps`) (`KismetMathLibrary.MapRangeClamped` Speed 60.0 500.0 0.30 0.75)) :`PitchMultiplier` (`KismetMathLibrary.RandomFloatInRange` 0.93 1.07))))
  (set `self.StepDist` 0.0)
  (bind Yaw (.yaw (`self.K2_GetActorRotation`)))
  (bind Turn (/ (`KismetMathLibrary.NormalizeAxis` (- Yaw (`self.LastYaw`))) (`KismetMathLibrary.FMax` DeltaSeconds 0.001)))
  (set `self.LastYaw` Yaw)
  (set `self.Lean` ({FI} (`self.Lean`) (`KismetMathLibrary.SelectFloat` 0.0 (`KismetMathLibrary.FClamp` (* Turn (* Speed 0.000075)) -7.0 7.0) Eye) DeltaSeconds 5.0))
  (`SceneComponent.K2_SetRelativeRotation` :`self` (`self.Mesh`) :`NewRotation` (`KismetMathLibrary.MakeRotator` :`Roll` 0.0 :`Pitch` (`self.Lean`) :`Yaw` -90.0) :`bSweep` false :`bTeleport` false))
'''
for i in range(2):
    try: await call_tool(DS+'Write',assetPath=M.get_path_name(),dsl=D); break
    except Exception as e: log.append('write '+str(e)[:2200]); break
try: await call_tool(BT+'CompileBlueprint',blueprint=M)
except Exception as e: log.append('compile '+str(e)[:900])
cdo=unreal.get_default_object(M.generated_class())
for k,v in dict(ViewMode=0,CamDist=310.,ViewWidth=85.,HeadMove=.5,ShowBody=True,WalkFast=False,RunToggle=False,MouseSpeed=.5,InvertY=False,VolSteps=.8,LastView=-1).items():
    try: cdo.set_editor_property(k,v)
    except Exception as e: log.append('default '+k+' '+str(e)[:80])
mv=cdo.get_editor_property('character_movement')
for k,v in dict(max_acceleration=620.,braking_deceleration_walking=780.,ground_friction=5.,braking_friction_factor=1.,rotation_rate=unreal.Rotator(0,0,500.),jump_z_velocity=430.,air_control=.3,min_analog_walk_speed=20.).items(): mv.set_editor_property(k,v)
await call_tool(BT+'CompileBlueprint',blueprint=M); eal.save_loaded_asset(M,False); o['log']=log; o['parts']=list(C); json.dumps(o)
