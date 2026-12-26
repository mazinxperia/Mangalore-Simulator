# Unreal: time of day and weather. BP_DayTime holds: Mode 0 golden evening, 1 afternoon (start), 2 night, 3 morning; Weather 0 clear, 1 cloudy, 2 light rain, 3 heavy rain, 4 fog; WetMode 0 by itself, 1 dry, 2 wet; LampMode 0 by itself, 1 on, 2 off; Auto = minutes per part of the day (0 = time stands still); Snap = change at once.
# Key T: afternoon -> golden evening -> night -> morning. Menus only set these numbers. Colours come from the film look (u83_film_look.py), run that one first. ARGS: key=value (four numbers)
import unreal,json,math,importlib,sys
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import R,Mat,SM
B='/Game/Mangalore'; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]
#        golden, afternoon, night, morning
O=dict(az=(262.,238.,120.,98.),el=(14.5,37.9,43.,19.),sun=(12.,14.5,.22,11.),r=(1.,1.,.62,1.),g=(.640,.905,.78,.775),b=(.360,.765,1.,.570),sky=(1.30,1.12,1.8,1.35),fd=(.0060,.0052,.0080,.0085),fr=(.235,.62,.0070,.32),fg=(.283,.75,.0088,.38),fb=(.368,.93,.0150,.46),dr=(.76,.62,.009,.80),dg=(.54,.60,.010,.66),db=(.360,.54,.013,.48),vol=(1.,.55,1.,1.),lamps=(1.,0.,1.15,0.),exp=(-.25,-.50,-.15,-.35))      # sun : sky about 5 : 1 as in reality
for a in ARGS:
    if '=' in a: k,v=a.split('=',1); O[k]=tuple(float(q) for q in v.split(','))
A={a.get_actor_label():a for a in eas.get_all_level_actors() if a.get_actor_label().startswith('SKY_')}; G=A['SKY_Camera Look']; st=G.get_editor_property('settings'); G.set_editor_property('priority',0.); A['SKY_Sunset Dome'].set_editor_property('tags',['Dome'])
def look(p,**k):
    s=p.get_editor_property('settings')
    for a,b in k.items():
        try: s.set_editor_property('override_'+a,True); s.set_editor_property(a,b)
        except Exception as x: log.append(a+' '+str(x)[:60])
    p.set_editor_property('settings',s)
def vol(n,pr,**k):
    p=A.get(n) or eas.spawn_actor_from_class(unreal.PostProcessVolume,unreal.Vector(0,0,0)); p.set_actor_label(n); p.set_folder_path(G.get_folder_path()); p.set_editor_property('settings',st.copy() if hasattr(st,'copy') else st); look(p,**k); p.set_editor_property('unbound',True); p.set_editor_property('priority',pr); p.set_editor_property('blend_weight',0.); p.set_editor_property('tags',[n.split('_')[1]])
look(G,auto_exposure_bias=O['exp'][0],vignette_intensity=.20,film_grain_intensity=.05,bloom_intensity=.45)
vol('SKY_Noon',1.,auto_exposure_bias=O['exp'][1],auto_exposure_min_brightness=-1.0,auto_exposure_max_brightness=.60,bloom_intensity=.38,vignette_intensity=.18,film_grain_intensity=.05)
vol('SKY_Night',2.,auto_exposure_bias=O['exp'][2],auto_exposure_min_brightness=-.35,auto_exposure_max_brightness=.60,bloom_intensity=.80,bloom_threshold=-1.,vignette_intensity=.30,film_grain_intensity=.12)
A['SKY_Sky Light'].light_component.set_editor_property('real_time_capture',True); hz=A['SKY_Evening Haze'].component
for k,v in dict(enable_volumetric_fog=True,volumetric_fog_distance=9000.,volumetric_fog_extinction_scale=1.2,volumetric_fog_scattering_distribution=.55,volumetric_fog_albedo=unreal.Color(r=228,g=232,b=238)).items(): hz.set_editor_property(k,v)
# ---- rain: three rings of falling streaks round the camera
if not eal.does_asset_exist(B+'/Textures/T_MG_RainFall') or 'rain' in ARGS:
    for f,d,n in((R+'SourceFiles/Mangalore/T_MG_RainFall.png',B+'/Textures','T_MG_RainFall'),(R+'SourceFiles/Mangalore/sounds/Rain_Loop.wav',B+'/Sounds','Rain_Loop')): t=unreal.AssetImportTask(); t.filename=f; t.destination_path=d; t.destination_name=n; t.automated=True; t.replace_existing=True; at.import_asset_tasks([t]); eal.save_asset(d+'/'+n)
    x=eal.load_asset(B+'/Textures/T_MG_RainFall'); x.set_editor_property('srgb',False); x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_GRAYSCALE); eal.save_loaded_asset(x,False); w=eal.load_asset(B+'/Sounds/Rain_Loop'); w.set_editor_property('looping',True); eal.save_loaded_asset(w,False)
