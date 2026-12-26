# Unreal: working lift (ground <-> floor 14), call buttons, and the door of flat A
import unreal,json,asyncio
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); G=json.load(open(R+'SourceFiles/Layout/game_places.json')); eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary; B='/Game/NorthernSky'; D=B+'/Blueprints'; MV=B+'/Lobby/Moving/'; BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]
U=eal.load_asset(D+'/BP_Usable')
def T(v,s=1.): return unreal.Transform(unreal.Vector(*v[:3]),unreal.Quat(*v[3:7]).rotator(),unreal.Vector(s,s,s))
def fresh(name):
    p=f'{D}/{name}'
    if eal.does_asset_exist(p): return eal.load_asset(p),False
    f=unreal.BlueprintFactory(); f.set_editor_property('parent_class',U.generated_class()); return at.create_asset(name,D,unreal.Blueprint,f),True
def part(bp,name,cls,parent=None,**k):
    H={}; root=None
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d=SF.get_data(h); n=str(SF.get_variable_name(d)); H[n]=h
        if root is None and isinstance(SF.get_object(d),unreal.SceneComponent): root=h
    if name in H: h=H[name]
    else: p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',H.get(parent) or root or sds.k2_gather_subobject_data_for_blueprint(bp)[0]); p.set_editor_property('new_class',cls); p.set_editor_property('blueprint_context',bp); h,_=sds.add_new_subobject(p); sds.rename_subobject(h,unreal.Text(name))
    c=SF.get_object(SF.get_data(h)); mesh=k.pop('mesh',None); ab=k.pop('absolute',False); c.set_mobility(unreal.ComponentMobility.MOVABLE) if hasattr(c,'set_mobility') else None
    if mesh: c.set_static_mesh(eal.load_asset(mesh)); c.set_collision_profile_name('BlockAll')
    if ab: c.set_absolute(True,True,True)
    for a,b in k.items(): c.set_editor_property(a,b)
    return c
async def var(bp,**v):
    for n,t in v.items():
        try: await call_tool(BT+'AddVariable',blueprint=bp,variableName=n,typeName=t)
        except Exception as e: 'already' in str(e) or 'exist' in str(e) or log.append(f'var {n}: {str(e)[:140]}')
        try: await call_tool(BT+'SetVariableInstanceEditable',blueprint=bp,variableName=n,bInstanceEditable=True)
        except Exception as e: pass
async def write(bp,dsl):
    try: await call_tool(DS+'Write',assetPath=bp.get_path_name(),dsl=dsl)
    except Exception as e: log.append(f'{bp.get_name()} write: {str(e)[:900]}'); return
    try: await call_tool(BT+'CompileBlueprint',blueprint=bp)
    except Exception as e: log.append(f'{bp.get_name()} compile: {str(e)[:700]}')
    eal.save_loaded_asset(bp,False)
SN=lambda n:eal.load_asset(B+'/Sounds/'+n) if eal.does_asset_exist(B+'/Sounds/'+n) else None; SAY=lambda v:f'(if (`KismetSystemLibrary.IsValid` (`self.{v}`)) (`GameplayStatics.PlaySoundAtLocation` :`Sound` (`self.{v}`) :`Location` (`self.K2_GetActorLocation`)))'
V=unreal.Vector; SM,SC,PT=unreal.StaticMeshComponent,unreal.SceneComponent,unreal.PointLightComponent; leaf=MV+'SM_Lift_Leaf_S'
# ---- lift
L,_=fresh('BP_Lift'); part(L,'Car',SM,mesh=MV+'SM_Lift_Car_S')
part(L,'CarL',SM,mesh=leaf,relative_location=V(-23.6,92,-90)); part(L,'CarR',SM,mesh=leaf,relative_location=V(23.6,92,-90)); part(L,'CarLamp',PT,relative_location=V(0,0,118),intensity_units=unreal.LightUnits.CANDELAS,intensity=1.9,attenuation_radius=260.,light_color=unreal.Color(r=255,g=236,b=214),cast_shadows=False)
for i in(0,1):
    t=T(G['land'][i]); part(L,f'Land{i}',SC,absolute=True,relative_location=t.translation,relative_rotation=t.rotation.rotator()); part(L,f'Land{i}L',SM,parent=f'Land{i}',mesh=leaf,relative_location=V(-23.6,0,0)); part(L,f'Land{i}R',SM,parent=f'Land{i}',mesh=leaf,relative_location=V(23.6,0,0))
