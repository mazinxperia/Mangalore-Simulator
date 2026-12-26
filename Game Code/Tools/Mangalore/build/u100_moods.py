# Unreal: the 13 moods (moods.py). BP_DayTime holds: Mode = number of the mood, LampMode 0 by itself 1 on 2 off, WetMode 0 by itself 1 dry 2 wet, WindSet from the menu, Snap = change at once without the short fade. Only the sky of the mood is loaded.
# ARGS: sky = make the sky surface again, pictures = load all sky photos again, nobp = only numbers, key=... nothing else. Moods are chosen in the menu only (no key, no change by itself). Test in the running game: console  ke * Mood 5   and   ke * Tune sun 12
import unreal,sys,json,importlib,asyncio,math,re
ROOT=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); sys.path.insert(0,ROOT+'Tools/Mangalore/build')
import mglib,moods
importlib.reload(mglib); importlib.reload(moods)
from mglib import R,B,MT,TX,NOISE,mel,eal,at,SM,BL,tex,MPC,RTC,Mat
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]; ROW=moods.rows(); SK=json.load(open(moods.P)); HD='C:/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/assets/polyhaven/hdri/'; SD=B+'/Textures/Sky'
BIG=('Sunrise','Morning','Afternoon','Golden','Sunset','Drizzle','HeavyRain','AfterRain')      # skies with fine clouds: 4096 a side, the smooth ones 2048
for key,_,_ in ROW:
    n='T_SKY_'+key
    if eal.does_asset_exist(f'{SD}/{n}') and 'pictures' not in ARGS: continue
    t=unreal.AssetImportTask(); t.filename=HD+SK[key]['file']; t.destination_path=SD; t.destination_name=n; t.automated=True; t.replace_existing=True; t.save=False; at.import_asset_tasks([t]); x=eal.load_asset(f'{SD}/{n}'); x.set_editor_property('max_texture_size',4096 if key in BIG else 2048); x.set_editor_property('never_stream',True); eal.save_loaded_asset(x,False); log.append('sky '+n); await asyncio.sleep(0)
