# Unreal: at night the lamps near you give real light (second version of u45_night_lamps.py). Every group has a list of places (inst/nl_*.bin, a102_lamps_better.py) and a few real lights. The nearest places win (a little more what you look at, 15 percent more what burns already), a light fades out, moves, fades in. Strength follows the number Pool, so bulb, pool and far light always agree.
import unreal,json,array
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); B='/Game/Mangalore'; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary; BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]
def add(a,cls): h=sds.k2_gather_subobject_data_for_instance(a)[0]; p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',h); p.set_editor_property('new_class',cls); nh,_=sds.add_new_subobject(p); return SF.get_object(SF.get_data(nh))
P=B+'/Player/BP_LampGroup'; X=eal.load_asset(P)
for n,t in dict(Radius='Float',Strength='Float',Flicker='Boolean',Lit='Boolean',Acc='Float',Near='Float',Lights='Array of LocalLightComponent Object Reference',Places='InstancedStaticMeshComponent Object Reference',Slots='Array of Integer',Lvl='Array of Float',Str='Array of Float',Hold='Array of Boolean',Queue='Array of Integer',Keys='Array of Float',Sorted='Array of Float',Last='Float').items():
    try: await call_tool(BT+'AddVariable',blueprint=X,variableName=n,typeName=t)
    except Exception as e: 'already' in str(e) or 'exist' in str(e) or log.append(str(e)[:200])
