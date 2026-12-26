# Helpers for the menus of the game. The u86 scripts run this file with exec(), so call_tool is known here. Look: thin white lines, Roboto Light, orange #EF9F27, dark see-through panels, screen height = 1080 units.
import unreal,json,math,re,os,traceback
U='/Game/Mangalore/UI'; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); W=unreal.get_editor_subsystem(unreal.WidgetBlueprintEditorSubsystem); mel=unreal.MaterialEditingLibrary
ROOT=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); SRC=ROOT+'SourceFiles/Mangalore/ui/'; BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]; done=[]
DATA=json.load(open(SRC+'ui_data.json')); OPT=dict(a.split('=',1) for a in ARGS if '=' in a); V2=unreal.Vector2D; H_=unreal.HorizontalAlignment; Y_=unreal.VerticalAlignment
WH=(1.,1.,1.); OR=(.863,.347,.020); INK=(.0060,.0078,.0115); SG=U+'/SG_Mangalore'; BR=U+'/BP_SettingsApply'
col=lambda c,a=1.:'(struct :`R` %.4f :`G` %.4f :`B` %.4f :`A` %.4f)'%(*c,a)
def lc(c,a=1.): return unreal.LinearColor(c[0],c[1],c[2],a)
def sc(c,a=1.): s=unreal.SlateColor(); s.set_editor_property('specified_color',lc(c,a)); return s
def T(n):
    t=eal.load_asset(f'{U}/T_MG_UI_{n}')
    if not t: raise RuntimeError('no picture '+n)
    return t
def font(size,face='Light',sp=0):
    f=unreal.SlateFontInfo(); f.set_editor_property('font_object',eal.load_asset('/Engine/EngineFonts/Roboto')); f.set_editor_property('typeface_font_name',face); f.set_editor_property('size',float(size)); f.set_editor_property('letter_spacing',int(sp)); return f
def brush(res=None,c=WH,a=1.,size=(32.,32.),r=None,line=None,lw=1.5,la=1.):
    """res = picture or surface; r = round corners (units); line = colour of the thin outline; nothing = plain colour; res='none' = nothing"""
    b=unreal.SlateBrush(); D=unreal.SlateBrushDrawType; b.set_editor_property('draw_as',D.NO_DRAW_TYPE if res=='none' else D.ROUNDED_BOX if r is not None else D.IMAGE); b.set_editor_property('tint_color',sc(c,a)); b.set_editor_property('image_size',unreal.DeprecateSlateVector2D(size[0],size[1]) if hasattr(unreal,'DeprecateSlateVector2D') else V2(*size))
    if res not in(None,'none'): b.set_editor_property('resource_object',res)
    if r is not None:
        o=unreal.SlateBrushOutlineSettings(); o.set_editor_property('corner_radii',unreal.Vector4(r,r,r,r)); o.set_editor_property('rounding_type',unreal.SlateBrushRoundingType.FIXED_RADIUS); o.set_editor_property('color',sc(line or c,la if line else 0.)); o.set_editor_property('width',lw if line else 0.); b.set_editor_property('outline_settings',o)
    return b
def new_bp(name,parent):
    p=f'{U}/{name}'
    if eal.does_asset_exist(p): return eal.load_asset(p)
    f=unreal.BlueprintFactory(); f.set_editor_property('parent_class',parent); return at.create_asset(name,U,unreal.Blueprint,f)
def cdo(bp): return unreal.get_default_object(bp.generated_class())
async def variables(bp,edit=(),**k):
    for n,t in k.items():
        try: await call_tool(BT+'AddVariable',blueprint=bp,variableName=n,typeName=t)
        except Exception as e: 'already' in str(e) or 'exist' in str(e) or log.append(f'{bp.get_name()} variable {n}: {str(e)[:200]}')
        if n in edit or n=='Brain':
            try: await call_tool(BT+'SetVariableInstanceEditable',blueprint=bp,variableName=n,bInstanceEditable=True)
            except Exception as e: log.append(f'{bp.get_name()} edit {n}: {str(e)[:120]}')
async def dispatcher(bp,name,**params):
    try: g=await call_tool(BT+'AddEventDispatcher',blueprint=bp,name=name)
    except Exception as e:
        if 'already' in str(e) or 'exist' in str(e): return
        log.append(f'{bp.get_name()} dispatcher {name}: {str(e)[:200]}'); return
    for n,t in params.items():
        try: await call_tool(BT+'AddFunctionParam',graph=g,paramName=n,paramType=t,bInputParam=True)
        except Exception as e: log.append(f'{bp.get_name()} dispatcher {name}.{n}: {str(e)[:200]}')
