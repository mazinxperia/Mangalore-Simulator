# Unreal: the man may walk in low places near the river; in water he stops when it reaches his chest; when he falls into deep water he comes back to the last place he stood. (Same text as in Build/52_ue_player.py, only this rule is new.)
import unreal,json
DS='BlueprintToolsets.BlueprintDslToolset.'; BT='BlueprintToolsets.BlueprintToolset.'; M=unreal.EditorAssetLibrary.load_asset('/Game/NorthernSky/Player/BP_Man'); log=[]
try: await call_tool(DS+'Write',assetPath=M.get_path_name(),dsl='''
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
except Exception as e: log.append('write '+str(e)[:1200])
try: await call_tool(BT+'CompileBlueprint',blueprint=M)
except Exception as e: log.append('compile '+str(e)[:900])
unreal.EditorAssetLibrary.save_loaded_asset(M,False); json.dumps(log)
