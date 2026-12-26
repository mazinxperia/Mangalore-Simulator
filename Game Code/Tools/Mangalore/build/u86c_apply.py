# Unreal, menus part c: BP_SettingsApply (loads, saves and applies the settings; picture, graphics, sound) and its child BP_SettingsCity, which also knows the city: time of day, weather, the man, trees, people, cars.
# One call does everything: ApplyAll(SG). Only what really changed is sent to Unreal. ARGS: man=on  the man's settings are set (all variables of MAN must exist in BP_Man), man=off  not, nothing = those that exist already
import unreal
exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build/u86_lib.py',encoding='utf-8').read())
# ==================== the places to change numbers ====================
MAN=['ViewMode','CamDist','ViewWidth','HeadMove','ShowBody','WalkFast','RunToggle','MouseSpeed','InvertY','VolSteps']      # settings that go straight into BP_Man (same names, same types)
#        setting    what Unreal gets                                       low   medium  high  ultra      (high = how the game looked on 23 Dec 2026)
LEVELS=(('QShadow','sg.ShadowQuality',                                     '1',  '2',  '2',  '3'),
        ('QShadow','r.Shadow.Virtual.SMRT.RayCountDirectional',            '5',  '7',  '9',  '16'),
        ('QShadow','r.Shadow.Virtual.SMRT.SamplesPerRayDirectional',       '3',  '4',  '5',  '6'),
        ('QLight','sg.GlobalIlluminationQuality',                          '1',  '2',  '2',  '3'),
        ('QLight','r.Lumen.ScreenProbeGather.DownsampleFactor',            '32', '24', '16', '8'),
        ('QLight','r.Lumen.TraceMeshSDFs',                                 '0',  '0',  '0',  '1'),
        ('QReflect','sg.ReflectionQuality',                                '1',  '2',  '2',  '3'),
        ('QTexture','sg.TextureQuality',                                   '1',  '2',  '3',  '3'),
        ('QTrees','sg.FoliageQuality',                                     '1',  '2',  '3',  '3'),
        ('QTrees','grass.densityScale',                                    '0.35','0.7','1.0','1.4'),      # after sg.FoliageQuality, which sets it too
        ('QTrees','grass.CullDistanceScale',                               '0.6','0.8','1.0','1.4'),
        ('QView','r.ViewDistanceScale',                                    '0.6','0.8','1.0','1.25'),
        ('QView','r.Nanite.MaxPixelsPerEdge',                              '2.0','1.4','1.0','1.0'),
        ('Gfx','sg.PostProcessQuality',                                    '1',  '2',  '3',  '3'),
        ('Gfx','sg.AntiAliasingQuality',                                   '1',  '2',  '3',  '3'))
POINTS=(576000.,800000.,1024000.,1350000.); LEAST=(33.,40.,47.,55.)      # how many points are calculated (the rest is scaled up): 960x600, 1130x707, 1280x800, 1470x918 (ultra was 1620x1012 with cinema light: too much for the card, 24 Dec 2026); never below this share of the screen
TREES=('SM_T_','SM_Part_ba','SM_Part_bush','SM_Meadow','SM_Wild','SM_Real_','SM_Red_','SM_Yellow_',      # beginnings of mesh names; from mango_tree on: /Game/Mangalore/Meshes/Free
       'mango_tree','tree_round','neem_tree','gulmohar','rain_tree','tree_tall','cashew_tree','fruit_tree','coconut_palm','palm_tall','banana_plant','bamboo_clump','bush_','oleander','cordyline','calathea','anthurium')
