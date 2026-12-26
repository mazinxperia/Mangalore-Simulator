# Unreal, menus part a: pictures, sounds, surfaces of the maps and lines, the saved settings SG_Mangalore. ARGS: pictures = import all pictures again, surfaces = make the surfaces again
import unreal
exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build/u86_lib.py',encoding='utf-8').read())
import asyncio
# ---- pictures: T_MG_UI_<name>. Small ones get soft smaller copies (mips), so thin lines stay whole on a 720p screen; the distance picture of the map is data, not colour
tc=unreal.TextureCompressionSettings; TM=unreal.TextureMipGenSettings; F=[f[:-4] for f in sorted(os.listdir(SRC)) if f.endswith('.png') and not f.startswith('map_outline')]; n=0      # map_outline_8192 is not needed: M_MG_BigMap draws the same lines sharper out of map_field
if eal.does_asset_exist(U+'/T_MG_UI_map_outline'): eal.delete_asset(U+'/T_MG_UI_map_outline')
for f in F:
    a='T_MG_UI_'+f.replace('_4096','').replace('_8192','')
    if eal.does_asset_exist(f'{U}/{a}') and 'pictures' not in ARGS: continue
    big=f.startswith(('map_city','map_outline','map_field','back_')); t=unreal.AssetImportTask(); t.filename=SRC+f+'.png'; t.destination_path=U; t.destination_name=a; t.automated=True; t.replace_existing=True; t.save=False; at.import_asset_tasks([t]); x=eal.load_asset(f'{U}/{a}'); n+=1
    for k,v in dict(srgb=not f.startswith('map_field'),compression_settings=tc.TC_BC7 if big else tc.TC_EDITOR_ICON,mip_gen_settings=TM.TMGS_NO_MIPMAPS if f.startswith(('map_field','back_')) else TM.TMGS_SIMPLE_AVERAGE,lod_group=unreal.TextureGroup.TEXTUREGROUP_UI,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP,never_stream=True,virtual_texture_streaming=False,filter=unreal.TextureFilter.TF_TRILINEAR if not f.startswith(('map_field','back_')) else unreal.TextureFilter.TF_BILINEAR).items():
        try: x.set_editor_property(k,v)
        except Exception as e: log.append(f'{a} {k}: {str(e)[:100]}')
    eal.save_loaded_asset(x,False); await asyncio.sleep(0)
done.append(f'{n} pictures of {len(F)}')
# ---- sounds and their groups. Volumes are set while the game runs through the mix SM_MG_Mix
for a,p in(('Tick','Menu_Tick'),('Click','Menu_Click'),('Music','Menu_Music')):
    if eal.does_asset_exist(f'{U}/S_MG_{a}') and 'pictures' not in ARGS: continue
    t=unreal.AssetImportTask(); t.filename=SRC+p+'.wav'; t.destination_path=U; t.destination_name='S_MG_'+a; t.automated=True; t.replace_existing=True; t.save=False; at.import_asset_tasks([t]); await asyncio.sleep(0)
def asset(n,cls,fac): return eal.load_asset(f'{U}/{n}') if eal.does_asset_exist(f'{U}/{n}') else at.create_asset(n,U,cls,fac())
SC_={k:asset('SC_MG_'+k,unreal.SoundClass,unreal.SoundClassFactory) for k in('City','Steps','Menu','Music')}; MX=asset('SM_MG_Mix',unreal.SoundMix,unreal.SoundMixFactory)
for a,k in(('Tick','Menu'),('Click','Menu'),('Music','Music')):
    x=eal.load_asset(f'{U}/S_MG_{a}'); x.set_editor_property('sound_class_object',SC_[k]); a=='Music' and x.set_editor_property('looping',True); eal.save_loaded_asset(x,False)
