# Unreal: new pictures for menu and loading screen (SourceFiles/Mangalore/ui/<name>.png -> T_MG_UI_<name>, same settings as u86a_base.py). ARGS: names, e.g. back_menu back_loading
import unreal,json
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); o={}
old=[p for p in eal.list_assets('/Game/Mangalore',recursive=True) if 'T_MG_UI_back_' in p]; U=old[0].rsplit('/',1)[0]
for f in [a for a in ARGS if a.startswith('back_')]:
    a='T_MG_UI_'+f; t=unreal.AssetImportTask(); t.filename=R+f'SourceFiles/Mangalore/ui/{f}.png'; t.destination_path=U; t.destination_name=a; t.automated=True; t.replace_existing=True; t.save=False; at.import_asset_tasks([t]); x=eal.load_asset(f'{U}/{a}')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,lod_group=unreal.TextureGroup.TEXTUREGROUP_UI,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP,never_stream=True,virtual_texture_streaming=False,filter=unreal.TextureFilter.TF_BILINEAR).items(): x.set_editor_property(k,v)
    eal.save_loaded_asset(x,False); o[a]=[x.blueprint_get_size_x(),x.blueprint_get_size_y(),U]
json.dumps(o)