HEAD=re.compile(r'^\((event|fn) `((?:[^`\\]|\\.)*)`',re.M)
async def write(bp,dsl,fns=(),keep=()):
    """writes all events and functions of a blueprint; old ones that are not in the text any more go out"""
    for f in fns:
        try: await call_tool(BT+'AddFunctionGraph',blueprint=bp,graphName=f)
        except Exception as e: log.append(f'{bp.get_name()} function {f}: {str(e)[:200]}')
    try: r=await call_tool(DS+'Read',assetPath=bp.get_path_name()); old=HEAD.findall(r['dsl'] if isinstance(r,dict) else r.dsl)
    except Exception as e: old=[]; log.append(f'{bp.get_name()} read: {str(e)[:200]}')
    new={n for _,n in HEAD.findall(dsl)}; dead=[(k,n) for k,n in old if n not in new and n not in keep and n!='UserConstructionScript']
    doc=dsl+''.join(f'\n({k} `{n}` :!delete)' for k,n in dead)
    try: await call_tool(DS+'Write',assetPath=bp.get_path_name(),dsl=doc); return True
    except Exception as e: log.append(f'{bp.get_name()} WRITE: {str(e)[:2600]}'); return False
async def comp(bp,save=True):
    try:
        r=await call_tool(BT+'CompileBlueprint',blueprint=bp); w=[x for x in (r if isinstance(r,(list,tuple)) else [r]) if x and str(x) not in('[]','{}')]
        if w: log.append(f'{bp.get_name()} compile: {str(w)[:1500]}')
    except Exception as e: log.append(f'{bp.get_name()} COMPILE: {str(e)[:1800]}')
    if save: eal.save_loaded_asset(bp,False); done.append(bp.get_name())
class Page:
    """one widget blueprint; a second run makes a new tree"""
    def __init__(s,name,size=None,focus=False,visible=None):
        p=f'{U}/{name}'; s.n=name; s.bp=eal.load_asset(p) if eal.does_asset_exist(p) else W.create_widget_blueprint(U,name,unreal.UserWidget); s.focus=focus; s.visible=visible; s.txt=[]; s.sub=[]
        for a in list(W.list_widget_animations(s.bp)): W.remove_widget_animation(s.bp,a.animation)
        r=list(W.get_widgets(s.bp).widgets)
        if r: W.remove_widget(s.bp,r[0].widget)
    def add(s,c,name,parent=None,var=False,**k):
        w=W.create_and_add_widget(s.bp,c,name,parent).widget
        if w is None: raise RuntimeError(f'{s.n}: cannot add {name}')
        for a,b in k.items(): w.set_editor_property(a,b)
        if var: W.toggle_widget_as_variable(s.bp,w,True)
        return w
    def text(s,name,parent,t='',size=18,c=WH,a=.92,face='Light',sp=0,just=None,shadow=0.,wrap=0,grow=True):
        w=s.add(unreal.TextBlock,name,parent,True,text=t,font=font(size,face,sp),color_and_opacity=sc(c,a))
        if just: w.set_editor_property('justification',getattr(unreal.TextJustify,just))
        if shadow: w.set_editor_property('shadow_offset',V2(0.,1.5)); w.set_editor_property('shadow_color_and_opacity',lc((0,0,0),shadow))
        if wrap: w.set_editor_property('auto_wrap_text',True)
        if grow: s.txt.append((name,size))
        return w
    def img(s,name,parent,br,var=False,c=None,a=1.): w=s.add(unreal.Image,name,parent,var,brush=br); w.set_editor_property('color_and_opacity',lc(c or WH,a)); return w
    def pic(s,name,parent,tex,w,h,var=False,c=None,a=1.): b=s.box(name+'Box',parent,w,h,var); s.img(name,b,brush(T(tex) if isinstance(tex,str) else tex,size=(w,h)),var,c,a); return b
    def box(s,name,parent,w=None,h=None,var=False):
        b=s.add(unreal.SizeBox,name,parent,var)
        if w is not None: b.set_width_override(float(w))
        if h is not None: b.set_height_override(float(h))
        return b
    def key(s,name,parent,k,w,h,a=.95):
        """a key picture on a small dark see-through plate: to be read on every street"""
        b=s.box(name+'Box',parent,w,h); o=s.add(unreal.Overlay,name+'Lay',b); slot(s.img(name+'Plate',o,brush(c=INK,r=h*.23)),h='FILL',v='FILL',pad=(1,1,1,1)).set_editor_property('color_and_opacity',lc(WH,.46)); slot(s.img(name,o,brush(T('key_'+k),size=(w,h)),False,None,a),h='FILL',v='FILL'); return b
    def button(s,name,parent=None):
        st=unreal.ButtonStyle(); [st.set_editor_property(q,brush('none')) for q in('normal','hovered','pressed','disabled')]; [st.set_editor_property(q,unreal.Margin(0,0,0,0)) for q in('normal_padding','pressed_padding')]
        b=s.add(unreal.Button,name,parent,True,widget_style=st,background_color=lc(WH,0.)); b.set_editor_property('is_focusable',False); b.set_editor_property('cursor',unreal.MouseCursor.HAND); b.set_editor_property('override_cursor',True) if 'override_cursor' in dir(b) else None; return b
    def lines(s,k='K'): return ''.join(f'\n  (`TextBlock.SetFontSize` :`self` (`self.{n}`) :`DisplayFontSize` (* {k} {z:.1f}))' for n,z in s.txt)+''.join(f'\n  (`{U}/{c}.Grow` (`self.{n}`) {k})' for n,c in s.sub)
    def loose(s):
        try: W.compile_widget_blueprint(s.bp)
        except Exception as e: s.first=str(e)[:300]
    async def finish(s,dsl,fns=(),keep=(),defaults=None):
        s.loose(); ok=await write(s.bp,dsl,fns,keep)
        try: W.compile_widget_blueprint(s.bp)
        except Exception as e: log.append(f'{s.n} COMPILE: {str(e)[:1800]}')
        d=cdo(s.bp)
        for k,v in dict(**({'is_focusable':True} if s.focus else {}),**(defaults or {})).items():
            try: d.set_editor_property(k,v)
            except Exception as e: log.append(f'{s.n} default {k}: {str(e)[:160]}')
        if s.visible is not None:
            try: d.set_editor_property('visibility',s.visible)
            except Exception as e: log.append(f'{s.n} visibility: {str(e)[:160]}')
        await comp(s.bp); return ok
