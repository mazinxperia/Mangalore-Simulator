# Unreal: the lamps of NorthernSky (compound, lobby, lift, flat, clubhouse) throw real shadows when you are near them. BP_LampShadow looks at some lamps every frame and switches the shadow of a lamp on inside Near metres and off outside. Run in both levels.
import unreal,json
P='/Game/NorthernSky/Blueprints/BP_LampShadow'; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]
if not eal.does_asset_exist(P): f=unreal.BlueprintFactory(); f.set_editor_property('parent_class',unreal.Actor); at.create_asset('BP_LampShadow',P.rsplit('/',1)[0],unreal.Blueprint,f)
X=eal.load_asset(P)
for n,t in dict(Lamps='Array of LocalLightComponent Object Reference',On='Array of Boolean',At='Integer',Count='Integer').items():
    try: await call_tool(BT+'AddVariable',blueprint=X,variableName=n,typeName=t)
    except Exception as e: 'already' in str(e) or 'exist' in str(e) or log.append(str(e)[:200])
D='''
(event `self.ReceiveBeginPlay`
  (bind Found (`GameplayStatics.GetAllActorsWithTag` :`Tag` "Lamp"))
  (for a Found
    (bind c (`Actor.GetComponentByClass` :`self` a :`ComponentClass` "/Script/Engine.LocalLightComponent"))
    (if (`KismetSystemLibrary.IsValid` c)
      (`KismetArrayLibrary.Array_Add` (`self.Lamps`) c)
      (`KismetArrayLibrary.Array_Add` (`self.On`) false)))
  (set `self.Count` (`KismetArrayLibrary.Array_Length` (`self.Lamps`))))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (if (> (`self.Count`) 0)
    (bind Eye (`PlayerCameraManager.GetCameraLocation` (`GameplayStatics.GetPlayerCameraManager` 0)))
    (for i (range 40)
      (set `self.At` (mod (+ (`self.At`) 1) (`self.Count`)))
      (bind c (`KismetArrayLibrary.Array_Get` (`self.Lamps`) (`self.At`)))
      (bind d (`KismetMathLibrary.Vector_Distance` Eye (`SceneComponent.K2_GetComponentLocation` :`self` c)))
      (bind was (`KismetArrayLibrary.Array_Get` (`self.On`) (`self.At`)))
      (if (and (not was) (< d 1000.0))
        (`KismetArrayLibrary.Array_Set` (`self.On`) (`self.At`) true false)
        (`LightComponent.SetCastShadows` :`self` c :`bNewValue` true)
        (elif (and was (> d 1300.0))
          (`KismetArrayLibrary.Array_Set` (`self.On`) (`self.At`) false false)
          (`LightComponent.SetCastShadows` :`self` c :`bNewValue` false))))))
'''
try: await call_tool(DS+'Write',assetPath=X.get_path_name(),dsl=D)
except Exception as e: log.append('write '+str(e)[:1500])
try: await call_tool(BT+'CompileBlueprint',blueprint=X)
except Exception as e: log.append('compile '+str(e)[:900])
eal.save_loaded_asset(X,False); n=0
for a in list(eas.get_all_level_actors()):
    l=a.get_actor_label()
    if l=='GAME_LampShadow': eas.destroy_actor(a); continue
    if l.startswith('LAMP_') and isinstance(a,unreal.Light): a.set_editor_property('tags',['Lamp']); n+=1
if n: a=eas.spawn_actor_from_class(X.generated_class(),unreal.Vector(0,0,0)); a.set_actor_label('GAME_LampShadow'); a.set_folder_path('Lights'); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
json.dumps(dict(problems=log,lamps=n))
