# Unreal: the player, the camera behind him, controls, help text, and the "usable thing" (doors, lift) he can press E on
import unreal,json,asyncio
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); B='/Game/NorthernSky'; PL=B+'/Player'; BPD=B+'/Blueprints'; BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]
def make(path,parent):
    if eal.does_asset_exist(path): return eal.load_asset(path)
    f=unreal.BlueprintFactory(); f.set_editor_property('parent_class',parent); d,n=path.rsplit('/',1); return at.create_asset(n,d,unreal.Blueprint,f)
async def var(bp,**v):
    for n,t in v.items():
        try: await call_tool(BT+'AddVariable',blueprint=bp,variableName=n,typeName=t)
        except Exception as e:
            if 'already' not in str(e) and 'exist' not in str(e): log.append(f'var {n}: {str(e)[:160]}')
        try: await call_tool(BT+'SetVariableInstanceEditable',blueprint=bp,variableName=n,bInstanceEditable=True)
        except Exception as e: log.append(f'edit {n}: {str(e)[:120]}')
async def write(bp,dsl):
    p=bp.get_path_name()
    try: r=await call_tool(DS+'Write',assetPath=p,dsl=dsl)
    except Exception as e: log.append(f'{bp.get_name()} write: {str(e)[:900]}'); return
    try: await call_tool(BT+'CompileBlueprint',blueprint=bp)
    except Exception as e: log.append(f'{bp.get_name()} compile: {str(e)[:700]}')
    eal.save_loaded_asset(bp,False)
# ---- anything you can use with E
U=make(BPD+'/BP_Usable',unreal.Actor); await var(U,Hint='String',Reach='Float',Busy='Boolean')
await write(U,'(event `Use`\n  _)' if False else '(event `Use`)')
# ---- the man
for n,src in(('BP_Man','BP_ThirdPersonCharacter'),('BP_Controls','BP_ThirdPersonPlayerController'),('BP_Game','BP_ThirdPersonGameMode')):
    if not eal.does_asset_exist(f'{PL}/{n}'): log.append(f'made {n} again: '+str(bool(eal.duplicate_asset('/Game/ThirdPerson/Blueprints/'+src,f'{PL}/{n}')))); eal.save_asset(f'{PL}/{n}',False)
M=eal.load_asset(PL+'/BP_Man'); await var(M,Running='Boolean',Near=BPD+'/BP_Usable Object Reference',BestD='Float',StepDist='Float',Steps='Array of SoundBase Object Reference',StepsIn='Array of SoundBase Object Reference',Inside='Float',StartAt='Vector',EscAt='Float',Zoom='Float')
sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary
def sound_part(bp,name):
    H=list(sds.k2_gather_subobject_data_for_blueprint(bp)); h=next((q for q in H if str(SF.get_variable_name(SF.get_data(q)))==name),None)
    if h is None: p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',H[0]); p.set_editor_property('new_class',unreal.AudioComponent); p.set_editor_property('blueprint_context',bp); h,_=sds.add_new_subobject(p); sds.rename_subobject(h,unreal.Text(name))
    c=SF.get_object(SF.get_data(h)); c.set_editor_property('auto_activate',True); c.set_editor_property('allow_spatialization',False); return c
