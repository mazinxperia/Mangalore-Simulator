# Unreal: main materials (few) + one light instance per surface, from SourceFiles/Layout/materials.json. Safe to run again.
import unreal,json,re,asyncio
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); J=json.load(open(R+'SourceFiles/Layout/materials.json')); B='/Game/NorthernSky'; TX=B+'/Textures/Surfaces/'; MM=B+'/Materials/Main'; mel=unreal.MaterialEditingLibrary; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); tex=lambda n:eal.load_asset(TX+n)
MPC=eal.load_asset(MM+'/MPC_NSC')
if not MPC:
    MPC=at.create_asset('MPC_NSC',MM,unreal.MaterialParameterCollection,unreal.MaterialParameterCollectionFactoryNew()); P=[]
    for n,v in(('LampScale',1.),('Wind',1.)): p=unreal.CollectionScalarParameter(); p.set_editor_property('parameter_name',n); p.set_editor_property('default_value',v); P.append(p)
    MPC.set_editor_property('scalar_parameters',P); eal.save_loaded_asset(MPC,False)
class Mat:
    def __init__(s,name,**k):
        p=f'{MM}/{name}'; s.m=eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(name,MM,unreal.Material,unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(s.m); s.x=-200
        for a,b in dict(used_with_nanite=True,used_with_instanced_static_meshes=True,**k).items(): s.m.set_editor_property(a,b)
    def e(s,cls,**k):
        s.x-=20; n=mel.create_material_expression(s.m,getattr(unreal,'MaterialExpression'+cls),-1800+(-s.x*7)%1600,(-s.x*3)%1200)
        for a,b in k.items(): n.set_editor_property(a,b)
        return n
    def c(s,a,b,pin='',out=''):
        if isinstance(a,tuple): a,out=a
        mel.connect_material_expressions(a,out,b,pin); return b
    def num(s,v): return s.e('Constant',r=float(v)) if isinstance(v,(int,float)) else s.e('Constant3Vector',constant=unreal.LinearColor(*v)) if isinstance(v,(list,)) else v
    def op(s,cls,a,b): n=s.e(cls); s.c(s.num(a),n,'A'); s.c(s.num(b),n,'B'); return n
    def mul(s,a,b): return s.op('Multiply',a,b)
    def add(s,a,b): return s.op('Add',a,b)
    def lerp(s,a,b,t): n=s.e('LinearInterpolate'); s.c(s.num(a),n,'A'); s.c(s.num(b),n,'B'); s.c(s.num(t),n,'Alpha'); return n
    def par(s,n,v): return s.e('ScalarParameter',parameter_name=n,default_value=float(v))
    def vec(s,n,v): return s.e('VectorParameter',parameter_name=n,default_value=unreal.LinearColor(*v))
    def tx(s,n,t,uv,kind='COLOR'): q=s.e('TextureSampleParameter2D',parameter_name=n,texture=tex(t),sampler_type=getattr(unreal.MaterialSamplerType,'SAMPLERTYPE_'+kind),sampler_source=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS); s.c(uv,q,'UVs'); return q
    def hlsl(s,code,out,**inp):
        n=s.e('Custom',code=code,output_type=getattr(unreal.CustomMaterialOutputType,'CMOT_'+out)); I=[]
        for k in inp: i=unreal.CustomInput(); i.set_editor_property('input_name',k); I.append(i)
        n.set_editor_property('inputs',I)
        for k,v in inp.items(): s.c(s.num(v),n,k)
        return n
    def lamp(s): return s.e('CollectionParameter',collection=MPC,parameter_name='LampScale')
    def out(s,**k):
        for p,v in k.items():
            v,o=(v if isinstance(v,tuple) else (v,'')); mel.connect_material_property(v,o,getattr(unreal.MaterialProperty,'MP_'+p.upper()))
    def done(s): mel.layout_material_expressions(s.m); r=mel.recompile_material(s.m); eal.save_loaded_asset(s.m,False); return s.m
SUB=unreal.MaterialShadingModel; BL=unreal.BlendMode
# ---- 1 every solid surface
m=Mat('M_NSC_Surface'); uv=m.e('TextureCoordinate'); u=m.op('Divide',uv,m.par('Size',2)); D=m.tx('Picture','T_plastered_wall_04_D',u); N=m.tx('PictureNormal','T_plastered_wall_04_N',u,'NORMAL'); Q=m.tx('PictureRough','T_plastered_wall_04_R',u,'ALPHA'); am=m.par('Amount',.6)
det=m.lerp([1,1,1],m.hlsl('float3 r=D*M; float3 w=float3(.3,.55,.15); float l=dot(D,w)/max(dot(1/M,w),.001); return M.x+M.y+M.z<3.01?D:lerp(r,l,.7);','FLOAT3',D=(D,'RGB'),M=(m.vec('MeanInverse',(1,1,1,1)),'')),am); tint=m.vec('Tint',(.8,.8,.8,1)); nz=m.tx('Noise','T_NSC_Noise',m.mul(uv,.085),'MASKS'); sm=m.e('ComponentMask',r=True,g=True); m.c(uv,sm); nz2=m.tx('Noise','T_NSC_Noise',m.hlsl('return float2(U.x*.45,U.y*.032);','FLOAT2',U=uv),'MASKS')
col=m.mul(m.mul((tint,''),det),m.hlsl('return 1+(N-.5)*.34;','FLOAT1',N=(nz,'R')))
jo=m.hlsl('if(J.x<=0) return float2(0,.5); float2 g=U/J; float2 f=frac(g); float2 d=min(f,1-f)*J; float a=max(D*.0000085,.0004); float l=1-smoothstep(W,W+a,min(d.x,d.y)); l*=saturate(1.4-a/max(W*6,.0005)*.12); float2 c=floor(g); return float2(l,frac(sin(dot(c,float2(12.99,78.23)))*43758.5));','FLOAT2',U=uv,J=m.hlsl('return float2(A,B);','FLOAT2',A=m.par('Joint',0),B=m.par('Joint2',0)),W=m.par('JointWidth',0),D=m.e('PixelDepth'))
col=m.hlsl('return C*(1+(T.y-.5)*2*V)*lerp(1,.42,T.x);','FLOAT3',C=col,T=jo,V=m.par('TileVariation',0)); st=m.hlsl('return smoothstep(.56,.84,S)*smoothstep(.35,.7,B)*G;','FLOAT1',S=(nz2,'G'),B=(nz,'B'),G=m.par('Grime',0)); col=m.lerp(col,m.mul(col,[.34,.31,.27]),st)
ro=m.hlsl('return clamp(R+(T-.5)*.35*A+J.x*.25,.03,1);','FLOAT1',R=m.par('Roughness',.7),T=(Q,'A'),A=am,J=jo); nr=m.hlsl('return normalize(float3(N.xy*S,N.z));','FLOAT3',N=(N,'RGB'),S=m.par('NormalStrength',.7)); m.out(BASE_COLOR=col,ROUGHNESS=ro,NORMAL=nr,METALLIC=m.par('Metal',0),SPECULAR=m.par('Shine',.4)); SURF=m.done(); await asyncio.sleep(0)
# ---- 2 glowing things
m=Mat('M_NSC_Lamp',shading_model=SUB.MSM_UNLIT); m.out(EMISSIVE_COLOR=m.mul(m.mul((m.vec('Glow',(1,.8,.6,1)),''),m.par('Strength',5)),m.lamp())); LAMP=m.done()
# ---- 3 glass and nets
m=Mat('M_NSC_Glass',blend_mode=BL.BLEND_TRANSLUCENT,two_sided=True,translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE); fr=m.e('Fresnel',exponent=4.,base_reflect_fraction=.04); op=m.par('Opacity',.3); m.out(BASE_COLOR=(m.vec('Tint',(.6,.7,.68,1)),''),ROUGHNESS=m.par('Roughness',.05),SPECULAR=m.par('Shine',.9),OPACITY=m.lerp(op,m.par('EdgeOpacity',.92),fr)); GLASS=m.done()
m=Mat('M_NSC_Net',blend_mode=BL.BLEND_TRANSLUCENT,two_sided=True,translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL); m.out(BASE_COLOR=(m.vec('Tint',(.1,.3,.7,1)),''),ROUGHNESS=m.par('Roughness',.9),SPECULAR=m.num(0.),OPACITY=m.hlsl('return min(O*.55/max(abs(dot(N,V)),.05),.8);','FLOAT1',O=m.par('Opacity',.3),N=m.e('PixelNormalWS'),V=m.e('CameraVectorWS'))); NET=m.done(); await asyncio.sleep(0)
# ---- 4 cloth: every copy picks its own colour
m=Mat('M_NSC_Cloth',two_sided=True,shading_model=SUB.MSM_TWO_SIDED_FOLIAGE); r=m.e('PerInstanceRandom'); q=m.tx('Colours','T_Curtains',m.hlsl('return float2(R,.5);','FLOAT2',R=r)); c=m.mul((q,'RGB'),(m.vec('Tint',(.8,.8,.8,1)),'')); m.out(BASE_COLOR=c,ROUGHNESS=m.num(.92),SPECULAR=m.num(.2),SUBSURFACE_COLOR=m.mul(c,.45)); CLOTH=m.done()
# ---- 5 leaves with wind
m=Mat('M_NSC_Leaf',two_sided=True,shading_model=SUB.MSM_TWO_SIDED_FOLIAGE); r=m.e('PerInstanceRandom'); wp=m.e('WorldPosition'); t=m.vec('Tint',(.12,.2,.05,1)); c=m.hlsl('float h=frac(sin(dot(floor(P/9),float3(12.9,78.2,37.7)))*43758.5); return C*(.72+.5*frac(R*7.31))*(.8+.4*h);','FLOAT3',C=(t,''),R=r,P=wp); wind=m.hlsl('float a=T*1.3+dot(P.xy,float2(.004,.0031))+R*6.28; float g=.6+.4*sin(T*.37+P.x*.0007); return float3(sin(a)+.4*sin(a*2.7),cos(a*.83)+.4*sin(a*2.1),.25*sin(a*1.7))*W*S*g;','FLOAT3',T=m.e('Time'),P=wp,R=r,W=m.par('WindAmount',1.5),S=m.e('CollectionParameter',collection=MPC,parameter_name='Wind')); m.out(BASE_COLOR=c,ROUGHNESS=m.num(.55),SPECULAR=m.num(.3),SUBSURFACE_COLOR=m.mul(c,[1.25,1.15,.5]),WORLD_POSITION_OFFSET=wind); LEAF=m.done(); await asyncio.sleep(0)
# ---- 6 pool water, 7 rubber waves, 8 shop goods
m=Mat('M_NSC_Water',shading_model=SUB.MSM_SINGLE_LAYER_WATER); uv=m.e('TextureCoordinate'); tm=m.e('Time'); n1=m.tx('Ripples','T_NSC_Noise',m.hlsl('return U*.42+float2(T*.021,T*.013);','FLOAT2',U=uv,T=tm),'MASKS'); n2=m.tx('Ripples','T_NSC_Noise',m.hlsl('return U*.91-float2(T*.017,-T*.026);','FLOAT2',U=uv,T=tm),'MASKS'); m.out(BASE_COLOR=m.num([.0,.006,.01]),ROUGHNESS=m.num(.05),SPECULAR=m.num(.255),OPACITY=m.num(.04),NORMAL=m.hlsl('float2 d=(A.xy+B.yz-1)*S; return normalize(float3(d,1));','FLOAT3',A=(n1,'RGB'),B=(n2,'RGB'),S=m.par('Waves',.16)))
w=m.e('SingleLayerWaterMaterialOutput'); m.c(m.vec('Scatter',(.0004,.0011,.0014,1)),w,'ScatteringCoefficients'); m.c(m.vec('Absorb',(.0042,.0011,.0005,1)),w,'AbsorptionCoefficients'); m.c(m.num(.1),w,'PhaseG'); WATER=m.done()
m=Mat('M_NSC_RubberWaves'); uv=m.e('TextureCoordinate'); G=m.tx('Picture','T_asphalt_04_N',m.mul(uv,.8),'NORMAL'); c=m.hlsl('float a=-.698132; float2 w=float2(U.x*cos(a)-U.y*sin(a),U.x*sin(a)+U.y*cos(a)); float b=1.01229; float2 r=float2(w.x*cos(b)-w.y*sin(b),w.x*sin(b)+w.y*cos(b)); float k=frac((r.x+sin(r.y*.62)*1.5)/15); float3 g=float3(.055,.069,.065); return k<.24?g:k<.54?float3(.552,.098,.080):k<.68?float3(.216,.030,.030):k<.82?float3(.037,.270,.392):k<.92?float3(.025,.048,.156):g;','FLOAT3',U=uv); m.out(BASE_COLOR=c,ROUGHNESS=m.num(.85),NORMAL=(G,'RGB')); WAVES=m.done()
m=Mat('M_NSC_Goods'); q=m.tx('Colours','T_ShopGoods',m.e('TextureCoordinate')); m.out(BASE_COLOR=(q,'RGB'),ROUGHNESS=m.num(.4)); GOODS=m.done(); await asyncio.sleep(0)
# ---- instances
clean=lambda s:re.sub(r'_+','_',re.sub(r'[^A-Za-z0-9]+','_',s)).strip('_'); PAR=dict(surface=(SURF,'Surfaces'),lamp=(LAMP,'Lamps'),glass=(GLASS,'Glass'),cloth=(CLOTH,'Surfaces'),leaf=(LEAF,'Plants'),water=(WATER,'Glass'),waves=(WAVES,'Surfaces'),goods=(GOODS,'Surfaces')); LC=lambda v:unreal.LinearColor(v[0],v[1],v[2],1); n=0
S_=mel.set_material_instance_scalar_parameter_value; V_=mel.set_material_instance_vector_parameter_value; T_=mel.set_material_instance_texture_parameter_value
for e in J['materials']:
    par,d=PAR[e['type']]; par=NET if e['name'].startswith(('Net ','Fence Mesh')) else par; nm='MI_'+clean(e['name']); p=f'{B}/Materials/{d}'; i=eal.load_asset(f'{p}/{nm}') if eal.does_asset_exist(f'{p}/{nm}') else at.create_asset(nm,p,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i,par)
    if e['type']=='surface':
        V_(i,'Tint',LC(e['tint'])); [S_(i,a,float(e[b])) for a,b in(('Size','size'),('Roughness','rough'),('Metal','metal'),('Joint','joint'),('Joint2','joint2'),('JointWidth','jw'),('TileVariation','var'),('NormalStrength','normal'),('Grime','grime'))]; S_(i,'Shine',.5 if e['rough']<.25 else .35); t=e.get('tex')
        if t: T_(i,'Picture',tex(f'T_{t}_D')); T_(i,'PictureNormal',tex(f'T_{t}_N')); T_(i,'PictureRough',tex(f'T_{t}_R')); S_(i,'Amount',float(e['amount'])); V_(i,'MeanInverse',LC([1,1,1] if e['own'] else [1/max(v,.01) for v in J['mean'][t]]))
        else: S_(i,'Amount',0.); S_(i,'NormalStrength',.12)
    elif e['type']=='lamp': V_(i,'Glow',LC(e['glow'])); S_(i,'Strength',float(e['strength']))
    elif e['type']=='glass': V_(i,'Tint',LC(e['tint'])); S_(i,'Opacity',e['opacity']); S_(i,'Roughness',e['rough'])
    elif e['type']=='cloth': T_(i,'Colours',tex(e['picture']))
    elif e['type']=='leaf': V_(i,'Tint',LC(e['tint']))
    mel.update_material_instance(i); eal.save_loaded_asset(i,False); n+=1
    if n%12==0: await asyncio.sleep(0)
f'main materials 9, surfaces {n}'
