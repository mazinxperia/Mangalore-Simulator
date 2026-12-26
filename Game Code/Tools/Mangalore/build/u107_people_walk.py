# Unreal: real recorded walks (100STYLE, a103_style.py) for the people in the streets. Every walker has his own way of walking and standing (hands in the pockets, phone at the ear, heavy, proud ...), steps fit his speed, he rests only at the two ends of his way, steps aside for you, takes an umbrella when it rains.
# Routes come new from people.json (a105_routes.py). ARGS: clips = bring in the movements again, nobp, noplace
import unreal,json,os,asyncio,math
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); B='/Game/Mangalore/People'; P=B+'/Anims'; D=R+'SourceFiles/Player/mocap/out_style/'; BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]; o={}
SK=eal.load_asset(B+'/Common/Female/Medium/NormalWeight/Body/metahuman_base_skel'); INFO={}
for f in os.listdir(D):
    if f.startswith('clips_'):
        for c in json.load(open(D+f)): INFO[c['name']]=c
for f in sorted(os.listdir(D)):
    if not f.endswith('.fbx') or ('clips' not in ARGS and eal.does_asset_exist(f'{P}/{f[:-4]}')): continue
    u=unreal.FbxImportUI(); [u.set_editor_property(k,v) for k,v in dict(import_mesh=False,import_animations=True,import_materials=False,import_textures=False,mesh_type_to_import=unreal.FBXImportType.FBXIT_ANIMATION,skeleton=SK).items()]; d=u.get_editor_property('anim_sequence_import_data')
    for k,v in dict(import_bone_tracks=True,animation_length=unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME,remove_redundant_keys=False,use_default_sample_rate=False,custom_sample_rate=30).items():
        try: d.set_editor_property(k,v)
        except Exception as e: log.append(k+str(e)[:60])
    t=unreal.AssetImportTask(); t.filename=D+f; t.destination_path=P; t.destination_name=f[:-4]; t.automated=True; t.replace_existing=True; t.save=True; t.options=u; at.import_asset_tasks([t]); a=eal.load_asset(f'{P}/{f[:-4]}'); o[f[:-4]]=round(a.get_play_length(),2) if a else 'missing'; await asyncio.sleep(0)
