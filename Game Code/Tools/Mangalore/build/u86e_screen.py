# Unreal, menus part e: what lies over the game. WBP_Hud (round small map, light keys, E line, place names, pictures per second) and WBP_BigMap (whole city: wheel zooms, drag moves). ARGS: names = only these
import unreal
exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build/u86_lib.py',encoding='utf-8').read())
ONLY=[a for a in ARGS if a.startswith('WBP_')]; want=lambda n:not ONLY or n in ONLY; M_=lambda n:eal.load_asset(f'{U}/{n}'); MANP='/Game/NorthernSky/Player/BP_Man'; DAY='/Game/Mangalore/Player/BP_DayTime'; USE='/Game/NorthernSky/Blueprints/BP_Usable'
P=DATA['places']; PINS=DATA['pins']; u_=lambda x:(x+5080)/10160; v_=lambda y:(5080-y)/10160; NAMES={0: 'Sunrise, river mist', 1: 'Winter morning', 2: 'Sunny winter day', 3: 'Hot afternoon', 4: 'Golden evening', 5: 'Sunset over the sea', 6: 'Blue hour', 7: 'Monsoon drizzle', 8: 'Monsoon heavy rain', 9: 'After the rain', 10: 'Moonlit night', 11: 'Dark night', 12: 'Rainy night'}
MAT='MaterialInstanceDynamic Object Reference'; NUM=lambda m,n,v:f'(`MaterialInstanceDynamic.SetScalarParameterValue` :`self` (`self.{m}`) :`ParameterName` "{n}" :`Value` {v})'; CEN=lambda m,u,v:f'(`MaterialInstanceDynamic.SetVectorParameterValue` :`self` (`self.{m}`) :`ParameterName` "Centre" :`Value` (`KismetMathLibrary.MakeColor` {u} {v} 0.0 1.0))'
XY=lambda a,b:f'(`KismetMathLibrary.MakeVector2D` {a} {b})'; POS=lambda w,a,b:f'(`CanvasPanelSlot.SetPosition` :`self` (`WidgetLayoutLibrary.SlotAsCanvasSlot` {w}) :`InPosition` {XY(a,b)})'
if want('WBP_Hud'):
    Q=236.; near=4; p=Page('WBP_Hud',(1728.,1080.)); r=p.add(unreal.CanvasPanel,'Page',None,True)
    # small map
    b=p.add(unreal.CanvasPanel,'MapBox',r,True); at_(b,0,1,34,-32,Q,Q,px=0,py=1); m=p.img('Map',b,brush(M_('M_MG_SmallMap'),size=(Q,Q)),True); full(m)
    for i in range(near): at_(p.pic(f'Pin{i}',b,'pin_petrol',25,25,True),0,0,Q/2,Q/2,px=.5,py=.94,z=1)
    at_(p.pic('Home',b,'pin_home',28,28,True),0,0,Q/2,Q/2,px=.5,py=.94,z=2); at_(p.pic('North',b,'map_north',21,21,True),0,0,Q/2,0,px=.5,py=.5,z=2); at_(p.pic('Arrow',b,'map_arrow',24,24,True),0,0,Q/2,Q/2,px=.5,py=.5,z=3)
    # light keys at the right, no bar
    s=p.img('KeysShade',r,brush(M_('M_MG_Soft')),True,INK,.0); at_(s,1,1,330,250,1060,780,px=1,py=1); l=p.add(unreal.VerticalBox,'KeyList',r,True); at_(l,1,1,-34,-30,px=1,py=1); KW=dict(shift=112,esc=84,space=188)
    for i,(t,ks) in enumerate((('Walk','wasd'),('Run',['shift']),('Map','m'),('Menu',['esc']))):
        h=p.add(unreal.HorizontalBox,f'Line{i}',l); slot(h,h='RIGHT',pad=(0,0,0,9)); slot(p.text(f'What{i}',h,t,14,a=.88,shadow=.65),v='CENTER',pad=(0,0,12,0))
        for j,k in enumerate(ks): slot(p.key(f'Key{i}_{j}',h,k,KW.get(k,64)*.44,28),v='CENTER',pad=(0 if j==0 else 5,0,0,0))
    # E line, place name, number
    s=p.img('UseShade',r,brush(M_('M_MG_Soft')),True,INK,.0); at_(s,.5,.76,0,0,760,250,px=.5,py=.5); h=p.add(unreal.HorizontalBox,'Use',r,True); at_(h,.5,.76,0,0,px=.5,py=.5); slot(p.key('UseKey',h,'e',36,36),v='CENTER',pad=(0,0,15,0)); slot(p.text('UseText',h,'Open the door',20,a=.96,shadow=.6),v='CENTER')
    s=p.img('NameShade',r,brush(M_('M_MG_Soft')),True,INK,.0); at_(s,.5,0,0,-55,980,360,px=.5,py=0); c=p.add(unreal.VerticalBox,'NameBox',r,True); at_(c,.5,0,0,84,px=.5,py=0); slot(p.text('NameText',c,'Hampankatta',32,a=.97,shadow=.55),h='CENTER'); x=p.box('NameLineBox',c,54,2); p.img('NameLine',x,brush(r=1.),False,OR); slot(x,h='CENTER',pad=(0,13,0,0))
    at_(p.text('FpsText',r,'30',15,a=.75,shadow=.7),1,0,-34,26,px=1,py=0)
    few=[q for q in PINS if q['kind'] in('petrol','station')]
    await variables(p.bp,('AX','AY','AK','NX','NY','NT'),Brain=f'{BR} Object Reference',Day=f'{DAY} Object Reference',Mat=MAT,On='Boolean',Fade='Float',Turn='Float',View='Float',Still='Float',KeysT='Float',KeysA='Float',UseA='Float',NameT='Float',NameA='Float',Slow='Float',Fps='Float',FpsT='Float',LastPlace='Integer',LastMode='Integer',AX='Array of Float',AY='Array of Float',AK='Array of Integer',NX='Array of Float',NY='Array of Float',NT='Array of Text',Nearest='Array of Integer',BestD='Float',BestI='Integer',U='Float',V='Float',Rx='Float',Ry='Float',Rr='Float')
    S_=f'(`{BR}.SG` (`self.Brain`))'; G=lambda n:f'(`{SG}.{n}` {S_})'; FI='`KismetMathLibrary.FInterpTo`'; FC='`KismetMathLibrary.FInterpTo_Constant`'
    PIN=lambda w:POS(f'(`self.{w}Box`)',f'(* {Q} (+ 0.5 (`self.Rx`)))',f'(* {Q} (+ 0.5 (`self.Ry`)))')
    await p.finish(f'''
(event `Grow`
  (params (K :type Float)){p.lines()})
(event `self.PreConstruct`
  (params (IsDesignTime))
  (if IsDesignTime
    (`Image.SetOpacity` :`self` (`self.KeysShade`) :`InOpacity` 0.6)
    (`Image.SetOpacity` :`self` (`self.UseShade`) :`InOpacity` 0.62)
    (`Image.SetOpacity` :`self` (`self.NameShade`) :`InOpacity` 0.58)))
(event `Begin`
  (set `self.On` true)
  (set `self.KeysT` 12.0)
  (set `self.LastPlace` -1))
(event `Seen`
  (params (B :type Boolean))
  (set `self.On` B))
(event `Announce`
  (params (Words :type Text))
  {SAY('NameText','Words')}
  (set `self.NameT` 4.2))
(event `self.Construct`
  (set `self.Mat` (`Image.GetDynamicMaterial` (`self.Map`)))
  (set `self.LastMode` -1)
  (set `self.View` 300.0)
  (`KismetArrayLibrary.Array_Clear` (`self.Nearest`)){''.join(f"""
  (bind a{i} (`KismetArrayLibrary.Array_Add` (`self.Nearest`) -1))""" for i in range(near))}
  {OPA('Use','0.0')}
  {OPA('NameBox','0.0')}
  {OPA('KeyList','0.0')}
  (`Widget.SetRenderTransformPivot` :`self` (`self.MapBox`) :`Pivot` (0.0 1.0))
  (`Widget.SetRenderTransformPivot` :`self` (`self.HomeBox`) :`Pivot` (0.5 0.94))
  (if {IV('(`self.Brain`)')}
    (if {IV(S_)}
      (`self.Grow` {f'(+ 0.8 (* 0.4 {G("TextSize")}))'})))
  {OPA('Page','0.0')})
(event `Where`
  (params (X :type Float) (Y :type Float))
  (bind Dx (/ (* 10160.0 (- X (`self.U`))) (`self.View`)))
  (bind Dy (/ (* 10160.0 (- Y (`self.V`))) (`self.View`)))
  (bind Co (`KismetMathLibrary.Cos` (`self.Turn`)))
  (bind Si (`KismetMathLibrary.Sin` (`self.Turn`)))
  (set `self.Rx` (+ (* Dx Co) (* Dy Si)))
  (set `self.Ry` (- (* Dy Co) (* Dx Si)))
  (set `self.Rr` (`KismetMathLibrary.Sqrt` (+ (* (`self.Rx`) (`self.Rx`)) (* (`self.Ry`) (`self.Ry`))))))
(event `Search`
  (for w (range {near})
    (`self.Pick` w)){''.join(f"""
  (bind J{i} (`KismetArrayLibrary.Array_Get` (`self.Nearest`) {i}))
  (if (>= J{i} 0)
    (`Image.SetBrushFromTexture` :`self` (`self.Pin{i}`) :`Texture` (select `int` (`KismetArrayLibrary.Array_Get` (`self.AK`) J{i}) :`0` "{U}/T_MG_UI_pin_petrol.T_MG_UI_pin_petrol" :`1` "{U}/T_MG_UI_pin_station.T_MG_UI_pin_station" :!type "Texture2D Object Reference") :`bMatchSize` false))""" for i in range(near))})
(event `Pick`
  (params (W :type Integer))
  (set `self.BestD` (* 0.6 (/ (`self.View`) 10160.0)))
  (set `self.BestI` -1)
  (for (x i) (`self.AX`)
    (bind Ex (- x (`self.U`)))
    (bind Ey (- (`KismetArrayLibrary.Array_Get` (`self.AY`) i) (`self.V`)))
    (bind Ed (`KismetMathLibrary.Sqrt` (+ (* Ex Ex) (* Ey Ey))))
    (if (and (< Ed (`self.BestD`)) (not (`self.Before` W i)))
      (set `self.BestD` Ed)
      (set `self.BestI` i)))
  (`KismetArrayLibrary.Array_Set` (`self.Nearest`) W (`self.BestI`) true))
(event `Names`
  (set `self.BestD` {430/10160:.6f})
  (set `self.BestI` -1)
  (for (x i) (`self.NX`)
    (bind Fx (- x (`self.U`)))
    (bind Fy (- (`KismetArrayLibrary.Array_Get` (`self.NY`) i) (`self.V`)))
    (bind Fd (`KismetMathLibrary.Sqrt` (+ (* Fx Fx) (* Fy Fy))))
    (if (< Fd (`self.BestD`))
      (set `self.BestD` Fd)
      (set `self.BestI` i)))
  (if (and (>= (`self.BestI`) 0) (!= (`self.BestI`) (`self.LastPlace`)))
    (set `self.LastPlace` (`self.BestI`))
    (`self.Announce` (`KismetArrayLibrary.Array_Get` (`self.NT`) (`self.BestI`))))
  (if {IV('(`self.Day`)')}
    (bind Mo (`{DAY}.Mode` (`self.Day`)))
    (if (and (>= (`self.LastMode`) 0) (!= Mo (`self.LastMode`)))
      (`self.Announce` (select `int` Mo {' '.join(f':`{k}` "{NAMES[k]}"' for k in range(13))} :!type "Text")))
    (set `self.LastMode` Mo)))
(fn `Before`
  (params (W :type Integer) (I :type Integer))
  (returns (Yes :type Boolean))
  (bind At (`KismetArrayLibrary.Array_Find` (`self.Nearest`) I))
  (return (and (>= At 0) (< At W)))){''.join(f"""
(event `Show{i}`
  (bind I (`KismetArrayLibrary.Array_Get` (`self.Nearest`) {i}))
  (if (>= I 0)
    (`self.Where` (`KismetArrayLibrary.Array_Get` (`self.AX`) I) (`KismetArrayLibrary.Array_Get` (`self.AY`) I))
    {PIN(f'Pin{i}')}
    {OPA(f'Pin{i}Box','(`KismetMathLibrary.FClamp` (* (- 0.44 (`self.Rr`)) 16.0) 0.0 1.0)')}
    (else
      {OPA(f'Pin{i}Box','0.0')})))""" for i in range(near))}
(event `self.Tick`
  (params (MyGeometry) (InDeltaTime))
  (bind Dt (`KismetMathLibrary.FMin` InDeltaTime 0.1))
  (set `self.Fade` ({FC} (`self.Fade`) {SF('1.0','0.0','(`self.On`)')} Dt 4.0))
  {OPA('Page','(`self.Fade`)')}
  (bind (Man Ok) (cast `{MANP}` (`self.GetOwningPlayerPawn`) :!pure true))
  (if (and (and Ok {IV('(`self.Brain`)')}) {IV('(`self.Mat`)')})
    (bind P (`Actor.K2_GetActorLocation` Man))
    (bind Speed (`KismetMathLibrary.VSizeXY` (`Actor.GetVelocity` Man)))
    (set `self.U` (+ (/ (.x P) 1016000.0) 0.5))
    (set `self.V` (+ (/ (.y P) 1016000.0) 0.5))
    (bind ManYaw (.yaw (`Actor.K2_GetActorRotation` Man)))
    (bind CamYaw (.yaw (`PlayerCameraManager.GetCameraRotation` (`self.GetOwningPlayerCameraManager`))))
    (set `self.Turn` (`KismetMathLibrary.DegreesToRadians` (`KismetMathLibrary.SelectFloat` (+ CamYaw 90.0) 0.0 {G('MapTurn')})))
    (set `self.View` ({FI} (`self.View`) (`KismetMathLibrary.MapRangeClamped` Speed 220.0 480.0 290.0 380.0) Dt 1.2))
    (`Widget.SetVisibility` :`self` (`self.MapBox`) :`InVisibility` (select `bool` {G('MapOn')} :`true` (enumliteral `ESlateVisibility` "HitTestInvisible") :`false` (enumliteral `ESlateVisibility` "Collapsed")))
    (if {G('MapOn')}
      (bind Sz (+ 0.65 (* 0.7 {G('MapSize')})))
      (`Widget.SetRenderScale` :`self` (`self.MapBox`) :`Scale` {XY('Sz','Sz')})
      {CEN('Mat','(`self.U`)','(`self.V`)')}
      {NUM('Mat','Turn','(`self.Turn`)')}
      {NUM('Mat','View','(`self.View`)')}
      {NUM('Mat','Disc',f"(- 0.90 (* 0.60 {G('MapSee')}))")}
      {NUM('Mat','Line',f"(- 1.0 (* 0.12 {G('MapSee')}))")}
      (`Widget.SetRenderTransformAngle` :`self` (`self.ArrowBox`) :`Angle` (`KismetMathLibrary.SelectFloat` (- ManYaw CamYaw) (+ ManYaw 90.0) {G('MapTurn')}))
      {POS('(`self.NorthBox`)',f"(* {Q} (- 0.5 (* 0.462 (`KismetMathLibrary.Sin` (`self.Turn`)))))",f"(* {Q} (- 0.5 (* 0.462 (`KismetMathLibrary.Cos` (`self.Turn`)))))")}
      (`self.Where` {u_(10):.6f} {v_(-60):.6f})
      (bind Cut (`KismetMathLibrary.FMin` 1.0 (/ 0.415 (`KismetMathLibrary.FMax` (`self.Rr`) 0.0001))))
      {POS('(`self.HomeBox`)',f'(* {Q} (+ 0.5 (* Cut (`self.Rx`))))',f'(* {Q} (+ 0.5 (* Cut (`self.Ry`))))')}
      (bind Hs {SF('0.82','1.0','(< Cut 0.999)')})
      (`Widget.SetRenderScale` :`self` (`self.HomeBox`) :`Scale` {XY('Hs','Hs')}){''.join(f"""
      (`self.Show{i}`)""" for i in range(near))})
    (if {G('ShowFps')}
      (set `self.Fps` ({FI} (`self.Fps`) (/ 1.0 (`KismetMathLibrary.FMax` InDeltaTime 0.0005)) Dt 3.0))
      (set `self.FpsT` (- (`self.FpsT`) Dt))
      (if (< (`self.FpsT`) 0.0)
        (set `self.FpsT` 0.5)
        {SAY('FpsText','(`KismetTextLibrary.Conv_IntToText` (`KismetMathLibrary.Round` (`self.Fps`)))')}))
    {OPA('FpsText',SF('1.0','0.0',G('ShowFps')))}
    (if (< Speed 12.0)
      (set `self.Still` (+ (`self.Still`) Dt))
      (else
        (set `self.Still` 0.0)))
    (if (> (`self.Still`) 40.0)
      (set `self.Still` 0.0)
      (set `self.KeysT` 6.0))
    (if (`self.On`)
      (set `self.KeysT` (- (`self.KeysT`) Dt)))
    (set `self.KeysA` ({FC} (`self.KeysA`) {SF('1.0','0.0',f"(and (> (`self.KeysT`) 0.0) {G('Hints')})")} Dt 1.8))
    {OPA('KeyList','(`self.KeysA`)')}
    (`Image.SetOpacity` :`self` (`self.KeysShade`) :`InOpacity` (* 0.6 (`self.KeysA`)))
    (bind Thing (`{MANP}.Near` Man))
    (bind Can {IV('Thing')})
    (if Can
      (bind Words (`{USE}.Hint` Thing))
      {SAY('UseText','(`KismetTextLibrary.Conv_StringToText` Words)')}
      (set `self.UseA` ({FC} (`self.UseA`) {SF('0.0','1.0','(== Words "")')} Dt 5.0))
      (else
        (set `self.UseA` ({FC} (`self.UseA`) 0.0 Dt 5.0))))
    {OPA('Use','(`self.UseA`)')}
    (`Image.SetOpacity` :`self` (`self.UseShade`) :`InOpacity` (* 0.62 (`self.UseA`)))
    (set `self.NameT` (`KismetMathLibrary.FMax` 0.0 (- (`self.NameT`) Dt)))
    (set `self.NameA` ({FC} (`self.NameA`) {SF('1.0','0.0','(> (`self.NameT`) 0.0)')} Dt {SF('2.6','1.4','(> (`self.NameT`) 0.0)')}))
    {OPA('NameBox','(`self.NameA`)')}
    (`Image.SetOpacity` :`self` (`self.NameShade`) :`InOpacity` (* 0.58 (`self.NameA`)))
    (set `self.Slow` (- (`self.Slow`) Dt))
    (if (< (`self.Slow`) 0.0)
      (set `self.Slow` 0.6)
      (`self.Search`)
      (if (`self.On`)
        (`self.Names`)))))''',('Before',),defaults=dict(AX=[u_(q['x']) for q in few],AY=[v_(q['y']) for q in few],AK=[int(q['kind']=='station') for q in few],NX=[u_(q['x']) for q in P],NY=[v_(q['y']) for q in P],NT=[q['name'] for q in P])); shot('WBP_Hud')
