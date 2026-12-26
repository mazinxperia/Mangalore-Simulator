# Unreal, menus part b: the small building bricks. WBP_Entry (menu line), WBP_Tab, WBP_RowChoice, WBP_RowSlider, WBP_RowSwitch, WBP_Keys. ARGS: names = only these
import unreal
exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build/u86_lib.py',encoding='utf-8').read())
ONLY=[a for a in ARGS if a.startswith('WBP_')]; want=lambda n:not ONLY or n in ONLY; VIS=unreal.SlateVisibility; TX='Text'; T2='Texture2D Object Reference'
# keyboard and mouse light the same line: what the mouse touches gets the focus
LIGHT=f'''
(event `self.OnMouseEnter`
  (params (MyGeometry) (MouseEvent))
  (`self.SetFocus`))
(event `self.OnRemovedFromFocusPath`
  (params (InFocusEvent))
  (set `self.IsOn` false))
(event `self.Tick`
  (params (MyGeometry) (InDeltaTime))
  (bind Goal {SF('1.0','0.0','(`self.IsOn`)')})
  (if (> (`KismetMathLibrary.Abs` (- Goal (`self.A`))) 0.002)
    (set `self.A` (`KismetMathLibrary.FInterpTo` (`self.A`) Goal InDeltaTime 16.0))
    (`self.Paint`)))'''
MIX=lambda a:f'(`KismetMathLibrary.LinearColorLerp` {col(WH,a)} {col(OR)} (`self.A`))'
TINT=lambda w,c:f'(`TextBlock.SetColorAndOpacity` :`self` (`self.{w}`) :`InColorAndOpacity` (make `SlateColor` :`SpecifiedColor` {c}))'
# a key that is held down counts once, except arrows (R = may repeat)
KEYS_FN=lambda *cases:'''
(fn `OnKeyDown`
  (bind K (`KismetInputLibrary.GetKey` InKeyEvent))'''+''.join(f'''
  (if {KEY(*k)}
    {do if R else f"""(if (not (`KismetInputLibrary.InputEvent_IsRepeat` InKeyEvent))
      {do})"""}
    (return (`WidgetBlueprintLibrary.Handled`)))''' for k,do,R in((*c,False)[:3] for c in cases))+'''
  (return (`WidgetBlueprintLibrary.Unhandled`)))'''
if want('WBP_Entry'):       # icon and words; orange with a small line at the left when chosen
    p=Page('WBP_Entry',(420.,64.),True,VIS.VISIBLE); b=p.button('Btn'); l=p.add(unreal.HorizontalBox,'Line',b,True); slot(l,pad=(0,0,0,0),h='LEFT',v='CENTER')
    x=p.box('BarBox',l,3,30); p.img('Bar',x,brush(r=1.5),True,OR); slot(x,v='CENTER',pad=(0,0,20,0)); x=p.box('IcoBox',l,32,32,True); p.img('Ico',x,brush(T('icon_play')),True); slot(x,v='CENTER',pad=(0,0,20,0)); slot(p.text('Cap',l,'Entry',23,a=.88,grow=False),v='CENTER'); slot(p.text('Note',l,'',14,a=.5,grow=False),v='CENTER',pad=(14,5,0,0))
    await variables(p.bp,('Caption','Extra','Icon','Id','Px','Lit'),Caption=TX,Extra=TX,Icon=T2,Id='String',Px='Float',Lit='Boolean',IsOn='Boolean',A='Float'); await dispatcher(p.bp,'Picked',What='String'); await dispatcher(p.bp,'Chosen',What='String')
    await p.finish(f'''
(event `self.PreConstruct`
  (params (IsDesignTime))
  {SAY('Cap','(`self.Caption`)')}
  {SAY('Note','(`self.Extra`)')}
  (`self.Grow` 1.0)
  (if {IV('(`self.Icon`)')}
    (`Image.SetBrushFromTexture` :`self` (`self.Ico`) :`Texture` (`self.Icon`) :`bMatchSize` false)
    (else
      {SEE('IcoBox','Collapsed')}))
  (if (`self.Lit`)
    (set `self.A` 1.0))
  (`self.Paint`))
(event `SayName`
  (params (Words :type Text))
  (set `self.Caption` Words)
  {SAY('Cap','Words')})
(event `SayMore`
  (params (Words :type Text))
  (set `self.Extra` Words)
  {SAY('Note','Words')})
(event `Grow`
  (params (K :type Float))
  (`TextBlock.SetFontSize` :`self` (`self.Cap`) :`DisplayFontSize` (* K (`self.Px`)))
  (`TextBlock.SetFontSize` :`self` (`self.Note`) :`DisplayFontSize` (* K (* 0.62 (`self.Px`))))
  (`SizeBox.SetWidthOverride` :`self` (`self.IcoBox`) :`InWidthOverride` (* 1.36 (`self.Px`)))
  (`SizeBox.SetHeightOverride` :`self` (`self.IcoBox`) :`InHeightOverride` (* 1.36 (`self.Px`))))
(event `Paint`
  (bind C {MIX(.86)})
  (`Image.SetColorAndOpacity` :`self` (`self.Ico`) :`InColorAndOpacity` C)
  {TINT('Cap','C')}
  {OPA('Bar','(`self.A`)')}
  (`Widget.SetRenderTranslation` :`self` (`self.Line`) :`Translation` (`KismetMathLibrary.MakeVector2D` (* 7.0 (`self.A`)) 0.0))){LIGHT}
(event `self.OnAddedToFocusPath`
  (params (InFocusEvent))
  (if (not (`self.IsOn`))
    (set `self.IsOn` true)
    {TIK}
    (`self.Chosen` (`self.Id`))))
(event `self.Btn.OnClicked`
  (`self.Press`))
(event `Press`
  {CLK}
  (`self.Picked` (`self.Id`))){KEYS_FN((('Enter','SpaceBar','Gamepad_FaceButton_Bottom'),'(`self.Press`)'))}''',('OnKeyDown',),defaults=dict(Px=23.,Caption='Entry'))
