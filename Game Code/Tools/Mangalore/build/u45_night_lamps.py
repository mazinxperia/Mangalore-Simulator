# Unreal: at night the lamps near you give real light. Every group (white street lamps, orange ones, flickering ones, shops, porches, pumps and stations) has a list of places (SourceFiles/Mangalore/inst/nl_*.bin, drawn never) and a few real lights that always sit at the nearest places. BP_LampGroup does it.
import unreal,json,array
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); B='/Game/Mangalore'; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary; BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]; O=dict(a.split('=') for a in ARGS if '=' in a); SH=O.get('shadow','near')
def add(a,cls): h=sds.k2_gather_subobject_data_for_instance(a)[0]; p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',h); p.set_editor_property('new_class',cls); nh,_=sds.add_new_subobject(p); return SF.get_object(SF.get_data(nh))
P=B+'/Player/BP_LampGroup'
if not eal.does_asset_exist(P): f=unreal.BlueprintFactory(); f.set_editor_property('parent_class',unreal.Actor); at.create_asset('BP_LampGroup',B+'/Player',unreal.Blueprint,f)
X=eal.load_asset(P)
for n,t in dict(Radius='Float',Strength='Float',Flicker='Boolean',Lit='Boolean',Acc='Float',Near='Float',Lights='Array of LocalLightComponent Object Reference',Places='InstancedStaticMeshComponent Object Reference',Slots='Array of Integer').items():
    try: await call_tool(BT+'AddVariable',blueprint=X,variableName=n,typeName=t)
    except Exception as e: 'already' in str(e) or 'exist' in str(e) or log.append(str(e)[:200])
    if n in('Radius','Strength','Flicker','Acc','Near'):
        try: await call_tool(BT+'SetVariableInstanceEditable',blueprint=X,variableName=n,bInstanceEditable=True)
        except Exception as e: log.append(str(e)[:100])