def slot(w,**k):
    s=w.slot
    for a,b in k.items():
        if a=='pad': s.set_editor_property('padding',unreal.Margin(*b))
        elif a=='h': s.set_editor_property('horizontal_alignment',getattr(H_,'H_ALIGN_'+b))
        elif a=='v': s.set_editor_property('vertical_alignment',getattr(Y_,'V_ALIGN_'+b))
        elif a=='fill': s.set_editor_property('size',unreal.SlateChildSize(value=float(b),size_rule=unreal.SlateSizeRule.FILL))
        else: s.set_editor_property(a,b)
    return w
def at_(w,ax,ay,x,y,sw=None,sh=None,px=0.,py=0.,z=0):
    """place on a canvas: anchor point (0..1), distance from it, size (nothing = as big as its content), own turning point (0..1)"""
    s=w.slot; s.set_anchors(unreal.Anchors(minimum=V2(ax,ay),maximum=V2(ax,ay))); s.set_alignment(V2(px,py)); s.set_position(V2(x,y))
    if sw is None: s.set_auto_size(True)
    else: s.set_auto_size(False); s.set_size(V2(sw,sh))
    s.set_z_order(z); return w
def full(w,l=0.,t=0.,r=0.,b=0.,z=0): s=w.slot; s.set_anchors(unreal.Anchors(minimum=V2(0,0),maximum=V2(1,1))); s.set_offsets(unreal.Margin(l,t,r,b)); s.set_z_order(z); return w
def shot(name,to=None):
    f=OPT.get('shots','C:/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/scripts/photos/work/ui86/shots')+'/'+(to or name)+'.png'
    try: W.export_widget_preview_to_png(eal.load_asset(f'{U}/{name}'),f)
    except Exception as e: log.append(f'picture {name}: {str(e)[:200]}')
def report(**k): return json.dumps(dict(done=done,problems=log,**k),indent=0)
# often used pieces of blueprint text
IV=lambda x:f'(`KismetSystemLibrary.IsValid` {x})'
SF=lambda a,b,c:f'(`KismetMathLibrary.SelectFloat` {a} {b} {c})'
SEE=lambda w,v:f'(`Widget.SetVisibility` :`self` (`self.{w}`) :`InVisibility` "{v}")'
OPA=lambda w,v:f'(`Widget.SetRenderOpacity` :`self` (`self.{w}`) :`InOpacity` {v})'
SAY=lambda w,t:f'(`TextBlock.SetText` :`self` (`self.{w}`) :`InText` {t})'
TIK=f'(`GameplayStatics.PlaySound2D` :`Sound` "{U}/S_MG_Tick.S_MG_Tick" :`VolumeMultiplier` 0.55)'; CLK=f'(`GameplayStatics.PlaySound2D` :`Sound` "{U}/S_MG_Click.S_MG_Click" :`VolumeMultiplier` 0.8)'
KEY=lambda *k:('(or '+' '.join(f'(`KismetInputLibrary.EqualEqual_KeyKey` K (struct :`KeyName` "{q}"))' for q in k)+')') if len(k)>1 else f'(`KismetInputLibrary.EqualEqual_KeyKey` K (struct :`KeyName` "{k[0]}"))'
# every page: comes and goes softly; Out = true lets it fade and takes it off the screen
FADE='''  (set `self.Fade` (`KismetMathLibrary.FInterpTo_Constant` (`self.Fade`) (`KismetMathLibrary.SelectFloat` 0.0 1.0 (`self.Out`)) (`KismetMathLibrary.FMin` InDeltaTime 0.05) 4.0))
  (`Widget.SetRenderOpacity` :`self` (`self.Page`) :`InOpacity` (* (* (`self.Fade`) (`self.Fade`)) (- 3.0 (* 2.0 (`self.Fade`)))))
  (if (and (`self.Out`) (<= (`self.Fade`) 0.0))
    (`self.RemoveFromParent`))'''
LEAVE='''
(event `Leave`
  (set `self.Out` true)
  (`self.SetVisibility` "HitTestInvisible"))'''
PV=dict(Fade='Float',Out='Boolean')