CARS=('SM_V2_','SM_Car_','SM_Part_lorry','SM_Part_bike','SM_Part_bicycle','scooter_','bicycle_','car_covered','jeep_','coach_bus'); NOT=('SM_Car_Wash','SM_Real_AC')      # NOT = begins the same but is something else
MOUSE=(2.5,-2.5,3.)      # turning left and right, up and down (numbers of Unreal) at mouse speed 50 %; the slider goes from a third to three times of that. It works through the player controller: do not use MouseSpeed and InvertY in BP_Man too
TREEFAR=(.55,.80,1.,1.35); CARFAR=(1.,1.,1.6); CITYVOL=1.25      # plants (low to ultra) and vehicles (few, normal, many) are drawn so much further; city volume .8 in the menu = as loud as it was made
TREEKEEP,TREEMOST=20000.,37000.      # cm: plants that are seen further than this never come nearer, and none is drawn further than that: from 300 to 370 m on the far tree crowns (Far_Leaf in u13_mat_far.py) take over, a gap would show
# ======================================================================
MANP='/Game/NorthernSky/Player/BP_Man'; DAY='/Game/Mangalore/Player/BP_DayTime'; TOWN='/Game/Mangalore/Player/BP_PeopleGroup'; MPC='/Game/Mangalore/Materials/MPC_MG.MPC_MG'; g=lambda n:f'(`{SG}.{n}` S)'; SGT=f'(S :type "{SG} Object Reference")'
X=new_bp('BP_SettingsApply',unreal.Actor); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF_=unreal.SubobjectDataBlueprintFunctionLibrary
def parts(): return {str(SF_.get_variable_name(SF_.get_data(h))):h for h in sds.k2_gather_subobject_data_for_blueprint(X)}
C=parts()
if 'Look' not in C: p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',sds.k2_gather_subobject_data_for_blueprint(X)[0]); p.set_editor_property('new_class',unreal.PostProcessComponent); p.set_editor_property('blueprint_context',X); h,e=sds.add_new_subobject(p); sds.rename_subobject(h,unreal.Text('Look')); C=parts()
q=SF_.get_object(SF_.get_data(C['Look'])); [q.set_editor_property(k,v) for k,v in dict(unbound=True,priority=100.,blend_weight=1.,enabled=True).items()]
await variables(X,('SG','Sent','MixOn'),SG=f'{SG} Object Reference',Sent='Map of String to String',MixOn='Boolean',FullNow='Boolean',Size='Vector2D Structure')
LV=lambda n,*v:f'(select `int` {g(n)} '+' '.join(f':`{i}` "{x}"' for i,x in enumerate(v))+')'; FS=lambda x:f'(`KismetStringLibrary.Conv_DoubleToString` {x})'; F4=lambda n,v:f'(select `int` {g(n)} '+' '.join(f':`{i}` {x:.3f}' for i,x in enumerate(v))+')'
PCT=f"(`KismetMathLibrary.FClamp` (* 100.0 (`KismetMathLibrary.Sqrt` (/ {F4('Gfx',POINTS)} (`KismetMathLibrary.FMax` 1.0 (* VX VY))))) {F4('Gfx',LEAST)} 100.0)"      # share of the screen that is calculated; from 60 pictures per second on Unreal may go down to 78 % of it to hold the speed
PP='(`PostProcessComponent.Settings` (`self.Look`))'; SETM=lambda **k:f'(setmembers `PostProcessSettings` :`StructRef` {PP} '+' '.join(f':`{a}` {b}' for a,b in k.items())+')'; Q4=lambda *v:'(struct :`X` %.3f :`Y` %.3f :`Z` %.3f :`W` %.3f)'%v
VOL=lambda c,v:f'(`GameplayStatics.SetSoundMixClassOverride` :`InSoundMixModifier` "{U}/SM_MG_Mix.SM_MG_Mix" :`InSoundClass` "{c}" :`Volume` {v} :`Pitch` 1.0 :`FadeInTime` 0.15 :`bApplyToChildren` true)'
D=f'''
(event `Fetch`
  (if (`GameplayStatics.DoesSaveGameExist` "mangalore" 0)
    (bind Raw (`GameplayStatics.LoadGameFromSlot` "mangalore" 0))
    (bind (Old Ok) (cast `{SG}` Raw :!pure true))
    (if Ok
      (set `self.SG` Old)))
  (if (not {IV('(`self.SG`)')})
    (`self.Fresh`)))
(event `Fresh`
  (bind Made (`GameplayStatics.CreateSaveGameObject` :`SaveGameClass` "{SG}.SG_Mangalore_C"))
  (bind (New Good) (cast `{SG}` Made :!pure true))
  (if {IV('(`self.SG`)')}
    (set `{SG}.HasPlace` New (`{SG}.HasPlace` (`self.SG`)))
    (set `{SG}.LastPlace` New (`{SG}.LastPlace` (`self.SG`)))
    (set `{SG}.LastYaw` New (`{SG}.LastYaw` (`self.SG`)))
    (set `{SG}.TimeOfDay` New (`{SG}.TimeOfDay` (`self.SG`))))
  (set `self.SG` New))
(event `Keep`
  (if {IV('(`self.SG`)')}
    (bind Went (`GameplayStatics.SaveGameToSlot` (`self.SG`) "mangalore" 0))))
(event `Send`
  (params (K :type String) (V :type String))
  (bind (Was Found) (`BlueprintMapLibrary.Map_Find` (`self.Sent`) K))
  (if (or (not Found) (not (`KismetStringLibrary.EqualEqual_StrStr` Was V)))
    (`BlueprintMapLibrary.Map_Add` (`self.Sent`) K V)
    (`KismetSystemLibrary.ExecuteConsoleCommand` :`Command` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` K " ") V))))
(event `ApplyAll`
  (params {SGT})
  (if {IV('S')}
    (`self.DoGraphics` S)
    (`self.DoPicture` S)
    (`self.DoSound` S)
    (`self.DoCity` S)))
(event `DoCity`
  (params {SGT})
  _)
(event `DoGraphics`
  (params {SGT})
  (bind VS (`WidgetLayoutLibrary.GetViewportSize`))
  (bind (VX VY) (`KismetMathLibrary.BreakVector2D` VS))
  (set `self.Size` VS)
  (if (> (* VX VY) 1000.0)
    (`self.Send` "r.ScreenPercentage" {FS(f"(`KismetMathLibrary.FClamp` (* 100.0 (`KismetMathLibrary.Sqrt` (/ {F4('Gfx',POINTS)} (* VX VY)))) {F4('Gfx',LEAST)} 100.0)")}))'''+''.join(f'\n  (`self.Send` "{c}" {LV(n,*v)})' for n,c,*v in LEVELS)+f'''
  (`self.Send` "t.MaxFPS" (`KismetStringLibrary.Conv_IntToString` {g('Fps')}))
  (bind Hold (>= {g('Fps')} 60))
  (`self.Send` "r.DynamicRes.FrameTimeBudget" {FS(f"(/ 960.0 (`KismetMathLibrary.FMax` 1.0 (`KismetMathLibrary.Conv_IntToDouble` {g('Fps')})))")})
  (`self.Send` "r.DynamicRes.MaxScreenPercentage" {FS(PCT)})
  (`self.Send` "r.DynamicRes.MinScreenPercentage" {FS(f"(* 0.78 {PCT})")})
  (`self.Send` "r.DynamicRes.OperationMode" (`KismetMathLibrary.SelectString` "2" "0" Hold))
  (`self.Send` "r.VSync" (`KismetMathLibrary.SelectString` "1" "0" {g('VSync')}))
  (`self.Send` "r.Tonemapper.Sharpen" {FS(g('Sharp'))})
  (`self.Send` "r.MotionBlur.Amount" {FS(g('MotionBlur'))})
  (if (!= {g('FullScreen')} (`self.FullNow`))
    (set `self.FullNow` {g('FullScreen')})
    (`KismetSystemLibrary.ExecuteConsoleCommand` :`Command` (`KismetMathLibrary.SelectString` "r.SetRes 1920x1080wf" "r.SetRes 1920x1080w" {g('FullScreen')}))))
(event `DoPicture`
  (params {SGT})
  (set `PostProcessComponent.Settings` (`self.Look`) (make `PostProcessSettings`))
  (if (> (`KismetMathLibrary.Abs` (- {g('Bright')} 0.5)) 0.004)
    (bind Lift (`KismetMathLibrary.MultiplyMultiply_FloatFloat` 2.0 (* 1.7 (- {g('Bright')} 0.5))))
    {SETM(ColorGain='(`KismetMathLibrary.MakeVector4` 1.0 1.0 1.0 Lift)')})
  (if (not {g('Grain')})
    {SETM(FilmGrainIntensity='0.0')})
  (if (not {g('Glow')})
    {SETM(BloomIntensity='0.0')})
  (if {g('LensBlur')}
    {SETM(DepthOfFieldFocalDistance=f"(`KismetMathLibrary.SelectFloat` 600.0 (+ {g('CamDist')} 60.0) (== {g('ViewMode')} 0))",DepthOfFieldFstop='1.0',DepthOfFieldSensorWidth='72.0')})
  (if (== {g('PicStyle')} 1)
    {SETM(WhiteTemp='7350.0',ColorSaturation=Q4(1.10,1.08,1.04,1.))}
    (elif (== {g('PicStyle')} 2)
      {SETM(ColorSaturation=Q4(1.,1.,1.,.90),ColorContrast=Q4(1.,1.,1.,1.10),ColorGainShadows=Q4(.93,1.,1.09,1.),ColorGainHighlights=Q4(1.05,1.,.94,1.),VignetteIntensity='0.45')})))
(event `DoSound`
  (params {SGT})
  (if (not (`self.MixOn`))
    (set `self.MixOn` true)
    (`GameplayStatics.PushSoundMixModifier` "{U}/SM_MG_Mix.SM_MG_Mix"))
  {VOL('/Engine/EngineSounds/Master.Master',g('VolAll'))}
  {VOL(U+'/SC_MG_City.SC_MG_City',f"(* {g('VolAll')} (* {CITYVOL} {g('VolCity')}))")}
  {VOL(U+'/SC_MG_Steps.SC_MG_Steps',g('VolAll'))}
  {VOL(U+'/SC_MG_Menu.SC_MG_Menu',f"(* {g('VolAll')} {g('VolMenu')})")}
  {VOL(U+'/SC_MG_Music.SC_MG_Music',f"(* {g('VolAll')} {g('VolMusic')})")})
'''
await write(X,D); await comp(X); cdo(X).set_editor_property('FullNow',True); await comp(X)
# ---- the child that knows the city
Y=new_bp('BP_SettingsCity',X.generated_class()); mc=unreal.get_default_object(eal.load_asset(MANP).generated_class()); have=[]
for n in MAN:
    try: mc.get_editor_property(n); have.append(n)
    except Exception: pass