X=eal.load_asset('/Game/NorthernSky/Blueprints/BP_Person'); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary
def comps(): return {str(SF.get_variable_name(SF.get_data(h))):h for h in sds.k2_gather_subobject_data_for_blueprint(X)}
if 'nobp' not in ARGS:
    C=comps(); mesh=next(k for k,h in C.items() if isinstance(SF.get_object(SF.get_data(h)),unreal.SkeletalMeshComponent) and k!='Face')
    if 'Umb' not in C: p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',C[mesh]); p.set_editor_property('new_class',unreal.StaticMeshComponent); p.set_editor_property('blueprint_context',X); h,e=sds.add_new_subobject(p); sds.rename_subobject(h,unreal.Text('Umb')); C=comps()
    um=SF.get_object(SF.get_data(C['Umb'])); q='/Game/Mangalore/Meshes/Cars2/SM_V2_umbrella_c'
    if eal.does_asset_exist(q): um.set_static_mesh(eal.load_asset(q))
    um.set_collision_profile_name('NoCollision'); [um.set_editor_property(k,v) for k,v in dict(visible=False,cast_shadow=True).items()]
    for n,t in dict(WalkAn='AnimSequence Object Reference',IdleAn='AnimSequence Object Reference',RainAn='AnimSequence Object Reference',RainIdle='AnimSequence Object Reference',ClipSpeed='Float',RainSpeed='Float',Going='Integer',Wet='Boolean',LookT='Float').items():
        try: await call_tool(BT+'AddVariable',blueprint=X,variableName=n,typeName=t)
        except Exception as e: 'already' in str(e) or 'exist' in str(e) or log.append(n+' '+str(e)[:150])
        try: await call_tool(BT+'SetVariableInstanceEditable',blueprint=X,variableName=n,bInstanceEditable=True)
        except Exception as e: log.append(str(e)[:100])
    PLAY=lambda a,r:f'(`AnimInstance.PlaySlotAnimationAsDynamicMontage` :`self` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) :`Asset` {a} :`SlotNodeName` "DefaultSlot" :`BlendInTime` 0.35 :`BlendOutTime` 0.35 :`InPlayRate` {r} :`LoopCount` 9999 :`BlendOutTriggerTime` -1.0 :`InTimeToStartMontageAt` 0.0)'
    dsl=f'''
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind Man (`GameplayStatics.GetPlayerPawn` 0))
  (bind Off (> (`KismetMathLibrary.VSizeXY` (- (`Actor.K2_GetActorLocation` Man) (`self.K2_GetActorLocation`))) 9000.0))
  (`self.SetActorTickInterval` (`KismetMathLibrary.SelectFloat` 1.0 0.0 Off))
  (`ActorComponent.SetComponentTickEnabled` :`self` (`self.CharacterMovement`) :`bEnabled` (not Off))
  (`ActorComponent.SetComponentTickEnabled` :`self` (`self.Mesh`) :`bEnabled` (not Off))
  (bind Rainy (> (`KismetMaterialLibrary.GetScalarParameterValue` :`Collection` "/Game/Mangalore/Materials/MPC_MG.MPC_MG" :`ParameterName` "Rain") 0.1))
  (if (!= Rainy (`self.Wet`))
    (set `self.Wet` Rainy)
    (set `self.Going` 0)
    (`SceneComponent.SetVisibility` :`self` (`self.Umb`) :`bNewVisibility` Rainy))
  (bind Long (`KismetArrayLibrary.Array_Length` (`self.Route`)))
  (if (> Long 1)
    (if (> (`self.Wait`) 0.0)
      (set `self.Wait` (- (`self.Wait`) DeltaSeconds))
      (else
        (bind Way (- (`KismetArrayLibrary.Array_Get` (`self.Route`) (`self.Idx`)) (`self.K2_GetActorLocation`)))
        (bind You (- (`Actor.K2_GetActorLocation` Man) (`self.K2_GetActorLocation`)))
        (bind Dir (`KismetMathLibrary.Normal` (`KismetMathLibrary.Multiply_VectorVector` Way (1 1 0))))
        (if (< (`KismetMathLibrary.VSizeXY` Way) 45.0)
          (if (or (== (`self.Idx`) 0) (== (`self.Idx`) (/ Long 2)))
            (set `self.Wait` (`KismetMathLibrary.RandomFloatInRange` 1.5 (+ 2.0 (`self.Pause`)))))
          (set `self.Idx` (mod (+ (`self.Idx`) 1) Long))
          (else
            (bind Front (`KismetMathLibrary.Dot_VectorVector` (`KismetMathLibrary.Normal` You) Dir))
            (bind Close (and (< (`KismetMathLibrary.VSize` You) 170.0) (> Front 0.25)))
            (bind Side (`KismetMathLibrary.Cross_VectorVector` Dir (0 0 1)))
            (bind Sgn (`KismetMathLibrary.SelectFloat` -1.0 1.0 (> (`KismetMathLibrary.Dot_VectorVector` You Side) 0.0)))
            (if (not (and Close (< (`KismetMathLibrary.VSize` You) 75.0)))
              (`self.AddMovementInput` (`KismetMathLibrary.Normal` (+ Dir (* Side (* Sgn (`KismetMathLibrary.SelectFloat` 0.75 0.0 Close))))) 1.0 true)))))))
  (bind Speed (`KismetMathLibrary.VSizeXY` (`self.GetVelocity`)))
  (bind Clip (`KismetMathLibrary.SelectFloat` (`self.RainSpeed`) (`self.ClipSpeed`) (`self.Wet`)))
  (bind Want (select `bool` (> Speed 12.0) :`true` 2 :`false` 1))
  (if (and (!= Want (`self.Going`)) (`KismetSystemLibrary.IsValid` (`self.WalkAn`)))
    (set `self.Going` Want)
    (if (== Want 2)
      (if (`self.Wet`)
        {PLAY('(`self.RainAn`)','(`KismetMathLibrary.FClamp` (/ (`CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`)) Clip) 0.8 1.3)')}
        (else
          {PLAY('(`self.WalkAn`)','(`KismetMathLibrary.FClamp` (/ (`CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`)) Clip) 0.8 1.3)')}))
      (else
        (if (`self.Wet`)
          {PLAY('(`self.RainIdle`)','1.0')}
          (else
            {PLAY('(`self.IdleAn`)','1.0')})))))
  (set `self.StepDist` (+ (`self.StepDist`) (* Speed DeltaSeconds)))
  (if (and (> (`self.StepDist`) (`KismetMathLibrary.FClamp` (* 0.66 Clip) 32.0 80.0)) (> (`KismetArrayLibrary.Array_Length` (`self.Steps`)) 0))
    (set `self.StepDist` 0.0)
    (`GameplayStatics.PlaySoundAtLocation` :`Sound` (`KismetArrayLibrary.Array_Get` (`self.Steps`) (`KismetMathLibrary.RandomIntegerInRange` 0 (- (`KismetArrayLibrary.Array_Length` (`self.Steps`)) 1))) :`Location` (- (`self.K2_GetActorLocation`) (0 0 88)) :`VolumeMultiplier` 0.22 :`PitchMultiplier` (`KismetMathLibrary.RandomFloatInRange` 0.86 1.02))))
'''
    try: await call_tool(DS+'Write',assetPath=X.get_path_name(),dsl=dsl)
    except Exception as e: log.append('write '+str(e)[:1800])
    r=await call_tool(DS+'Read',assetPath=X.get_path_name()); src=r['dsl'] if isinstance(r,dict) else r.dsl
    if 'SocketName` "hand_r"' not in src:
        i=src.index('(event `self.ReceiveBeginPlay`'); d=0
        for k,ch in enumerate(src[i:]):
            d+=(ch=='(')-(ch==')')
            if d==0: end=i+k+1; break
        ev=src[i:end][:-1]+'\n  (`SceneComponent.K2_AttachToComponent` :`self` (`self.Umb`) :`Parent` (`self.Mesh`) :`SocketName` "hand_r" :`LocationRule` "KeepRelative" :`RotationRule` "KeepRelative" :`ScaleRule` "KeepWorld"))'
        try: await call_tool(DS+'Write',assetPath=X.get_path_name(),dsl=ev)
        except Exception as e: log.append('write start '+str(e)[:900])
    try: r=await call_tool(BT+'CompileBlueprint',blueprint=X); str(r) not in('None','[]','{}','') and log.append('compile said '+str(r)[:500])
    except Exception as e: log.append('compile '+str(e)[:900])
    eal.save_loaded_asset(X,False)
