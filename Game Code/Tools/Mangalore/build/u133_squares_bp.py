# Unreal (small level Empty is enough): BP_Squares, the loader of the city squares. It looks five times a second where the player is, loads the squares near him and drops the far ones.
# N squares (small things, drawn up to 180 m) are loaded 240 m before you reach them, M squares (trees, gates, poles, vehicles, up to 480 m) 540 m before; more or less with the setting view distance. New squares get the player's tree and car settings (BP_SettingsCity.NewSquare). The lists come from c2_city_squares.py. Ready = all squares of the start are there (the loading picture waits for it).
import unreal,json
B='/Game/Mangalore/Player'; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]; P=B+'/BP_Squares'
X=eal.load_asset(P) if eal.does_asset_exist(P) else None
if not X: f=unreal.BlueprintFactory(); f.set_editor_property('parent_class',unreal.Actor); X=at.create_asset('BP_Squares',B,unreal.Blueprint,f)
IN,FL,AI,AF='Integer','Float','Array of Integer','Array of Float'
for n,t in dict(Sq='Array of String',Px=AF,Py=AF,Rad=AF,Grid=AI,Lv='Array of LevelStreamingDynamic Object Reference',St=AI,On=AI,X=FL,Y=FL,I=IN,J=IN,N=IN,Ix=IN,Iy=IN,Cx=IN,Cy=IN,Miss=IN,Go='Boolean',Ready='Boolean',Loads=IN,Drops=IN,Half=FL,Vs=FL,Bad=IN).items():
    try: await call_tool(BT+'AddVariable',blueprint=X,variableName=n,typeName=t)
    except Exception as e: 'already' in str(e) or 'exist' in str(e) or log.append(n+' '+str(e)[:200])
for n in('Sq','Px','Py','Rad','Grid','Ready','Loads','Drops','On','Bad'):
    try: await call_tool(BT+'SetVariableInstanceEditable',blueprint=X,variableName=n,bInstanceEditable=True)
    except Exception as e: log.append(str(e)[:100])
