# Unreal: big pictures that nobody sees in full size: skies compressed (160 -> 20 MB), ground mask half size, far signs
import unreal,json
eal=unreal.EditorAssetLibrary; T='/Game/Mangalore/Textures/'; o={}
for n,k in (('T_MG_Sky_Golden',dict(compression_settings=unreal.TextureCompressionSettings.TC_HDR_COMPRESSED)),('T_MG_Sky_Clouds',dict(compression_settings=unreal.TextureCompressionSettings.TC_HDR_COMPRESSED)),('T_MG_GroundMask',dict(max_texture_size=4096))):
    x=eal.load_asset(T+n); [x.set_editor_property(a,b) for a,b in k.items()]; eal.save_loaded_asset(x,False); o[n]=round(x.blueprint_get_memory_size()/1048576,1) if hasattr(x,'blueprint_get_memory_size') else 'done'
json.dumps(o)