D0=SD+'/T_SKY_None'      # a tiny sky, so the surface itself keeps no big picture in memory
if not eal.does_asset_exist(D0): t=unreal.AssetImportTask(); t.filename=ROOT+'SourceFiles/Mangalore/tex/T_SKY_None.hdr'; t.destination_path=SD; t.destination_name='T_SKY_None'; t.automated=True; t.replace_existing=True; at.import_asset_tasks([t]); eal.save_asset(D0,False)
if 'sky' in ARGS or not eal.does_asset_exist(MT+'/M_MG_Sky4'):
    m=Mat('M_MG_Sky4',shading_model=SM.MSM_UNLIT,two_sided=True,is_sky=True); v=m.e('CameraVectorWS'); t=m.one('Time'); P_=lambda n,d:m.par(n,d)
    # the photo is turned so that its sun stands where the light comes from, lifted or lowered to the right height (EP photo -> ED here); the clouds drift: two readings, each pushed by the wind for a while, then faded over; the sun itself stays
    CO='''float3 d=-V; float a=SA; float2 s=float2(cos(a),sin(a)); float x=d.x*s.x+d.y*s.y,y=-d.x*s.y+d.y*s.x; float e=asin(clamp(d.z,-1,1)); float ep=e<ED?e*EP/ED:EP+(e-ED)*(1.5708-EP)/(1.5708-ED); ep=ep>.012?ep:.012*exp((ep-.012)*30.); float l=max(length(float2(x,y)),1e-4); float3 q=float3(x/l*cos(ep),y/l*cos(ep),sin(ep)); float ph=frac(T/84.+K*.5)-.5; float keep=saturate((1-dot(q,float3(cos(EP),0,sin(EP))))*12.); float2 pl=q.xy/(q.z+.22)+float2(.35,.94)*ph*.034*DR*keep*saturate(q.z*7.); float r2=dot(pl,pl); const float k2=.22; float zz=(-k2*r2+sqrt(max(k2*k2*r2*r2-(1+r2)*(k2*k2*r2-1),0)))/(1+r2); float3 w=normalize(float3(pl*(zz+k2),zz)); q=q.z>.02?normalize(lerp(q,w,saturate(q.z*20.-.4))):q; return float3(q.x*cos(PA)-q.y*sin(PA),q.x*sin(PA)+q.y*cos(PA),q.z);'''
    I=dict(V=v,T=t,SA=P_('SunYaw',0.),PA=P_('PhotoYaw',0.),EP=P_('ElPhoto',.7),ED=P_('ElHere',.7),DR=P_('Drift',1.)); ds=[m.hl(CO,'FLOAT3',K=m.num(float(k)),**I) for k in(0,1)]; cb=[]
    for d in ds: s=m.e('TextureSampleParameterCube',parameter_name='Sky',texture=eal.load_asset(D0),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR); m.c(d,s,'UVs' if 'UVs' in [str(x) for x in mel.get_material_expression_input_names(s)] else 'Coordinates'); cb.append((s,'RGB'))
    C=lambda n:P_(n,0.)
    MO=m.hl('float3 d=-V; float3 M=float3(cos(ED)*cos(SA),cos(ED)*sin(SA),sin(ED)); float3 u=normalize(cross(M,float3(0,0,1))),w=cross(u,M); return float2(dot(d,u),-dot(d,w))/.0105*.5+.5;','FLOAT2',V=v,SA=I['SA'],ED=I['ED']); mt=m.e('TextureSample',texture=tex('Moon_D'),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR,sampler_source=unreal.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS); m.c(MO,mt,'UVs')
    n=m.hl('''float3 d=-V; float z=d.z; float2 s=float2(cos(SA),sin(SA)); float f=abs(frac(T/84.)-.5)*2.; float3 c=lerp(S1,S0,smoothstep(0,1,1-f))*BR; float l=max(dot(c,float3(.2126,.7152,.0722)),1e-5); float cap=View.RealTimeReflectionCapture>0?CR:CP; c/=1+l/max(cap,1e-3); float cloud=saturate(l/max(HR.g*1.5,1e-4));
float sd=saturate(dot(normalize(float3(d.xy,.001)),float3(s,0))*.5+.5); float3 hc=lerp(HR,HT,pow(sd,6.)); float hz=saturate(exp(-max(z,0)*13.)*HA+step(z,0)); c=lerp(c,hc,hz); c+=GLC*exp(-max(z,0)*6.)*GL; c*=View.RealTimeReflectionCapture>0?1.:VD;
float3 sp=d*170.,ce=floor(sp); float h=frac(sin(dot(ce,float3(127.1,311.7,74.7)))*43758.5453); float3 of=frac(sin(float3(dot(ce,float3(269.5,183.3,246.1)),dot(ce,float3(113.5,271.9,124.6)),dot(ce,float3(41.7,289.3,97.1))))*43758.5453)-.5; float q=length(frac(sp)-.5-of*.6); c+=step(.9955,h)*smoothstep(.15,0.,q)*1.5*pow(frac(h*917.3),3.)*(.75+.25*sin(T*(3.+6.*frac(h*37.7))+h*600.))*smoothstep(.05,.35,z)*float3(.85,.92,1.1)*ST*(View.RealTimeReflectionCapture>0?0.:1.);
float3 M=float3(cos(ED)*s.x,cos(ED)*s.y,sin(ED)); float disc=smoothstep(1.,.95,length((MU-.5)*2.))*step(0,dot(d,M))*MN; c=lerp(c,pow(MD,1.2)*float3(1.,.97,.90)*2.4,disc*MA); c+=FL*float3(.72,.84,1.)*(.10+.75*cloud)*(.35+.65*smoothstep(-.6,.9,dot(d,normalize(float3(.4,-.6,.35)))));
return c;''','FLOAT3',V=v,T=t,S0=cb[0],S1=cb[1],SA=I['SA'],ED=I['ED'],BR=P_('Bright',1.),CP=P_('Cap',30.),CR=P_('CapCapture',4.),VD=P_('ViewDim',1.),HR=m.vec('Haze',(.3,.35,.4)),HT=m.vec('HazeSun',(.5,.45,.4)),HA=P_('HazeAmount',.62),GL=C('CityGlow'),GLC=m.num([.055,.031,.014]),ST=C('Stars'),MU=MO,MD=(mt,'RGB'),MA=(mt,'A'),MN=C('Moon'),FL=m.cp('Storm'))
    m.out(EMISSIVE_COLOR=n,WORLD_POSITION_OFFSET=m.hl('return C-O;','FLOAT3',C=m.one('CameraPositionWS'),O=m.one('ObjectPositionWS'))); m.done(False,rain=False); log.append('sky surface')
p=MT+'/MI_MG_Sky'; i=eal.load_asset(p); mel.set_material_instance_parent(i,eal.load_asset(MT+'/M_MG_Sky4')); mel.update_material_instance(i); eal.save_loaded_asset(i,False)
A={a.get_actor_label():a for a in eas.get_all_level_actors() if a.get_actor_label().startswith('SKY_')}; dome=A['SKY_Sunset Dome']; dome.static_mesh_component.set_material(0,i); dome.set_editor_property('tags',['Dome'])
for n in('SKY_Noon','SKY_Night'):
    if n in A: eas.destroy_actor(A[n])