for i,(tu,tv,sp,so) in enumerate(((3.,2.2,1.7,.34),(8.,3.4,1.5,.30),(18.,5.,1.35,.26))):
    m=Mat(f'M_MG_Rain_{i}',used_with_nanite=False,used_with_instanced_static_meshes=False,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,shading_model=SM.MSM_UNLIT,two_sided=True); s=m.tx('RainFall',m.hl(f'return float2(U.x*{tu}+{i*.37},U.y*{tv}-T*{sp});','FLOAT2',U=m.uv(0),T=m.one('Time')),'LINEAR_GRAYSCALE'); c=m.hl('return lerp(lerp(.42,.62,D),.030,N)*float3(.92,.97,1.05);','FLOAT3',D=m.cp('Noon'),N=m.cp('Night')); m.out(EMISSIVE_COLOR=c,OPACITY=m.hl(f'return saturate(S.r)*{so}*R*step(abs(N.z),.5)*smoothstep(0.,.18,U.y)*smoothstep(1.,.82,U.y);','FLOAT1',S=s,R=m.cp('Rain'),N=m.one('VertexNormalWS'),U=m.uv(0))); m.done(False)
P=B+'/Player/BP_DayTime'; X=eal.load_asset(P); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary
def comps(): return {str(SF.get_variable_name(SF.get_data(h))):h for h in sds.k2_gather_subobject_data_for_blueprint(X)}
C=comps(); root=next(h for k,h in C.items() if k=='DefaultSceneRoot') if 'DefaultSceneRoot' in C else sds.k2_gather_subobject_data_for_blueprint(X)[0]
for i,(r,h) in enumerate(((2.2,5.),(5.5,9.),(12.,16.))):
    n=f'RainRing{i}'
    if n not in C: p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',root); p.set_editor_property('new_class',unreal.StaticMeshComponent); p.set_editor_property('blueprint_context',X); q,e=sds.add_new_subobject(p); sds.rename_subobject(q,unreal.Text(n)); C=comps()
    c=SF.get_object(SF.get_data(C[n]))
    for k,v in dict(static_mesh=eal.load_asset('/Engine/BasicShapes/Cylinder'),relative_scale3d=unreal.Vector(r*2,r*2,h),cast_shadow=False,visible=False,mobility=unreal.ComponentMobility.MOVABLE,affect_distance_field_lighting=False,visible_in_ray_tracing=False).items():
        try: c.set_editor_property(k,v)
        except Exception as x: log.append(k+' '+str(x)[:60])
    c.set_material(0,eal.load_asset(f'{B}/Materials/M_MG_Rain_{i}')); c.set_collision_profile_name('NoCollision')
