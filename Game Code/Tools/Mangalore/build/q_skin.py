# Unreal (only looks): which numbers and pictures the skin of the town people has
import unreal,json
eal=unreal.EditorAssetLibrary; mel=unreal.MaterialEditingLibrary; o={}
for p in ('/Game/Mangalore/Materials/PeopleSkin/PS_P1_Body','/Game/Mangalore/Materials/PeopleSkin/PS_P1_Face'):
    m=eal.load_asset(p)
    if not m: o[p]=None; continue
    ch=[]; q=m
    while isinstance(q,unreal.MaterialInstanceConstant): ch.append(q.get_name()); q=q.get_editor_property('parent')
    ch.append(q.get_path_name()); T={}
    for n in mel.get_texture_parameter_names(m):
        t=mel.get_material_instance_texture_parameter_value(m,n); T[str(n)]=[t.get_name(),t.blueprint_get_size_x(),bool(t.get_editor_property('virtual_texture_streaming')),t.get_editor_property('srgb')] if isinstance(t,unreal.Texture2D) else str(t and t.get_name())
    o[p.split('/')[-1]]=dict(chain=ch,tex=T,num={str(n):round(mel.get_material_instance_scalar_parameter_value(m,n),3) for n in mel.get_scalar_parameter_names(m)},vec={str(n):[round(v,3) for v in mel.get_material_instance_vector_parameter_value(m,n).to_tuple()] for n in mel.get_vector_parameter_names(m)})
o['list']=sorted(a.split('/')[-1].split('.')[0] for a in eal.list_assets('/Game/Mangalore/Materials/PeopleSkin'))[:60]
json.dumps(o)