USE=[] if OPT.get('man')=='off' else MAN if OPT.get('man')=='on' else have
IS='InstancedStaticMeshComponent'; await variables(Y,Known='Boolean',Shown='Boolean',Plants=f'Array of {IS} Object Reference',PlantA='Array of Integer',PlantB='Array of Integer',Rides=f'Array of {IS} Object Reference',RideA='Array of Integer',RideB='Array of Integer',TreeNow='Integer',PeopleNow='Integer',CarNow='Integer',WasFew='Boolean')
def START(n,L):
    T=[f'(`KismetStringLibrary.StartsWith` {n} "{q}")' for q in L]
    while len(T)>1: T=['(or '+' '.join(T[i:i+6])+')' if len(T[i:i+6])>1 else T[i] for i in range(0,len(T),6)]
    return T[0]
TAGN=lambda c,i:f'(`KismetStringLibrary.Conv_StringToInt` (`KismetStringLibrary.Conv_NameToString` (`KismetArrayLibrary.Array_Get` (`ActorComponent.ComponentTags` {c}) {i})))'      # the drawing distance the part was made with (tags of sq_part.py)
E=f'''
(event `self.DoCity`
  (params (S))
  (bind D0 (`GameplayStatics.GetActorOfClass` :`ActorClass` "{DAY}.BP_DayTime_C"))
  (bind (Day Ok) (cast `{DAY}` D0 :!pure true))
  (if Ok
    (if (not (`self.Shown`))
      (set `self.Shown` true)
      (set `{DAY}.Snap` Day true)
      (elif (or (or (!= (`{DAY}.LampMode` Day) {g('LampMode')}) (!= (`{DAY}.WetMode` Day) {g('WetMode')})) (> (`KismetMathLibrary.Abs` (- (`{DAY}.WindSet` Day) (* 2.0 {g('Wind')}))) 0.01))
        (set `{DAY}.Fresh` Day true)))
    (set `{DAY}.Mode` Day {g('TimeOfDay')})
    (set `{DAY}.WetMode` Day {g('WetMode')})
    (set `{DAY}.LampMode` Day {g('LampMode')})
    (set `{DAY}.WindSet` Day (* 2.0 {g('Wind')})))
  (bind Hand (`GameplayStatics.GetPlayerController` 0))
  (if {IV('Hand')}
    (bind Fast (`KismetMathLibrary.MultiplyMultiply_FloatFloat` {MOUSE[2]} (- (* 2.0 {g('MouseSpeed')}) 1.0)))
    (`PlayerController.SetDeprecatedInputYawScale` :`self` Hand :`NewValue` (* {MOUSE[0]} Fast))
    (`PlayerController.SetDeprecatedInputPitchScale` :`self` Hand :`NewValue` (* (`KismetMathLibrary.SelectFloat` {-MOUSE[1]} {MOUSE[1]} {g('InvertY')}) Fast)))
  (bind (Man Here) (cast `{MANP}` (`GameplayStatics.GetPlayerPawn` 0) :!pure true))
  (if Here'''+(''.join(f'\n    (set `{MANP}.{n}` Man {g(n)})' for n in USE) or '\n    _')+f''')
  (if (or (or (!= {g('QTrees')} (`self.TreeNow`)) (!= {g('People')} (`self.PeopleNow`))) (!= {g('Cars')} (`self.CarNow`)))
    (`self.DoTown` S)))
(event `Learn`
  (if (not (`self.Known`))
    (set `self.Known` true)
    (bind All (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "/Script/Engine.Actor"))
    (for a All
      (if (not (or (`Actor.ActorHasTag` a "SQ") (`KismetStringLibrary.StartsWith` (`KismetSystemLibrary.GetObjectName` a) "Landscape")))
        (bind Parts (`Actor.K2_GetComponentsByClass` a "/Script/Engine.{IS}"))
        (for q Parts
          (bind (I Fine) (cast `{IS}` q :!pure true))
          (bind Nm (`KismetSystemLibrary.GetObjectName` (`StaticMeshComponent.StaticMesh` I)))
          (bind Real (not {START('Nm',NOT)}))
          (if (and Real {START('Nm',TREES)})
            (bind z1 (`KismetArrayLibrary.Array_Add` (`self.Plants`) I))
            (bind z2 (`KismetArrayLibrary.Array_Add` (`self.PlantA`) (`{IS}.InstanceStartCullDistance` I)))
            (bind z3 (`KismetArrayLibrary.Array_Add` (`self.PlantB`) (`{IS}.InstanceEndCullDistance` I))))
          (if (and Real {START('Nm',CARS)})
            (bind z4 (`KismetArrayLibrary.Array_Add` (`self.Rides`) I))
            (bind z5 (`KismetArrayLibrary.Array_Add` (`self.RideA`) (`{IS}.InstanceStartCullDistance` I)))
            (bind z6 (`KismetArrayLibrary.Array_Add` (`self.RideB`) (`{IS}.InstanceEndCullDistance` I)))))))))
(event `Reach`
  (params (Part :type "{IS} Object Reference") (From :type Integer) (To :type Integer) (M :type Float) (Keep :type Float) (Most :type Float))
  (bind Eb (`KismetMathLibrary.Conv_IntToDouble` To))
  (bind Ne (`KismetMathLibrary.SelectFloat` Eb (`KismetMathLibrary.FMin` (* M Eb) (`KismetMathLibrary.FMax` Eb Most)) (and (< M 1.0) (> Eb Keep))))
  (if {IV('Part')}
    (`{IS}.SetCullDistances` :`self` Part :`StartCullDistance` (`KismetMathLibrary.Round` (/ (* Ne (`KismetMathLibrary.Conv_IntToDouble` From)) (`KismetMathLibrary.FMax` 1.0 Eb))) :`EndCullDistance` (`KismetMathLibrary.Round` Ne))))
(event `DoTown`
  (params {SGT})
  (`self.Learn`)
  (if (!= {g('QTrees')} (`self.TreeNow`))
    (set `self.TreeNow` {g('QTrees')})
    (for (t i) (`self.Plants`)
      (`self.Reach` t (`KismetArrayLibrary.Array_Get` (`self.PlantA`) i) (`KismetArrayLibrary.Array_Get` (`self.PlantB`) i) {F4('QTrees',TREEFAR)} {TREEKEEP} {TREEMOST}))
    (for sp (`GameplayStatics.GetAllActorsWithTag` :`Tag` "SQP")
      (`self.Leaves` sp)))
  (if (!= {g('People')} (`self.PeopleNow`))
    (set `self.PeopleNow` {g('People')})
    (bind Groups (`GameplayStatics.GetAllActorsOfClass` :`ActorClass` "{TOWN}.BP_PeopleGroup_C"))
    (for (h j) Groups
      (bind (G Gk) (cast `{TOWN}` h :!pure true))
      (bind Off (and (== {g('People')} 0) (== (mod j 2) 1)))
      (`Actor.SetActorHiddenInGame` :`self` h :`bNewHidden` Off)
      (`Actor.SetActorTickEnabled` :`self` h :`bEnabled` (not Off))
      (if Off
        (for w (`{TOWN}.Town` G)
          (`Actor.SetActorHiddenInGame` :`self` w :`bNewHidden` true)))
      (bind (Pl Pk) (cast `{IS}` (`Actor.GetComponentByClass` h "/Script/Engine.{IS}") :!pure true))
      (if Pk
        (`{IS}.SetCullDistances` :`self` Pl :`StartCullDistance` (`KismetMathLibrary.SelectInt` 22000 11000 (== {g('People')} 2)) :`EndCullDistance` (`KismetMathLibrary.SelectInt` 30000 15000 (== {g('People')} 2))))))
  (if (!= {g('Cars')} (`self.CarNow`))
    (set `self.WasFew` (== (`self.CarNow`) 0))
    (set `self.CarNow` {g('Cars')})
    (bind Few1 (== {g('Cars')} 0))
    (for (r n) (`self.Rides`)
      (`self.Reach` r (`KismetArrayLibrary.Array_Get` (`self.RideA`) n) (`KismetArrayLibrary.Array_Get` (`self.RideB`) n) {F4('Cars',CARFAR)} 0.0 90000.0)
      (if (!= (`self.WasFew`) Few1)
        (`self.Sink` r (`KismetMathLibrary.SelectFloat` -60000.0 60000.0 Few1))))
    (for sr (`GameplayStatics.GetAllActorsWithTag` :`Tag` "SQR")
      (`self.Wheels` sr (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.SelectFloat` -60000.0 60000.0 Few1) 0.0 (!= (`self.WasFew`) Few1))))))
(event `NewSquare`
  (params (Tg :type Name))
  (if (or (!= (`self.TreeNow`) 2) (!= (`self.CarNow`) 1))
    (for ns (`GameplayStatics.GetAllActorsWithTag` :`Tag` Tg)
      (if (and (!= (`self.TreeNow`) 2) (`Actor.ActorHasTag` ns "SQP"))
        (`self.Leaves` ns))
      (if (and (!= (`self.CarNow`) 1) (`Actor.ActorHasTag` ns "SQR"))
        (`self.Wheels` ns (`KismetMathLibrary.SelectFloat` -60000.0 0.0 (== (`self.CarNow`) 0)))))))
(event `Leaves`
  (params (La :type "Actor Object Reference"))
  (for lq (`Actor.K2_GetComponentsByClass` La "/Script/Engine.{IS}")
    (bind (Li Lf) (cast `{IS}` lq :!pure true))
    (`self.Reach` Li {TAGN('Li',0)} {TAGN('Li',1)} (select `int` (`self.TreeNow`) {' '.join(f':`{i}` {x:.3f}' for i,x in enumerate(TREEFAR))}) {TREEKEEP} {TREEMOST})))
(event `Wheels`
  (params (Wa :type "Actor Object Reference") (Dn :type Float))
  (for wq (`Actor.K2_GetComponentsByClass` Wa "/Script/Engine.{IS}")
    (bind (Wi Wf) (cast `{IS}` wq :!pure true))
    (`self.Reach` Wi {TAGN('Wi',0)} {TAGN('Wi',1)} (select `int` (`self.CarNow`) {' '.join(f':`{i}` {x:.3f}' for i,x in enumerate(CARFAR))}) 0.0 90000.0)
    (if (!= Dn 0.0)
      (`self.Sink` Wi Dn))))
(event `Sink`
  (params (Rs :type "{IS} Object Reference") (By :type Float))
  (bind Nr (`{IS}.GetInstanceCount` Rs))
  (for k (range Nr)
    (if (== (mod k 2) 1)
      (bind (Tr Tk) (`{IS}.GetInstanceTransform` :`self` Rs :`InstanceIndex` k :`bWorldSpace` true :!pure false))
      (bind Mv (`{IS}.UpdateInstanceTransform` :`self` Rs :`InstanceIndex` k :`NewInstanceTransform` (`KismetMathLibrary.MakeTransform` (+ (.location Tr) (`KismetMathLibrary.MakeVector` 0.0 0.0 By)) (.rotation Tr) (.scale Tr)) :`bWorldSpace` true :`bMarkRenderStateDirty` (>= k (- Nr 2)) :`bTeleport` true)))))
'''
await write(Y,E); await comp(Y); d=cdo(Y); [d.set_editor_property(k,v) for k,v in dict(TreeNow=2,PeopleNow=1,CarNow=1,FullNow=True).items()]; await comp(Y)
if OPT.get('man')=='on':      # the old "press Esc twice to quit" of BP_Man goes out: Esc belongs to the menu now (comes back only when u30_man_water.py runs again)
    M=eal.load_asset(MANP); r=await call_tool(DS+'Read',assetPath=M.get_path_name()); old=[n for _,n in HEAD.findall(r['dsl'] if isinstance(r,dict) else r.dsl)]
    if 'Key|Escape' in old:
        try: await call_tool(DS+'Write',assetPath=M.get_path_name(),dsl='(event `Key|Escape` :!delete)'); await comp(M)
        except Exception as e: log.append('BP_Man Esc: '+str(e)[:600])
        r=await call_tool(DS+'Read',assetPath=M.get_path_name()); new=[n for _,n in HEAD.findall(r['dsl'] if isinstance(r,dict) else r.dsl)]; gone=[n for n in old if n not in new]
        if gone!=['Key|Escape']: log.append(f'BP_Man: these entries are gone: {gone}')
report(man_has=have,man_set=USE)