G=lambda a,i:f'(`KismetArrayLibrary.Array_Get` (`self.{a}`) {i})'; SET=lambda a,i,v:f'(`KismetArrayLibrary.Array_Set` (`self.{a}`) {i} {v} false)'; LEN=lambda a:f'(`KismetArrayLibrary.Array_Length` (`self.{a}`))'; CMD=lambda c:f'(`KismetSystemLibrary.ExecuteConsoleCommand` :`Command` "{c}")'
GAP=lambda v,p:f'(`KismetMathLibrary.FMax` (- (`KismetMathLibrary.Abs` (- (`self.{v}`) {G(p,"(`self.I`)")})) 200.0) 0.0)'
REACH='(+ (* (`self.Vs`) %s) 60.0)'%G('Rad','(`self.I`)')      # how far its things are drawn (180 or 480 m, times the setting "view distance") + 60 m to load
CITY='/Game/Mangalore/UI/BP_SettingsCity'
DIST=f'(`KismetMathLibrary.Hypotenuse` {GAP("X","Px")} {GAP("Y","Py")})'
FAST='s.LevelStreamingActorsUpdateTimeLimit 25'; CALM='s.LevelStreamingActorsUpdateTimeLimit 2.5'
D=f'''
(event `self.ReceiveBeginPlay`
  (`self.SetActorTickInterval` 0.2)
  (`KismetArrayLibrary.Array_Resize` (`self.Lv`) {LEN('Sq')})
  (`KismetArrayLibrary.Array_Resize` (`self.St`) {LEN('Sq')})
  {CMD(FAST)}
  (`KismetSystemLibrary.Delay` 0.4)
  (set `self.Go` true))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (if (`self.Go`)
    (`self.Step`)))
(event `Step`
  (bind Who (`GameplayStatics.GetPlayerPawn` 0))
  (if (`KismetSystemLibrary.IsValid` Who)
    (bind At (`PlayerCameraManager.GetCameraLocation` (`GameplayStatics.GetPlayerCameraManager` 0)))
    (set `self.X` (* 0.01 (.x At)))
    (set `self.Y` (* -0.01 (.y At)))
    (set `self.Vs` (`KismetMathLibrary.FClamp` (`KismetSystemLibrary.GetConsoleVariableFloatValue` "r.ViewDistanceScale") 0.5 1.4))
    (`self.Drop`)
    (`self.Greet`)
    (`self.Fetch` 0 1)
    (`self.Fetch` 676 2)
    (if (not (`self.Ready`))
      (`self.Look`))))
(event `Drop`
  (set `self.N` {LEN('On')})
  (for k (range (`self.N`))
    (set `self.J` (- (- (`self.N`) 1) k))
    (set `self.I` {G('On','(`self.J`)')})
    (if (> {DIST} (+ {REACH} 90.0))
      (bind Old {G('Lv','(`self.I`)')})
      (if (`KismetSystemLibrary.IsValid` Old)
        (`LevelStreaming.SetIsRequestingUnloadAndRemoval` :`self` Old :`bInIsRequestingUnloadAndRemoval` true))
      {SET('St','(`self.I`)','0')}
      (`KismetArrayLibrary.Array_Remove` (`self.On`) (`self.J`))
      (set `self.Drops` (+ (`self.Drops`) 1)))))
(event `Fetch`
  (params (Base :type Integer) (W :type Integer))
  (set `self.Cx` (`KismetMathLibrary.FFloor` (/ (+ (`self.X`) 5200.0) 400.0)))
  (set `self.Cy` (`KismetMathLibrary.FFloor` (/ (+ (`self.Y`) 5200.0) 400.0)))
  (for a (range (+ (* W 2) 1))
    (for b (range (+ (* W 2) 1))
      (set `self.Ix` (+ (`self.Cx`) (- a W)))
      (set `self.Iy` (+ (`self.Cy`) (- b W)))
      (if (and (and (>= (`self.Ix`) 0) (>= (`self.Iy`) 0)) (and (< (`self.Ix`) 26) (< (`self.Iy`) 26)))
        (set `self.I` {G('Grid','(+ Base (+ (* (`self.Iy`) 26) (`self.Ix`)))')})
        (if (>= (`self.I`) 0)
          (if (== {G('St','(`self.I`)')} 0)
            (if (< {DIST} {REACH})
              (bind (Good Made) (`LevelStreamingDynamic.LoadLevelInstance` :`LevelName` {G('Sq','(`self.I`)')} :`Location` (0 0 0) :`Rotation` (`KismetMathLibrary.MakeRotator` :`Roll` 0.0 :`Pitch` 0.0 :`Yaw` 0.0)))
              {SET('St','(`self.I`)','9')}
              (set `self.Bad` (+ (`self.Bad`) 1))
              (if Good
                {SET('St','(`self.I`)','1')}
                (set `self.Bad` (- (`self.Bad`) 1))
                {SET('Lv','(`self.I`)','Made')}
                (`KismetArrayLibrary.Array_Add` (`self.On`) (`self.I`))
                (set `self.Loads` (+ (`self.Loads`) 1))))))))))
(event `Greet`
  (for g (range {LEN('On')})
    (bind Gi {G('On','g')})
    (if (== {G('St','Gi')} 1)
      (if (`LevelStreaming.IsLevelVisible` {G('Lv','Gi')})
        {SET('St','Gi','2')}
        (bind (Bc Bk) (cast `{CITY}` (`GameplayStatics.GetActorOfClass` :`ActorClass` "{CITY}.BP_SettingsCity_C") :!pure true))
        (if Bk
          (`{CITY}.NewSquare` Bc (`KismetStringLibrary.Conv_StringToName` (`KismetStringLibrary.Right` {G('Sq','Gi')} 7))))))))
(event `Look`
  (set `self.Miss` 0)
  (for q (range {LEN('On')})
    (bind Lq {G('Lv',G('On','q'))})
    (if (not (`LevelStreaming.IsLevelVisible` Lq))
      (set `self.Miss` (+ (`self.Miss`) 1))))
  (if (== (`self.Miss`) 0)
    (set `self.Ready` true)
    {CMD(CALM)}))
'''
try: await call_tool(DS+'Write',assetPath=X.get_path_name(),dsl=D)
except Exception as e: log.append('write '+str(e)[:2600])
try: r=await call_tool(BT+'CompileBlueprint',blueprint=X); str(r) not in('None','[]','{}','') and log.append('compile said '+str(r)[:900])
except Exception as e: log.append('compile '+str(e)[:900])
eal.save_loaded_asset(X,False); json.dumps(dict(log=log[:8],cls=str(X.generated_class().get_path_name())))
