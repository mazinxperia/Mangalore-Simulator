# helpers for the Mangalore materials inside Unreal
import unreal,json,os
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); B='/Game/Mangalore'; MT=B+'/Materials'; TX=B+'/Textures/T_MG_'; NOISE='/Game/NorthernSky/Textures/Surfaces/T_NSC_Noise'; mel=unreal.MaterialEditingLibrary; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); SM=unreal.MaterialShadingModel; BL=unreal.BlendMode
def tex(n):
    t=eal.load_asset(n if n.startswith('/') else TX+n)
    if not t: raise RuntimeError('no texture '+n)
    return t
def mpc():      # numbers all surfaces share. New names are only added at the end, so the old ones keep their places in all surfaces
    p=MT+'/MPC_MG'; m=eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset('MPC_MG',MT,unreal.MaterialParameterCollection,unreal.MaterialParameterCollectionFactoryNew()); P=list(m.get_editor_property('scalar_parameters')); have=[str(q.get_editor_property('parameter_name')) for q in P]; add=[(n,v) for n,v in(('Wet',0.),('Lamps',1.),('Wind',1.),('Night',0.),('Noon',0.),('Dust',0.),('Flick',1.),('Cloud',0.),('Rain',0.),('Pool',0.),('Storm',0.)) if n not in have]
    if add:
        for n,v in add: q=unreal.CollectionScalarParameter(); q.set_editor_property('parameter_name',n); q.set_editor_property('default_value',v); P.append(q)
        m.set_editor_property('scalar_parameters',P); eal.save_loaded_asset(m,False)
    V=list(m.get_editor_property('vector_parameters'))
    if 'CoverAt' not in [str(q.get_editor_property('parameter_name')) for q in V]: q=unreal.CollectionVectorParameter(); q.set_editor_property('parameter_name','CoverAt'); q.set_editor_property('default_value',unreal.LinearColor(0,0,-1e6,1)); V.append(q); m.set_editor_property('vector_parameters',V); eal.save_loaded_asset(m,False)
    return m
def cover_picture():      # heights seen from above, 64 m round the player (BP_DayTime takes it when it rains): what lies lower than this stays dry
    p=B+'/Textures/RT_MG_Cover'
    if eal.does_asset_exist(p): return eal.load_asset(p)
    t=at.create_asset('RT_MG_Cover',B+'/Textures',unreal.TextureRenderTarget2D,unreal.TextureRenderTargetFactoryNew())
    for k,v in dict(size_x=1024,size_y=1024,render_target_format=unreal.TextureRenderTargetFormat.RTF_R32F,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP,auto_generate_mips=False,clear_color=unreal.LinearColor(1e7,1e7,1e7,1)).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t,False); return t