for x in [*SC_.values(),MX]: eal.save_loaded_asset(x,False)
# ---- surfaces for the screen
class UM:
    def __init__(s,name):
        s.m=eal.load_asset(f'{U}/{name}') if eal.does_asset_exist(f'{U}/{name}') else at.create_asset(name,U,unreal.Material,unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(s.m); s.i=0
        for a,b in dict(material_domain=unreal.MaterialDomain.MD_UI,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT).items(): s.m.set_editor_property(a,b)
    def e(s,c,**k):
        s.i+=1; n=mel.create_material_expression(s.m,getattr(unreal,'MaterialExpression'+c),-1500+(s.i%5)*240,(s.i//5)*200); [n.set_editor_property(a,b) for a,b in k.items()]; return n
    def par(s,n,v): return s.e('ScalarParameter',parameter_name=n,default_value=float(v))
    def vec(s,n,v): return s.e('VectorParameter',parameter_name=n,default_value=unreal.LinearColor(*v))
    def tex(s,n,t,uv,kind):
        q=s.e('TextureSampleParameter2D',parameter_name=n,texture=T(t),sampler_type=getattr(unreal.MaterialSamplerType,'SAMPLERTYPE_'+kind),sampler_source=unreal.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS); s.link(uv,'',q,'UVs'); return q
    def link(s,a,o,b,p):
        if not mel.connect_material_expressions(a,o,b,p): raise RuntimeError(f'cannot connect {a.get_name()}.{o} to {p}')
    def code(s,c,out,**inp):
        n=s.e('Custom',code=c,output_type=getattr(unreal.CustomMaterialOutputType,'CMOT_'+out)); I=[]
        for k in inp: i=unreal.CustomInput(); i.set_editor_property('input_name',k); I.append(i)
        n.set_editor_property('inputs',I)
        for k,v in inp.items(): a,o=v if isinstance(v,tuple) else (v,''); s.link(a,o,n,k)
        return n
    def done(s,x):      # x = colour and strength in one (FLOAT4). Unreal does not fade surfaces on the screen by itself: the colour and strength of the widget come in here
        v=s.e('VertexColor'); x=s.code('return float4(X.rgb*VC,X.a*VA);','FLOAT4',X=x,VC=(v,''),VA=(v,'A')); c=s.e('ComponentMask',r=True,g=True,b=True,a=False); a=s.e('ComponentMask',r=False,g=False,b=False,a=True); s.link(x,'',c,''); s.link(x,'',a,''); M=unreal.MaterialProperty
        if not mel.connect_material_property(c,'',M.MP_EMISSIVE_COLOR) or not mel.connect_material_property(a,'',M.MP_OPACITY): raise RuntimeError('no output')
        mel.recompile_material(s.m); eal.save_loaded_asset(s.m,False); done.append(s.m.get_name())
def want(n): return 'surfaces' in ARGS or not eal.does_asset_exist(f'{U}/{n}')
LINES='float3 d=(F-.5)*8.; float k=1./max(length(ddy(UV))*VW,1e-4); float a=saturate(.5+d.r*k); a=max(a,saturate(.5+(.5-abs(d.g-.2))*k)*.40); a=max(a,saturate(.5+(.7-abs(d.b))*k)*.55); '
if want('M_MG_SmallMap'):      # round small map: only white outlines on a soft see-through dark disc. View = metres across, Turn = radians, Disc and Line = strength
    m=UM('M_MG_SmallMap'); uv=m.e('TextureCoordinate'); V,TU,D,L,C=m.par('View',300.),m.par('Turn',0.),m.par('Disc',.54),m.par('Line',.95),m.vec('Centre',(.5,.5,0.,0.))
    p=m.code('float2 p=UV-.5; float c=cos(TT),s=sin(TT); return CC.xy+float2(p.x*c-p.y*s,p.x*s+p.y*c)*VW/10160.;','FLOAT2',UV=uv,CC=C,VW=V,TT=TU); f=m.tex('Field','map_field',p,'LINEAR_COLOR')
    m.done(m.code(LINES+'float r=length(UV-.5); a*=(1.-smoothstep(.41,.5,r))*LI; float g=DI*(1.-smoothstep(.40,.5,r)); float o=a+(1.-a)*g; return float4((a+(1.-a)*g*float3(.006,.0078,.0115))/max(o,1e-4),o);','FLOAT4',F=(f,'RGB'),UV=uv,VW=V,DI=D,LI=L))
if want('M_MG_BigMap'):        # big map: the picture of the whole city from far, needle-sharp lines from the distance picture nearer, houses from close (map_outline is not needed: 85 MB less graphics memory). View = metres from top to bottom, Aspect = width / height, Round = 1 cuts a circle
    m=UM('M_MG_BigMap'); uv=m.e('TextureCoordinate'); V,A,R,C=m.par('View',3000.),m.par('Aspect',1.6),m.par('Round',0.),m.vec('Centre',(.5,.5,0.,0.))
    p=m.code('return (UV-.5)*float2(AS,1.)*VW/10160.+CC.xy;','FLOAT2',UV=uv,CC=C,VW=V,AS=A); f=m.tex('Field','map_field',p,'LINEAR_COLOR'); c=m.tex('City','map_city',p,'COLOR')
    m.done(m.code('float3 d=(F-.5)*8.; float k=1./max(length(ddy(UV))*VW,1e-4); float a=saturate(.5+d.r*k); a=max(a,saturate(.5+(.5-abs(d.g-.2))*k)*.40*(1.-smoothstep(1500.,3000.,VW))); a=max(a,saturate(.5+(.7-abs(d.b))*k)*.55); a=lerp(a,CI,smoothstep(4300.,6200.,VW)); float2 q=min(P,1.-P)*10160./60.; a*=saturate(min(q.x,q.y)); float l=length((UV-.5)*float2(AS,1.)); float e=1.; if(RO>.5){ e=1.-smoothstep(.492,.5,l); float ring=1.-saturate(abs(l-.495)/max(length(ddy(UV))*1.3,1e-5)); a=max(a*(1.-smoothstep(.44,.495,l)),ring*.35);} return float4(lerp(float3(.0060,.0078,.0115),float3(1.,1.,1.),a*.92),e*lerp(.955,1.,a));','FLOAT4',F=(f,'RGB'),UV=uv,VW=V,AS=A,RO=R,P=p,CI=(c,'A')))
if want('M_MG_Line'):          # thin loading line: an orange piece that wanders over a faint white one
    m=UM('M_MG_Line'); uv=m.e('TextureCoordinate'); t=m.e('Time'); m.done(m.code('float x=frac(TI*.30)*1.5-.25; float s=smoothstep(.20,0.,abs(UV.x-x)); return float4(lerp(float3(1.,1.,1.),float3(.863,.347,.020),saturate(s*1.6)),max(.20,s));','FLOAT4',UV=uv,TI=t))
if want('M_MG_Soft'):          # very soft round spot, lies behind words on bright streets; colour and strength come from the picture widget
    m=UM('M_MG_Soft'); uv=m.e('TextureCoordinate'); m.done(m.code('float a=saturate(1.-length(UV-.5)*2.); return float4(1.,1.,1.,a*a*(3.-2.*a));','FLOAT4',UV=uv))
if want('M_MG_Plate'):         # soft plate without an edge in the colour of the map ground, lies behind names and lines of words on the map: only the white streets disappear there
    m=UM('M_MG_Plate'); uv=m.e('TextureCoordinate'); m.done(m.code('float2 d=min(UV,1.-UV); return float4(.0060,.0078,.0115,smoothstep(0.,.24,d.x)*smoothstep(0.,.46,d.y));','FLOAT4',UV=uv))
if want('M_MG_Shade'):         # dark from the left, softly to nothing. Dark = strength, From and To = where it fades (0..1)
    m=UM('M_MG_Shade'); uv=m.e('TextureCoordinate'); d,a,b=m.par('Dark',.84),m.par('From',.60),m.par('To',1.); m.done(m.code('float x=saturate((UV.x-FR)/max(TT-FR,1e-3)); x=x*x*(3.-2.*x); return float4(.0060,.0078,.0115,DA*(1.-x));','FLOAT4',UV=uv,DA=d,FR=a,TT=b))
if eal.does_asset_exist(U+'/M_MG_Glow'): eal.delete_asset(U+'/M_MG_Glow')      # first try, not used any more
# ---- the settings that are kept (slot "mangalore")
I_,F_,B_,V_='Integer','Float','Boolean','Vector Structure'; S=new_bp('SG_Mangalore',unreal.SaveGame)
SETS=dict(ViewMode=(I_,0),CamDist=(F_,310.),ViewWidth=(F_,85.),HeadMove=(F_,.5),ShowBody=(B_,True),WalkFast=(B_,False),RunToggle=(B_,False),Hints=(B_,True),Kannada=(B_,False),TimeOfDay=(I_,1),TimeFlow=(I_,0),Weather=(I_,0),Wind=(F_,.5),WetMode=(I_,0),LampMode=(I_,0),People=(I_,1),Cars=(I_,1),Gfx=(I_,2),Fps=(I_,60),VSync=(B_,False),FullScreen=(B_,True),Sharp=(F_,.5),Bright=(F_,.5),PicStyle=(I_,0),Grain=(B_,True),Glow=(B_,True),LensBlur=(B_,False),QShadow=(I_,2),QLight=(I_,2),QReflect=(I_,2),QTexture=(I_,2),QTrees=(I_,2),QView=(I_,2),MotionBlur=(F_,.3),VolAll=(F_,1.),VolCity=(F_,.8),VolSteps=(F_,.8),VolMenu=(F_,.7),VolMusic=(F_,.4),MouseSpeed=(F_,.5),InvertY=(B_,False),MapOn=(B_,True),MapSize=(F_,.5),MapSee=(F_,.6),MapTurn=(B_,True),TextSize=(F_,.5),ShowFps=(B_,False),HasPlace=(B_,False),LastPlace=(V_,None),LastYaw=(F_,0.),GoTo=(I_,-1))
await variables(S,tuple(SETS),**{k:v[0] for k,v in SETS.items()}); await comp(S,False); d=cdo(S); bad=[]
for k,(t,v) in SETS.items():
    if v is not None: d.set_editor_property(k,v)
await comp(S); d=cdo(S)
for k,(t,v) in SETS.items():
    if v is not None and (abs(d.get_editor_property(k)-v)>1e-6 if isinstance(v,float) else d.get_editor_property(k)!=v): bad.append(k)
if bad: log.append('defaults not kept: '+' '.join(bad))
report(settings=len(SETS))
