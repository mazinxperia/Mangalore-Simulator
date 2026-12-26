# Unreal: folders + surface pictures
import unreal,os,asyncio
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); S=R+'SourceFiles/Textures/'; B='/Game/NorthernSky'; eal=unreal.EditorAssetLibrary
for d in('Maps','Materials/Main','Materials/Surfaces','Materials/Lamps','Materials/Glass','Materials/Plants','Textures/Surfaces','Textures/Sky','Textures/Assets','Towers','Lobby','Flat14','Compound','Clubhouse','Plants','City','Vehicles','People','Player','Blueprints','Sounds'): eal.make_directory(f'{B}/{d}')
D=f'{B}/Textures/Surfaces'; T=[]
for f in sorted(os.listdir(S)):
    n=f[:-4]
    if not f.endswith('.png') or eal.does_asset_exist(f'{D}/{n}'): continue
    t=unreal.AssetImportTask(); t.filename=S+f; t.destination_path=D; t.destination_name=n; t.automated=True; t.replace_existing=True; t.save=False; T.append(t)
at=unreal.AssetToolsHelpers.get_asset_tools()
for i in range(0,len(T),6): at.import_asset_tasks(T[i:i+6]); await asyncio.sleep(0)
bad=[]; n=0
for p in eal.list_assets(D):
    x=eal.load_asset(p); a=x.get_name()
    if a.endswith('_N'): x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP); x.set_editor_property('srgb',False); x.set_editor_property('flip_green_channel',True)
    elif a.endswith('_R'): x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_ALPHA); x.set_editor_property('srgb',False)
    elif a.endswith('_D'): x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_DEFAULT); x.set_editor_property('srgb',True)
    elif a=='T_NSC_Noise': x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS); x.set_editor_property('srgb',False)
    elif a in('T_ShopGoods','T_Curtains','T_Laundry'): x.set_editor_property('filter',unreal.TextureFilter.TF_NEAREST); x.set_editor_property('mip_gen_settings',unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS); x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    eal.save_loaded_asset(x,False); n+=1; await asyncio.sleep(0)
f'textures {n}, new {len(T)}'
