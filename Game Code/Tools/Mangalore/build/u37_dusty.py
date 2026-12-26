# Unreal: vehicles get dust and mud, old plants calmer greens, only in the Mangalore level (copies in Materials/Dusty, put on the parts of the level). Run again after u10_instances.py.
import unreal,json,sys,importlib,asyncio
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import mel,eal,at,tex,NOISE,MT
D=MT+'/Dusty'; NS='/Game/NorthernSky/Materials/Main/'; MP=unreal.MaterialProperty; CO=unreal.CustomMaterialOutputType; log=[]; base={}
def node(m,code,out,**inp):
    n=mel.create_material_expression(m,unreal.MaterialExpressionCustom,1200,0); n.set_editor_property('code',code); n.set_editor_property('output_type',getattr(CO,'CMOT_'+out)); I=[]
    for k in inp: i=unreal.CustomInput(); i.set_editor_property('input_name',k); I.append(i)
    n.set_editor_property('inputs',I)
    for k,(a,o) in inp.items():
        if not mel.connect_material_expressions(a,o,n,k): raise RuntimeError('cannot connect '+k)
    return n
def make(b,kind):
    p=D+'/M_MG_'+b[6:]
    if eal.does_asset_exist(p) and 'fresh' not in ARGS: return eal.load_asset(p)
    if eal.does_asset_exist(p): m=eal.load_asset(p); mel.delete_all_material_expressions(m); eal.delete_asset(p)
    m=eal.duplicate_asset(NS+b,p); G=lambda q:(mel.get_material_property_input_node(m,q),mel.get_material_property_input_node_output_name(m,q)); E=lambda c:mel.create_material_expression(m,getattr(unreal,'MaterialExpression'+c),900,300); c=G(MP.MP_BASE_COLOR)
    if kind=='leaf':
        r=E('PerInstanceRandom'); code='float g=dot(C,float3(.3,.55,.15)); return lerp(C,g*float3(1.08,1.02,.58),.38)*lerp(.55,.86,R);'; mel.connect_material_property(node(m,code,'FLOAT3',C=c,R=(r,'')),'',MP.MP_BASE_COLOR); s=G(MP.MP_SUBSURFACE_COLOR)
        if s[0]: mel.connect_material_property(node(m,code.replace('.86','.95'),'FLOAT3',C=s,R=(r,'')),'',MP.MP_SUBSURFACE_COLOR)
    else:
        w,o,v=E('WorldPosition'),E('ObjectPositionWS'),E('VertexNormalWS'); t=E('TextureSample'); t.set_editor_property('texture',tex(NOISE)); t.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_MASKS); mel.connect_material_expressions(node(m,'return float2(W.x+W.z*.7,W.y+W.z*.7)*.0071;','FLOAT2',W=(w,'')),'',t,'UVs')
        k='float h=(W.z-O.z)/100.; float n=N.r*.6+N.g*.4; float k=saturate(.16+.95*(n-.42)+.22*saturate(V.z)+smoothstep(.95,.12,h)*(.30+.7*N.b)); float gl=step(1.25*C.r,C.b)*step(C.b,.024)*step(.0035,C.b); k*=1.-gl; '; I=dict(W=(w,''),O=(o,''),V=(v,''),N=(t,'RGB')); mel.connect_material_property(node(m,k+'float g=dot(C,float3(.3,.55,.15)); float3 c=lerp(C,g.xxx,.20); return lerp(c,float3(.185,.112,.062)*(.7+.6*N.b),k*.66);','FLOAT3',C=c,**I),'',MP.MP_BASE_COLOR); q=G(MP.MP_ROUGHNESS)
        if q[0]: mel.connect_material_property(node(m,k+'return lerp(lerp(R,.88,k*.85),.05,gl);','FLOAT1',R=q,C=c,**I),'',MP.MP_ROUGHNESS)
    mel.recompile_material(m); eal.save_loaded_asset(m,False); return m