AO,AI=sound_part(M,'AirOutside'),sound_part(M,'AirInside'); SN=lambda n:eal.load_asset(B+'/Sounds/'+n) if eal.does_asset_exist(B+'/Sounds/'+n) else None
AO.set_editor_property('sound',SN('Outside_Evening_Loop')); AI.set_editor_property('sound',SN('Inside_Air_Loop')); AI.set_editor_property('volume_multiplier',.02); await call_tool(BT+'CompileBlueprint',blueprint=M)
await write(M,'''
(event `Key|LeftShift`
  (params (Key))
  (:`Pressed` (set `self.Running` true))
  (:`Released` (set `self.Running` false)))
(event `Key|E`
  (params (Key))
  (:`Pressed`
    (if (`KismetSystemLibrary.IsValid` (`self.Near`))
      (`/Game/NorthernSky/Blueprints/BP_Usable.Use` (`self.Near`)))))
(event `Key|Escape`
  (params (Key))
  (:`Pressed`
    (if (and (> (`self.EscAt`) 0.0) (< (- (`KismetSystemLibrary.GetGameTimeInSeconds`) (`self.EscAt`)) 3.0))
      (`KismetSystemLibrary.QuitGame` :`QuitPreference` "Quit")
      (else
        (set `self.EscAt` (`KismetSystemLibrary.GetGameTimeInSeconds`))))))
(event `Key|MouseScrollUp`
  (params (Key))
  (:`Pressed`
    (set `self.Zoom` (`KismetMathLibrary.FClamp` (- (`self.Zoom`) 40.0) 150.0 620.0))))
(event `Key|MouseScrollDown`
  (params (Key))
  (:`Pressed`
    (set `self.Zoom` (`KismetMathLibrary.FClamp` (+ (`self.Zoom`) 40.0) 150.0 620.0))))
(event `self.ReceiveBeginPlay`
  (`KismetSystemLibrary.ExecuteConsoleCommand` :`Command` "sg.ShadowQuality 2")
  (set `self.Zoom` 310.0)
  (set `self.StartAt` (`self.K2_GetActorLocation`)))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind (HereX HereY HereZ) (`KismetMathLibrary.BreakVector` (`self.K2_GetActorLocation`)))
  (if (< HereZ -1555.0)
    (`self.K2_TeleportTo` (`self.StartAt`) (`self.K2_GetActorRotation`))
    (else
      (if (`NavMovementComponent.IsMovingOnGround` (`self.CharacterMovement`))
        (set `self.StartAt` (`self.K2_GetActorLocation`)))))
  (set `SpringArmComponent.TargetArmLength` (`self.CameraBoom`) (`KismetMathLibrary.FInterpTo` (`SpringArmComponent.TargetArmLength` (`self.CameraBoom`)) (`self.Zoom`) DeltaSeconds 6.0))
  (bind (Up Roof) (`KismetSystemLibrary.LineTraceSingle` :`Start` (`self.K2_GetActorLocation`) :`End` (+ (`self.K2_GetActorLocation`) (0 0 650)) :`TraceChannel` "TraceTypeQuery1" :`bTraceComplex` true :`bIgnoreSelf` true))
  (set `self.Inside` (`KismetMathLibrary.FInterpTo` (`self.Inside`) (`KismetMathLibrary.SelectFloat` 1.0 0.0 Roof) DeltaSeconds 1.6))
  (`AudioComponent.SetVolumeMultiplier` (`self.AirOutside`) (- 0.9 (* 0.74 (`self.Inside`))))
  (`AudioComponent.SetVolumeMultiplier` (`self.AirInside`) (+ 0.01 (* 0.55 (`self.Inside`))))
  (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) (`KismetMathLibrary.FInterpTo` (`CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`)) (`KismetMathLibrary.SelectFloat` 480.0 175.0 (`self.Running`)) DeltaSeconds 5.0))
  (set `self.Near` null)
  (set `self.BestD` 99999.0)
  (bind Things (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "/Game/NorthernSky/Blueprints/BP_Usable.BP_Usable_C"))
  (for a Things
    (bind D (`KismetMathLibrary.Vector_Distance` (`Actor.K2_GetActorLocation` a) (`self.K2_GetActorLocation`)))
    (if (and (< D (`/Game/NorthernSky/Blueprints/BP_Usable.Reach` a)) (< D (`self.BestD`)))
      (set `self.BestD` D)
      (set `self.Near` a)))
  (bind Speed (`KismetMathLibrary.VSizeXY` (`self.GetVelocity`)))
  (if (and (`CharacterMovementComponent.IsMovingOnGround` (`self.CharacterMovement`)) (> Speed 25.0))
    (set `self.StepDist` (+ (`self.StepDist`) (* Speed DeltaSeconds)))
    (if (> (`self.StepDist`) (`KismetMathLibrary.MapRangeClamped` Speed 170.0 480.0 74.0 128.0))
      (set `self.StepDist` 0.0)
      (if (and (> (`self.Inside`) 0.5) (> (`KismetArrayLibrary.Array_Length` (`self.StepsIn`)) 0))
        (`GameplayStatics.PlaySoundAtLocation` :`Sound` (`KismetArrayLibrary.Array_Get` (`self.StepsIn`) (`KismetMathLibrary.RandomIntegerInRange` 0 (- (`KismetArrayLibrary.Array_Length` (`self.StepsIn`)) 1))) :`Location` (- (`self.K2_GetActorLocation`) (0 0 88)) :`VolumeMultiplier` (`KismetMathLibrary.MapRangeClamped` Speed 170.0 480.0 0.3 0.6) :`PitchMultiplier` (`KismetMathLibrary.RandomFloatInRange` 0.92 1.08)))
      (if (and (<= (`self.Inside`) 0.5) (> (`KismetArrayLibrary.Array_Length` (`self.Steps`)) 0))
        (`GameplayStatics.PlaySoundAtLocation` :`Sound` (`KismetArrayLibrary.Array_Get` (`self.Steps`) (`KismetMathLibrary.RandomIntegerInRange` 0 (- (`KismetArrayLibrary.Array_Length` (`self.Steps`)) 1))) :`Location` (- (`self.K2_GetActorLocation`) (0 0 88)) :`VolumeMultiplier` (`KismetMathLibrary.MapRangeClamped` Speed 170.0 480.0 0.35 0.7) :`PitchMultiplier` (`KismetMathLibrary.RandomFloatInRange` 0.92 1.08))))))
''')
gc=M.generated_class(); cdo=unreal.get_default_object(gc); me=cdo.get_editor_property('mesh'); me.set_editor_property('skeletal_mesh_asset',eal.load_asset(PL+'/SK_Man')); me.set_editor_property('relative_location',unreal.Vector(0,0,-91)); an=me.get_editor_property('anim_class')
ST=lambda k:[q for q in(SN(f'Step_{k}_{i}') for i in range(1,7)) if q]; cdo.set_editor_property('Steps',ST('Stone')); cdo.set_editor_property('StepsIn',ST('Tile'))
cap=cdo.get_editor_property('capsule_component'); cap.set_editor_property('capsule_half_height',91.); cap.set_editor_property('capsule_radius',32.); mv=cdo.get_editor_property('character_movement')
for k,v in dict(max_walk_speed=175.,max_acceleration=1100.,braking_deceleration_walking=1300.,ground_friction=7.,jump_z_velocity=420.,air_control=.25,max_step_height=42.,rotation_rate=unreal.Rotator(0,0,420.),min_analog_walk_speed=20.).items(): mv.set_editor_property(k,v)
mv.set_walkable_floor_angle(52.)
sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary; CP={}
for h in sds.k2_gather_subobject_data_for_blueprint(M):
    ob=SF.get_object(SF.get_data(h)); CP[type(ob).__name__]=ob