def put(o,**k):
    for a,b in k.items():
        try: o.set_editor_property(a,b)
        except Exception as x: log.append(a+' '+str(x)[:70])
L=[a for a in A.values() if isinstance(a,unreal.DirectionalLight)][0]; put(L.light_component,light_source_angle=.53,indirect_lighting_intensity=1.,contact_shadow_length=.05,contact_shadow_length_in_ws=False,dynamic_shadow_distance_movable_light=20000.,enable_light_shaft_bloom=True,bloom_scale=0.,bloom_threshold=0.,bloom_max_brightness=6.)
S=A['SKY_Sky Light'].light_component; put(S,real_time_capture=True,cubemap_resolution=256,intensity=1.,light_color=unreal.Color(r=255,g=255,b=255),lower_hemisphere_is_black=True,cubemap=None)
H=A['SKY_Evening Haze'].component; put(H,enable_volumetric_fog=True,volumetric_fog_distance=9000.,volumetric_fog_extinction_scale=1.,volumetric_fog_scattering_distribution=.6,volumetric_fog_albedo=unreal.Color(r=236,g=238,b=242),directional_inscattering_exponent=6.,start_distance=600.,fog_max_opacity=.94)
G=A['SKY_Camera Look']; G.set_editor_property('priority',0.); G.set_editor_property('blend_weight',1.); G.set_editor_property('tags',['Look']); st=G.get_editor_property('settings')
for a,b in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_HISTOGRAM,auto_exposure_speed_up=2.4,auto_exposure_speed_down=1.2,bloom_threshold=-1.,scene_fringe_intensity=.06,local_exposure_highlight_contrast_scale=.88,local_exposure_shadow_contrast_scale=.86,local_exposure_detail_strength=1.05,lumen_skylight_leaking=.02).items():
    try: st.set_editor_property('override_'+a,True); st.set_editor_property(a,b)
    except Exception as x: log.append('pp '+a+str(x)[:60])
