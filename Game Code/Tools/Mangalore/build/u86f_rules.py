# Unreal, menus part f: who shows which page and when. BP_ScreenUI (HUD of the city), BP_MenuScreen (HUD of the small menu level), BP_MenuRules (GameMode of the menu level).
# GoTo in the saved settings: -1 = start at the gate, -2 = go on at the last place, 0 to 13 = one of the chosen places.
import unreal
exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build/u86_lib.py',encoding='utf-8').read())
CITY='/Game/Mangalore/Maps/Mangalore'; MENU=OPT.get('menu','/Game/Mangalore/Maps/Menu')      # the two levels
DAY='/Game/Mangalore/Player/BP_DayTime'; SQR='/Game/Mangalore/Player/BP_Squares';      # the loading picture waits until the squares around the start are there
MANP='/Game/NorthernSky/Player/BP_Man'; P=DATA['places']; PC='(`self.PC`)'; BRN='(`self.Brain`)'; SGN=f'(`{BR}.SG` {BRN})'; SGE='SoundClass Object Reference'
CMD=lambda c:f'(`KismetSystemLibrary.ExecuteConsoleCommand` :`Command` "{c}")'; O_=lambda n:f'{U}/{n} Object Reference'
MAKE=lambda n,v,z,pick=True:f'''(bind New{n} (`|CreateWidget` :`Class` "{U}/{n}.{n}_C" :`OwningPlayer` {PC}))
      (set `{U}/{n}.Brain` New{n} {BRN})
      (add `{U}/{n}.Picked` New{n} (`|CreateDelegate` :!event `OnPicked`))
      (`UserWidget.AddToViewport` New{n} {z})
      (set `self.{v}` New{n})
      (set `self.Top` New{n})'''
UIMODE=f'''(`WidgetBlueprintLibrary.SetInputMode_GameAndUIEx` :`PlayerController` {PC} :`InWidgetToFocus` (`self.Top`) :`InMouseLockMode` "DoNotLock" :`bHideCursorDuringCapture` false :`bFlushInput` true)
  (set `PlayerController.bShowMouseCursor` {PC} true)'''
PAGES=(('Pause','WBP_Pause','PPause'),('Map','WBP_BigMap','PMap'),('Settings','WBP_Settings','PSet'),('Controls','WBP_Controls','PKeys'))
SHUT=lambda L:'\n  (switch `string` (`self.Open`)'+''.join(f'''
    (:`{n}`
      (if {IV(f'(`self.{v}`)')}
        (`{U}/{w}.Leave` (`self.{v}`))))''' for n,w,v in L)+')'
SHOW=lambda L:'\n  (switch `string` What'+''.join(f'''
    (:`{n}`
      {MAKE(w,v,20)})''' for n,w,v in L)+')'
async def hud(name,kinds,dsl,**d):
    X=new_bp(name,unreal.HUD); await variables(X,**kinds); ok=await write(X,dsl); await comp(X); c=cdo(X)
    for k,v in d.items():
        try: c.set_editor_property(k,v)
        except Exception as e: log.append(f'{name} default {k}: {str(e)[:160]}')
    await comp(X); return X
BASE=dict(PC='PlayerController Object Reference',Brain=O_('BP_SettingsApply'),Top='UserWidget Object Reference',Open='String',Under='String',Loading=O_('WBP_Loading'),**{v:O_(w) for _,w,v in PAGES})
# ---------------------------------------------------------------- the city
LIVE=lambda b:f'''(set `PlayerController.bShouldPerformFullTickWhenPaused` {PC} {b})
    (if {IV('(`self.Day`)')}
      (`Actor.SetTickableWhenPaused` :`self` (`self.Day`) :`bTickableWhenPaused` {b}))
    (bind Who{b} (`self.GetOwningPawn`))
    (if {IV(f'Who{b}')}
      (`Actor.SetTickableWhenPaused` :`self` Who{b} :`bTickableWhenPaused` {b}))'''
_m=unreal.get_default_object(eal.load_asset(MANP).generated_class())
def has(n):
    try: _m.get_editor_property(n); return True
    except Exception: return False
WHEEL=f'''
    (bind (Mw Mo) (cast `{MANP}` (`self.GetOwningPawn`) :!pure true))
    (if (and Mo (== (`self.Open`) ""))
      (set `{SG}.CamDist` {SGN} (`{MANP}.CamDist` Mw)))''' if has('CamDist') else ''      # the mouse wheel changes the distance too: keep it
