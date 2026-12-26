# Unreal: people farther than 65 m sleep, so they cost nothing
import unreal,json
DS='BlueprintToolsets.BlueprintDslToolset.'; BT='BlueprintToolsets.BlueprintToolset.'; X=unreal.EditorAssetLibrary.load_asset('/Game/NorthernSky/Blueprints/BP_Person'); log=[]
try: await call_tool(DS+'Write',assetPath=X.get_path_name(),dsl='''
(event `self.ReceiveBeginPlay`
  (`SceneComponent.K2_AttachToComponent` :`self` (`self.Cap`) :`Parent` (`self.Mesh`) :`SocketName` "head" :`LocationRule` "KeepRelative" :`RotationRule` "KeepRelative" :`ScaleRule` "KeepRelative")
  (`SceneComponent.SetVisibility` :`self` (`self.Cap`) :`bNewVisibility` (`self.HasCap`)))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind Off (> (`KismetMathLibrary.VSizeXY` (- (`Actor.K2_GetActorLocation` (`GameplayStatics.GetPlayerPawn` 0)) (`self.K2_GetActorLocation`))) 6500.0))
  (`self.SetActorTickInterval` (`KismetMathLibrary.SelectFloat` 1.0 0.0 Off))
  (`ActorComponent.SetComponentTickEnabled` :`self` (`self.CharacterMovement`) :`bEnabled` (not Off))
  (`ActorComponent.SetComponentTickEnabled` :`self` (`self.Mesh`) :`bEnabled` (not Off))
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
unreal.EditorAssetLibrary.save_loaded_asset(X,False); json.dumps(log)