G.set_editor_property('settings',st)
P=B+'/Player/BP_DayTime'; X=eal.load_asset(P)
if 'nobp' not in ARGS:
    sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary
    def comps(): return {str(SF.get_variable_name(SF.get_data(h))):h for h in sds.k2_gather_subobject_data_for_blueprint(X)}
    Cc=comps(); root=sds.k2_gather_subobject_data_for_blueprint(X)[0]
    for n in('RainRing0','RainRing1','RainRing2'):      # the old rain: three rings of streaks
        if n in Cc: sds.delete_subobjects(root,[Cc[n]],X)
    Cc=comps()
    for n,cls in(('CoverCam',unreal.SceneCaptureComponent2D),('Drops',unreal.StaticMeshComponent),('Splash',unreal.StaticMeshComponent)):
        if n not in Cc: q_=unreal.AddNewSubobjectParams(); q_.set_editor_property('parent_handle',root); q_.set_editor_property('new_class',cls); q_.set_editor_property('blueprint_context',X); h,e=sds.add_new_subobject(q_); sds.rename_subobject(h,unreal.Text(n)); Cc=comps()
    cam=SF.get_object(SF.get_data(Cc['CoverCam'])); put(cam,projection_type=unreal.CameraProjectionMode.PERSPECTIVE,fov_angle=35.4893,texture_target=RTC,capture_source=unreal.SceneCaptureSource.SCS_SCENE_DEPTH,capture_every_frame=False,capture_on_movement=False,always_persist_rendering_state=True,max_view_distance_override=30000.)
    F=[]
    for n in 'Fog Atmosphere DynamicShadows Lighting Translucency Particles PostProcessing AntiAliasing LumenGlobalIllumination LumenReflections SkyLighting ContactShadows VolumetricFog Decals Bloom MotionBlur AmbientOcclusion'.split(): f_=unreal.EngineShowFlagsSetting(); f_.set_editor_property('show_flag_name',n); f_.set_editor_property('enabled',False); F.append(f_)
    put(cam,show_flag_settings=F)
    for n in('Drops','Splash'):
        c=SF.get_object(SF.get_data(Cc[n])); put(c,cast_shadow=False,visible=False,mobility=unreal.ComponentMobility.MOVABLE,affect_distance_field_lighting=False,visible_in_ray_tracing=False,affect_dynamic_indirect_lighting=False,bounds_scale=3.); c.set_collision_profile_name('NoCollision'); g='/Game/Mangalore/Meshes/Rain/SM_MG_Rain_'+n
        if eal.does_asset_exist(g): put(c,static_mesh=eal.load_asset(g)); c.set_material(0,eal.load_asset(f'{MT}/M_MG_Rain_{n}'))
    FL,ST_,BO,IN='Float','String','Boolean','Integer'; AU='AudioComponent Object Reference'
    for n,t in dict(T='Map of String to Float',Skies='Array of TextureCube Soft Object Reference',Booms='Array of SoundBase Object Reference',MS=ST_,Mode=IN,Shown=IN,Stage=IN,StageT=FL,Dirty=BO,Fresh=BO,Snap=BO,LampMode=IN,WetMode=IN,WindSet=FL,WetC=FL,RainC=FL,LampC=FL,NightC=FL,CapAt='Vector Structure',CapT=FL,Capped=BO,BoltT=FL,Bolt=FL,BoomT=FL,StormC=FL,SkyC=FL,OutOn=BO,OutLamps='Array of Actor Object Reference',ShowAt=FL,Weather=IN,Auto=FL,DomeM='MaterialInstanceDynamic Object Reference',Sun='DirectionalLight Object Reference',Sky='SkyLight Object Reference',Haze='ExponentialHeightFog Object Reference',LookG='PostProcessVolume Object Reference',RainM='MaterialInstanceDynamic Object Reference',BedG=AU,BedN=AU,BedM=AU,BedL=AU,BedR=AU,BedW=AU,BedT=AU,VG=FL,VN=FL,VM=FL,VL=FL,VR=FL,VW=FL).items():
        try: await call_tool(BT+'AddVariable',blueprint=X,variableName=n,typeName=t)
        except Exception as e: 'already' in str(e) or 'exist' in str(e) or log.append(n+': '+str(e)[:200])
    V=lambda n:f'(`BlueprintMapLibrary.Map_Find` (`self.T`) (`KismetStringLibrary.Concat_StrStr` (`self.MS`) "{n}"))'; mpc=lambda n,v:f'(`KismetMaterialLibrary.SetScalarParameterValue` :`Collection` "{MT}/MPC_MG.MPC_MG" :`ParameterName` "{n}" :`ParameterValue` {v})'; RGB=lambda a,b,c:f'(`KismetMathLibrary.MakeColor` {V(a)} {V(b)} {V(c)} 1.0)'; DM=lambda n,v:f'(`MaterialInstanceDynamic.SetScalarParameterValue` (`self.DomeM`) "{n}" {v})'
    bed=lambda v,s:f'(set `self.{v}` (`GameplayStatics.SpawnSound2D` :`Sound` "/Game/Mangalore/Sounds/{s}.{s}" :`VolumeMultiplier` 0.01))'; RAD=lambda n:f'(* 0.0174533 {V(n)})'; PCM='(`GameplayStatics.GetPlayerCameraManager` 0)'; FADE=lambda a,b,s,h:f'(`PlayerCameraManager.StartCameraFade` :`self` {PCM} :`FromAlpha` {a} :`ToAlpha` {b} :`Duration` {s} :`Color` (struct :`R` 0.0 :`G` 0.0 :`B` 0.0 :`A` 1.0) :`bShouldFadeAudio` false :`bHoldWhenFinished` {h})'
    LC='(`Light.LightComponent` (`self.Sun`))'; HC='(`ExponentialHeightFog.Component` (`self.Haze`))'; SL='(`SkyLight.LightComponent` (`self.Sky`))'; vol=lambda b,v:f'(`AudioComponent.SetVolumeMultiplier` :`self` (`self.{b}`) :`NewVolumeMultiplier` (+ 0.003 (* Out {v})))'
    D=f'''
(event `self.ReceiveBeginPlay`
  (set `self.Sun` (`GameplayStatics.GetActorOfClass` :`ActorClass` "/Script/Engine.DirectionalLight"))
  (set `self.Sky` (`GameplayStatics.GetActorOfClass` :`ActorClass` "/Script/Engine.SkyLight"))
  (set `self.Haze` (`GameplayStatics.GetActorOfClass` :`ActorClass` "/Script/Engine.ExponentialHeightFog"))
  (bind Looks (`GameplayStatics.GetAllActorsWithTag` :`Tag` "Look"))
  (for p Looks
    (bind (Pv Pk) (cast `/Script/Engine.PostProcessVolume` p :!pure true))
    (if Pk
      (set `self.LookG` Pv)))
  (bind Domes (`GameplayStatics.GetAllActorsWithTag` :`Tag` "Dome"))
  (for d Domes
    (set `self.DomeM` (`PrimitiveComponent.CreateDynamicMaterialInstance` :`self` (`Actor.GetComponentByClass` d "/Script/Engine.StaticMeshComponent") :`ElementIndex` 0)))
  (set `self.OutLamps` (`GameplayStatics.GetAllActorsWithTag` :`Tag` "OutLamp"))
  (set `self.OutOn` true)
  (set `self.ShowAt` -100.0)
  (set `self.Shown` -1)
  {bed('BedG','City_Evening')}
  {bed('BedN','City_Afternoon')}
  {bed('BedM','City_Night')}
  {bed('BedL','Leaves_Wind')}
  {bed('BedR','Drip_After_Rain')}
  {bed('BedW','Rain_Loop')}
  {bed('BedT','Roof_Rain')}
  (set `self.Snap` true)
  (`KismetSystemLibrary.Delay` 3.0)
  (set `self.CapT` 9.0)
  (`KismetSystemLibrary.ExecuteConsoleCommand` :`Command` "grass.GrassMap.EvictAll 1")
  (`KismetSystemLibrary.ExecuteConsoleCommand` :`Command` "grass.FlushCache"))
(event `Mood`
  (params (N :type Integer))
  (set `self.Mode` N)
  (set `self.Snap` true))
(event `Tune`
  (params (K :type String) (Nv :type Float))
  (`BlueprintMapLibrary.Map_Add` (`self.T`) (`KismetStringLibrary.Concat_StrStr` (`self.MS`) K) Nv)
  (`self.Apply`))
(event `Probe`
  (`KismetSystemLibrary.PrintString` :`InString` (`KismetStringLibrary.Concat_StrStr` "PROBE depth middle " (`KismetStringLibrary.Conv_ColorToString` (`KismetRenderingLibrary.ReadRenderTargetRawUV` :`TextureRenderTarget` "/Game/Mangalore/Textures/RT_MG_Cover.RT_MG_Cover" :`U` 0.5 :`V` 0.5)))))
(event `Apply`
  (set `self.MS` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` (`self.Mode`)) "."))
  (set `self.ShowAt` (`KismetSystemLibrary.GetGameTimeInSeconds`))
  (set `self.LampC` (select `int` (`self.LampMode`) :`0` {V('lamps')} :`1` (`KismetMathLibrary.FMax` 1.1 {V('lamps')}) :`2` 0.0))
  (bind PoolNow (select `int` (`self.LampMode`) :`0` {V('pool')} :`1` (`KismetMathLibrary.FMax` 0.25 {V('pool')}) :`2` 0.0))
  (set `self.WetC` (select `int` (`self.WetMode`) :`0` {V('wet')} :`1` 0.0 :`2` 1.0))
  (set `self.RainC` {V('rain')})
  (set `self.StormC` {V('storm')})
  (set `self.NightC` {V('night')})
  (bind NightS (`GameplayStatics.GetAllActorsWithTag` :`Tag` "NightSound"))
  (for q NightS
    (`AudioComponent.SetVolumeMultiplier` :`self` (`Actor.GetComponentByClass` q "/Script/Engine.AudioComponent") :`NewVolumeMultiplier` (`KismetMathLibrary.SelectFloat` 0.7 0.002 (> (`self.NightC`) 0.45))))
  (bind DayS (`GameplayStatics.GetAllActorsWithTag` :`Tag` "DaySound"))
  (for q DayS
    (`AudioComponent.SetVolumeMultiplier` :`self` (`Actor.GetComponentByClass` q "/Script/Engine.AudioComponent") :`NewVolumeMultiplier` (`KismetMathLibrary.SelectFloat` 0.002 0.6 (or (> (`self.NightC`) 0.45) (> (`self.RainC`) 0.4)))))
  (bind Raining (> (`self.RainC`) 0.05))
  (bind WetOnes (`GameplayStatics.GetAllActorsWithTag` :`Tag` "RainOnly"))
  (for q WetOnes
    (`Actor.SetActorHiddenInGame` :`self` q :`bNewHidden` (not Raining))
    (`Actor.SetActorEnableCollision` :`self` q :`bNewActorEnableCollision` Raining))
  (bind DryOnes (`GameplayStatics.GetAllActorsWithTag` :`Tag` "DryOnly"))
  (for q DryOnes
    (`Actor.SetActorHiddenInGame` :`self` q :`bNewHidden` Raining)
    (`Actor.SetActorEnableCollision` :`self` q :`bNewActorEnableCollision` (not Raining)))
  (set `self.VG` {V('bg')})
  (set `self.VN` {V('bn')})
  (set `self.VM` {V('bm')})
  (set `self.VL` {V('bl')})
  (set `self.VR` {V('br')})
  (set `self.VW` {V('bw')})
  (set `self.CapT` 9.0)
  (set `self.BoltT` 3.0)
  (bind Pic (`KismetSystemLibrary.LoadAsset_Blocking` (`KismetArrayLibrary.Array_Get` (`self.Skies`) (`self.Mode`))))
  (bind (Cube Ck) (cast `/Script/Engine.TextureCube` Pic :!pure true))
  (if (and Ck (`KismetSystemLibrary.IsValid` (`self.DomeM`)))
    (`MaterialInstanceDynamic.SetTextureParameterValue` (`self.DomeM`) "Sky" Cube)
    {DM('SunYaw',f"(`KismetMathLibrary.Atan2` (- (`KismetMathLibrary.Cos` {RAD('az')})) (`KismetMathLibrary.Sin` {RAD('az')}))")}
    {DM('PhotoYaw',RAD('photo'))}
    {DM('ElPhoto',RAD('elp'))}
    {DM('ElHere',RAD('up'))}
    {DM('Drift',V('drift'))}
    {DM('Bright',V('bright'))}
    {DM('Cap',V('cap'))}
    {DM('CapCapture',V('capr'))}
    {DM('ViewDim',V('vdim'))}
    {DM('CityGlow',V('glow'))}
    {DM('Stars',V('stars'))}
    {DM('Moon',V('moon'))}
    (`MaterialInstanceDynamic.SetVectorParameterValue` (`self.DomeM`) "Haze" {RGB('hr','hg','hb')})
    (`MaterialInstanceDynamic.SetVectorParameterValue` (`self.DomeM`) "HazeSun" {RGB('tr','tg','tb')}))
  (`Actor.K2_SetActorRotation` (`self.Sun`) (`KismetMathLibrary.MakeRotator` :`Roll` 0.0 :`Pitch` (- {V('up')}) :`Yaw` (+ {V('az')} 90.0)) false)
  (`LightComponent.SetLightColor` {LC} {RGB('sr','sg','sb')} true)
  (`LightComponent.SetIntensity` {LC} {V('sun')})
  (`SceneComponent.SetVisibility` :`self` {LC} :`bNewVisibility` (> {V('sun')} 0.001))
  (`LightComponent.SetVolumetricScatteringIntensity` {LC} {V('vol')})
  (`LightComponent.SetBloomScale` {LC} {V('shaft')})
  (bind (Dl Dk) (cast `/Script/Engine.DirectionalLightComponent` {LC} :!pure true))
  (if Dk
    (`DirectionalLightComponent.SetLightSourceAngle` Dl {V('angle')}))
  (`SkyLightComponent.SetIntensity` {SL} 1.0)
  (`SkyLightComponent.SetLowerHemisphereColor` {SL} {RGB('gr','gg','gb')})
  (`ExponentialHeightFogComponent.SetFogDensity` {HC} {V('fog')})
  (`ExponentialHeightFogComponent.SetFogHeightFalloff` {HC} {V('fall')})
  (`ExponentialHeightFogComponent.SetSecondFogDensity` {HC} {V('mist')})
  (`ExponentialHeightFogComponent.SetSecondFogHeightFalloff` {HC} 1.1)
  (`ExponentialHeightFogComponent.SetSecondFogHeightOffset` {HC} (- -1500.0 (.z (`Actor.K2_GetActorLocation` (`self.Haze`)))))
  (`ExponentialHeightFogComponent.SetFogInscatteringColor` {HC} {RGB('fr','fg','fb')})
  (`ExponentialHeightFogComponent.SetDirectionalInscatteringColor` {HC} {RGB('dr','dg','db')})
  (setmembers `PostProcessSettings` :`StructRef` (`PostProcessVolume.Settings` (`self.LookG`)) :`AutoExposureBias` {V('exp')} :`AutoExposureMinBrightness` {V('lo')} :`AutoExposureMaxBrightness` {V('hi')} :`BloomIntensity` {V('bloom')} :`VignetteIntensity` {V('vig')} :`FilmGrainIntensity` {V('grain')} :`WhiteTemp` {V('temp')} :`ColorSaturation` (`KismetMathLibrary.MakeVector4` {V('sat')} {V('sat')} {V('sat')} 1.0) :`ColorContrast` (`KismetMathLibrary.MakeVector4` {V('con')} {V('con')} {V('con')} 1.0))
  {mpc('Night',V('night'))}
  {mpc('Noon',V('noon'))}
  {mpc('Dust',V('dust'))}
  {mpc('Cloud',V('cloud'))}
  {mpc('Wet','(`self.WetC`)')}
  {mpc('Rain','(`self.RainC`)')}
  {mpc('Lamps','(`self.LampC`)')}
  {mpc('Pool','PoolNow')}
  {mpc('Storm','0.0')}
  {mpc('Wind',f"(* (`self.WindSet`) {V('wind')})")}
  (bind Falling (> (`self.RainC`) 0.02))
  (`SceneComponent.SetVisibility` :`self` (`self.Drops`) :`bNewVisibility` Falling)
  (`SceneComponent.SetVisibility` :`self` (`self.Splash`) :`bNewVisibility` Falling)
  (if (and (<= (`self.WetC`) 0.01) (<= (`self.RainC`) 0.02))
    (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "{MT}/MPC_MG.MPC_MG" :`ParameterName` "CoverAt" :`ParameterValue` (`KismetMathLibrary.MakeColor` 0.0 0.0 -1000000.0 6400.0)))
  (bind DarkNow (> (`self.LampC`) 0.32))
  (if (!= DarkNow (`self.OutOn`))
    (set `self.OutOn` DarkNow)
    (for q (`self.OutLamps`)
      (`SceneComponent.SetVisibility` :`self` (`Actor.GetComponentByClass` q "/Script/Engine.LocalLightComponent") :`bNewVisibility` DarkNow))))
(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (if (`self.Fresh`)
    (set `self.Fresh` false)
    (`self.Apply`))
  (if (`self.Snap`)
    (set `self.Snap` false)
    (set `self.Dirty` false)
    (set `self.Shown` (`self.Mode`))
    (set `self.Stage` 0)
    (`self.Apply`)
    (elif (and (== (`self.Stage`) 0) (or (`self.Dirty`) (!= (`self.Mode`) (`self.Shown`))))
      (set `self.Dirty` false)
      (set `self.Stage` 1)
      (set `self.StageT` 0.0)
      {FADE('0.0','1.0','0.30','true')}
      (else
      (if (> (`self.Stage`) 0)
        (set `self.StageT` (+ (`self.StageT`) DeltaSeconds))
        (if (and (== (`self.Stage`) 1) (> (`self.StageT`) 0.36))
          (set `self.Stage` 2)
          (set `self.StageT` 0.0)
          (set `self.Shown` (`self.Mode`))
          (`self.Apply`)
          (else
            (if (and (== (`self.Stage`) 2) (> (`self.StageT`) 0.60))
              (set `self.Stage` 0)
              {FADE('1.0','0.0','0.80','false')})))))))
  (bind Eye (`PlayerCameraManager.GetCameraLocation` {PCM}))
  (bind (Who Ok) (cast `/Game/NorthernSky/Player/BP_Man` (`GameplayStatics.GetPlayerPawn` 0) :!pure true))
  (if Ok
    (bind Out (- 1.0 (* 0.86 (`/Game/NorthernSky/Player/BP_Man.Inside` Who))))
    {vol('BedG','(`self.VG`)')}
    {vol('BedN','(`self.VN`)')}
    {vol('BedM','(`self.VM`)')}
    {vol('BedL','(* (`self.VL`) (`KismetMathLibrary.FClamp` (`self.WindSet`) 0.2 1.6))')}
    {vol('BedR','(`self.VR`)')}
    {vol('BedW','(`self.VW`)')}
    (`AudioComponent.SetVolumeMultiplier` :`self` (`self.BedT`) :`NewVolumeMultiplier` (+ 0.003 (* (- 1.0 Out) (* 0.85 (`self.RainC`)))))
    (if (and (<= (`self.BoomT`) 0.0) (> (`self.BoomT`) -50.0))
      (set `self.BoomT` -100.0)
      (`GameplayStatics.PlaySound2D` :`Sound` (`KismetArrayLibrary.Array_Get` (`self.Booms`) (`KismetMathLibrary.RandomInteger` 3)) :`VolumeMultiplier` (* Out (`KismetMathLibrary.RandomFloatInRange` 0.55 1.0)) :`PitchMultiplier` (`KismetMathLibrary.RandomFloatInRange` 0.85 1.1))))
  (if (or (> (`self.WetC`) 0.01) (> (`self.RainC`) 0.02))
    (set `self.CapT` (+ (`self.CapT`) DeltaSeconds))
    (if (> (`self.RainC`) 0.02)
      (`SceneComponent.K2_SetWorldLocation` :`self` (`self.Drops`) :`NewLocation` Eye :`bSweep` false :`bTeleport` true)
      (`SceneComponent.K2_SetWorldLocation` :`self` (`self.Splash`) :`NewLocation` Eye :`bSweep` false :`bTeleport` true))
    (if (or (> (`KismetMathLibrary.Vector_Distance` Eye (`self.CapAt`)) 420.0) (and (> (`self.CapT`) 8.0) (< (`self.CapT`) 1000.0)))
      (set `self.CapT` (`KismetMathLibrary.SelectFloat` 5.0 2000.0 (< (- (`KismetSystemLibrary.GetGameTimeInSeconds`) (`self.ShowAt`)) 9.0)))
      (set `self.CapAt` Eye)
      (`SceneComponent.K2_SetWorldLocationAndRotation` :`self` (`self.CoverCam`) :`NewLocation` (+ Eye (`KismetMathLibrary.MakeVector` 0.0 0.0 10000.0)) :`NewRotation` (`KismetMathLibrary.MakeRotator` :`Roll` 0.0 :`Pitch` -90.0 :`Yaw` 0.0) :`bSweep` false :`bTeleport` true)
      (`SceneCaptureComponent2D.CaptureScene` (`self.CoverCam`))
      (`KismetMaterialLibrary.SetVectorParameterValue` :`Collection` "{MT}/MPC_MG.MPC_MG" :`ParameterName` "CoverAt" :`ParameterValue` (`KismetMathLibrary.MakeColor` (.x Eye) (.y Eye) (+ (.z Eye) 10000.0) 0.64))))
  (if (> (`self.StormC`) 0.01)
    (set `self.BoltT` (- (`self.BoltT`) DeltaSeconds))
    (set `self.BoomT` (- (`self.BoomT`) DeltaSeconds))
    (if (< (`self.BoltT`) 0.0)
      (set `self.BoltT` (/ (`KismetMathLibrary.RandomFloatInRange` 5.0 17.0) (`self.StormC`)))
      (set `self.Bolt` (`KismetMathLibrary.RandomFloatInRange` 0.45 1.0))
      (set `self.BoomT` (`KismetMathLibrary.RandomFloatInRange` 0.5 4.5)))
    (if (> (`self.Bolt`) 0.0)
      (set `self.Bolt` (- (`self.Bolt`) (* DeltaSeconds 1.5)))
      (bind Fl (`KismetMathLibrary.FClamp` (* (`self.Bolt`) (+ 0.45 (* 0.75 (`KismetMathLibrary.Sin` (* 41.0 (`KismetSystemLibrary.GetGameTimeInSeconds`)))))) 0.0 1.0))
      {mpc('Storm','(* Fl 1.6)')}
      (`SkyLightComponent.SetIntensity` {SL} (+ 1.0 (* Fl (`KismetMathLibrary.SelectFloat` 26.0 2.4 (> (`self.NightC`) 0.8)))))
      (if (<= (`self.Bolt`) 0.0)
        {mpc('Storm','0.0')}
        (`SkyLightComponent.SetIntensity` {SL} 1.0)))))
'''
    try:
        r=await call_tool(DS+'Read',assetPath=X.get_path_name()); old=re.findall(r'^\((event|fn) `((?:[^`\\]|\\.)*)`',r['dsl'] if isinstance(r,dict) else r.dsl,re.M); new={n for _,n in re.findall(r'^\((event|fn) `((?:[^`\\]|\\.)*)`',D,re.M)}; D+=''.join(f'\n({k} `{n}` :!delete)' for k,n in old if n not in new and n!='UserConstructionScript')
    except Exception as e: log.append('read '+str(e)[:300])
    try: await call_tool(DS+'Write',assetPath=X.get_path_name(),dsl=D)
    except Exception as e: log.append('write '+str(e)[:3000])
    try: r=await call_tool(BT+'CompileBlueprint',blueprint=X); str(r) not in('None','[]','{}','') and log.append('compile said '+str(r)[:1500])
    except Exception as e: log.append('compile '+str(e)[:1800])
