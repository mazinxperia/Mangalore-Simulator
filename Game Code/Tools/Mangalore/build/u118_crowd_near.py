# Unreal: twelve walkers who are always somewhere near you. When one is more than 82 m away he gets a new footpath way (a117_crowd_routes.py) that starts out of your sight 18 to 62 m from you; six at night and in rain. ARGS: nobp, n=12
import unreal,json
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); B='/Game/Mangalore'; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]; O=dict(a.split('=') for a in ARGS if '=' in a); NP=int(O.get('n','18')); J=json.load(open(R+'SourceFiles/Mangalore/crowd_routes.json')); PB='/Game/NorthernSky/Blueprints/BP_Person'; P=B+'/People/BP_CrowdNear'; o={}
X=eal.load_asset(P) if eal.does_asset_exist(P) else None
if not X: f=unreal.BlueprintFactory(); f.set_editor_property('parent_class',unreal.Actor); X=at.create_asset('BP_CrowdNear',B+'/People',unreal.Blueprint,f)
for n,t in dict(Folk='Array of Actor Object Reference',Pts='Array of Vector Structure',Frm='Array of Integer',Cells='Array of Integer',Way='Array of Vector Structure',K='Integer',F='Integer',T='Integer',Rev='Boolean',Last='Array of Vector Structure',Stuck='Array of Integer',RowOf='Array of Integer').items():
    try: await call_tool(BT+'AddVariable',blueprint=X,variableName=n,typeName=t)
    except Exception as e: 'already' in str(e) or 'exist' in str(e) or log.append(n+' '+str(e)[:200])
for n in('Pts','Frm','Cells'):
    try: await call_tool(BT+'SetVariableInstanceEditable',blueprint=X,variableName=n,bInstanceEditable=True)
    except Exception as e: log.append(str(e)[:100])