for n,t in dict(OutOn='Boolean',OutLamps='Array of Actor Object Reference',Mode='Integer',SunAt='Integer',WN='Float',WM='Float',East='Float',ShowAt='Float',Ready='Boolean',Snap='Boolean',Weather='Integer',WetMode='Integer',LampMode='Integer',Auto='Float',Since='Float',CloudC='Float',RainC='Float',MistC='Float',WetC='Float',Seen='Float',Speed='Float',DomeM='MaterialInstanceDynamic Object Reference',BedW='AudioComponent Object Reference',Sun='DirectionalLight Object Reference',Sky='SkyLight Object Reference',Haze='ExponentialHeightFog Object Reference',LookN='PostProcessVolume Object Reference',LookM='PostProcessVolume Object Reference',BedG='AudioComponent Object Reference',BedN='AudioComponent Object Reference',BedM='AudioComponent Object Reference',BedL='AudioComponent Object Reference',BedR='AudioComponent Object Reference').items():
    try: await call_tool(BT+'AddVariable',blueprint=X,variableName=n,typeName=t)
    except Exception as e: 'already' in str(e) or 'exist' in str(e) or log.append(str(e)[:200])
f4=lambda k:'(+ (+ (* GG (+ (* (- 1.0 (`self.East`)) %.6f) (* (`self.East`) %.6f))) (* (`self.WN`) %.6f)) (* (`self.WM`) %.6f))'%(O[k][0],O[k][3],O[k][1],O[k][2]); pick=lambda k:'(select `int` (`self.SunAt`) :`0` %.6f :`1` %.6f :`2` %.6f :`3` %.6f)'%O[k]
rot=[unreal.MathLibrary.make_rot_from_x(unreal.Vector(-math.sin(math.radians(a))*math.cos(math.radians(e)),math.cos(math.radians(a))*math.cos(math.radians(e)),-math.sin(math.radians(e)))) for a,e in zip(O['az'],O['el'])]; pr=lambda n:'(select `int` (`self.SunAt`) :`0` %.4f :`1` %.4f :`2` %.4f :`3` %.4f)'%tuple(getattr(r,n) for r in rot)
yaw=lambda a:math.atan2(-math.cos(math.radians(a)),math.sin(math.radians(a))); mpc=lambda n,v:f'(`KismetMaterialLibrary.SetScalarParameterValue` :`Collection` "{B}/Materials/MPC_MG.MPC_MG" :`ParameterName` "{n}" :`ParameterValue` {v})'
bed=lambda v,s:f'(set `self.{v}` (`GameplayStatics.SpawnSound2D` :`Sound` "/Game/Mangalore/Sounds/{s}.{s}" :`VolumeMultiplier` 0.01))'; W5=lambda *v:'(select `int` (`self.Weather`) '+' '.join(f':`{i}` {x:.3f}' for i,x in enumerate(v))+')'; CON=lambda v,t,s:f'(set `self.{v}` (`KismetMathLibrary.FInterpTo_Constant` (`self.{v}`) {t} DeltaSeconds {s}))'; vis=lambda b:'\n    '.join(f'(`SceneComponent.SetVisibility` :`self` (`self.RainRing{i}`) :`bNewVisibility` {b})' for i in range(3))
D=f'''
(event `self.ReceiveBeginPlay`
  (set `self.Sun` (`GameplayStatics.GetActorOfClass` :`ActorClass` "/Script/Engine.DirectionalLight"))
  (set `self.Sky` (`GameplayStatics.GetActorOfClass` :`ActorClass` "/Script/Engine.SkyLight"))
  (set `self.Haze` (`GameplayStatics.GetActorOfClass` :`ActorClass` "/Script/Engine.ExponentialHeightFog"))
  (bind Looks (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "/Script/Engine.PostProcessVolume"))
  (for p Looks
    (if (`Actor.ActorHasTag` p "Noon") (set `self.LookN` p))
    (if (`Actor.ActorHasTag` p "Night") (set `self.LookM` p)))
  (bind Domes (`GameplayStatics.GetAllActorsWithTag` :`Tag` "Dome"))
  (for d Domes
    (set `self.DomeM` (`PrimitiveComponent.CreateDynamicMaterialInstance` :`self` (`Actor.GetComponentByClass` d "/Script/Engine.StaticMeshComponent") :`ElementIndex` 0)))
  (set `self.OutLamps` (`GameplayStatics.GetAllActorsWithTag` :`Tag` "OutLamp"))
  (set `self.OutOn` true)
  (set `self.ShowAt` -100.0)
  (set `self.Mode` 1)
  (set `self.SunAt` 0)
  (set `self.Speed` 0.15)
  {bed('BedG','City_Evening')}
  {bed('BedN','City_Afternoon')}
  {bed('BedM','City_Night')}
  {bed('BedL','Leaves_Wind')}
  {bed('BedR','Drip_After_Rain')}
  {bed('BedW','Rain_Loop')}
  (set `self.Snap` true)
  (set `self.Ready` false)
  (`KismetSystemLibrary.Delay` 3.0)
  (`KismetSystemLibrary.ExecuteConsoleCommand` :`Command` "grass.GrassMap.EvictAll 1")
  (`KismetSystemLibrary.ExecuteConsoleCommand` :`Command` "grass.FlushCache"))
(event `Key|T`
  (params (Key))
  (:`Pressed`
    (set `self.Mode` (select `int` (`self.Mode`) :`0` 2 :`1` 0 :`2` 3 :`3` 1))
    (set `self.Speed` 0.15)
    (set `self.Since` 0.0)
    (set `self.ShowAt` (`KismetSystemLibrary.GetGameTimeInSeconds`))))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (if (> (`self.Auto`) 0.0)
    (set `self.Since` (+ (`self.Since`) DeltaSeconds))
    (if (> (`self.Since`) (* (`self.Auto`) 60.0))
      (set `self.Since` 0.0)
      (set `self.Speed` 0.02)
      (set `self.Mode` (select `int` (`self.Mode`) :`0` 2 :`1` 0 :`2` 3 :`3` 1))))
  {CON('CloudC',W5(0.,.72,.86,1.,.40),.10)}
  {CON('RainC',W5(0.,0.,.42,1.,0.),.08)}
  {CON('MistC',W5(0.,.03,.12,.30,1.),.10)}
  (bind WetGoal (select `int` (`self.WetMode`) :`0` (`KismetMathLibrary.SelectFloat` 1.0 0.0 (> (`self.RainC`) 0.04)) :`1` 0.0 :`2` 1.0))
  (set `self.WetC` (`KismetMathLibrary.FInterpTo_Constant` (`self.WetC`) WetGoal DeltaSeconds (`KismetMathLibrary.SelectFloat` 0.07 0.012 (> WetGoal (`self.WetC`)))))
  (bind TN (`KismetMathLibrary.SelectFloat` 1.0 0.0 (== (`self.Mode`) 1)))
  (bind TM (`KismetMathLibrary.SelectFloat` 1.0 0.0 (== (`self.Mode`) 2)))
  (bind TE (`KismetMathLibrary.SelectFloat` 1.0 0.0 (== (`self.Mode`) 3)))
  (if (`self.Snap`)
    (set `self.Snap` false)
    (set `self.WN` TN)
    (set `self.WM` TM)
    (set `self.CloudC` {W5(0.,.72,.86,1.,.40)})
    (set `self.RainC` {W5(0.,0.,.42,1.,0.)})
    (set `self.MistC` {W5(0.,.03,.12,.30,1.)})
    (set `self.WetC` WetGoal)
    (set `self.East` TE)
    (set `self.Seen` -1.0)
    (if (`KismetSystemLibrary.IsValid` (`self.DomeM`))
      (`MaterialInstanceDynamic.SetScalarParameterValue` (`self.DomeM`) "SunYaw" (`KismetMathLibrary.SelectFloat` {yaw(O['az'][3]):.5f} {yaw(O['az'][0]):.5f} (> TE 0.5))))
    (set `self.Ready` false))
  (bind (Who Ok) (cast `/Game/NorthernSky/Player/BP_Man` (`GameplayStatics.GetPlayerPawn` 0) :!pure true))
  (if Ok
    (bind Out (- 1.0 (* 0.86 (`/Game/NorthernSky/Player/BP_Man.Inside` Who))))
    (bind Dry (- 1.0 (* 0.55 (`self.RainC`))))
    (`AudioComponent.SetVolumeMultiplier` :`self` (`self.BedG`) :`NewVolumeMultiplier` (+ 0.004 (* (* Out Dry) (* 0.55 (`KismetMathLibrary.FClamp` (- (- 1.0 (`self.WN`)) (`self.WM`)) 0.0 1.0)))))
    (`AudioComponent.SetVolumeMultiplier` :`self` (`self.BedN`) :`NewVolumeMultiplier` (+ 0.004 (* (* Out Dry) (* 0.55 (`self.WN`)))))
    (`AudioComponent.SetVolumeMultiplier` :`self` (`self.BedM`) :`NewVolumeMultiplier` (+ 0.004 (* (* Out Dry) (* 0.60 (`self.WM`)))))
    (`AudioComponent.SetVolumeMultiplier` :`self` (`self.BedL`) :`NewVolumeMultiplier` (+ 0.004 (* Out 0.30)))
    (`AudioComponent.SetVolumeMultiplier` :`self` (`self.BedR`) :`NewVolumeMultiplier` (+ 0.002 (* Out (* 0.16 (* (`self.WetC`) (- 1.0 (`self.RainC`)))))))
    (`AudioComponent.SetVolumeMultiplier` :`self` (`self.BedW`) :`NewVolumeMultiplier` (+ 0.002 (* Out (* 0.75 (`self.RainC`)))))
    (if (and (> (`self.RainC`) 0.02) (< (`/Game/NorthernSky/Player/BP_Man.Inside` Who) 0.5))
      {vis('true')}
      (`self.K2_SetActorLocation` :`NewLocation` (`PlayerCameraManager.GetCameraLocation` (`GameplayStatics.GetPlayerCameraManager` 0)) :`bSweep` false :`bTeleport` true)
      (else
        {vis('false')})))
  (bind Sum (+ (+ (+ (* 7.0 (`self.WN`)) (* 13.0 (`self.WM`))) (+ (* 17.0 (`self.CloudC`)) (* 23.0 (`self.MistC`)))) (+ (+ (* 29.0 (`self.WetC`)) (* 31.0 (`self.RainC`))) (* 37.0 (`KismetMathLibrary.Conv_IntToDouble` (`self.LampMode`))))))
  (if (or (or (not (`self.Ready`)) (> (`KismetMathLibrary.Abs` (- Sum (`self.Seen`))) 0.0004)) (> (+ (`KismetMathLibrary.Abs` (- TN (`self.WN`))) (`KismetMathLibrary.Abs` (- TM (`self.WM`)))) 0.0001))
    (set `self.Ready` true)
    (set `self.Seen` Sum)
    (set `self.WN` (`KismetMathLibrary.FInterpTo_Constant` (`self.WN`) TN DeltaSeconds (`self.Speed`)))
    (set `self.WM` (`KismetMathLibrary.FInterpTo_Constant` (`self.WM`) TM DeltaSeconds (`self.Speed`)))
    (bind GG (`KismetMathLibrary.FClamp` (- (- 1.0 (`self.WN`)) (`self.WM`)) 0.0 1.0))
    (if (and (< GG 0.02) (> (`KismetMathLibrary.Abs` (- TE (`self.East`))) 0.5))
      (set `self.East` TE)
      (if (`KismetSystemLibrary.IsValid` (`self.DomeM`))
        (`MaterialInstanceDynamic.SetScalarParameterValue` (`self.DomeM`) "SunYaw" (`KismetMathLibrary.SelectFloat` {yaw(O['az'][3]):.5f} {yaw(O['az'][0]):.5f} (> TE 0.5)))))
    (if (< (select `int` (`self.SunAt`) :`0` (* GG (- 1.0 (`self.East`))) :`1` (`self.WN`) :`2` (`self.WM`) :`3` (* GG (`self.East`))) 0.5)
      (set `self.SunAt` (`self.Mode`))
      (`Actor.K2_SetActorRotation` (`self.Sun`) (`KismetMathLibrary.MakeRotator` :`Roll` 0.0 :`Pitch` {pr('pitch')} :`Yaw` {pr('yaw')}) false)
      (`LightComponent.SetLightColor` (`Light.LightComponent` (`self.Sun`)) (`KismetMathLibrary.MakeColor` {pick('r')} {pick('g')} {pick('b')} 1.0) true)
      (`LightComponent.SetVolumetricScatteringIntensity` (`Light.LightComponent` (`self.Sun`)) {pick('vol')}))
    (bind SW (select `int` (`self.SunAt`) :`0` (* GG (- 1.0 (`self.East`))) :`1` (`self.WN`) :`2` (`self.WM`) :`3` (* GG (`self.East`))))
    (bind Clear (- 1.0 (* 0.93 (`self.CloudC`))))
    (`LightComponent.SetIntensity` (`Light.LightComponent` (`self.Sun`)) (* (* {pick('sun')} Clear) (`KismetMathLibrary.FClamp` (* (- SW 0.5) 2.0) 0.0 1.0)))
    (`SkyLightComponent.SetIntensity` (`SkyLight.LightComponent` (`self.Sky`)) (* {f4('sky')} (+ 1.0 (* 0.55 (`self.CloudC`)))))
    (bind HC (`ExponentialHeightFog.Component` (`self.Haze`)))
    (bind Dull (- 1.0 (* 0.42 (`self.CloudC`))))
    (`ExponentialHeightFogComponent.SetFogDensity` HC (+ {f4('fd')} (* 0.075 (`self.MistC`))))
    (`ExponentialHeightFogComponent.SetFogInscatteringColor` HC (`KismetMathLibrary.MakeColor` (* Dull {f4('fr')}) (* Dull {f4('fg')}) (* Dull {f4('fb')}) 1.0))
    (`ExponentialHeightFogComponent.SetDirectionalInscatteringColor` HC (`KismetMathLibrary.MakeColor` (* Clear {f4('dr')}) (* Clear {f4('dg')}) (* Clear {f4('db')}) 1.0))
    (set `PostProcessVolume.BlendWeight` (`self.LookN`) (`KismetMathLibrary.FClamp` (/ (`self.WN`) (`KismetMathLibrary.FMax` 0.001 (- 1.0 (`self.WM`)))) 0.0 1.0))
    (set `PostProcessVolume.BlendWeight` (`self.LookM`) (`self.WM`))
    {mpc('Night','(`self.WM`)')}
    {mpc('Noon','(`self.WN`)')}
    {mpc('Dust','(* (`self.WN`) (- 1.0 (`self.WetC`)))')}
    {mpc('Wet','(`self.WetC`)')}
    {mpc('Cloud','(`self.CloudC`)')}
    {mpc('Rain','(`self.RainC`)')}
    (bind LampNow (select `int` (`self.LampMode`) :`0` {f4('lamps')} :`1` 1.1 :`2` 0.0))
    {mpc('Lamps','LampNow')}
    (bind Dark (> LampNow 0.35))
    (if (!= Dark (`self.OutOn`))
      (set `self.OutOn` Dark)
      (for q (`self.OutLamps`)
        (`SceneComponent.SetVisibility` :`self` (`Actor.GetComponentByClass` q "/Script/Engine.LocalLightComponent") :`bNewVisibility` Dark)))))
'''
try: await call_tool(DS+'Write',assetPath=X.get_path_name(),dsl=D)
except Exception as e: log.append('write '+str(e)[:2600])
d=unreal.get_default_object(X.generated_class()); d.set_editor_property('auto_receive_input',unreal.AutoReceiveInput.PLAYER0)
try: await call_tool(BT+'CompileBlueprint',blueprint=X)
except Exception as e: log.append('compile '+str(e)[:1500])
eal.save_loaded_asset(X,False); [eas.destroy_actor(a) for a in list(eas.get_all_level_actors()) if a.get_actor_label()=='MG_DayTime']; a=eas.spawn_actor_from_class(X.generated_class(),unreal.Vector(0,0,0)); a.set_actor_label('MG_DayTime'); a.set_folder_path('Mangalore/Light'); a.set_editor_property('auto_receive_input',unreal.AutoReceiveInput.PLAYER0)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(problems=log,rot=[[round(r.pitch,1),round(r.yaw,1)] for r in rot]))
