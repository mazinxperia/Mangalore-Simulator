# Unreal: BP_Man gets the new man: clothes with the recorded walk, real face, beard, eyebrows, lashes; he leans into turns, the camera is softer, steps sound like the ground he walks on (road wet or dry, soil, tiles). Everything else (lift, doors, water rule, keys) stays as it was. Used in both levels.
import unreal,json,math
eal=unreal.EditorAssetLibrary; B='/Game/Mangalore/People'; H=B+'/MHC_Man'; M=eal.load_asset('/Game/NorthernSky/Player/BP_Man'); BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]; sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary
def comps(): return {str(SF.get_variable_name(SF.get_data(h))):h for h in sds.k2_gather_subobject_data_for_blueprint(M)}
C=comps(); ob=lambda k:SF.get_object(SF.get_data(C[k])); mesh=next(k for k,h in C.items() if isinstance(SF.get_object(SF.get_data(h)),unreal.SkeletalMeshComponent) and k not in('Face',))
def add(name,cls,parent):
    global C
    if name not in C:
        p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',C[parent]); p.set_editor_property('new_class',cls); p.set_editor_property('blueprint_context',M); h,e=sds.add_new_subobject(p); sds.rename_subobject(h,unreal.Text(name)); C=comps()
    return ob(name)
m=ob(mesh); m.set_editor_property('skeletal_mesh_asset',eal.load_asset(B+'/Clothes/SK_ManClothes')); a=eal.load_asset(B+'/Anims/ABP_Man'); m.set_editor_property('anim_class',a.generated_class()); m.set_editor_property('relative_location',unreal.Vector(0,0,-91.)); m.set_editor_property('relative_rotation',unreal.Rotator(0,0,-90)); m.set_editor_property('override_materials',[])
f=add('Face',unreal.SkeletalMeshComponent,mesh); f.set_editor_property('skeletal_mesh_asset',eal.load_asset(H+'/Face/SKM_MHC_Man_FaceMesh')); f.set_collision_profile_name('NoCollision'); f.set_editor_property('disable_post_process_blueprint',True)
for n,g in(('Beard','Beard_S_Stubble'),('Mustache','Mustache_L_Stubble'),('Brows','Eyebrows_M_Wide'),('Lashes','Eyelashes_L_SlightCurl')):
    if not eal.does_asset_exist(f'{H}/Grooms/{g}'): log.append('no '+g); continue
    q=add(n,unreal.GroomComponent,'Face'); q.set_groom_asset(eal.load_asset(f'{H}/Grooms/{g}')); b=eal.load_asset(f'{H}/Grooms/{g}_Binding'); b and q.set_binding_asset(b); q.set_editor_property('cast_shadow',n=='Beard')
for n,t in dict(LastYaw='Float',Lean='Float',StepsWet='Array of SoundBase Object Reference',StepsDry='Array of SoundBase Object Reference',StepsSoil='Array of SoundBase Object Reference').items():
    try: await call_tool(BT+'AddVariable',blueprint=M,variableName=n,typeName=t)
    except Exception as e: 'already' in str(e) or 'exist' in str(e) or log.append(str(e)[:150])
