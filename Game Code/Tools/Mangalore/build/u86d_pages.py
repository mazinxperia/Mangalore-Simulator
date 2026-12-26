# Unreal, menus part d: the pages. WBP_Loading, WBP_MainMenu, WBP_Pause, WBP_Places, WBP_Controls, WBP_Settings. Every page only says what was picked (dispatcher Picked); BP_ScreenUI and BP_MenuScreen do the work.
# ARGS: names = only these. All words of the menus stand here.
import unreal
exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build/u86_lib.py',encoding='utf-8').read())
ONLY=[a for a in ARGS if a.startswith('WBP_')]; want=lambda n:not ONLY or n in ONLY; M_=lambda n:eal.load_asset(f'{U}/{n}'); C_=lambda n:eal.load_asset(f'{U}/{n}').generated_class()
KTEXT='(+ 0.8 (* 0.4 (`%s.TextSize` (`%s.SG` (`self.Brain`)))))'%(SG,BR)      # text size of the settings: 0.8 to 1.2
def back(p,dim,dark,to,frm=.42):      # the game (or picture) stays to be seen at the right, the words stand on a dark that fades out
    r=p.add(unreal.CanvasPanel,'Page',None,True); full(p.img('Dim',r,brush(c=INK),False,None,dim)); g=p.img('Side',r,brush(M_('M_MG_Shade'))); s=g.slot; s.set_anchors(unreal.Anchors(minimum=V2(0,0),maximum=V2(to,1))); s.set_offsets(unreal.Margin(0,0,0,0)); return r
def entry(p,name,parent,cap,icon=None,id=None,px=23.,extra='',lit=False):
    w=p.add(C_('WBP_Entry'),name,parent,True,Caption=cap,Id=id or name,Px=px,Extra=extra,Lit=False); icon and w.set_editor_property('Icon',T('icon_'+icon)); p.sub.append((name,'WBP_Entry')); return w
def title(p,r,t,y=74): at_(p.text('Title',r,t,31,a=.95),0,0,120,y)
PICK=lambda names,ev='Picked':''.join(f'\n(event `self.{n}.{ev}`\n  (params (What))\n  (`self.Picked` What))' for n in names)
HOLD='''
(fn `OnMouseButtonDown`
  (return (`WidgetBlueprintLibrary.Handled`)))'''; FN=('OnKeyDown','OnMouseButtonDown')      # clicks on empty places stay in the page, else the game window would take the mouse
ESC=f'''
(fn `OnKeyDown`
  (bind K (`KismetInputLibrary.GetKey` InKeyEvent))
  (if {KEY('Escape','Gamepad_FaceButton_Right')}
    (if (not (`KismetInputLibrary.InputEvent_IsRepeat` InKeyEvent))
      (`self.Picked` "Back"))
    (return (`WidgetBlueprintLibrary.Handled`)))
  (return (`WidgetBlueprintLibrary.Unhandled`)))'''+HOLD
def tick(more=''): return f'''
(event `self.Tick`
  (params (MyGeometry) (InDeltaTime))
{more}{FADE})'''
CON=lambda first,more='':f'''
(event `self.Construct`
  (`self.SetDesiredFocusWidget` (`self.{first}`)){more}
  (if {IV('(`self.Brain`)')}
    (if {IV(f'(`{BR}.SG` (`self.Brain`))')}
      (`self.Grow` {KTEXT}))))'''
BV=dict(Brain=f'{BR} Object Reference',**PV)
def wrap(first,names):      # up and down go round in a circle
    return ''.join(f'\n  (`Widget.SetNavigationRuleExplicit` :`self` (`self.{names[i]}`) :`Direction` "{d}" :`InWidget` (`self.{names[(i+s)%len(names)]}`))' for i in range(len(names)) for d,s in(('Up',-1),('Down',1)))