if want('WBP_Tab'):         # one tab: icon, name, thin orange line below the open one
    p=Page('WBP_Tab',(150.,60.)); b=p.button('Btn'); c=p.add(unreal.VerticalBox,'Col',b); slot(c,pad=(0,0,0,0),h='FILL',v='CENTER'); l=p.add(unreal.HorizontalBox,'Line',c); slot(l,h='CENTER',pad=(3,0,3,9)); x=p.pic('Ico',l,'icon_game',25,25,True); slot(x,v='CENTER',pad=(0,0,9,0)); slot(p.text('Cap',l,'Tab',15.5,a=.6),v='CENTER'); x=p.box('UnderBox',c,None,2); p.img('Under',x,brush(),True,OR); slot(x,h='FILL')
    await variables(p.bp,('Caption','Icon','Id','Active'),Caption=TX,Icon=T2,Id='Integer',Active='Boolean',A='Float'); await dispatcher(p.bp,'Picked',What='Integer')
    await p.finish(f'''
(event `self.PreConstruct`
  (params (IsDesignTime))
  {SAY('Cap','(`self.Caption`)')}
  (if {IV('(`self.Icon`)')}
    (`Image.SetBrushFromTexture` :`self` (`self.Ico`) :`Texture` (`self.Icon`) :`bMatchSize` false))
  (set `self.A` {SF('1.0','0.0','(`self.Active`)')})
  (`self.Paint` 0.62))
(event `Grow`
  (params (K :type Float)){p.lines()})
(event `Paint`
  (params (Dim :type Float))
  (bind C (`KismetMathLibrary.LinearColorLerp` (`KismetMathLibrary.MakeColor` 1.0 1.0 1.0 Dim) {col(OR)} (`self.A`)))
  (`Image.SetColorAndOpacity` :`self` (`self.Ico`) :`InColorAndOpacity` C)
  {TINT('Cap','C')}
  {OPA('Under','(`self.A`)')})
(event `self.Btn.OnHovered`
  {TIK})
(event `self.Btn.OnClicked`
  {CLK}
  (`self.Picked` (`self.Id`)))
(event `self.Tick`
  (params (MyGeometry) (InDeltaTime))
  (set `self.A` (`KismetMathLibrary.FInterpTo` (`self.A`) {SF('1.0','0.0','(`self.Active`)')} InDeltaTime 14.0))
  (`self.Paint` {SF('1.0','0.62','(`Widget.IsHovered` :`self` (`self.Btn`))')}))''',defaults=dict(Caption='Tab'))