OWN=f'''
      (bind (Mm Mq) (cast `{MANP}` Who :!pure true))
      (if Mq
        (set `{MANP}.OwnMenu` Mm true))''' if has('OwnMenu') else ''
S=await hud('BP_ScreenUI',dict(**BASE,Hud=O_('WBP_Hud'),Day=f'{DAY} Object Reference',Stage='Integer',Age='Float',Chosen='Boolean',HasGoal='Boolean',Found='Boolean',Sent='Boolean',Goal='Vector Structure',GoalYaw='Float',FreshT='Float',FreshN='Integer',SaveT='Float',SizeT='Float',PlaceAt='Array of Vector Structure',PlaceYaw='Array of Float'),f'''
(event `self.ReceiveBeginPlay`
  (set `self.PC` (`self.GetOwningPlayerController`))
  (`self.EnableInput` {PC})
  (`self.SetTickableWhenPaused` true)
  {CMD('DisableAllScreenMessages')}
  (bind B (`|SpawnActorFromClass` :`Class` "{U}/BP_SettingsCity.BP_SettingsCity_C" :`SpawnTransform` (`self.GetTransform`) :`CollisionHandlingOverride` "AlwaysSpawn"))
  (set `self.Brain` B)
  (`{BR}.Fetch` B)
  (bind L (`|CreateWidget` :`Class` "{U}/WBP_Loading.WBP_Loading_C" :`OwningPlayer` {PC}))
  (set `self.Loading` L)
  (`UserWidget.AddToViewport` L 100)
  (`{U}/WBP_Loading.Whole` L)
  (bind H (`|CreateWidget` :`Class` "{U}/WBP_Hud.WBP_Hud_C" :`OwningPlayer` {PC}))
  (set `{U}/WBP_Hud.Brain` H B)
  (`UserWidget.AddToViewport` H 0)
  (set `self.Hud` H)
  (`Controller.SetIgnoreMoveInput` {PC} true)
  (`Controller.SetIgnoreLookInput` {PC} true)
  (set `self.Stage` 1))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind Dt (`KismetMathLibrary.FMin` DeltaSeconds 0.1))
  (if (== (`self.Stage`) 1)
    (`self.Arrive` Dt)
    (elif (== (`self.Stage`) 2)
      (`self.Watch` Dt))))
(event `Arrive`
  (params (Dt :type Float))
  (set `self.Age` (+ (`self.Age`) Dt))
  (bind Who (`self.GetOwningPawn`))
  (if {IV('Who')}
    (if (not (`self.Chosen`))
      (set `self.Chosen` true)
      (`self.Choose`))
    (if (and (`self.HasGoal`) (not (`self.Found`)))
      (`self.Stand`))
    (if (and (not (`self.Sent`)) (> (`self.Age`) 0.35))
      (set `self.Sent` true)
      (bind (Dy Dk) (cast `{DAY}` (`GameplayStatics.GetActorOfClass` :`ActorClass` "{DAY}.BP_DayTime_C") :!pure true))
      (if Dk
        (set `self.Day` Dy)
        (set `{U}/WBP_Hud.Day` (`self.Hud`) Dy))
      (`{BR}.ApplyAll` {BRN} {SGN}){OWN})
    (bind (Sq Sk) (cast `{SQR}` (`GameplayStatics.GetActorOfClass` :`ActorClass` "{SQR}.BP_Squares_C") :!pure true))
    (if (or (and (and (> (`self.Age`) 3.0) (or (not Sk) (`{SQR}.Ready` Sq))) (or (`self.Found`) (not (`self.HasGoal`)))) (> (`self.Age`) 20.0))
      (set `self.Stage` 2)
      (bind (Ch Ck) (cast `Character` Who :!pure true))
      (if (and Ck (`self.HasGoal`))
        (`CharacterMovementComponent.SetMovementMode` :`self` (`Character.CharacterMovement` Ch) :`NewMovementMode` "MOVE_Walking"))
      (`Controller.SetIgnoreMoveInput` {PC} false)
      (`Controller.SetIgnoreLookInput` {PC} false)
      (`self.Play`)
      (`{U}/WBP_Loading.FadeOut` (`self.Loading`))
      (`{U}/WBP_Hud.Begin` (`self.Hud`)))
    (else
      (if (> (`self.Age`) 25.0)
        (set `self.Stage` 2)
        (`self.Play`)
        (`{U}/WBP_Loading.FadeOut` (`self.Loading`))))))
(event `Choose`
  (bind Go (`{SG}.GoTo` {SGN}))
  (if (`KismetArrayLibrary.Array_IsValidIndex` (`self.PlaceAt`) Go)
    (set `self.HasGoal` true)
    (set `self.Goal` (`KismetArrayLibrary.Array_Get` (`self.PlaceAt`) Go))
    (set `self.GoalYaw` (`KismetArrayLibrary.Array_Get` (`self.PlaceYaw`) Go))
    (elif (and (== Go -2) (`{SG}.HasPlace` {SGN}))
      (set `self.HasGoal` true)
      (set `self.Goal` (- (`{SG}.LastPlace` {SGN}) (0 0 92)))
      (set `self.GoalYaw` (`{SG}.LastYaw` {SGN}))))
  (set `{SG}.GoTo` {SGN} -1)
  (`{BR}.Keep` {BRN})
  (if (`self.HasGoal`)
    (bind Me (`self.GetOwningPawn`))
    (bind (C1 K1) (cast `Character` Me :!pure true))
    (if K1
      (`CharacterMovementComponent.DisableMovement` (`Character.CharacterMovement` C1)))
    (bind Mv (`Actor.K2_SetActorLocation` :`self` Me :`NewLocation` (+ (`self.Goal`) (0 0 98)) :`bSweep` false :`bTeleport` true))
    (bind Rt (`Actor.K2_SetActorRotation` :`self` Me :`NewRotation` (`KismetMathLibrary.MakeRotator` :`Roll` 0.0 :`Pitch` 0.0 :`Yaw` (`self.GoalYaw`)) :`bTeleportPhysics` true))
    (`Controller.SetControlRotation` {PC} (`KismetMathLibrary.MakeRotator` :`Roll` 0.0 :`Pitch` -3.0 :`Yaw` (`self.GoalYaw`)))))
(event `Stand`
  (bind Me (`self.GetOwningPawn`))
  (bind (Hit Down) (`KismetSystemLibrary.LineTraceSingle` :`Start` (+ (`self.Goal`) (0 0 150)) :`End` (- (`self.Goal`) (0 0 700)) :`TraceChannel` "TraceTypeQuery1" :`bTraceComplex` true :`ActorsToIgnore` (`|MakeArray` Me) :`bIgnoreSelf` true))
  (if Down
    (bind (b1 b2 b3 b4 Spot) (`GameplayStatics.BreakHitResult` Hit))
    (bind Mv (`Actor.K2_SetActorLocation` :`self` Me :`NewLocation` (+ Spot (0 0 94)) :`bSweep` false :`bTeleport` true))
    (set `self.Found` true)))
(event `Watch`
  (params (Dt :type Float))
  (if (< (`self.FreshN`) 4)
    (set `self.FreshT` (+ (`self.FreshT`) Dt))
    (if (and (== (`self.FreshN`) 0) (> (`self.FreshT`) 1.6))
      (set `self.FreshN` 1)
      {CMD('r.Shadow.Virtual.Cache 0')}
      (elif (and (== (`self.FreshN`) 1) (> (`self.FreshT`) 1.7))
        (set `self.FreshN` 2)
        {CMD('r.Shadow.Virtual.Cache 1')}
        (elif (and (== (`self.FreshN`) 2) (> (`self.FreshT`) 7.0))
          (set `self.FreshN` 3)
          {CMD('r.Shadow.Virtual.Cache 0')}
          (elif (and (== (`self.FreshN`) 3) (> (`self.FreshT`) 7.1))
            (set `self.FreshN` 4)
            {CMD('r.Shadow.Virtual.Cache 1')})))))
  (if (== (`self.Open`) "")
    (set `self.SaveT` (+ (`self.SaveT`) Dt))
    (if (> (`self.SaveT`) 20.0)
      (set `self.SaveT` 0.0)
      (`self.Remember`))
    (if {IV('(`self.Day`)')}
      (if (!= (`{DAY}.Mode` (`self.Day`)) (`{SG}.TimeOfDay` {SGN}))
        (set `{SG}.TimeOfDay` {SGN} (`{DAY}.Mode` (`self.Day`))))))
  (set `self.SizeT` (+ (`self.SizeT`) Dt))
  (if (> (`self.SizeT`) 1.0)
    (set `self.SizeT` 0.0){WHEEL}
    (bind Vs (`WidgetLayoutLibrary.GetViewportSize`))
    (if (`KismetMathLibrary.NotEqual_Vector2DVector2D` Vs (`{BR}.Size` {BRN}) 1.0)
      (`{BR}.DoGraphics` {BRN} {SGN}))))
(event `Remember`
  (if (== (`self.Stage`) 2)
    (bind Me (`self.GetOwningPawn`))
    (bind (C2 K2) (cast `Character` Me :!pure true))
    (if K2
      (if (`NavMovementComponent.IsMovingOnGround` (`Character.CharacterMovement` C2))
        (set `{SG}.LastPlace` {SGN} (`Actor.K2_GetActorLocation` Me))
        (set `{SG}.LastYaw` {SGN} (.yaw (`Controller.GetControlRotation` {PC})))
        (set `{SG}.HasPlace` {SGN} true)))
    (`{BR}.Keep` {BRN})))
(event `Key|Escape` :paused true
  (params (Key))
  (:`Pressed`
    (if (== (`self.Stage`) 2)
      (if (== (`self.Open`) "")
        (`self.Remember`)
        (`self.Go` "Pause")
        (else
          (`self.OnPicked` "Back"))))))
(event `Key|M` :paused true
  (params (Key))
  (:`Pressed`
    (if (== (`self.Stage`) 2)
      (if (== (`self.Open`) "")
        (`self.Go` "Map")
        (elif (== (`self.Open`) "Map")
          (`self.OnPicked` "Back"))))))
(event `Shut`{SHUT(PAGES)}
  (if (== (`self.Open`) "Settings")
    (`{BR}.Keep` {BRN})
    {LIVE('false')})
  (set `self.Open` ""))
(event `Go`
  (params (What :type String))
  (`self.Shut`){SHOW(PAGES)}
  (set `self.Open` What)
  (`{U}/WBP_Hud.Seen` (`self.Hud`) false)
  (bind Ps (`GameplayStatics.SetGamePaused` true))
  {UIMODE}
  (if (== What "Settings")
    {LIVE('true')}))
(event `Play`
  (`self.Shut`)
  (set `self.Under` "")
  (bind Pg (`GameplayStatics.SetGamePaused` false))
  (`WidgetBlueprintLibrary.SetInputMode_GameOnly` :`PlayerController` {PC} :`bFlushInput` true)
  (set `PlayerController.bShowMouseCursor` {PC} false)
  (`{U}/WBP_Hud.Seen` (`self.Hud`) true)
  (bind (Mn Mk) (cast `{MANP}` (`self.GetOwningPawn`) :!pure true))
  (if Mk
    (if (not (`{SG}.RunToggle` {SGN}))
      (set `{MANP}.Running` Mn false))))
(event `OnPicked`
  (params (What :type String))
  (switch `string` What
    (:`Resume`
      (`self.Play`))
    (:`Map`
      (set `self.Under` "Pause")
      (`self.Go` "Map"))
    (:`Settings`
      (set `self.Under` "Pause")
      (`self.Go` "Settings"))
    (:`Back`
      (if (== (`self.Under`) "Pause")
        (set `self.Under` "")
        (`self.Go` "Pause")
        (else
          (`self.Play`))))
    (:`MainMenu`
      (`self.Remember`)
      (`GameplayStatics.OpenLevel` :`LevelName` "{MENU}" :`bAbsolute` true :`Options` "quiet"))
    (:`Quit`
      (`self.Remember`)
      (`KismetSystemLibrary.QuitGame` :`SpecificPlayer` {PC} :`QuitPreference` "Quit"))))
(event `self.ReceiveEndPlay`
  (params (EndPlayReason))
  (if {IV(BRN)}
    (if {IV(SGN)}
      (`self.Remember`))))
''',PlaceAt=[unreal.Vector(q['x']*100,-q['y']*100,q['z']*100) for q in P],PlaceYaw=[float(q['yaw']) for q in P])
# ---------------------------------------------------------------- the menu level
MP=(('Places','WBP_Places','PPlaces'),)+PAGES[2:]
X=await hud('BP_MenuScreen',dict({k:v for k,v in BASE.items() if k not in('PPause','PMap')},PPlaces=O_('WBP_Places'),Main=O_('WBP_MainMenu'),Music='AudioComponent Object Reference',City='Object Object Reference',Busy='Boolean'),f'''
(event `self.ReceiveBeginPlay`
  (set `self.PC` (`self.GetOwningPlayerController`))
  (`self.EnableInput` {PC})
  {CMD('DisableAllScreenMessages')}
  (bind B (`|SpawnActorFromClass` :`Class` "{BR}.BP_SettingsApply_C" :`SpawnTransform` (`self.GetTransform`) :`CollisionHandlingOverride` "AlwaysSpawn"))
  (set `self.Brain` B)
  (`{BR}.Fetch` B)
  (`{BR}.ApplyAll` B (`{BR}.SG` B))
  (bind M (`|CreateWidget` :`Class` "{U}/WBP_MainMenu.WBP_MainMenu_C" :`OwningPlayer` {PC}))
  (set `{U}/WBP_MainMenu.Brain` M B)
  (add `{U}/WBP_MainMenu.Picked` M (`|CreateDelegate` :!event `OnPicked`))
  (`UserWidget.AddToViewport` M 0)
  (set `self.Main` M)
  (set `self.Top` M)
  {UIMODE}
  (set `self.Music` (`GameplayStatics.SpawnSound2D` :`Sound` "{U}/S_MG_Music.S_MG_Music" :`VolumeMultiplier` 1.0))
  (`AudioComponent.FadeIn` :`self` (`self.Music`) :`FadeInDuration` 3.0 :`FadeVolumeLevel` 1.0))
(event `Key|Escape`
  (params (Key))
  (:`Pressed`
    (if (and (!= (`self.Open`) "") (not (`self.Busy`)))
      (`self.OnPicked` "Back"))))
(event `Shut`{SHUT(MP)}
  (set `self.Open` ""))
(event `Go`
  (params (What :type String))
  (`self.Shut`)
  (`{U}/WBP_MainMenu.Hide` (`self.Main`) true){SHOW(MP)}
  (set `self.Open` What)
  {UIMODE})
(event `OnPicked`
  (params (What :type String))
  (if (not (`self.Busy`))
    (switch `string` What
      (:`Continue`
        (`self.Start` -2))
      (:`NewWalk`
        (`self.Start` -1))
      (:`Places`
        (`self.Go` "Places"))
      (:`Settings`
        (`self.Go` "Settings"))
      (:`Controls`
        (`self.Go` "Controls"))
      (:`Back`
        (`self.Shut`)
        (`{U}/WBP_MainMenu.Hide` (`self.Main`) false)
        (set `self.Top` (`self.Main`))
        {UIMODE})
      (:`Quit`
        (`KismetSystemLibrary.QuitGame` :`SpecificPlayer` {PC} :`QuitPreference` "Quit"))
      (:`Default`
        (if (`KismetStringLibrary.IsNumeric` What)
          (`self.Start` (`KismetStringLibrary.Conv_StringToInt` What)))))))
(event `Start`
  (params (Where :type Integer))
  (set `self.Busy` true)
  (set `{SG}.GoTo` {SGN} Where)
  (`{BR}.Keep` {BRN})
  (bind L (`|CreateWidget` :`Class` "{U}/WBP_Loading.WBP_Loading_C" :`OwningPlayer` {PC}))
  (set `self.Loading` L)
  (`UserWidget.AddToViewport` L 100)
  (set `PlayerController.bShowMouseCursor` {PC} false)
  (if {IV('(`self.Music`)')}
    (`AudioComponent.FadeOut` :`self` (`self.Music`) :`FadeOutDuration` 2.5 :`FadeVolumeLevel` 0.0))
  (`KismetSystemLibrary.Delay` 0.7)
  {CMD('s.AsyncLoadingTimeLimit 26')}
  {CMD('s.AsyncLoadingUseFullTimeLimit 1')}
  {CMD('t.MaxFPS 60')}
  {CMD('r.VSync 0')}
  (`|LoadAsset` "soft:{CITY}.{CITY.rsplit('/',1)[1]}"
    (:`Completed`
      (set `self.City` _object)
      {CMD('s.AsyncLoadingTimeLimit 5')}
      {CMD('Engine.DelayTrimMemoryDuringMapLoadMode 1')}
      (`GameplayStatics.OpenLevel` :`LevelName` "{CITY}" :`bAbsolute` true :`Options` "quiet"))))
''')
R=new_bp('BP_MenuRules',unreal.GameModeBase); d=cdo(R); d.set_editor_property('default_pawn_class',None); d.set_editor_property('hud_class',X.generated_class()); await comp(R); d=cdo(R)
report(menu_hud=str(d.get_editor_property('hud_class')),places=len(P))