# glass, lamps and chrome of the vehicles stay clean and shiny (only a little dust at the lower edge)
GLASS=dict(CarGlass=('audi_glassdark001','bus_glass','duster_glass','landcruiser_Car_windshield_glass003','landcruiser_Glass_dark','nano_Architectural_Glass','nano_Transparent_Glass'),CarLens=('audi_headlights','audi_glass_headlights','bus_light','duster_front_lamps','duster_rearlights_white','vespa_headlight_in'),CarRed=('audi_plasticbacklights','duster_brakelights_red','nano_red_glass','nano_chrome_red','vespa_rear_light'),CarOrange=('duster_blinker_lamps','nano_chrome_orage'),CarChrome=('alto_Cromium001','bus_chrome','duster_chrome','landcruiser_Chrome')); CG={}
for n,(c,ro,me) in dict(CarGlass=('float3(.010,.012,.012)',.045,0.),CarLens=('float3(.62,.63,.62)',.10,.55),CarRed=('float3(.36,.010,.008)',.12,0.),CarOrange=('float3(.52,.13,.010)',.12,0.),CarChrome=('float3(.52,.52,.53)',.20,1.)).items():
    p_=D+'/M_MG_'+n
    if eal.does_asset_exist(p_) and 'fresh' not in ARGS: x=eal.load_asset(p_)
    else:
        m=mglib.Mat('M_MG_'+n,'Dusty'); q=m.hl(f'float d=smoothstep(.52,.80,N.r*.6+N.g*.4)*.35; RO={ro}+d*.5; return lerp({c},float3(.17,.115,.07),d*.5);','FLOAT3',dict(RO='FLOAT1'),N=m.tx(NOISE,m.hl('return float2(W.x+W.y,W.z)*.9;','FLOAT2',W=m.world3()))); m.out(BASE_COLOR=q,ROUGHNESS=(q,'RO'),SPECULAR=m.num(.6),METALLIC=m.num(me)); x=m.done(); await asyncio.sleep(0)
    for k in GLASS[n]: CG['MA_'+k]=x
K={'M_NSC_Asset':'dust','M_NSC_CarPaint':'dust','M_NSC_Leaf':'leaf','M_NSC_LeafPicture':'leaf'}; done={}; n=0
for b,k in K.items(): base[b]=make(b,k); await asyncio.sleep(0)
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    l=a.get_actor_label()
    if not l.startswith(('MG_I_Green','MG_I_Vehicles','MG_I_Median','NSC_Plants','MG_I_Life')): continue
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        for i,m in enumerate(c.get_materials()):
            if not m or m.get_path_name().startswith(D): continue
            if l.startswith('MG_I_Vehicles') and m.get_name() in CG: c.set_material(i,CG[m.get_name()]); n+=1; continue
            b=m.get_base_material().get_name()
            if b not in K or (K[b]=='dust' and not l.startswith('MG_I_Vehicles')): continue
            q=m.get_name()
            if q not in done:
                p=D+'/'+q
                if m.get_name()==b: done[q]=base[b]
                else:
                    new=not eal.does_asset_exist(p) or 'fresh' in ARGS; x=eal.duplicate_asset(m.get_path_name().split('.')[0],p) if not eal.does_asset_exist(p) else eal.load_asset(p)
                    if new: mel.set_material_instance_parent(x,base[b]); mel.update_material_instance(x); eal.save_loaded_asset(x,False)
                    done[q]=x
                if len(done)%20==0: await asyncio.sleep(0)
            c.set_material(i,done[q]); n+=1
for q,t in(('MA_auto_Autorickshaw','AutoA_D'),('MA_auto_black_and_yellow','AutoB_D')):          # the windscreen is dark glass
    x=eal.load_asset(D+'/'+q) if eal.does_asset_exist(D+'/'+q) else None; tn=[str(k) for k in mel.get_texture_parameter_names(x)] if x else []; k=next((k for k in tn if mel.get_material_instance_texture_parameter_value(x,k) and 'uto' in mel.get_material_instance_texture_parameter_value(x,k).get_name() and not mel.get_material_instance_texture_parameter_value(x,k).get_name().endswith('_N')),None)
    if k: mel.set_material_instance_texture_parameter_value(x,k,tex(t)); mel.update_material_instance(x); eal.save_loaded_asset(x,False); log.append(q+' '+k)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(log=log,surfaces=len(done),put=n))