def row(name,w=880.):       # the frame all setting rows share: hair line below, small orange line at the left, words, room for the control at the right
    p=Page(name,(w,54.),True,VIS.VISIBLE); f=p.box('Frame',None,None,52); o=p.add(unreal.Overlay,'Row',f); slot(o,h='FILL',v='FILL'); g=p.box('GlowBox',o,None,1.2); p.img('Glow',g,brush(),True,OR,.55); slot(g,h='FILL',v='BOTTOM'); x=p.box('BarBox',o,3,28); p.img('Bar',x,brush(r=1.5),True,OR); slot(x,h='LEFT',v='CENTER'); l=p.add(unreal.HorizontalBox,'Line',o); slot(l,h='FILL',v='FILL',pad=(20,0,8,0)); slot(p.text('Cap',l,'Name',17.5,a=.86),fill=1.,v='CENTER'); return p,l

ROWV=dict(Caption=TX,Help=TX,Lit='Boolean',IsOn='Boolean',A='Float')
PAINT=lambda *w:f'''
(event `Paint`
  (bind C {MIX(.86)})
  {TINT('Cap','C')}
  {OPA('Bar','(`self.A`)')}
  {OPA('Glow','(`self.A`)')}'''+''.join(f'\n  {TINT(n,MIX(a))}' for n,a in w)+')'
FOC=f'''
(event `self.OnAddedToFocusPath`
  (params (InFocusEvent))
  (if (not (`self.IsOn`))
    (set `self.IsOn` true)
    {TIK}
    (`self.Chosen` (`self.Help`))))'''
CLICKED=lambda do:f'''
(fn `OnMouseButtonDown`
  (if (`KismetInputLibrary.EqualEqual_KeyKey` (`KismetInputLibrary.PointerEvent_GetEffectingButton` MouseEvent) (struct :`KeyName` "LeftMouseButton"))
    {do}
    (return (`WidgetBlueprintLibrary.Handled`)))
  (return (`WidgetBlueprintLibrary.Unhandled`)))'''
PRE='''
(event `self.PreConstruct`
  (params (IsDesignTime))
  '''+SAY('Cap','(`self.Caption`)')+'''
  (if (`self.Lit`)
    (set `self.A` 1.0))
  (`self.Paint`)
  (`self.Print`))'''
if want('WBP_RowChoice'):   # one of several words, arrows left and right
    p,l=row('WBP_RowChoice'); b=p.button('Less',l); slot(b,v='CENTER'); slot(p.text('LessT',b,'‹',25,a=.55),pad=(16,0,16,4)); x=p.box('ValBox',l,190); slot(x,v='CENTER'); p.text('Val',x,'Value',17.5,just='CENTER'); b=p.button('More',l); slot(b,v='CENTER'); slot(p.text('MoreT',b,'›',25,a=.55),pad=(16,0,16,4))
    await variables(p.bp,('Caption','Help','Lit','Names','Vals','Cycle','Index'),**ROWV,Names='Array of Text',Vals='Array of Integer',Cycle='Integer',Index='Integer'); await dispatcher(p.bp,'Changed',Value='Integer'); await dispatcher(p.bp,'Chosen',Help='Text')
    await p.finish(PRE+f'''
(event `Grow`
  (params (K :type Float)){p.lines()})
(event `Print`
  (if (`KismetArrayLibrary.Array_IsValidIndex` (`self.Names`) (`self.Index`))
    {SAY('Val','(`KismetArrayLibrary.Array_Get` (`self.Names`) (`self.Index`))')}))
(event `Put`
  (params (V :type Integer))
  (bind F (`KismetArrayLibrary.Array_Find` (`self.Vals`) V))
  (if (>= F 0)
    (set `self.Index` F)
    (`self.Print`)))
(event `Step`
  (params (D :type Integer))
  (bind N (`KismetMathLibrary.SelectInt` (`self.Cycle`) (`KismetArrayLibrary.Array_Length` (`self.Names`)) (> (`self.Cycle`) 0)))
  (set `self.Index` (mod (+ (+ (`KismetMathLibrary.Min` (`self.Index`) N) D) N) N))
  (`self.Print`)
  {CLK}
  (`self.Changed` (`KismetArrayLibrary.Array_Get` (`self.Vals`) (`self.Index`))))
(event `self.Less.OnClicked`
  (`self.Step` -1))
(event `self.More.OnClicked`
  (`self.Step` 1)){PAINT(('LessT',.45),('MoreT',.45),('Val',.95))}{LIGHT}{FOC}{CLICKED('(`self.Step` 1)')}{KEYS_FN((('Left','Gamepad_DPad_Left'),'(`self.Step` -1)',True),(('Right','Gamepad_DPad_Right'),'(`self.Step` 1)',True),(('Enter','SpaceBar','Gamepad_FaceButton_Bottom'),'(`self.Step` 1)'))}''',('OnKeyDown','OnMouseButtonDown'),defaults=dict(Caption='Name',Names=['One','Two'],Vals=[0,1]))