if want('WBP_Loading'):
    TIPS=['Press M for the map of the whole city.','The orange arrow on the small map is you.','Rain, sunset or a dark night? Esc, Settings, World: Mood of the city.','When it rains, people open umbrellas. Those under a roof stay dry.','Hold Shift to run.','The green boards at big junctions show the way in Kannada and English.','Press E at doors and in the lift.','Press Esc for the menu and all settings.','You like it calmer? Settings, Game: less head movement.']
    p=Page('WBP_Loading',(1728.,1080.),False,unreal.SlateVisibility.VISIBLE); r=p.add(unreal.CanvasPanel,'Page',None,True); s=p.add(unreal.ScaleBox,'Back',r,stretch=unreal.Stretch.SCALE_TO_FILL); full(s); x=p.box('PicBox',s,2560,1440); p.img('Pic',x,brush(T('back_loading'),size=(2560,1440)),True)
    at_(p.pic('Logo',r,'logo_mangalore_640',430,126),0,1,112,-196,px=0,py=1); at_(p.text('Tip',r,TIPS[0],17,a=.80,shadow=.5),0,1,118,-128,px=0,py=1); l=p.img('Run',r,brush(M_('M_MG_Line'))); g=l.slot; g.set_anchors(unreal.Anchors(minimum=V2(0,1),maximum=V2(1,1))); g.set_offsets(unreal.Margin(118,-92,118,2.5))
    await variables(p.bp,('Tips',),Tips='Array of Text',Age='Float',No='Integer',TipA='Float',**PV)
    await p.finish(f'''
(event `self.Construct`
  (set `self.No` (`KismetMathLibrary.RandomIntegerInRange` 0 {len(TIPS)-1}))
  {SAY('Tip','(`KismetArrayLibrary.Array_Get` (`self.Tips`) (`self.No`))')})
(event `FadeOut`
  (set `self.Out` true)
  (`self.SetVisibility` "HitTestInvisible"))
(event `Whole`
  (set `self.Fade` 1.0)
  {OPA('Page','1.0')})
(event `self.Tick`
  (params (MyGeometry) (InDeltaTime))
  (bind Dt (`KismetMathLibrary.FMin` InDeltaTime 0.05))
  (set `self.Age` (+ (`self.Age`) Dt))
  (if (> (`self.Age`) 4.6)
    (set `self.Age` 0.0)
    (set `self.No` (mod (+ (`self.No`) 1) {len(TIPS)}))
    {SAY('Tip','(`KismetArrayLibrary.Array_Get` (`self.Tips`) (`self.No`))')})
  {OPA('Tip','(* (`KismetMathLibrary.FClamp` (* (`self.Age`) 2.5) 0.0 1.0) (`KismetMathLibrary.FClamp` (* (- 4.6 (`self.Age`)) 2.5) 0.0 1.0))')}
  (set `self.Fade` (`KismetMathLibrary.FInterpTo_Constant` (`self.Fade`) {SF('0.0','1.0','(`self.Out`)')} Dt {SF('1.25','3.3','(`self.Out`)')}))
  {OPA('Page','(* (* (`self.Fade`) (`self.Fade`)) (- 3.0 (* 2.0 (`self.Fade`))))')}
  (if (and (`self.Out`) (<= (`self.Fade`) 0.0))
    (`self.RemoveFromParent`)))''',defaults=dict(Tips=TIPS)); shot('WBP_Loading')