M=f'"{B}/Materials/MPC_MG.MPC_MG"'; NUM=lambda n:f'(`KismetMaterialLibrary.GetScalarParameterValue` :`Collection` {M} :`ParameterName` "{n}")'; G=lambda a,i:f'(`KismetArrayLibrary.Array_Get` (`self.{a}`) {i})'; SI=lambda a,b,c:f'(`KismetMathLibrary.SelectInt` {a} {b} {c})'; ST=lambda a,v:f'(`KismetArrayLibrary.Array_Set` (`self.{a}`) (`self.K`) {v} false)'; OFF,CE,GN=float(J['off']),float(J['cell']),J['G']
D=f'''
(event `self.ReceiveBeginPlay`
  (`self.SetActorTickInterval` 0.06)
  (`KismetSystemLibrary.Delay` 1.5)
  (bind All (`GameplayStatics.GetAllActorsWithTag` :`Tag` "Crowd"))
  (for a All
    (`KismetArrayLibrary.Array_Add` (`self.Last`) (0 0 0))
    (`KismetArrayLibrary.Array_Add` (`self.Stuck`) 9)
    (`KismetArrayLibrary.Array_Add` (`self.RowOf`) -1)
    (for b All
      (`PrimitiveComponent.IgnoreActorWhenMoving` :`self` (`Actor.GetComponentByClass` a "/Script/Engine.CapsuleComponent") :`Actor` b :`bShouldIgnore` true)))
  (set `self.Folk` All))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind N (`KismetArrayLibrary.Array_Length` (`self.Folk`)))
  (if (> N 0)
    (set `self.K` (mod (+ (`self.K`) 1) N))
    (bind Who {G('Folk','(`self.K`)')})
    (bind M (`PlayerCameraManager.GetCameraLocation` (`GameplayStatics.GetPlayerCameraManager` 0)))
    (bind Here (`Actor.K2_GetActorLocation` Who))
    (bind Eye (`KismetMathLibrary.GetForwardVector` (`PlayerCameraManager.GetCameraRotation` (`GameplayStatics.GetPlayerCameraManager` 0))))
    (bind Far (`KismetMathLibrary.VSizeXY` (- Here M)))
    (bind InView (> (`KismetMathLibrary.Dot_VectorVector` (`KismetMathLibrary.Normal` (- Here M)) Eye) 0.3))
    (bind Moved (`KismetMathLibrary.VSizeXY` (- Here {G('Last','(`self.K`)')})))
    (set `self.F` {SI('0','(+ '+G('Stuck','(`self.K`)')+' 1)','(> Moved 40.0)')})
    {ST('Last','Here')}
    {ST('Stuck','(`self.F`)')}
    (bind Lost (or (> Far 8800.0) (or (and (> Far 5500.0) (not InView)) (and (> (`self.F`) 7) (or (not InView) (> Far 4500.0))))))
    (bind Most {SI('6','64',f"(> (+ {NUM('Night')} {NUM('Rain')}) 0.6)")})
    (if Lost
      (if (>= (`self.K`) Most)
        (`Actor.SetActorHiddenInGame` :`self` Who :`bNewHidden` true)
        (else
          (bind Cx (+ (`KismetMathLibrary.FFloor` (/ (+ (.x M) {OFF}) {CE})) (`KismetMathLibrary.RandomIntegerInRange` -1 1)))
          (bind Cy (+ (`KismetMathLibrary.FFloor` (/ (- {OFF} (.y M)) {CE})) (`KismetMathLibrary.RandomIntegerInRange` -1 1)))
          (if (and (and (> Cx 0) (> Cy 0)) (and (< Cx {GN-1}) (< Cy {GN-1})))
            (bind C (+ (* Cy {GN}) Cx))
            (bind A {G('Cells','C')})
            (bind Bn {G('Cells','(+ C 1)')})
            (if (> Bn A)
              (bind Rw (`KismetMathLibrary.RandomIntegerInRange` :`Min` A :`Max` (- Bn 1) :!pure false))
              (set `self.F` {G('Frm','Rw')})
              (set `self.T` {G('Frm','(+ Rw 1)')})
              (set `self.Rev` (`KismetMathLibrary.RandomBool`))
              (bind S {G('Pts',SI('(- (`self.T`) 1)','(`self.F`)','(`self.Rev`)'))})
              (bind V (- S M))
              (bind L (`KismetMathLibrary.VSizeXY` V))
              (bind Seen (> (`KismetMathLibrary.Dot_VectorVector` (`KismetMathLibrary.Normal` V) Eye) 0.3))
              (bind (Pb Pk) (cast `{PB}` Who :!pure true))
              (if (and (and Pk (not (`KismetArrayLibrary.Array_Contains` (`self.RowOf`) Rw))) (and (> L (`KismetMathLibrary.SelectFloat` 6500.0 1500.0 Seen)) (< L 8300.0)))
                {ST('RowOf','Rw')}
                {ST('Stuck','0')}
                {ST('Last','(0 0 0)')}
                (`KismetArrayLibrary.Array_Clear` (`self.Way`))
                (for i (range (- (`self.T`) (`self.F`)))
                  (`KismetArrayLibrary.Array_Add` (`self.Way`) {G('Pts',SI('(- (- (`self.T`) 1) i)','(+ (`self.F`) i)','(`self.Rev`)'))}))
                (for j (range (- (- (`self.T`) (`self.F`)) 2))
                  (`KismetArrayLibrary.Array_Add` (`self.Way`) {G('Pts',SI('(+ (`self.F`) (+ j 1))','(- (- (`self.T`) 2) j)','(`self.Rev`)'))}))
                (set `{PB}.Route` Pb (`self.Way`))
                (set `{PB}.Idx` Pb 1)
                (set `{PB}.Wait` Pb 0.0)
                (set `{PB}.Going` Pb 0)
                (`Actor.K2_SetActorLocation` :`self` Who :`NewLocation` S :`bSweep` false :`bTeleport` true)
                (`Actor.SetActorHiddenInGame` :`self` Who :`bNewHidden` false)))))))))
'''
if 'nobp' not in ARGS:
    try: await call_tool(DS+'Write',assetPath=X.get_path_name(),dsl=D)
    except Exception as e: log.append('write '+str(e)[:2400])
    try: r=await call_tool(BT+'CompileBlueprint',blueprint=X); str(r) not in('None','[]','{}','') and log.append('compile said '+str(r)[:900])
    except Exception as e: log.append('compile '+str(e)[:900])
    eal.save_loaded_asset(X,False)
if log: raise RuntimeError(' | '.join(log)[:3000])
[eas.destroy_actor(a) for a in list(eas.get_all_level_actors()) if a.get_actor_label().startswith(('MG_CrowdNear','PEOPLE_CROWD'))]
a=eas.spawn_actor_from_class(X.generated_class(),unreal.Vector(0,0,0)); a.set_actor_label('MG_CrowdNear'); a.set_folder_path('Mangalore/People'); a.set_editor_property('Pts',[unreal.Vector(*p) for p in J['pts']]); a.set_editor_property('Frm',J['frm']); a.set_editor_property('Cells',J['cells'])
W=[x for x in eas.get_all_level_actors() if x.get_actor_label().startswith('PEOPLE_MG') and len(x.get_editor_property('route'))>2]; W.sort(key=lambda x:x.get_actor_label()); step=max(1,len(W)//NP); n=0; O_=[]
for x in W[::step][:NP]:
    y=eas.duplicate_actor(x,None,unreal.Vector(0,0,0)); y.set_actor_label(f'PEOPLE_CROWD {n:02d}'); y.set_folder_path('Mangalore/People'); y.set_editor_property('tags',list(y.get_editor_property('tags'))+['Crowd']); y.set_editor_property('idx',int(n%3)+1); O_.append(x.get_actor_label()); n+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); o.update(ways=len(J['frm'])-1,points=len(J['pts']),folk=n,copies_of=O_[:12],log=log[:6]); json.dumps(o)