MPC=mpc(); RTC=cover_picture()
# rings of rain drops on water: put RIPPLE into a Custom node (struct trick), then rr_.f(metres,time) gives the tilt
RIPPLE='''struct RR{ float2 one(float2 p,float t){ float2 c=floor(p),f=frac(p)-.5; float h=frac(sin(dot(c,float2(127.1,311.7)))*43758.5453); float a=frac(t*(.85+.5*h)+h*7.31); float2 q=f-(float2(frac(h*17.3),frac(h*91.7))-.5)*.55; float r=length(q); float e=r-a*.42; return q/max(r,1e-3)*sin(e*62.)*exp(-abs(e)*26.)*(1.-a)*step(r,.5); } float2 f(float2 w,float t){ return one(w*4.1,t)+one(w*6.7+3.7,t*1.13)+one(w*2.7+9.1,t*.87); } }; RR rr_; '''
class Mat:
    def __init__(s,name,folder='',**k):
        d=MT+('/'+folder if folder else ''); p=f'{d}/{name}'; s.m=eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(name,d,unreal.Material,unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(s.m); s.i=0; s.cache={}
        for a,b in {**dict(used_with_nanite=True,used_with_instanced_static_meshes=True),**k}.items(): s.m.set_editor_property(a,b)
    def e(s,cls,**k):
        s.i+=1; n=mel.create_material_expression(s.m,getattr(unreal,'MaterialExpression'+cls),-2400+(s.i%9)*230,(s.i//9)*190)
        for a,b in k.items(): n.set_editor_property(a,b)
        return n
    def c(s,a,b,pin=''):
        o=''
        if isinstance(a,tuple): a,o=a
        if not mel.connect_material_expressions(a,o,b,pin): raise RuntimeError(f'cannot connect {a.get_name()}.{o} -> {b.get_name()}.{pin}')
        return b
    def num(s,v): return s.e('Constant',r=float(v)) if isinstance(v,(int,float)) else s.e('Constant3Vector',constant=unreal.LinearColor(*v)) if isinstance(v,list) else v
    def one(s,cls,**k):
        q=cls+str(k)
        if q not in s.cache: s.cache[q]=s.e(cls,**k)
        return s.cache[q]
    def par(s,n,v): return s.e('ScalarParameter',parameter_name=n,default_value=float(v))
    def vec(s,n,v): return (s.e('VectorParameter',parameter_name=n,default_value=unreal.LinearColor(*v,*([1.] if len(v)==3 else []))),'')
    def tx(s,t,uv,kind=None,par=None,clamp=False):
        T=tex(t); kind=kind or ('NORMAL' if t.endswith('_N') else 'MASKS' if t.endswith('_M') or t==NOISE else 'COLOR'); k=dict(texture=T,sampler_type=getattr(unreal.MaterialSamplerType,'SAMPLERTYPE_'+kind),sampler_source=unreal.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS if clamp else unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS); q=s.e('TextureSampleParameter2D',parameter_name=par,**k) if par else s.e('TextureSample',**k); s.c(uv,q,'UVs'); return (q,'RGB')
    def hl(s,code,out='FLOAT3',more=None,**inp):
        n=s.e('Custom',code=code,output_type=getattr(unreal.CustomMaterialOutputType,'CMOT_'+out)); I=[]
        for k in inp: i=unreal.CustomInput(); i.set_editor_property('input_name',k); I.append(i)
        n.set_editor_property('inputs',I)
        if more:
            O=[]
            for k,t in more.items(): o=unreal.CustomOutput(); o.set_editor_property('output_name',k); o.set_editor_property('output_type',getattr(unreal.CustomMaterialOutputType,'CMOT_'+t)); O.append(o)
            n.set_editor_property('additional_outputs',O)
        for k,v in inp.items(): s.c(s.num(v),n,k)
        return n
    def world(s):
        if 'W' not in s.cache: s.cache['W']=s.hl('return P.xy/100.;','FLOAT2',P=s.one('WorldPosition'))
        return s.cache['W']
    def world3(s):
        if 'W3' not in s.cache: s.cache['W3']=s.hl('return P/100.;','FLOAT3',P=s.one('WorldPosition'))
        return s.cache['W3']
    def uv(s,i=0): return s.one('TextureCoordinate',coordinate_index=i)
    def mulc(s,a,k): return s.hl(f'return A*{k};','FLOAT2',A=a)
    def vc(s): return s.one('VertexColor')
    def vcol(s): return s.hl('return float4(C,A);','FLOAT4',C=(s.vc(),''),A=(s.vc(),'A')) if 'vcol' not in s.cache else s.cache['vcol']
    def dry(s):      # 1 = no rain falls here (roof, awning, bridge above); walls look 35 cm in front of themselves
        if 'DRY' not in s.cache:
            c=s.one('CollectionParameter',collection=MPC,parameter_name='CoverAt'); p=s.one('WorldPosition'); u=s.hl('float2 q=P.xy+N.xy*35.*step(abs(N.z),.6); float k=1./max((C.z-P.z)*C.w,1.); return float2((q.y-C.y)*k+.5,.5-(q.x-C.x)*k);','FLOAT2',P=p,C=c,N=s.one('VertexNormalWS')); t=s.e('TextureSample',texture=RTC,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR,sampler_source=unreal.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS,mip_value_mode=unreal.TextureMipValueMode.TMVM_MIP_LEVEL,const_mip_value=0); s.c(u,t,'UVs')
            s.cache['DRY']=s.hl('float2 q=abs(U-.5); float a=smoothstep(.495,.47,max(q.x,q.y)); return a*step(-9e5,C.z)*smoothstep(22.,45.,C.z-H.r-P.z);','FLOAT1',U=u,H=(t,'RGB'),C=c,P=p)
        return s.cache['DRY']
    def wet(s):
        if 'WETK' not in s.cache: s.cache['WETK']=s.hl('return W*(1.-.93*D);','FLOAT1',W=s.one('CollectionParameter',collection=MPC,parameter_name='Wet'),D=s.dry())
        return s.cache['WETK']
    def raining(s):
        if 'RAINK' not in s.cache: s.cache['RAINK']=s.hl('return R*(1.-D);','FLOAT1',R=s.cp('Rain'),D=s.dry())
        return s.cache['RAINK']
    def lamps(s): return s.one('CollectionParameter',collection=MPC,parameter_name='Lamps')
    def cp(s,n): return s.one('CollectionParameter',collection=MPC,parameter_name=n)
    def pid(s,i,d=0.): return s.e('PerInstanceCustomData',data_index=i,const_default_value=float(d))
    def out(s,**k):
        for p,v in k.items():
            v,o=(v if isinstance(v,tuple) else (v,''))
            if not mel.connect_material_property(v,o,getattr(unreal.MaterialProperty,'MP_'+p.upper())): raise RuntimeError('cannot connect output '+p+' '+o)
    def addnight(s,tall=True):
        """at night far streets are lit by a map of all lamps (a48_night_lights.py); near the player real lamps take over (u45_night_lamps.py)"""
        MP=unreal.MaterialProperty; g=lambda q:(mel.get_material_property_input_node(s.m,q),mel.get_material_property_input_node_output_name(s.m,q)); b=g(MP.MP_BASE_COLOR); e=g(MP.MP_EMISSIVE_COLOR)
        if not b[0] or s.m.get_editor_property('shading_model')==SM.MSM_UNLIT: return
        w=s.one('WorldPosition'); u=s.hl('return P.xy/1016000.+.5;','FLOAT2',P=w); n=s.tx('Night_M',u,'MASKS',clamp=True); z=s.tx('GroundZ_M',u,'LINEAR_GRAYSCALE',clamp=True) if tall else None
        k='float3 l=(N.r*N.r*float3(1.,.60,.26)+N.g*N.g*float3(.84,.93,1.))*12.; l*=smoothstep(45.,80.,length(P-C)/100.);'+('float hg=P.z/100.-(Z.r*140.-25.); l*=smoothstep(9.5,2.5,hg)*lerp(.26,1.,saturate(VN.z));' if tall else '')+' return E+B*l*NI*.3183;'
        s.out(EMISSIVE_COLOR=s.hl(k,'FLOAT3',P=w,C=s.one('CameraPositionWS'),N=n,NI=s.cp('Pool'),B=b,E=e if e[0] else s.num([0.,0.,0.]),**({'Z':z,'VN':s.one('VertexNormalWS')} if tall else {})))
    def addwet(s,porous=.62,smooth=.26):
        MP=unreal.MaterialProperty; g=lambda q:(mel.get_material_property_input_node(s.m,q),mel.get_material_property_input_node_output_name(s.m,q)); b=g(MP.MP_BASE_COLOR); r=g(MP.MP_ROUGHNESS); me=g(MP.MP_METALLIC)
        if 'WETK' in s.cache or not b[0] or s.m.get_editor_property('shading_model') in(SM.MSM_UNLIT,SM.MSM_SINGLE_LAYER_WATER): return
        if s.m.get_editor_property('shading_model')==SM.MSM_TWO_SIDED_FOLIAGE: porous,smooth=.84,.50      # wet leaves get a little darker and only half shiny, else the grey sky makes them white
        w=s.one('WorldPosition'); t=s.tx(NOISE,s.hl('return float2((P.x+P.y)*.0031+P.z*.0004,P.z*.00055+T*.045);','FLOAT2',P=w,T=s.one('Time')),'MASKS')
        n=s.hl('float up=saturate(N.z*1.6-.1); float run=smoothstep(.50,.66,Q.r*.6+Q.g*.4); float k=W*lerp(.42+.38*run,1.,up); RO=lerp(R,min(R,%.2f+.10*(1.-up)),k*.9); RO=lerp(RO,.09,saturate(RA*run*(1.-up)*.75)); return B*lerp(1.,lerp(%.2f,.94,M),k);'%(smooth,porous),'FLOAT3',dict(RO='FLOAT1'),B=b,R=r if r[0] else s.num(.5),M=me if me[0] else s.num(0.),N=s.one('VertexNormalWS'),Q=t,W=s.wet(),RA=s.raining()); s.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'))
    def done(s,night=True,tall=True,rain=True):
        if rain: s.addwet()
        if night: s.addnight(tall)
        r=mel.recompile_material(s.m); eal.save_loaded_asset(s.m,False); return s.m