if want('WBP_MainMenu'):
    p=Page('WBP_MainMenu',(1728.,1080.),True,unreal.SlateVisibility.VISIBLE); r=p.add(unreal.CanvasPanel,'Page',None,True); s=p.add(unreal.ScaleBox,'Back',r,stretch=unreal.Stretch.SCALE_TO_FILL); full(s); x=p.box('PicBox',s,2560,1440); p.img('Pic',x,brush(T('back_menu'),size=(2560,1440)),True)
    c=p.add(unreal.CanvasPanel,'Words',r,True); full(c); at_(p.pic('Logo',c,'logo_mangalore_640',470,138),0,0,112,96); l=p.add(unreal.VerticalBox,'List',c); at_(l,0,0,112,392); L=(('Continue','Continue','play'),('NewWalk','New walk','walk'),('Places','Choose a place','pin'),('Settings','Settings','settings'),('Controls','Controls','controls'),('Quit','Quit','quit'))
    for n,t,i in L: slot(entry(p,n,l,t,i,px=24.),h='LEFT',pad=(0,0,0,20))
    await variables(p.bp,('PX','PY','PT'),**BV,Clock='Float',Gone='Boolean',Seen='Float',PX='Array of Float',PY='Array of Float',PT='Array of Text',BestD='Float',BestI='Integer'); await dispatcher(p.bp,'Picked',What='String'); N=[n for n,_,_ in L]; NEAR=DATA['places']
    await p.finish(f'''
(event `Grow`
  (params (K :type Float)){p.lines()})
(event `self.PreConstruct`
  (params (IsDesignTime))
  (set `self.Seen` 1.0)
  (if IsDesignTime
    (set `{U}/WBP_Entry.A` (`self.Continue`) 1.0)
    (`{U}/WBP_Entry.Paint` (`self.Continue`))))
(event `Has`
  (params (Place :type Boolean))
  (if Place
    {SEE('Continue','Visible')}
    (`self.SetDesiredFocusWidget` (`self.Continue`))
    (bind (Lx Ly Lz) (`KismetMathLibrary.BreakVector` (`{SG}.LastPlace` (`{BR}.SG` (`self.Brain`)))))
    (set `self.BestD` 90000.0)
    (set `self.BestI` -1)
    (for (x i) (`self.PX`)
      (bind Dx (- x Lx))
      (bind Dy (- (`KismetArrayLibrary.Array_Get` (`self.PY`) i) Ly))
      (bind Dd (`KismetMathLibrary.Sqrt` (+ (* Dx Dx) (* Dy Dy))))
      (if (< Dd (`self.BestD`))
        (set `self.BestD` Dd)
        (set `self.BestI` i)))
    (if (>= (`self.BestI`) 0)
      (`{U}/WBP_Entry.SayMore` (`self.Continue`) (`KismetArrayLibrary.Array_Get` (`self.PT`) (`self.BestI`))))
    (else
      {SEE('Continue','Collapsed')}
      (`Widget.SetNavigationRuleExplicit` :`self` (`self.NewWalk`) :`Direction` "Up" :`InWidget` (`self.Quit`))
      (`Widget.SetNavigationRuleExplicit` :`self` (`self.Quit`) :`Direction` "Down" :`InWidget` (`self.NewWalk`))
      (`self.SetDesiredFocusWidget` (`self.NewWalk`)))))
(event `Hide`
  (params (Away :type Boolean))
  (set `self.Gone` Away)
  (if Away
    {SEE('Words','HitTestInvisible')}
    (else
      {SEE('Words','SelfHitTestInvisible')})))
(event `self.Construct`{wrap('Continue',N)}
  (if {IV('(`self.Brain`)')}
    (if {IV(f'(`{BR}.SG` (`self.Brain`))')}
      (`self.Has` (`{SG}.HasPlace` (`{BR}.SG` (`self.Brain`))))
      (`self.Grow` {KTEXT})))){PICK(N)}
(event `self.Tick`
  (params (MyGeometry) (InDeltaTime))
  (set `self.Clock` (+ (`self.Clock`) (`KismetMathLibrary.FMin` InDeltaTime 0.05)))
  (bind Big (- 1.035 (* 0.035 (`KismetMathLibrary.Cos` (* 0.055 (`self.Clock`))))))
  (`Widget.SetRenderScale` :`self` (`self.Pic`) :`Scale` (`KismetMathLibrary.MakeVector2D` Big Big))
  (set `self.Seen` (`KismetMathLibrary.FInterpTo_Constant` (`self.Seen`) {SF('0.0','1.0','(`self.Gone`)')} (`KismetMathLibrary.FMin` InDeltaTime 0.05) 4.5))
  {OPA('Words','(`self.Seen`)')}
{FADE})'''+HOLD,('OnMouseButtonDown',),defaults=dict(PX=[q['x']*100. for q in NEAR],PY=[-q['y']*100. for q in NEAR],PT=[q['name'] for q in NEAR])); shot('WBP_MainMenu')
if want('WBP_Pause'):
    p=Page('WBP_Pause',(1728.,1080.),True,unreal.SlateVisibility.VISIBLE); r=back(p,.42,.8,.62); at_(p.pic('Logo',r,'logo_mangalore_640',350,103),0,0,112,96); l=p.add(unreal.VerticalBox,'List',r); at_(l,0,0,112,392); L=(('Resume','Resume','play'),('Map','Map','map'),('Settings','Settings','settings'),('MainMenu','Main menu','back'),('Quit','Quit','quit'))
    for n,t,i in L: slot(entry(p,n,l,t,i,px=24.),h='LEFT',pad=(0,0,0,20))
    N=[n for n,_,_ in L]; await variables(p.bp,(),**BV); await dispatcher(p.bp,'Picked',What='String')
    await p.finish(f'''
(event `Grow`
  (params (K :type Float)){p.lines()}){CON('Resume',wrap('Resume',N))}{PICK(N)}{LEAVE}{ESC.replace('"Back"','"Resume"')}{tick()}''',FN); shot('WBP_Pause')