M=f'"{B}/Materials/MPC_MG.MPC_MG"'
D=f'''
(event `self.ReceiveBeginPlay`
  (set `self.Lights` (`self.K2_GetComponentsByClass` "/Script/Engine.LocalLightComponent"))
  (set `self.Places` (`self.GetComponentByClass` "/Script/Engine.InstancedStaticMeshComponent"))
  (for l (`self.Lights`)
    (`KismetArrayLibrary.Array_Add` (`self.Slots`) -1)
    (`SceneComponent.SetVisibility` :`self` l :`bNewVisibility` false)))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind W (`KismetMaterialLibrary.GetScalarParameterValue` :`Collection` {M} :`ParameterName` "Night"))
  (if (> W 0.02)
    (set `self.Lit` true)
    (set `self.Acc` (+ (`self.Acc`) DeltaSeconds))
    (if (`self.Flicker`)
      (bind T (`KismetSystemLibrary.GetGameTimeInSeconds`))
      (bind F (`KismetMathLibrary.SelectFloat` 1.0 (`KismetMathLibrary.SelectFloat` 0.08 0.75 (> (`KismetMathLibrary.Sin` (* T 61.0)) 0.1)) (> (+ (`KismetMathLibrary.Sin` (* T 1.7)) (* 0.8 (`KismetMathLibrary.Sin` (* T 4.3)))) -0.35)))
      (`KismetMaterialLibrary.SetScalarParameterValue` :`Collection` {M} :`ParameterName` "Flick" :`ParameterValue` F)
      (for l (`self.Lights`)
        (`LightComponent.SetIntensity` :`self` l :`NewIntensity` (* (* (`self.Strength`) W) F))))
    (if (> (`self.Acc`) 0.4)
      (set `self.Acc` 0.0)
      (bind Cam (`GameplayStatics.GetPlayerCameraManager` 0))
      (bind Mid (+ (`PlayerCameraManager.GetCameraLocation` Cam) (* (`KismetMathLibrary.GetForwardVector` (`PlayerCameraManager.GetCameraRotation` Cam)) (* (`self.Radius`) 0.35))))
      (bind Found (`InstancedStaticMeshComponent.GetInstancesOverlappingSphere` :`self` (`self.Places`) :`Center` Mid :`Radius` (`self.Radius`) :`bSphereInWorldSpace` true :!pure false))
      (for (l j) (`self.Lights`)
        (if (and (>= (`KismetArrayLibrary.Array_Get` (`self.Slots`) j) 0) (not (`KismetArrayLibrary.Array_Contains` Found (`KismetArrayLibrary.Array_Get` (`self.Slots`) j))))
          (`KismetArrayLibrary.Array_Set` (`self.Slots`) j -1 false)
          (`SceneComponent.SetVisibility` :`self` l :`bNewVisibility` false))
        (if (not (`self.Flicker`))
          (`LightComponent.SetIntensity` :`self` l :`NewIntensity` (* (`self.Strength`) W))))
      (for k Found
        (if (not (`KismetArrayLibrary.Array_Contains` (`self.Slots`) k))
          (bind S (`KismetArrayLibrary.Array_Find` (`self.Slots`) -1 :!pure false))
          (if (>= S 0)
            (`KismetArrayLibrary.Array_Set` (`self.Slots`) S k false)
            (bind (Tr Ok) (`InstancedStaticMeshComponent.GetInstanceTransform` :`self` (`self.Places`) :`InstanceIndex` k :`bWorldSpace` true :!pure false))
            (`SceneComponent.K2_SetWorldLocation` :`self` (`KismetArrayLibrary.Array_Get` (`self.Lights`) S) :`NewLocation` (.location Tr) :`bSweep` false :`bTeleport` false)
            (`SceneComponent.SetVisibility` :`self` (`KismetArrayLibrary.Array_Get` (`self.Lights`) S) :`bNewVisibility` true))))
      (if (> (`self.Near`) 1.0)
        (for (l j) (`self.Lights`)
          (bind D (`KismetMathLibrary.Vector_Distance` (`SceneComponent.K2_GetComponentLocation` :`self` l) (`PlayerCameraManager.GetCameraLocation` Cam)))
          (if (< D (`self.Near`))
            (`LightComponent.SetCastShadows` :`self` l :`bNewValue` true)
            (else
              (if (> D (* (`self.Near`) 1.25))
                (`LightComponent.SetCastShadows` :`self` l :`bNewValue` false)))))))
    (else
      (if (`self.Lit`)
        (set `self.Lit` false)
        (for (l j) (`self.Lights`)
          (`KismetArrayLibrary.Array_Set` (`self.Slots`) j -1 false)
          (`SceneComponent.SetVisibility` :`self` l :`bNewVisibility` false))))))
'''
try: await call_tool(DS+'Write',assetPath=X.get_path_name(),dsl=D)
except Exception as e: log.append('write '+str(e)[:1800])
try: await call_tool(BT+'CompileBlueprint',blueprint=X)
except Exception as e: log.append('compile '+str(e)[:900])
eal.save_loaded_asset(X,False); gc=X.generated_class(); [eas.destroy_actor(a) for a in list(eas.get_all_level_actors()) if a.get_actor_label().startswith('MG_Lamps_')]; cube=eal.load_asset('/Engine/BasicShapes/Cube'); C=unreal.Color; n=0
#        how many, reach of the search (cm), strength (candela), reach of the light, cone (0 = all round), colour, size of the lamp, with shadows
G=dict(led=(26,7800,230.,2400,77,(219,240,255),12,1),sod=(22,7800,210.,2400,77,(255,190,112),12,1),flick=(2,7000,90.,2200,77,(219,240,255),12,0),shop=(16,3600,16.,850,0,(255,238,214),14,0),porch=(14,3200,8.,680,0,(255,206,148),5,0),area=(12,5200,75.,1500,80,(238,246,255),16,1))
for i,(k,(cnt,rad,cd,reach,cone,col,size,sh)) in enumerate(G.items()):
    a=eas.spawn_actor_from_class(gc,unreal.Vector(0,0,0)); a.set_actor_label('MG_Lamps_'+k); a.set_folder_path('Mangalore/Light')
    for q,v in dict(Radius=float(rad),Strength=cd,Flicker=k=='flick',Acc=.06*i,Near=float({'led':3000,'sod':3000,'area':2600}.get(k,0))).items(): a.set_editor_property(q,v)
    c=add(a,unreal.InstancedStaticMeshComponent); c.set_static_mesh(cube); c.set_editor_property('visible',False); c.set_editor_property('hidden_in_game',True); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_cast_shadow(False); c.set_editor_property('can_ever_affect_navigation',False)
    b=array.array('f'); f=open(R+f'SourceFiles/Mangalore/inst/nl_{k}.bin','rb').read(); b.frombytes(f); c.add_instances([unreal.Transform(unreal.Vector(b[o],b[o+1],b[o+2]),unreal.Rotator(0,0,0),unreal.Vector(.05,.05,.05)) for o in range(0,len(b),10)],False,True)
    for j in range(cnt):
        l=add(a,unreal.SpotLightComponent if cone else unreal.PointLightComponent); l.set_mobility(unreal.ComponentMobility.MOVABLE); p=dict(intensity_units=unreal.LightUnits.CANDELAS,intensity=cd,attenuation_radius=float(reach),light_color=C(r=col[0],g=col[1],b=col[2]),cast_shadows=False,source_radius=float(size),max_draw_distance=rad*1.25,max_distance_fade_range=rad*.3,volumetric_scattering_intensity=1. if sh else .4,visible=False)
        if cone: p.update(outer_cone_angle=float(cone),inner_cone_angle=cone*.45); l.set_editor_property('relative_rotation',unreal.Rotator(0,-90,0))
        for q,v in p.items(): l.set_editor_property(q,v)
        n+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(problems=log,lights=n))