d=unreal.get_default_object(X.generated_class()); T={f'{i}.{k}':float(v) for i,(_,_,r) in enumerate(ROW) for k,v in r.items()}
def nums():
    d=unreal.get_default_object(X.generated_class())
    for k,v in dict(T=T,Skies=[eal.load_asset(f'{SD}/T_SKY_{key}') for key,_,_ in ROW],Booms=[eal.load_asset(f'{B}/Sounds/Thunder_{k}') for k in(1,2,3)],Mode=1,WindSet=1.,BoomT=-100.,LampMode=0,WetMode=0).items():
        try: d.set_editor_property(k,v)
        except Exception as x: log.append('number '+k+' '+str(x)[:160])
    d.set_editor_property('auto_receive_input',unreal.AutoReceiveInput.DISABLED); tk=d.get_editor_property('primary_actor_tick'); tk.set_editor_property('tick_even_when_paused',True); d.set_editor_property('primary_actor_tick',tk)
nums()
try: await call_tool(BT+'CompileBlueprint',blueprint=X)
except Exception as e: log.append('compile 2 '+str(e)[:300])
nums(); eal.save_loaded_asset(X,False); d=unreal.get_default_object(X.generated_class()); have=len(d.get_editor_property('T')); sk=len(d.get_editor_property('Skies')); eal.save_loaded_asset(MPC,False)
[eas.destroy_actor(a) for a in list(eas.get_all_level_actors()) if a.get_actor_label()=='MG_DayTime']; a=eas.spawn_actor_from_class(X.generated_class(),unreal.Vector(0,0,0)); a.set_actor_label('MG_DayTime'); a.set_folder_path('Mangalore/Light')
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(problems=log,numbers=have,skies=sk,in_level=len(a.get_editor_property('T'))))