src=open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build/u30_man_water.py',encoding='utf-8').read(); D=src.split("dsl='''",1)[1].split("''')",1)[0]
D=D.replace('"sg.ShadowQuality 2")','"sg.ShadowQuality 3")\n  (`SkinnedMeshComponent.SetLeaderPoseComponent` :`self` (`self.Face`) :`NewLeaderBoneComponent` (`self.Mesh`) :`bForceUpdate` true)')
i=D.index('(if (> (`self.StepDist`)'); D=D[:i]+'''(if (> (`self.StepDist`) (`KismetMathLibrary.MapRangeClamped` Speed 175.0 480.0 76.0 160.0))
      (set `self.StepDist` 0.0)
      (bind (Hit Down) (`KismetSystemLibrary.LineTraceSingle` :`Start` (`self.K2_GetActorLocation`) :`End` (- (`self.K2_GetActorLocation`) (0 0 150)) :`TraceChannel` "TraceTypeQuery1" :`bTraceComplex` true :`bIgnoreSelf` true))
      (if Down
        (bind (b1 b2 b3 b4 b5 b6 b7 b8 b9 On) (`GameplayStatics.BreakHitResult` Hit))
        (bind R (`KismetMathLibrary.RandomIntegerInRange` 0 5))
        (bind Wet (> (`KismetMaterialLibrary.GetScalarParameterValue` :`Collection` "/Game/Mangalore/Materials/MPC_MG.MPC_MG" :`ParameterName` "Wet") 0.5))
        (`GameplayStatics.PlaySoundAtLocation` :`Sound` (select `bool` (`Actor.ActorHasTag` On "Road")
            :`true` (select `bool` Wet :`true` (`KismetArrayLibrary.Array_Get` (`self.StepsWet`) R) :`false` (`KismetArrayLibrary.Array_Get` (`self.StepsDry`) R))
            :`false` (select `bool` (`Actor.ActorHasTag` On "Soil")
              :`true` (`KismetArrayLibrary.Array_Get` (`self.StepsSoil`) R)
              :`false` (select `bool` (> (`self.Inside`) 0.5) :`true` (`KismetArrayLibrary.Array_Get` (`self.StepsIn`) R) :`false` (`KismetArrayLibrary.Array_Get` (`self.Steps`) R))))
          :`Location` (- (`self.K2_GetActorLocation`) (0 0 88)) :`VolumeMultiplier` (`KismetMathLibrary.MapRangeClamped` Speed 170.0 480.0 0.3 0.62) :`PitchMultiplier` (`KismetMathLibrary.RandomFloatInRange` 0.93 1.07)))))
  (bind Yaw (.yaw (`self.K2_GetActorRotation`)))
  (bind Turn (/ (`KismetMathLibrary.NormalizeAxis` (- Yaw (`self.LastYaw`))) (`KismetMathLibrary.FMax` DeltaSeconds 0.001)))
  (set `self.LastYaw` Yaw)
  (set `self.Lean` (`KismetMathLibrary.FInterpTo` (`self.Lean`) (`KismetMathLibrary.FClamp` (* Turn (* Speed 0.000075)) -7.0 7.0) DeltaSeconds 5.0))
  (`SceneComponent.K2_SetRelativeRotation` :`self` (`self.Mesh`) :`NewRotation` (`KismetMathLibrary.MakeRotator` :`Roll` 0.0 :`Pitch` (`self.Lean`) :`Yaw` -90.0) :`bSweep` false :`bTeleport` false))
'''
try: await call_tool(DS+'Write',assetPath=M.get_path_name(),dsl=D)
except Exception as e: log.append('write '+str(e)[:1800])
at=unreal.AssetToolsHelpers.get_asset_tools(); R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); SD='/Game/Mangalore/Sounds'; T=[]
for k in('WetRoad','DryRoad','Gravel','Tile'):
    for i in range(1,7):
        n=f'Step_{k}_{i}'
        if not eal.does_asset_exist(f'{SD}/{n}') or 'sounds' in ARGS: t=unreal.AssetImportTask(); t.filename=f'{R}SourceFiles/Mangalore/sounds/{n}.wav'; t.destination_path=SD; t.destination_name=n; t.automated=True; t.replace_existing=True; t.save=True; T.append(t)
T and at.import_asset_tasks(T); att=eal.load_asset('/Game/NorthernSky/Sounds/Heard_Steps'); G=lambda k:[eal.load_asset(f'{SD}/Step_{k}_{i}') for i in range(1,7)]
for k in('WetRoad','DryRoad','Gravel','Tile'):
    for x in G(k): x.set_editor_property('attenuation_settings',att); eal.save_loaded_asset(x,False)
try: await call_tool(BT+'CompileBlueprint',blueprint=M)
except Exception as e: log.append('compile '+str(e)[:900])
cdo=unreal.get_default_object(M.generated_class())
for k,v in(('StepsWet','WetRoad'),('StepsDry','DryRoad'),('StepsSoil','Gravel')): cdo.set_editor_property(k,G(v))
mv=cdo.get_editor_property('character_movement')
for k,v in dict(max_acceleration=760.,braking_deceleration_walking=720.,ground_friction=6.,braking_friction_factor=1.,rotation_rate=unreal.Rotator(0,0,300.)).items(): mv.set_editor_property(k,v)
C=comps()
for k,h in C.items():
    c=SF.get_object(SF.get_data(h))
    if isinstance(c,unreal.SpringArmComponent): [c.set_editor_property(a,b) for a,b in dict(camera_lag_speed=8.5,camera_rotation_lag_speed=12.,camera_lag_max_distance=70.,socket_offset=unreal.Vector(0,46,30)).items()]
    if isinstance(c,unreal.CameraComponent): c.set_editor_property('field_of_view',72.)
await call_tool(BT+'CompileBlueprint',blueprint=M); eal.save_loaded_asset(M,False); n=0; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if '/Mangalore/' in w.get_path_name():
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        l=a.get_actor_label(); t='Road' if l.startswith(('MG_Road_','MG_OldHW','MG_Entrance')) else 'Soil' if l=='MG_Ground' else None
        if t: a.set_editor_property('tags',[t]); n+=1
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
json.dumps(dict(log=log,mesh=mesh,comps=list(C),tagged=n))