part(L,'HumSound',unreal.AudioComponent,parent='Car',auto_activate=False,sound=SN('Lift_Travel_Loop'),volume_multiplier=.5)
await var(L,Moving='Boolean',WasBusy='Boolean',Doors='SoundBase Object Reference',Open='Float',Travel='Float',GoTo='Float',Home='Vector',Rise='Float',Speed='Float',WordsUp='String',WordsDown='String',Ding='SoundBase Object Reference',Hum='SoundBase Object Reference')
def move(n,sign,y,z,amt): return f'(`SceneComponent.K2_SetRelativeLocation` (`self.{n}`) (`KismetMathLibrary.MakeVector` ({"-" if sign<0 else "+"} {sign*23.6} (* 44.5 {amt})) {float(y)} {float(z)}) false false)'
await write(L,f'''
(event `self.ReceiveBeginPlay`
  (set `self.Home` (`self.K2_GetActorLocation`))
  (set `self.Open` 1.0)
  (set `self.Reach` 105.0))
(event `self.Use`
  (if (not (`self.Busy`))
    (set `self.GoTo` (`KismetMathLibrary.SelectFloat` 1.0 0.0 (< (`self.Travel`) 0.5)))
    (set `self.Busy` true)))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (if (and (`self.Busy`) (not (`self.WasBusy`)))
    (set `self.WasBusy` true)
    {SAY('Doors')})
  (if (`self.Busy`)
    (if (> (`self.Open`) 0.0005)
      (set `self.Open` (`KismetMathLibrary.FMax` 0.0 (- (`self.Open`) (/ DeltaSeconds 1.3))))
      (else
        (if (not (`self.Moving`))
          (set `self.Moving` true)
          (`AudioComponent.Play` (`self.HumSound`) 0.0))
        (set `self.Travel` (`KismetMathLibrary.FInterpTo_Constant` (`self.Travel`) (`self.GoTo`) DeltaSeconds (`self.Speed`)))
        (`self.K2_SetActorLocation` (`KismetMathLibrary.Add_VectorVector` (`self.Home`) (`KismetMathLibrary.MakeVector` 0.0 0.0 (* (`self.Rise`) (* (* (`self.Travel`) (`self.Travel`)) (- 3.0 (* 2.0 (`self.Travel`))))))) false false)
        (if (< (`KismetMathLibrary.Abs` (- (`self.Travel`) (`self.GoTo`))) 0.0002)
          (set `self.Busy` false)
          (set `self.WasBusy` false)
          (set `self.Moving` false)
          (`AudioComponent.Stop` (`self.HumSound`))
          {SAY('Doors')}
          {SAY('Ding')})))
    (else
      (set `self.Open` (`KismetMathLibrary.FMin` 1.0 (+ (`self.Open`) (/ DeltaSeconds 1.3))))))
  (set `self.Hint` (`KismetMathLibrary.SelectString` (`self.WordsUp`) (`self.WordsDown`) (< (`self.Travel`) 0.5)))
  (set `self.Reach` (`KismetMathLibrary.SelectFloat` 0.0 105.0 (`self.Busy`)))
  {move('CarL',-1,92,-90,'(`self.Open`)')}
  {move('CarR',1,92,-90,'(`self.Open`)')}
  (bind Low (`KismetMathLibrary.SelectFloat` (`self.Open`) 0.0 (< (`self.Travel`) 0.0005)))
  (bind High (`KismetMathLibrary.SelectFloat` (`self.Open`) 0.0 (> (`self.Travel`) 0.9995)))
  {move('Land0L',-1,0,0,'Low')}
  {move('Land0R',1,0,0,'Low')}
  {move('Land1L',-1,0,0,'High')}
  {move('Land1R',1,0,0,'High')})
''')
# ---- call button beside the lift
C,_=fresh('BP_LiftButton'); await var(C,Lift=D+'/BP_Lift Object Reference',Level='Float')
await write(C,f'''
(event `self.Use`
  (if (and (`KismetSystemLibrary.IsValid` (`self.Lift`)) (not (`{D}/BP_Usable.Busy` (`self.Lift`))))
    (set `{D}/BP_Lift.GoTo` (`self.Lift`) (`self.Level`))
    (set `{D}/BP_Usable.Busy` (`self.Lift`) true)))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (set `self.Hint` "Call the lift")
  (if (`KismetSystemLibrary.IsValid` (`self.Lift`))
    (set `self.Reach` (`KismetMathLibrary.SelectFloat` 170.0 0.0 (and (not (`{D}/BP_Usable.Busy` (`self.Lift`))) (> (`KismetMathLibrary.Abs` (- (`{D}/BP_Lift.Travel` (`self.Lift`)) (`self.Level`))) 0.5))))))
''')
# ---- door of the flat
F,_=fresh('BP_FlatDoor'); part(F,'Leaf',SM,mesh=MV+'SM_Flat_Door_S'); await var(F,WantOpen='Boolean',Angle='Float',Swing='SoundBase Object Reference')
await write(F,'''
(event `self.ReceiveBeginPlay`
  (set `self.Reach` 190.0))
(event `self.Use`
  (set `self.WantOpen` (not (`self.WantOpen`)))
  (if (`KismetSystemLibrary.IsValid` (`self.Swing`))
    (`GameplayStatics.PlaySoundAtLocation` :`Sound` (`self.Swing`) :`Location` (`self.K2_GetActorLocation`))))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (set `self.Angle` (`KismetMathLibrary.FInterpTo` (`self.Angle`) (`KismetMathLibrary.SelectFloat` -93.0 0.0 (`self.WantOpen`)) DeltaSeconds 3.2))
  (`SceneComponent.K2_SetRelativeRotation` (`self.Leaf`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`self.Angle`)) false false)
  (set `self.Hint` (`KismetMathLibrary.SelectString` "Close the door" "Open flat A" (`self.WantOpen`))))
''')
# ---- put them in the level
[eas.destroy_actor(a) for a in eas.get_all_level_actors() if a.get_actor_label().startswith('GAME_') and 'Start' not in a.get_actor_label()]
def sp(bp,n,v,f='Game/Lift and Doors'): a=eas.spawn_actor_from_class(bp.generated_class(),unreal.Vector(*v[:3]),unreal.Quat(*v[3:7]).rotator()); a.set_actor_label('GAME_'+n); a.set_folder_path(f); return a
li=sp(L,'Lift (Tower A)',G['lift']); li.set_editor_property('Rise',G['top']); li.set_editor_property('Speed',.08); li.set_editor_property('WordsUp','Go up to floor 14'); li.set_editor_property('WordsDown','Go down to the lobby'); li.set_editor_property('Ding',SN('Lift_Bell')); li.set_editor_property('Doors',SN('Lift_Doors'))
for i in(0,1): b=sp(C,'Lift Button '+('Lobby','Floor 14')[i],G['call'][i]); b.set_editor_property('Lift',li); b.set_editor_property('Level',float(i))
sp(F,'Flat A Door',G['door']).set_editor_property('Swing',SN('Flat_Door'))
# clubhouse lift: ground floor <-> gym floor (plan x -48, y 32, doors towards the hall)
import math
from collections import OrderedDict
_c,_s=math.cos(math.radians(-40)),math.sin(math.radians(-40)); PT=lambda x,y,z:[(x*_c-y*_s)*100,-(x*_s+y*_c)*100,z*100]; YAW=unreal.Rotator(0,0,40+90)      # local y of the car points along plan x
l2=eas.spawn_actor_from_class(L.generated_class(),unreal.Vector(*PT(-47.65+.86,32.,-6.42+.90)),YAW); l2.set_actor_label('GAME_Lift (Clubhouse)'); l2.set_folder_path('Game/Lift and Doors')
for a_,b_ in dict(Rise=347.,Speed=.22,WordsUp='Go up to the gym floor',WordsDown='Go down to table tennis and squash',Ding=SN('Lift_Bell'),Doors=SN('Lift_Doors')).items(): l2.set_editor_property(a_,b_)
for c_ in l2.get_components_by_class(SC):
    for i_,z_ in((0,-6.42),(1,-2.95)):
        if c_.get_name()==f'Land{i_}': c_.set_relative_location(unreal.Vector(*PT(-47.815,32.,z_)),False,False); c_.set_relative_rotation(YAW,False,False)