if want('WBP_Controls'):
    p=Page('WBP_Controls',(1728.,1080.),True,unreal.SlateVisibility.VISIBLE); r=back(p,.30,.86,.72); title(p,r,'Controls'); w=p.add(C_('WBP_Keys'),'Keys',r,True); at_(w,0,0,120,190); p.sub.append(('Keys','WBP_Keys')); at_(entry(p,'Back',r,'Back','back',px=19.),0,1,112,-72,px=0,py=1)
    await variables(p.bp,(),**BV); await dispatcher(p.bp,'Picked',What='String')
    await p.finish(f'''
(event `Grow`
  (params (K :type Float)){p.lines()}){CON('Back')}{PICK(['Back'])}{LEAVE}{ESC}{tick()}''',FN); shot('WBP_Controls')
if want('WBP_Places'):      # names at the left, a round map at the right that travels to the place under the mouse
    P=DATA['places']; UVX=[(q['x']+5080)/10160 for q in P]; UVY=[(5080-q['y'])/10160 for q in P]; HU,HV=(10+5080)/10160,(5080+60)/10160; Q=620.
    p=Page('WBP_Places',(1728.,1080.),True,unreal.SlateVisibility.VISIBLE); r=back(p,.42,.86,.80); title(p,r,'Choose a place'); at_(p.text('Sub',r,'Your walk begins there.',16,a=.55),0,0,121,140); N=[]
    for c in(0,1):
        l=p.add(unreal.VerticalBox,f'List{c}',r); at_(l,0,0,112+410*c,222)
        for i in range(c*7,min(len(P),c*7+7)): n=f'P{i}'; N.append(n); slot(entry(p,n,l,P[i]['name'],id=str(i),px=20.,extra='home' if i==0 else '%.1f km'%P[i]['km']),h='LEFT',pad=(0,0,0,24))
    at_(entry(p,'Back',r,'Back','back',px=19.),0,1,112,-72,px=0,py=1); b=p.add(unreal.CanvasPanel,'Disc',r); at_(b,1,.5,-Q-110,-Q/2,Q,Q); m=p.img('Map',b,brush(M_('M_MG_BigMap'),size=(Q,Q)),True); full(m)
    for i in range(len(P)): x=p.pic(f'Pin{i}',b,'pin_home' if i==0 else 'pin_place',34,34,True); at_(x,0,0,Q/2,Q/2,px=.5,py=.94,z=1)
    await variables(p.bp,('PU','PV'),**BV,PU='Array of Float',PV='Array of Float',CU='Float',CV='Float',Now='Integer',Mat='MaterialInstanceDynamic Object Reference'); await dispatcher(p.bp,'Picked',What='String')
    PIN=lambda i:f'''
  (`self.PinTo` (`self.Pin{i}Box`) {i})'''
    await p.finish(f'''
(event `Grow`
  (params (K :type Float)){p.lines()})
(event `Place`
  (`MaterialInstanceDynamic.SetVectorParameterValue` :`self` (`self.Mat`) :`ParameterName` "Centre" :`Value` (`KismetMathLibrary.MakeColor` (`self.CU`) (`self.CV`) 0.0 1.0)){''.join(PIN(i) for i in range(len(P)))})
(event `PinTo`
  (params (Pin :type "Widget Object Reference") (I :type Integer))
  (bind Px (* {Q/3600*10160:.3f} (- (`KismetArrayLibrary.Array_Get` (`self.PU`) I) (`self.CU`))))
  (bind Py (* {Q/3600*10160:.3f} (- (`KismetArrayLibrary.Array_Get` (`self.PV`) I) (`self.CV`))))
  (bind Far (`KismetMathLibrary.Sqrt` (+ (* Px Px) (* Py Py))))
  (`CanvasPanelSlot.SetPosition` :`self` (`WidgetLayoutLibrary.SlotAsCanvasSlot` Pin) :`InPosition` (`KismetMathLibrary.MakeVector2D` (+ {Q/2:.1f} Px) (+ {Q/2:.1f} Py)))
  (`Widget.SetRenderOpacity` :`self` Pin :`InOpacity` (* (`KismetMathLibrary.FClamp` (/ (- {Q*.47:.1f} Far) 26.0) 0.0 1.0) (`KismetMathLibrary.SelectFloat` 1.0 0.55 (== I (`self.Now`)))))
  (bind Sz (`KismetMathLibrary.SelectFloat` 1.25 0.8 (== I (`self.Now`))))
  (`Widget.SetRenderScale` :`self` Pin :`Scale` (`KismetMathLibrary.MakeVector2D` Sz Sz)))
(event `Look`
  (params (I :type Integer))
  (set `self.Now` I)){CON('P0',f"""{''.join(f'''
  (`Widget.SetRenderTransformPivot` :`self` (`self.Pin{i}Box`) :`Pivot` (0.5 0.94))''' for i in range(len(P)))}
  (set `self.Mat` (`Image.GetDynamicMaterial` (`self.Map`)))
  (`MaterialInstanceDynamic.SetScalarParameterValue` :`self` (`self.Mat`) :`ParameterName` "Round" :`Value` 1.0)
  (`MaterialInstanceDynamic.SetScalarParameterValue` :`self` (`self.Mat`) :`ParameterName` "Aspect" :`Value` 1.0)
  (`MaterialInstanceDynamic.SetScalarParameterValue` :`self` (`self.Mat`) :`ParameterName` "View" :`Value` 3600.0)
  (set `self.CU` {HU:.5f})
  (set `self.CV` {HV:.5f})""")}
(event `self.PreConstruct`
  (params (IsDesignTime))
  (if IsDesignTime
    (set `self.Now` 3)
    (set `self.CU` {UVX[3]:.5f})
    (set `self.CV` {UVY[3]:.5f})
    (set `self.Mat` (`Image.GetDynamicMaterial` (`self.Map`)))
    (`MaterialInstanceDynamic.SetScalarParameterValue` :`self` (`self.Mat`) :`ParameterName` "Round" :`Value` 1.0)
    (`MaterialInstanceDynamic.SetScalarParameterValue` :`self` (`self.Mat`) :`ParameterName` "Aspect" :`Value` 1.0)
    (`MaterialInstanceDynamic.SetScalarParameterValue` :`self` (`self.Mat`) :`ParameterName` "View" :`Value` 3600.0)
    (`self.Place`))){''.join(f"""
(event `self.{n}.Chosen`
  (params (What))
  (`self.Look` {i}))""" for i,n in enumerate(N))}{PICK(N+['Back'])}{LEAVE}{ESC}{tick(f"""  (set `self.CU` (`KismetMathLibrary.FInterpTo` (`self.CU`) (`KismetArrayLibrary.Array_Get` (`self.PU`) (`self.Now`)) InDeltaTime 5.0))
  (set `self.CV` (`KismetMathLibrary.FInterpTo` (`self.CV`) (`KismetArrayLibrary.Array_Get` (`self.PV`) (`self.Now`)) InDeltaTime 5.0))
  (`self.Place`)
""")}''',FN,defaults=dict(PU=UVX,PV=UVY)); shot('WBP_Places')
if want('WBP_Settings'):
    # kind, setting, name, [words, numbers] or (lowest, highest, step, shown x, digits, unit), explanation
    TABS=[('Game','game',[
        ('C','ViewMode','View',['Through his eyes','From behind'],[0,1],'Through his eyes: you see the city as he sees it. From behind: you see the whole man.'),
        ('S','CamDist','Camera distance',(150,620,10,.01,1,' m'),'How far the camera stays behind the man. Only for the view from behind.'),
        ('S','ViewWidth','Field of view',(60,110,1,1,0,'°'),'How much you see to the left and right. A small number brings things nearer.'),
        ('S','HeadMove','Head movement',(0,1,.05,100,0,' %'),'How much the picture moves with every step. Less is calmer.'),
        ('B','ShowBody','Own body','You see your own arms, legs and shoes when you look down.'),
        ('B','WalkFast','Walk faster','He walks with longer, quicker steps. Shift still makes him run.'),
        ('B','RunToggle','Run with one press','On: press Shift once to run and once more to walk. Off: hold Shift.'),
        ('B','Hints','Show keys','Small keys in the corner of the screen at the start and when you stand still for a while.')]),
      ('World','world',[
        ('C','TimeOfDay','Mood of the city',['Sunrise, river mist', 'Winter morning', 'Sunny winter day', 'Hot afternoon', 'Golden evening', 'Sunset over the sea', 'Blue hour', 'Monsoon drizzle', 'Monsoon heavy rain', 'After the rain', 'Moonlit night', 'Dark night', 'Rainy night'],[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],'Changes everything: sky, sun, haze, lamps, wet roads, sounds. It stays like this until you choose another one.'),
        ('S','Wind','Wind',(0,1,.05,100,0,' %'),'How much the trees, plants and cloths move.'),
        ('C','WetMode','Wet streets',['As the mood is','Always dry','Always wet'],[0,1,2],'Wet streets mirror the sky and the lamps.'),
        ('C','LampMode','Street lamps',['As the mood is','On','Off'],[0,1,2],'Lamps along the streets and at the houses.'),
        ('C','People','People',['Few','Normal','Many'],[0,1,2],'Many: you see people twice as far away.'),
        ('C','Cars','Cars',['Few','Normal','Many'],[0,1,2],'Few: every second vehicle is gone. Many: you see them much further away.')]),
      ('Graphics','graphics',[
        ('C','Gfx','Quality',['Low','Medium','High','Ultra','Own mix'],[0,1,2,3,4],'Changes all points of the page Advanced together. Take a lower one when the picture is not smooth.'),
        ('C','Fps','Pictures per second',['30','40','60','90','120','144','240','No limit'],[30,40,60,90,120,144,240,0],'60 is smooth. No limit: as many as the computer can. From 60 on the sharpness adapts a little to keep the speed.'),
        ('B','VSync','VSync','Stops the picture from tearing when you turn fast.'),
        ('B','FullScreen','Full screen','Off: the game runs in a window.'),
        ('S','Sharp','Sharpness',(0,1,.05,100,0,' %'),'Makes edges and small things clearer.'),
        ('S','Bright','Brightness',(0,1,.02,100,0,' %'),'50 % is how the city was made.'),
        ('C','PicStyle','Picture style',['Natural','Warm','Cinema'],[0,1,2],'Natural: true colours. Warm: more gold. Cinema: stronger contrast, calm colours.'),
        ('B','Grain','Film grain','Very fine grain, as in a real camera.'),
        ('B','Glow','Glow','Bright lamps and the sun glow a little.'),
        ('B','LensBlur','Lens blur','Things far away get a little soft, as with a real camera lens.')]),
      ('Advanced','advanced',[
        *(('C',n,t,['Low','Medium','High','Ultra'],[0,1,2,3],h) for n,t,h in(('QShadow','Shadows','Soft and clean edges of all shadows.'),('QLight','Light','Light that comes back from walls, streets and the sky.'),('QReflect','Reflections','Mirror pictures in windows, cars and wet streets.'),('QTexture','Surfaces','How sharp walls, streets and clothes are from close.'),('QTrees','Trees and plants','How far away trees, bushes and grass are drawn, and how thick the grass is.'),('QView','View distance','How far away houses and all other things keep their details.'))),
        ('S','MotionBlur','Motion blur',(0,1,.05,100,0,' %'),'Softens the picture when you turn quickly.')]),
      ('Sound','sound',[
        ('S','VolAll','All sounds',(0,1,.05,100,0,' %'),'The volume of everything together.'),
        ('S','VolCity','City',(0,1,.05,100,0,' %'),'Streets, birds, markets, rain and wind.'),
        ('S','VolSteps','Steps',(0,1,.05,100,0,' %'),'Your own steps on road, soil and tiles.'),
        ('S','VolMenu','Menu',(0,1,.05,100,0,' %'),'The small clicks in the menus.'),
        ('S','VolMusic','Music',(0,1,.05,100,0,' %'),'The quiet music of the main menu.')]),
      ('Controls','controls',[
        ('S','MouseSpeed','Mouse speed',(0,1,.02,100,0,' %'),'How fast the view turns when you move the mouse.'),
        ('B','InvertY','Invert mouse','Mouse forward looks down, mouse back looks up.')]),
      ('Screen','screen',[
        ('B','MapOn','Small map','The round map at the bottom left.'),
        ('S','MapSize','Size of the small map',(0,1,.05,100,0,' %'),'50 % is normal.'),
        ('S','MapSee','See-through map',(0,1,.05,100,0,' %'),'More: you see the street through the map.'),
        ('B','MapTurn','Map turns with you','Off: north is always up.'),
        ('S','TextSize','Size of the words',(0,1,.1,100,0,' %'),'For all menus and signs on the screen. 50 % is normal.'),
        ('B','ShowFps','Show pictures per second','A small number at the top right.')])]
    p=Page('WBP_Settings',(1728.,1080.),True,unreal.SlateVisibility.VISIBLE); r=back(p,.12,.92,.80); title(p,r,'Settings'); tb=p.add(unreal.HorizontalBox,'Tabs',r); at_(tb,0,0,90,146); slot(p.text('KeyQ',tb,'Q',13,a=.38),v='TOP',pad=(0,4,17,0)); SGD=cdo(eal.load_asset(SG)); sw=p.add(unreal.WidgetSwitcher,'Sheets',r,True); at_(sw,0,0,112,232,900,606); R=[]
    for i,(t,ic,rows) in enumerate(TABS):
        w=p.add(C_('WBP_Tab'),f'Tab{i}',tb,True,Caption=t,Icon=T('icon_'+ic),Id=i,Active=i==0); slot(w,pad=(0,0,17,0)); p.sub.append((f'Tab{i}','WBP_Tab')); sc_=p.add(unreal.ScrollBox,f'Sheet{i}',sw,scroll_bar_visibility=unreal.SlateVisibility.COLLAPSED,scroll_when_focus_changes=unreal.ScrollWhenFocusChanges.INSTANT_SCROLL)
        for q in rows:
            k,n,cap=q[:3]; w=p.add(C_({'C':'WBP_RowChoice','S':'WBP_RowSlider','B':'WBP_RowSwitch'}[k]),'R_'+n,sc_,True,Caption=cap,Help=q[-1]); w.slot.set_padding(unreal.Margin(0,0,0,6)); p.sub.append(('R_'+n,{'C':'WBP_RowChoice','S':'WBP_RowSlider','B':'WBP_RowSwitch'}[k])); R.append((k,n,i))
            v0=SGD.get_editor_property(n)
            if k=='C': w.set_editor_property('Names',q[3]); w.set_editor_property('Vals',q[4]); w.set_editor_property('Index',q[4].index(v0)); n=='Gfx' and w.set_editor_property('Cycle',4)
            if k=='B': w.set_editor_property('Value',v0)
            if k=='S': lo,hi,by,mu,dg,un=q[3]; [w.set_editor_property(a,b) for a,b in dict(Lo=float(lo),Hi=float(hi),By=float(by),Mult=float(mu),Digits=dg,Unit=un,Value=v0).items()]
        if t=='Controls': w=p.add(C_('WBP_Keys'),'Keys',sc_,True); w.slot.set_padding(unreal.Margin(20,26,0,0)); p.sub.append(('Keys','WBP_Keys'))
    slot(p.text('KeyE',tb,'E',13,a=.38),v='TOP',pad=(3,4,0,0)); ln=p.img('Rule',r,brush(),False,WH,.14); at_(ln,0,0,132,856,860,1.2); h=p.text('Help',r,TABS[0][2][0][-1],16,a=.62,wrap=1); at_(h,0,0,132,876,860,60); at_(entry(p,'Back',r,'Back','back',px=19.),0,1,112,-62,px=0,py=1); at_(entry(p,'Reset',r,'Reset all',px=19.),0,1,1000,-62,px=1,py=1)
    if 'oldrows' in ARGS: [p.add(C_('WBP_RowChoice'),'R_'+n_,sc_,True,Caption=n_,Help='') for n_ in('TimeFlow','Weather')]      # once after a row went out: its old events can only be deleted while the row exists
    await variables(p.bp,(),**BV,Tab='Integer',KeepIn='Float',Sure='Float',Busy='Boolean'); await dispatcher(p.bp,'Picked',What='String'); KD={'C':'WBP_RowChoice','S':'WBP_RowSlider','B':'WBP_RowSwitch'}; S_=f'(`{BR}.SG` (`self.Brain`))'; QS=[n for _,n,_ in R if n.startswith('Q')]; first=[next((f'R_{n}' for _,n,j in R if j==i),'Back') for i in range(len(TABS))]
    PUT=lambda k,n:f'\n    (`{U}/{KD[k]}.Put` (`self.R_{n}`) (`{SG}.{n}` {S_}))'
    def on(k,n):
        more=''
        if n=='Gfx': more=''.join(f'\n  (set `{SG}.{q}` {S_} Value)\n  (`{U}/WBP_RowChoice.Put` (`self.R_{q}`) Value)' for q in QS)
        if n in QS: more='\n  (`self.Mixed`)'
        if n=='TextSize': more=f'\n  (`self.Grow` {KTEXT})'
        return f'''
(event `self.R_{n}.Changed`
  (params (Value))
  (set `{SG}.{n}` {S_} Value){more}
  (`self.Touch`))
(event `self.R_{n}.Chosen`
  (params (Help))
  {SAY('Help','Help')})'''
    await p.finish(f'''
(event `Grow`
  (params (K :type Float)){p.lines()})
(event `Fill`
  (if {IV('(`self.Brain`)')}{''.join(PUT(k,n) for k,n,_ in R)}
    (`self.Mixed`)))
(event `Mixed`
  (bind Same (and {' '.join(f"(== (`{SG}.{q}` {S_}) (`{SG}.Gfx` {S_}))" for q in QS)}))
  (`{U}/WBP_RowChoice.Put` (`self.R_Gfx`) (`KismetMathLibrary.SelectInt` (`{SG}.Gfx` {S_}) 4 Same)))
(event `Touch`
  (`{BR}.ApplyAll` (`self.Brain`) {S_})
  (set `self.KeepIn` 0.5))
(event `Open`
  (params (I :type Integer))
  (set `self.Tab` (mod (+ I {len(TABS)}) {len(TABS)}))
  (`WidgetSwitcher.SetActiveWidgetIndex` :`self` (`self.Sheets`) :`Index` (`self.Tab`)){''.join(f"""
  (set `{U}/WBP_Tab.Active` (`self.Tab{i}`) (== (`self.Tab`) {i}))""" for i in range(len(TABS)))}
  (`Widget.SetFocus` (select `int` (`self.Tab`) {' '.join(f':`{i}` (`self.{f}`)' for i,f in enumerate(first))} :!type "Widget Object Reference"))){''.join(f"""
(event `self.Tab{i}.Picked`
  (params (What))
  (`self.Open` What))""" for i in range(len(TABS)))}{CON(first[0],'''
  (`self.Fill`)''')}{''.join(on(k,n) for k,n,_ in R)}
(event `self.Back.Picked`
  (params (What))
  (`self.Bye`))
(event `Bye`
  (`{BR}.Keep` (`self.Brain`))
  (`self.Picked` "Back"))
(event `self.Reset.Picked`
  (params (What))
  (if (> (`self.Sure`) 0.0)
    (set `self.Sure` 0.0)
    (`{BR}.Fresh` (`self.Brain`))
    (`self.Fill`)
    (`self.Grow` {KTEXT})
    (`self.Touch`)
    (`{U}/WBP_Entry.SayName` (`self.Reset`) "All as new")
    (else
      (set `self.Sure` 4.0)
      (`{U}/WBP_Entry.SayName` (`self.Reset`) "Press again to reset"))))
(event `self.Reset.Chosen`
  (params (What))
  {SAY('Help','"Puts all settings back to how they were at the beginning."')})
(event `self.Back.Chosen`
  (params (What))
  {SAY('Help','"All changes are kept at once."')}){LEAVE}
(fn `OnKeyDown`
  (bind K (`KismetInputLibrary.GetKey` InKeyEvent))
  (if {KEY('Escape','Gamepad_FaceButton_Right')}
    (if (not (`KismetInputLibrary.InputEvent_IsRepeat` InKeyEvent))
      (`self.Bye`))
    (return (`WidgetBlueprintLibrary.Handled`)))
  (if {KEY('Q','Gamepad_LeftShoulder')}
    (`self.Open` (- (`self.Tab`) 1))
    (return (`WidgetBlueprintLibrary.Handled`)))
  (if {KEY('E','Gamepad_RightShoulder')}
    (`self.Open` (+ (`self.Tab`) 1))
    (return (`WidgetBlueprintLibrary.Handled`)))
  (return (`WidgetBlueprintLibrary.Unhandled`))){tick(f"""  (if (> (`self.KeepIn`) 0.0)
    (set `self.KeepIn` (- (`self.KeepIn`) InDeltaTime))
    (if (<= (`self.KeepIn`) 0.0)
      (`{BR}.Keep` (`self.Brain`))))
  (if (> (`self.Sure`) 0.0)
    (set `self.Sure` (- (`self.Sure`) InDeltaTime))
    (if (<= (`self.Sure`) 0.0)
      (`{U}/WBP_Entry.SayName` (`self.Reset`) "Reset all")))
""")}'''+HOLD,FN); w=next(q.widget for q in W.get_widgets(p.bp).widgets if str(q.widget_name)=='Sheets')
    for i in range(len(TABS)):
        w.set_editor_property('active_widget_index',i)
        for j in range(len(TABS)): t=next(q.widget for q in W.get_widgets(p.bp).widgets if str(q.widget_name)==f'Tab{j}'); t.set_editor_property('Active',i==j)
        W.compile_widget_blueprint(p.bp); shot('WBP_Settings',f'WBP_Settings_{i}')
    w.set_editor_property('active_widget_index',0); [next(q.widget for q in W.get_widgets(p.bp).widgets if str(q.widget_name)==f'Tab{j}').set_editor_property('Active',j==0) for j in range(len(TABS))]; await comp(p.bp)
report()