if 'noplace' not in ARGS:
    J=json.load(open(R+'SourceFiles/Mangalore/people.json')); W={'PEOPLE_'+p['name'].replace(' ','_'):p for p in J}; W.update({'PEOPLE_'+p['name']:p for p in J}); n=0; miss=0; OLDP=('P3','P7'); K=[('W_Pockets','I_Pockets'),('N_Walk','N_Idle'),('W_PhoneL','I_PhoneL'),('W_Proud','N_Idle'),('W_Heavy','I_Heavy'),('W_Followed','N_Idle'),('N_Walk','I_Folded'),('W_PhoneR','I_PhoneR'),('N_Walk','I_Folded')]; o['labels']=[]
    A=lambda k:eal.load_asset(f'{P}/AN_{k}')
    for a in eas.get_all_level_actors():
        l=a.get_actor_label()
        if not l.startswith('PEOPLE_MG'): continue
        len(o['labels'])<2 and o['labels'].append(l); p=W.get(l) or W.get(l.replace('PEOPLE_MG_','PEOPLE_MG '));
        if not p: miss+=1; continue
        r=[unreal.Vector(q[0]*100,-q[1]*100,q[2]*100+90) for q in p['route']]; a.set_editor_property('route',r); a.set_editor_property('idx',1 if len(r)>1 else 0); a.set_editor_property('wait',0. if len(r)>1 else a.get_editor_property('wait')); a.set_actor_location(r[0],False,True)
        m=a.get_editor_property('mesh'); nm=m.get_skeletal_mesh_asset().get_name(); old=any(nm.endswith(q) for q in OLDP); w,i=('W_Old','I_Old') if old else ('W_Stick','N_Idle') if n%23==7 else K[n%len(K)]
        if not eal.does_asset_exist(f'{P}/AN_{w}') or not eal.does_asset_exist(f'{P}/AN_{i}'): log.append('no clip '+w+' '+i); w,i='N_Walk','N_Idle'
        v=INFO['AN_'+w]['speed']*100; ru=INFO['AN_W_Umbrella']['speed']*100; mv=v*(1.02+.22*((n*37)%10)/10) if not old else v*1.25
        for k,x in dict(walk_an=A(w),idle_an=A(i),rain_an=A('W_Umbrella') if not old else A(w),rain_idle=A('I_Umbrella') if not old else A(i),clip_speed=v,rain_speed=ru if not old else v).items():
            try: a.set_editor_property(k,x)
            except Exception as e: log.append(k+' '+str(e)[:80])
        a.get_editor_property('character_movement').set_editor_property('max_walk_speed',mv); a.get_editor_property('character_movement').set_editor_property('max_acceleration',260.); a.get_editor_property('character_movement').set_editor_property('braking_deceleration_walking',300.); n+=1
    o['walkers']=n; o['not_found']=miss; unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
json.dumps(dict(o,log=log[:14]))