if want('WBP_RowSlider'):   # a thin line with a round knob and the number
    WD,TH=230.,16.; p,l=row('WBP_RowSlider'); x=p.box('SldBox',l,WD,28); slot(x,v='CENTER'); o=p.add(unreal.Overlay,'Rail',x); t=p.box('TrackBox',o,WD-TH,2); p.img('Track',t,brush(r=1.),False,WH,.28); slot(t,h='CENTER',v='CENTER'); t=p.box('FillBox',o,60,2,True); p.img('Fill',t,brush(r=1.),False,OR); slot(t,h='LEFT',v='CENTER',pad=(TH/2,0,0,0))
    st=unreal.SliderStyle(); no=brush('none',size=(1.,1.)); [st.set_editor_property(k,no) for k in('normal_bar_image','hovered_bar_image','disabled_bar_image')]; kn=brush(r=TH/2,size=(TH,TH)); [st.set_editor_property(k,kn) for k in('normal_thumb_image','hovered_thumb_image','disabled_thumb_image')]; st.set_editor_property('bar_thickness',1.); s=p.add(unreal.Slider,'Sld',o,True,widget_style=st,slider_handle_color=lc(WH)); s.set_editor_property('is_focusable',False); s.set_editor_property('indent_handle',False); s.set_editor_property('step_size',.01); slot(s,h='FILL',v='CENTER')
    x=p.box('ValBox',l,82); slot(x,v='CENTER'); p.text('Val',x,'50 %',17.5,just='RIGHT')
    await variables(p.bp,('Caption','Help','Lit','Lo','Hi','By','Mult','Digits','Unit','Value'),**ROWV,Lo='Float',Hi='Float',By='Float',Mult='Float',Digits='Integer',Unit='String',Value='Float'); await dispatcher(p.bp,'Changed',Value='Float'); await dispatcher(p.bp,'Chosen',Help='Text')
    await p.finish(PRE+f'''
(event `Grow`
  (params (K :type Float)){p.lines()})
(event `Print`
  (bind X (`KismetMathLibrary.FClamp` (/ (- (`self.Value`) (`self.Lo`)) (`KismetMathLibrary.FMax` 0.0001 (- (`self.Hi`) (`self.Lo`)))) 0.0 1.0))
  (`Slider.SetValue` :`self` (`self.Sld`) :`InValue` X)
  (`SizeBox.SetWidthOverride` :`self` (`self.FillBox`) :`InWidthOverride` (* X {WD-TH:.1f}))
  {SAY('Val','(`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` (`KismetTextLibrary.Conv_TextToString` (`KismetTextLibrary.Conv_DoubleToText` :`Value` (* (`self.Value`) (`self.Mult`)) :`RoundingMode` "HalfFromZero" :`bAlwaysSign` false :`bUseGrouping` false :`MinimumIntegralDigits` 1 :`MaximumIntegralDigits` 6 :`MinimumFractionalDigits` (`self.Digits`) :`MaximumFractionalDigits` (`self.Digits`))) (`self.Unit`)))')})
(event `Put`
  (params (V :type Float))
  (set `self.Value` V)
  (`self.Print`))
(event `Take`
  (params (V :type Float))
  (bind New (`KismetMathLibrary.FClamp` (+ (`self.Lo`) (* (`KismetMathLibrary.Conv_Int64ToDouble` (`KismetMathLibrary.Round64` (/ (- V (`self.Lo`)) (`self.By`)))) (`self.By`))) (`self.Lo`) (`self.Hi`)))
  (if (> (`KismetMathLibrary.Abs` (- New (`self.Value`))) 0.00001)
    (set `self.Value` New)
    (`self.Changed` New))
  (`self.Print`))
(event `self.Sld.OnValueChanged`
  (params (Value))
  (`self.Take` (+ (`self.Lo`) (* Value (- (`self.Hi`) (`self.Lo`)))))){PAINT(('Val',.95))}{LIGHT}{FOC}{KEYS_FN((('Left','Gamepad_DPad_Left'),'(`self.Take` (- (`self.Value`) (* 0.05 (- (`self.Hi`) (`self.Lo`)))))',True),(('Right','Gamepad_DPad_Right'),'(`self.Take` (+ (`self.Value`) (* 0.05 (- (`self.Hi`) (`self.Lo`)))))',True))}''',('OnKeyDown',),defaults=dict(Caption='Name',Lo=0.,Hi=1.,By=.01,Mult=100.,Digits=0,Unit=' %',Value=.5))
