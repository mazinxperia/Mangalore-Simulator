# Unreal: floors and walls of the towers, lobby and clubhouse look used: the shine is uneven, faint stains and scuffs, corners not perfectly clean. Works on the one main surface M_NSC_Surface (both levels). Runs only once (nodes are marked WEAR); ARGS: k=1.0 strength
import unreal,json
mel=unreal.MaterialEditingLibrary; eal=unreal.EditorAssetLibrary; MP=unreal.MaterialProperty; CO=unreal.CustomMaterialOutputType; O=dict(a.split('=') for a in ARGS if '=' in a); K=float(O.get('k','1')); m=eal.load_asset('/Game/NorthernSky/Materials/Main/M_NSC_Surface'); G=lambda q:(mel.get_material_property_input_node(m,q),mel.get_material_property_input_node_output_name(m,q)); c=G(MP.MP_BASE_COLOR); r=G(MP.MP_ROUGHNESS); o={}
if c[0] and isinstance(c[0],unreal.MaterialExpressionCustom) and 'WEAR' in str(c[0].get_editor_property('code')): o='already there'
else:
    E=lambda k:mel.create_material_expression(m,getattr(unreal,'MaterialExpression'+k),900,300)
    def node(code,out,**inp):
        n=E('Custom'); n.set_editor_property('code',code); n.set_editor_property('output_type',getattr(CO,'CMOT_'+out)); I=[]
        for k in inp: i=unreal.CustomInput(); i.set_editor_property('input_name',k); I.append(i)
        n.set_editor_property('inputs',I)
        for k,(a,b) in inp.items():
            if not mel.connect_material_expressions(a,b,n,k): raise RuntimeError('cannot connect '+k)
        return n
    w,v=E('WorldPosition'),E('VertexNormalWS'); T=[]
    for k in(.0041,.029):
        t=E('TextureSample'); t.set_editor_property('texture',eal.load_asset('/Game/NorthernSky/Textures/Surfaces/T_NSC_Noise')); t.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_MASKS); t.set_editor_property('sampler_source',unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS); mel.connect_material_expressions(node(f'float2 a=abs(N.z)>.6?W.xy:float2(W.x+W.y,W.z); return a*{k};','FLOAT2',W=(w,''),N=(v,'')),'',t,'UVs'); T.append(t)
    H=f'/*WEAR*/ float n=A.r*.6+A.g*.4,q=B.r*.55+B.b*.45,fl=saturate(N.z*4.-3.); float sc=smoothstep(.55,.80,B.g*.55+A.b*.45); '; I=dict(A=(T[0],'RGB'),B=(T[1],'RGB'),N=(v,''))
    mel.connect_material_property(node(H+f'float3 d=C*lerp(1.,(.93+.13*n)*(.965+.07*q),{K}); d=lerp(d,dot(d,float3(.3,.55,.15))*float3(.97,.92,.84),{K}*(.10*sc+.14*fl*sc)); return d;','FLOAT3',C=c,**I),'',MP.MP_BASE_COLOR)
    if r[0]: mel.connect_material_property(node(H+f'return saturate(R+{K}*((q-.5)*.20+(n-.5)*.14+fl*sc*.13)*(1.-R*.6));','FLOAT1',R=r,**I),'',MP.MP_ROUGHNESS)
    mel.recompile_material(m); eal.save_loaded_asset(m,False); o='worn'
json.dumps(o)