for i_,z_ in((0,-6.42),(1,-2.95)): b=eas.spawn_actor_from_class(C.generated_class(),unreal.Vector(*PT(-48.1,32.63,z_+1.17)),unreal.Rotator(0,0,0)); b.set_actor_label('GAME_Club Lift Button '+('ground','upper')[i_]); b.set_folder_path('Game/Lift and Doors'); b.set_editor_property('Lift',l2); b.set_editor_property('Level',float(i_))
def static(names,v,label,folder):
    a=eas.spawn_actor_from_class(unreal.Actor,V(0,0,0)); a.set_actor_label(label); a.set_folder_path(folder)
    for n in names:
        h=sds.k2_gather_subobject_data_for_instance(a)[0]; p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',h); p.set_editor_property('new_class',unreal.InstancedStaticMeshComponent); nh,_=sds.add_new_subobject(p); c=SF.get_object(SF.get_data(nh)); c.set_mobility(unreal.ComponentMobility.STATIC); c.set_static_mesh(eal.load_asset(MV+n)); c.add_instances([T(v)],False,True)
        if '_G' in n[-4:]: c.set_cast_shadow(False)
static(G['parts']['Lift Hall 14'],G['hall'],'GAME_Floor 14 Lift Hall','NorthernSky/Lobby'); static(G['parts']['Flat to visit'],G['flat'],'GAME_Flat A','NorthernSky/Flat14')
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(problems=log))