if want('WBP_RowSwitch'):   # on or off: a small round-ended switch
    p,l=row('WBP_RowSwitch'); slot(p.text('Val',l,'On',17.5,just='RIGHT'),v='CENTER',pad=(0,0,16,0)); x=p.box('PillBox',l,50,26); slot(x,v='CENTER'); o=p.add(unreal.Overlay,'Pill',x); slot(p.img('PillOff',o,brush(c=WH,a=.04,r=13,line=WH,lw=1.6,la=.5),True),h='FILL',v='FILL'); slot(p.img('PillOn',o,brush(c=OR,a=.95,r=13,line=OR,lw=1.6),True),h='FILL',v='FILL'); t=p.box('KnobBox',o,16,16,True); p.img('Knob',t,brush(r=8),True); slot(t,h='CENTER',v='CENTER')
    await variables(p.bp,('Caption','Help','Lit','Value'),**ROWV,Value='Boolean',B='Float'); await dispatcher(p.bp,'Changed',Value='Boolean'); await dispatcher(p.bp,'Chosen',Help='Text')
    KNOB=f'''(`Widget.SetRenderTranslation` :`self` (`self.KnobBox`) :`Translation` (`KismetMathLibrary.MakeVector2D` (- (* 24.0 (`self.B`)) 12.0) 0.0))
  {OPA('PillOn','(`self.B`)')}
  {OPA('PillOff','(- 1.0 (`self.B`))')}
  {OPA('Knob','(+ 0.75 (* 0.25 (`self.B`)))')}'''
    await p.finish(PRE+f'''
(event `Grow`
  (params (K :type Float)){p.lines()})
(event `Print`
  (set `self.B` {SF('1.0','0.0','(`self.Value`)')})
  {KNOB}
  {SAY('Val','(`KismetTextLibrary.Conv_StringToText` (`KismetMathLibrary.SelectString` "On" "Off" (`self.Value`)))')})
(event `Put`
  (params (V :type Boolean))
  (set `self.Value` V)
  (`self.Print`))
(event `Turn`
  (set `self.Value` (not (`self.Value`)))
  {SAY('Val','(`KismetTextLibrary.Conv_StringToText` (`KismetMathLibrary.SelectString` "On" "Off" (`self.Value`)))')}
  {CLK}
  (`self.Changed` (`self.Value`))){PAINT(('Val',.62))}{LIGHT.replace("(`self.Paint`)))","(`self.Paint`))"+f"""
  (bind To {SF('1.0','0.0','(`self.Value`)')})
  (if (> (`KismetMathLibrary.Abs` (- To (`self.B`))) 0.001)
    (set `self.B` (`KismetMathLibrary.FInterpTo_Constant` (`self.B`) To InDeltaTime 6.5))
    {KNOB}))""")}{FOC}{CLICKED('(`self.Turn`)')}{KEYS_FN((('Left','Right','Enter','SpaceBar','Gamepad_DPad_Left','Gamepad_DPad_Right','Gamepad_FaceButton_Bottom'),'(`self.Turn`)'))}''',('OnKeyDown','OnMouseButtonDown'),defaults=dict(Caption='Name',Value=True))
