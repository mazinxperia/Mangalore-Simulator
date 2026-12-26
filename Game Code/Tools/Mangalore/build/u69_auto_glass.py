# Unreal: dark blue-black parts of the vehicle pictures (the painted windscreens of the autos) stay clean and shine like glass. Changes the two dusty main surfaces in place. Safe to run again
import unreal,json
mel=unreal.MaterialEditingLibrary; eal=unreal.EditorAssetLibrary; MP=unreal.MaterialProperty; o={}
for n in('M_MG_Asset','M_MG_CarPaint'):
    m=eal.load_asset('/Game/Mangalore/Materials/Dusty/'+n)
    if not m: o[n]='missing'; continue
    b=mel.get_material_property_input_node(m,MP.MP_BASE_COLOR); r=mel.get_material_property_input_node(m,MP.MP_ROUGHNESS); G=' float gl=step(1.25*C.r,C.b)*step(C.b,.024)*step(.0035,C.b); k*=1.-gl; '
    c=str(b.get_editor_property('code'))
    if 'float gl=' in c: o[n]='already'; continue
    a='*(.30+.7*N.b)); '
    if a not in c: o[n]='code not found '+c[:80]; continue
    b.set_editor_property('code',c.replace(a,a+G,1)); L=list(mel.get_inputs_for_material_expression(m,b)); names=[str(i.get_editor_property('input_name')) for i in b.get_editor_property('inputs')]; src=L[names.index('C')]; out=mel.get_input_node_output_name_for_material_expression(b,src)
    if r and isinstance(r,unreal.MaterialExpressionCustom):
        d=str(r.get_editor_property('code')); I=list(r.get_editor_property('inputs')); keep=[(str(i.get_editor_property('input_name')),x) for i,x in zip(I,mel.get_inputs_for_material_expression(m,r))]; q=unreal.CustomInput(); q.set_editor_property('input_name','C'); I.append(q); outs={k:mel.get_input_node_output_name_for_material_expression(r,x) for k,x in keep}; r.set_editor_property('inputs',I); r.set_editor_property('code',d.replace(a,a+G,1).replace('return lerp(R,.88,k*.85);','return lerp(lerp(R,.88,k*.85),.05,gl);'))
        for k,x in keep: mel.connect_material_expressions(x,outs[k],r,k)
        mel.connect_material_expressions(src,out,r,'C')
    mel.recompile_material(m); eal.save_loaded_asset(m,False); o[n]='glass'
json.dumps(o)