for n,cl in(('CameraBoom','SpringArmComponent'),('FollowCamera','CameraComponent')):
    c=CP.get(cl)
    if not c: log.append('no '+n+str(list(CP))); continue
    P=dict(target_arm_length=310.,socket_offset=unreal.Vector(0,42,34),target_offset=unreal.Vector(0,0,42),enable_camera_lag=True,camera_lag_speed=13.,enable_camera_rotation_lag=True,camera_rotation_lag_speed=17.,camera_lag_max_distance=60.,do_collision_test=True,probe_size=14.) if n=='CameraBoom' else dict(field_of_view=76.)
    for k,v in P.items(): c.set_editor_property(k,v)
await call_tool(BT+'CompileBlueprint',blueprint=M); eal.save_loaded_asset(M,False)
# ---- small help text on the screen
H=make(PL+'/BP_Screen',unreal.HUD); await write(H,'''
(event `self.ReceiveDrawHUD`
  (params (SizeX) (SizeY))
  (bind T (`KismetSystemLibrary.GetGameTimeInSeconds`))
  (if (< T 14.0)
    (`self.DrawText` "W A S D  walk     Shift  run     Mouse  look     Wheel  zoom     Space  jump     E  use     Esc  close" (struct :`R` 1.0 :`G` 0.95 :`B` 0.85 :`A` 0.85) (- (* (`KismetMathLibrary.Conv_IntToDouble` SizeX) 0.5) 390.0) (- (`KismetMathLibrary.Conv_IntToDouble` SizeY) 60.0) :`Scale` 1.25))
  (bind Man (cast `/Game/NorthernSky/Player/BP_Man` (`self.GetOwningPawn`)))
  (if (and (> (`/Game/NorthernSky/Player/BP_Man.EscAt` Man) 0.0) (< (- T (`/Game/NorthernSky/Player/BP_Man.EscAt` Man)) 3.0))
    (`self.DrawText` "Press Esc again to close the game" (struct :`R` 1.0 :`G` 0.85 :`B` 0.6 :`A` 1.0) (- (* (`KismetMathLibrary.Conv_IntToDouble` SizeX) 0.5) 190.0) (* (`KismetMathLibrary.Conv_IntToDouble` SizeY) 0.45) :`Scale` 1.6))
  (if (`KismetSystemLibrary.IsValid` (`/Game/NorthernSky/Player/BP_Man.Near` Man))
    (`self.DrawText` (`KismetStringLibrary.Concat_StrStr` "E   " (`/Game/NorthernSky/Blueprints/BP_Usable.Hint` (`/Game/NorthernSky/Player/BP_Man.Near` Man))) (struct :`R` 1.0 :`G` 1.0 :`B` 1.0 :`A` 1.0) (- (* (`KismetMathLibrary.Conv_IntToDouble` SizeX) 0.5) 60.0) (* (`KismetMathLibrary.Conv_IntToDouble` SizeY) 0.72) :`Scale` 1.6)))
''')
# ---- rules of the game
G=eal.load_asset(PL+'/BP_Game'); g=unreal.get_default_object(G.generated_class()); g.set_editor_property('default_pawn_class',gc); g.set_editor_property('player_controller_class',eal.load_asset(PL+'/BP_Controls').generated_class()); g.set_editor_property('hud_class',H.generated_class()); await call_tool(BT+'CompileBlueprint',blueprint=G); eal.save_loaded_asset(G,False)
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); w.get_world_settings().set_editor_property('default_game_mode',G.generated_class()); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
json.dumps(dict(anim=str(an.get_name() if an else None),problems=log))