if want('WBP_Keys'):        # which key does what, with the key pictures
    p=Page('WBP_Keys',(640.,520.)); c=p.add(unreal.VerticalBox,'List'); KW=dict(shift=112,space=188,esc=84,mouse=46,wheel=46)
    for i,(ks,t) in enumerate(((('w','a','s','d'),'Walk'),(('mouse',),'Look around'),(('shift',),'Run'),(('space',),'Jump'),(('e',),'Doors, lift, things you can use'),(('m',),'Map'),(('wheel',),'Camera nearer or further (view from behind)'),(('esc',),'Menu'))):
        r=p.box(f'Row{i}',c,None,49); h=p.add(unreal.HorizontalBox,f'Line{i}',r); x=p.box(f'KeyBox{i}',h,206); slot(x,v='CENTER'); k=p.add(unreal.HorizontalBox,f'Keys{i}',x); slot(k,h='LEFT',v='CENTER')
        for j,n in enumerate(ks): slot(p.pic(f'Key{i}_{j}',k,'key_'+n,KW.get(n,64)*.62,64*.62,a=.92),v='CENTER',pad=(0,0,7,0))
        slot(p.text(f'What{i}',h,t,17.5,a=.86),v='CENTER')
    await p.finish(f'''
(event `Grow`
  (params (K :type Float)){p.lines()})''')
if 'test' in ARGS:       # one picture with all bricks (only for looking, not used in the game)
    C_=lambda n:eal.load_asset(f'{U}/{n}').generated_class(); p=Page('ZZ_Bricks'); r=p.add(unreal.CanvasPanel,'Page'); full(p.img('Dark',r,brush(c=(.02,.024,.03)))); L=p.add(unreal.VerticalBox,'Left',r); at_(L,0,0,80,60); M=p.add(unreal.VerticalBox,'Mid',r); at_(M,0,0,560,60,880,900)
    for i,(t,ic,lit) in enumerate((('Continue','play',True),('New walk','walk',False),('Choose a place','pin',False),('Settings','settings',False),('Quit','quit',False))): slot(p.add(C_('WBP_Entry'),f'E{i}',L,False,Caption=t,Icon=T('icon_'+ic),Lit=lit,Extra='2.9 km' if i==2 else ''),pad=(0,0,0,20),h='LEFT')
    slot(p.add(C_('WBP_Keys'),'Keys',L),pad=(0,40,0,0)); h=p.add(unreal.HorizontalBox,'Tabs',M); slot(h,pad=(0,0,0,30))
    for i,(t,ic) in enumerate((('Game','game'),('World','world'),('Graphics','graphics'),('Advanced','advanced'),('Sound','sound'),('Controls','controls'),('Screen','screen'))): slot(p.add(C_('WBP_Tab'),f'T{i}',h,False,Caption=t,Icon=T('icon_'+ic),Active=i==0),pad=(0,0,17,0))
    slot(p.add(C_('WBP_RowChoice'),'R0',M,False,Caption='View',Names=['Through his eyes','From behind'],Vals=[0,1],Lit=True),pad=(0,0,0,6)); slot(p.add(C_('WBP_RowSlider'),'R1',M,False,Caption='Field of view',Lo=60.,Hi=110.,By=1.,Mult=1.,Unit='\u00b0',Value=85.),pad=(0,0,0,6)); slot(p.add(C_('WBP_RowSlider'),'R2',M,False,Caption='Camera distance',Lo=150.,Hi=620.,By=10.,Mult=.01,Digits=1,Unit=' m',Value=310.,Lit=True),pad=(0,0,0,6)); slot(p.add(C_('WBP_RowSwitch'),'R3',M,False,Caption='Own body',Value=True),pad=(0,0,0,6)); slot(p.add(C_('WBP_RowSwitch'),'R4',M,False,Caption='Walk faster',Value=False,Lit=True),pad=(0,0,0,6))
    W.compile_widget_blueprint(p.bp); eal.save_loaded_asset(p.bp,False); shot('ZZ_Bricks')
report()