if want('WBP_BigMap'):
    ALL=[q for q in PINS if q['kind']=='petrol']+[q for q in PINS if q['kind']=='station' and q['x']>0]+[dict(kind='place',x=q['x'],y=q['y'],name=q['name']) for q in P[1:]]+[dict(kind='home',x=10,y=-60,name='NorthernSky')]; SIDE={'State Bank':'L','Central Station':'R','Hampankatta':'R','Kudroli Temple':'R','Lalbagh':'L'}
    p=Page('WBP_BigMap',(1728.,1080.),True,unreal.SlateVisibility.VISIBLE); r=p.add(unreal.CanvasPanel,'Page',None,True); m=p.img('Map',r,brush(M_('M_MG_BigMap')),True); full(m); c=p.add(unreal.CanvasPanel,'Pins',r,True); full(c); lab=p.add(unreal.CanvasPanel,'Labels',r,True); full(lab); K=[]; L=[]
    for i,q in enumerate(ALL): z=dict(petrol=30,station=36,place=36,home=42)[q['kind']]; x=p.pic(f'Pin{i}',c,'pin_'+q['kind'],z,z); at_(x,0,0,0,0,px=.5,py=.94); K.append(i)
    for i,q in enumerate(ALL):
        if 'name' in q: s_=SIDE.get(q['name'],'R'); o=p.add(unreal.Overlay,f'Name{i}',lab); slot(p.img(f'Plate{i}',o,brush(M_('M_MG_Plate'),size=(1,1)),False,WH,.96),h='FILL',v='FILL',pad=(-26,-15,-26,-15)); slot(p.text(f'Label{i}',o,q['name'],15,a=.97,shadow=.9),v='CENTER'); at_(o,0,0,0,0,px=1. if s_=='L' else 0.,py=.5); L.append((i,s_))      # every name lies on a soft dark plate, else the white streets cross it
    at_(p.pic('Me',r,'map_arrow',40,40,True),0,0,0,0,px=.5,py=.5,z=3); at_(p.img('TopShade',r,brush(M_('M_MG_Plate')),False,WH,.96),0,0,-260,-130,690,340,z=2); at_(p.img('LowShade',r,brush(M_('M_MG_Plate')),False,WH,.97),0,1,-320,96,1330,300,px=0,py=1,z=2); at_(p.text('Title',r,'Mangalore',31,a=.95,shadow=.9),0,0,60,44,z=4); at_(p.pic('North',r,'map_north',44,44),1,0,-60,44,px=1,py=0,z=4)
    h=p.add(unreal.HorizontalBox,'Help',r); at_(h,0,1,60,-46,px=0,py=1,z=4)
    for i,(k,w,t) in enumerate((('wheel',46,'nearer, further'),('mouse',46,'hold and pull to move'),('m',64,'close'),('esc',84,''))): slot(p.pic(f'HK{i}',h,'key_'+k,w*.5,32,a=.9),v='CENTER',pad=(0,0,11 if t else 0,0)); t and slot(p.text(f'HT{i}',h,t,15,a=.75,shadow=.9),v='CENTER',pad=(0,0,30,0))
    F_='Float'; await variables(p.bp,('PX','PY','LI','LS','See','SeeU','SeeV'),See=F_,SeeU=F_,SeeV=F_,Brain=f'{BR} Object Reference',**PV,Mat=MAT,CU=F_,CV=F_,GU=F_,GV=F_,View=F_,GoalV=F_,OldV=F_,Drag='Boolean',Px0=F_,Py0=F_,W_=F_,H_=F_,PX='Array of Float',PY='Array of Float',LI='Array of Integer',LS='Array of Float',Preview='Boolean'); await dispatcher(p.bp,'Picked',What='String')
    SX=lambda u:f'(+ (* 0.5 (`self.W_`)) (* (- {u} (`self.CU`)) K))'; SY=lambda v:f'(+ (* 0.5 (`self.H_`)) (* (- {v} (`self.CV`)) K))'; HERE='''(bind (Sx Sy) (`KismetMathLibrary.BreakVector2D` (`SlateBlueprintLibrary.AbsoluteToLocal` MyGeometry (`KismetInputLibrary.PointerEvent_GetScreenSpacePosition` MouseEvent))))
  (bind (Gw Gh) (`KismetMathLibrary.BreakVector2D` (`SlateBlueprintLibrary.GetLocalSize` MyGeometry)))'''
    await p.finish(f'''
(event `Grow`
  (params (K :type Float)){p.lines()})
(event `Lay`
  (bind K (/ (* 10160.0 (`self.H_`)) (`self.View`)))
  {CEN('Mat','(`self.CU`)','(`self.CV`)')}
  {NUM('Mat','View','(`self.View`)')}
  {NUM('Mat','Aspect','(/ (`self.W_`) (`KismetMathLibrary.FMax` 1.0 (`self.H_`)))')}
  (bind Pz (`KismetMathLibrary.MapRangeClamped` (`self.View`) 1500.0 9000.0 1.0 0.66))
  (bind Lz (`KismetMathLibrary.MapRangeClamped` (`self.View`) 7000.0 11000.0 1.0 0.0))
  (for (x i) (`self.PX`)
    (bind Wp (`PanelWidget.GetChildAt` (`self.Pins`) i))
    {POS('Wp',SX('x'),SY('(`KismetArrayLibrary.Array_Get` (`self.PY`) i)'))}
    (`Widget.SetRenderScale` :`self` Wp :`Scale` {XY('Pz','Pz')}))
  (for (n j) (`self.LI`)
    (bind Wl (`PanelWidget.GetChildAt` (`self.Labels`) j))
    {POS('Wl',f"(+ {SX('(`KismetArrayLibrary.Array_Get` (`self.PX`) n)')} (* (* 21.0 Pz) (`KismetArrayLibrary.Array_Get` (`self.LS`) j)))",f"(- {SY('(`KismetArrayLibrary.Array_Get` (`self.PY`) n)')} (* 19.0 Pz))")}
    (`Widget.SetRenderOpacity` :`self` Wl :`InOpacity` Lz)))
(event `Man`
  (bind K (/ (* 10160.0 (`self.H_`)) (`self.View`)))
  (bind Who (`self.GetOwningPlayerPawn`))
  (if {IV('Who')}
    (bind P (`Actor.K2_GetActorLocation` Who))
    {POS('(`self.MeBox`)',SX('(+ (/ (.x P) 1016000.0) 0.5)'),SY('(+ (/ (.y P) 1016000.0) 0.5)'))}
    (`Widget.SetRenderTransformAngle` :`self` (`self.MeBox`) :`Angle` (+ 90.0 (.yaw (`Actor.K2_GetActorRotation` Who))))
    (else
      {OPA('MeBox','0.0')})))
(event `self.PreConstruct`
  (params (IsDesignTime))
  (set `self.Mat` (`Image.GetDynamicMaterial` (`self.Map`)))
  (set `self.W_` 1728.0)
  (set `self.H_` 1080.0)
  (set `self.View` (`self.See`))
  (set `self.CU` (`self.SeeU`))
  (set `self.CV` (`self.SeeV`))
  (if IsDesignTime
    (`self.Lay`)))
(event `self.Construct`
  (`self.SetFocus`)
  (set `self.GoalV` 3200.0)
  (set `self.View` 2300.0)
  (bind Who (`self.GetOwningPlayerPawn`))
  (if {IV('Who')}
    (bind P (`Actor.K2_GetActorLocation` Who))
    (set `self.CU` (+ (/ (.x P) 1016000.0) 0.5))
    (set `self.CV` (+ (/ (.y P) 1016000.0) 0.5)))
  (set `self.GU` (`self.CU`))
  (set `self.GV` (`self.CV`))
  (if {IV('(`self.Brain`)')}
    (if {IV(f'(`{BR}.SG` (`self.Brain`))')}
      (`self.Grow` (+ 0.8 (* 0.4 (`{SG}.TextSize` (`{BR}.SG` (`self.Brain`)))))))))
(event `self.Tick`
  (params (MyGeometry) (InDeltaTime))
  (bind (Gw Gh) (`KismetMathLibrary.BreakVector2D` (`SlateBlueprintLibrary.GetLocalSize` MyGeometry)))
  (if (> Gh 10.0)
    (set `self.W_` Gw)
    (set `self.H_` Gh))
  (set `self.GU` (`KismetMathLibrary.FClamp` (`self.GU`) 0.0 1.0))
  (set `self.GV` (`KismetMathLibrary.FClamp` (`self.GV`) 0.0 1.0))
  (bind Sp (`KismetMathLibrary.SelectFloat` 30.0 11.0 (`self.Drag`)))
  (set `self.View` (`KismetMathLibrary.FInterpTo` (`self.View`) (`self.GoalV`) InDeltaTime 11.0))
  (set `self.CU` (`KismetMathLibrary.FInterpTo` (`self.CU`) (`self.GU`) InDeltaTime Sp))
  (set `self.CV` (`KismetMathLibrary.FInterpTo` (`self.CV`) (`self.GV`) InDeltaTime Sp))
  (`self.Lay`)
  (`self.Man`)
{FADE})
(fn `OnMouseWheel`
  {HERE}
  (set `self.OldV` (`self.GoalV`))
  (set `self.GoalV` (`KismetMathLibrary.FClamp` (* (`self.OldV`) (`KismetMathLibrary.MultiplyMultiply_FloatFloat` 0.80 (`KismetInputLibrary.PointerEvent_GetWheelDelta` MouseEvent))) 380.0 10400.0))
  (bind Keep (/ (- (`self.OldV`) (`self.GoalV`)) (* 10160.0 (`KismetMathLibrary.FMax` 1.0 Gh))))
  (set `self.GU` (+ (`self.GU`) (* Keep (- Sx (* 0.5 Gw)))))
  (set `self.GV` (+ (`self.GV`) (* Keep (- Sy (* 0.5 Gh)))))
  (return (`WidgetBlueprintLibrary.Handled`)))
(fn `OnMouseButtonDown`
  {HERE}
  (set `self.Drag` true)
  (set `self.Px0` Sx)
  (set `self.Py0` Sy)
  (return (`WidgetBlueprintLibrary.CaptureMouse` (`WidgetBlueprintLibrary.Handled`) self)))
(fn `OnMouseMove`
  {HERE}
  (if (`self.Drag`)
    (bind M (/ (`self.View`) (* 10160.0 (`KismetMathLibrary.FMax` 1.0 Gh))))
    (set `self.GU` (- (`self.GU`) (* M (- Sx (`self.Px0`)))))
    (set `self.GV` (- (`self.GV`) (* M (- Sy (`self.Py0`)))))
    (set `self.Px0` Sx)
    (set `self.Py0` Sy)
    (return (`WidgetBlueprintLibrary.Handled`)))
  (return (`WidgetBlueprintLibrary.Unhandled`)))
(fn `OnMouseButtonUp`
  (set `self.Drag` false)
  (return (`WidgetBlueprintLibrary.ReleaseMouseCapture` (`WidgetBlueprintLibrary.Handled`))))
(fn `OnKeyDown`
  (bind K (`KismetInputLibrary.GetKey` InKeyEvent))
  (if {KEY('Escape','M','Gamepad_FaceButton_Right')}
    (if (not (`KismetInputLibrary.InputEvent_IsRepeat` InKeyEvent))
      (`self.Picked` "Back"))
    (return (`WidgetBlueprintLibrary.Handled`)))
  (return (`WidgetBlueprintLibrary.Unhandled`))){LEAVE}''',('OnMouseWheel','OnMouseButtonDown','OnMouseMove','OnMouseButtonUp','OnKeyDown'),defaults=dict(See=5200.,SeeU=.40,SeeV=.46,PX=[u_(q['x']) for q in ALL],PY=[v_(q['y']) for q in ALL],LI=[i for i,_ in L],LS=[-1. if s=='L' else 1. for _,s in L])); shot('WBP_BigMap')
report()