M=f'"{B}/Materials/MPC_MG.MPC_MG"'; G_=lambda a,i:f'(`KismetArrayLibrary.Array_Get` (`self.{a}`) {i})'; SET=lambda a,i,v:f'(`KismetArrayLibrary.Array_Set` (`self.{a}`) {i} {v} false)'; ADD=lambda a,v:f'(`KismetArrayLibrary.Array_Add` (`self.{a}`) {v})'; LEN=lambda a:f'(`KismetArrayLibrary.Array_Length` (`self.{a}`))'
D=f'''
(event `self.ReceiveBeginPlay`
  (set `self.Lights` (`self.K2_GetComponentsByClass` "/Script/Engine.LocalLightComponent"))
  (set `self.Places` (`self.GetComponentByClass` "/Script/Engine.InstancedStaticMeshComponent"))
  (for l (`self.Lights`)
    {ADD('Slots','-1')}
    {ADD('Lvl','0.0')}
    {ADD('Str','1.0')}
    {ADD('Hold','false')}
    (`SceneComponent.SetVisibility` :`self` l :`bNewVisibility` false)))
(event `Search`
  (bind Cam (`GameplayStatics.GetPlayerCameraManager` 0))
  (bind Eye (`PlayerCameraManager.GetCameraLocation` Cam))
  (bind Fwd (`KismetMathLibrary.GetForwardVector` (`PlayerCameraManager.GetCameraRotation` Cam)))
  (bind Found (`InstancedStaticMeshComponent.GetInstancesOverlappingSphere` :`self` (`self.Places`) :`Center` (+ Eye (* Fwd (* (`self.Radius`) 0.3))) :`Radius` (`self.Radius`) :`bSphereInWorldSpace` true :!pure false))
  (`KismetArrayLibrary.Array_Clear` (`self.Keys`))
  (`KismetArrayLibrary.Array_Clear` (`self.Sorted`))
  (`KismetArrayLibrary.Array_Clear` (`self.Queue`))
  (for k Found
    (bind (Tr Ok) (`InstancedStaticMeshComponent.GetInstanceTransform` :`self` (`self.Places`) :`InstanceIndex` k :`bWorldSpace` true :!pure false))
    (bind To (- (.location Tr) Eye))
    (bind Key0 (- (`KismetMathLibrary.VSize` To) (* 300.0 (`KismetMathLibrary.Dot_VectorVector` (`KismetMathLibrary.Normal` To) Fwd))))
    (bind Key (* Key0 (`KismetMathLibrary.SelectFloat` 0.85 1.0 (`KismetArrayLibrary.Array_Contains` (`self.Slots`) k))))
    {ADD('Keys','Key')}
    {ADD('Sorted','Key')})
  (set `self.Last` 1000000000.0)
  (if (> {LEN('Sorted')} {LEN('Lights')})
    (`KismetArrayLibrary.SortFloatArray` (`self.Sorted`))
    (set `self.Last` {G_('Sorted','(- '+LEN('Lights')+' 1)')}))
  (for (l j) (`self.Lights`)
    {SET('Hold','j','false')})
  (for (q i) Found
    (if (<= {G_('Keys','i')} (`self.Last`))
      (bind S (`KismetArrayLibrary.Array_Find` (`self.Slots`) q :!pure false))
      (if (>= S 0)
        {SET('Hold','S','true')}
        (else
          {ADD('Queue','q')})))))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind W (`KismetMaterialLibrary.GetScalarParameterValue` :`Collection` {M} :`ParameterName` "Pool"))
  (if (> W 0.004)
    (set `self.Lit` true)
    (set `self.Acc` (+ (`self.Acc`) DeltaSeconds))
    (bind T (`KismetSystemLibrary.GetGameTimeInSeconds`))
    (bind F (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.SelectFloat` 1.0 (`KismetMathLibrary.SelectFloat` 0.08 0.75 (> (`KismetMathLibrary.Sin` (* T 61.0)) 0.1)) (> (+ (`KismetMathLibrary.Sin` (* T 1.7)) (* 0.8 (`KismetMathLibrary.Sin` (* T 4.3)))) -0.35)) 1.0 (`self.Flicker`)))
    (if (`self.Flicker`)
      (`KismetMaterialLibrary.SetScalarParameterValue` :`Collection` {M} :`ParameterName` "Flick" :`ParameterValue` F))
    (if (> (`self.Acc`) 0.35)
      (set `self.Acc` 0.0)
      (`self.Search`)
      (if (> (`self.Near`) 1.0)
        (for (c h) (`self.Lights`)
          (bind Dn (`KismetMathLibrary.Vector_Distance` (`SceneComponent.K2_GetComponentLocation` :`self` c) (`PlayerCameraManager.GetCameraLocation` (`GameplayStatics.GetPlayerCameraManager` 0))))
          (if (< Dn (`self.Near`))
            (`LightComponent.SetCastShadows` :`self` c :`bNewValue` true)
            (else
              (if (> Dn (* (`self.Near`) 1.25))
                (`LightComponent.SetCastShadows` :`self` c :`bNewValue` false)))))))
    (for (l j) (`self.Lights`)
      (bind Lv {G_('Lvl','j')})
      (bind Sl {G_('Slots','j')})
      (if (and (>= Sl 0) {G_('Hold','j')})
        {SET('Lvl','j','(`KismetMathLibrary.FMin` 1.0 (+ Lv (* DeltaSeconds 3.5)))')}
        (else
          {SET('Lvl','j','(`KismetMathLibrary.FMax` 0.0 (- Lv (* DeltaSeconds 3.5)))')}
          (if (<= Lv 0.0)
            (if (> {LEN('Queue')} 0)
              (bind Nx {G_('Queue','0')})
              (bind (Tn On) (`InstancedStaticMeshComponent.GetInstanceTransform` :`self` (`self.Places`) :`InstanceIndex` Nx :`bWorldSpace` true :!pure false))
              {SET('Slots','j','Nx')}
              {SET('Hold','j','true')}
              {SET('Str','j','(* 20.0 (.x (.scale Tn)))')}
              {SET('Lvl','j','0.02')}
              (`KismetArrayLibrary.Array_Remove` (`self.Queue`) 0)
              (`SceneComponent.K2_SetWorldLocation` :`self` l :`NewLocation` (.location Tn) :`bSweep` false :`bTeleport` false)
              (`SceneComponent.SetVisibility` :`self` l :`bNewVisibility` true)
              (else
                (if (>= Sl 0)
                  {SET('Slots','j','-1')}
                  (`SceneComponent.SetVisibility` :`self` l :`bNewVisibility` false)))))))
      (if (>= Sl 0)
        (`LightComponent.SetIntensity` :`self` l :`NewIntensity` (* (* (`self.Strength`) (* W F)) (* {G_('Str','j')} (* {G_('Lvl','j')} {G_('Lvl','j')}))))))
    (else
      (if (`self.Lit`)
        (set `self.Lit` false)
        (for (e y) (`self.Lights`)
          {SET('Slots','y','-1')}
          {SET('Lvl','y','0.0')}
          {SET('Hold','y','false')}
          (`SceneComponent.SetVisibility` :`self` e :`bNewVisibility` false))))))
'''
try: await call_tool(DS+'Write',assetPath=X.get_path_name(),dsl=D)
except Exception as e: log.append('write '+str(e)[:2400])
try: r=await call_tool(BT+'CompileBlueprint',blueprint=X); str(r) not in('None','[]','{}','') and log.append('compile said '+str(r)[:900])
except Exception as e: log.append('compile '+str(e)[:900])
eal.save_loaded_asset(X,False); gc=X.generated_class(); [eas.destroy_actor(a) for a in list(eas.get_all_level_actors()) if a.get_actor_label().startswith('MG_Lamps_')]; cube=eal.load_asset('/Engine/BasicShapes/Cube'); C=unreal.Color; n=0
#        how many, reach of the search (cm), strength (candela), reach of the light, cone (0 = all round), warmth in Kelvin, size of the lamp, shadows inside this distance
G=dict(led=(24,7600,320.,2300,68,5200.,9,2800.),sod=(20,7600,320.,2300,68,2150.,9,2800.),flick=(2,6600,170.,2200,77,5600.,9,0.),shop=(16,3000,17.,850,0,4300.,14,520.),porch=(10,2600,8.,680,0,2800.,5,420.),area=(12,5200,140.,1500,80,5200.,16,2200.))
for i,(k,(cnt,rad,cd,reach,cone,kel,size,near)) in enumerate(G.items()):
    a=eas.spawn_actor_from_class(gc,unreal.Vector(0,0,0)); a.set_actor_label('MG_Lamps_'+k); a.set_folder_path('Mangalore/Light')
    for q,v in dict(Radius=float(rad),Strength=cd,Flicker=k=='flick',Acc=.055*i,Near=near).items(): a.set_editor_property(q,v)
    c=add(a,unreal.InstancedStaticMeshComponent); c.set_static_mesh(cube); c.set_editor_property('visible',False); c.set_editor_property('hidden_in_game',True); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_cast_shadow(False); c.set_editor_property('can_ever_affect_navigation',False)
    b=array.array('f'); f=open(R+f'SourceFiles/Mangalore/inst/nl_{k}.bin','rb').read(); b.frombytes(f); c.add_instances([unreal.Transform(unreal.Vector(b[o],b[o+1],b[o+2]),unreal.Rotator(0,0,0),unreal.Vector(.05*b[o+7],.05,.05)) for o in range(0,len(b),10)],False,True)
    for j in range(cnt):
        l=add(a,unreal.SpotLightComponent if cone else unreal.PointLightComponent); l.set_mobility(unreal.ComponentMobility.MOVABLE); p=dict(intensity_units=unreal.LightUnits.CANDELAS,intensity=cd,attenuation_radius=float(reach),light_color=C(r=255,g=255,b=255),use_temperature=True,temperature=kel,cast_shadows=False,source_radius=float(size),max_draw_distance=rad*1.25,max_distance_fade_range=rad*.3,volumetric_scattering_intensity=1. if cone else .4,contact_shadow_length=.03 if near else 0.,visible=False)
        if cone: p.update(outer_cone_angle=float(cone),inner_cone_angle=cone*.25); l.set_editor_property('relative_rotation',unreal.Rotator(0,-90,0))
        for q,v in p.items(): l.set_editor_property(q,v)
        n+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(problems=log,lights=n))
