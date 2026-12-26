# Unreal: pictures and light surfaces for signs that came later (real/signs.json), without touching the main surfaces
import unreal,json
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); B='/Game/Mangalore'; T=B+'/Textures/Real'; F=B+'/Materials/Real'; S=R+'SourceFiles/Mangalore/real/'; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); mel=unreal.MaterialEditingLibrary; MG=eal.load_asset(F+'/M_R_Sign'); n=0
for k in sorted(set(json.load(open(S+'signs.json')).values())):
    if eal.does_asset_exist(f'{F}/{k}_M'): continue
    t=unreal.AssetImportTask(); t.filename=S+f'tex/{k}.png'; t.destination_path=T; t.destination_name=k; t.automated=True; t.replace_existing=True; t.save=False; at.import_asset_tasks([t]); x=eal.load_asset(f'{T}/{k}'); x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_BC7); eal.save_loaded_asset(x,False)
    i=at.create_asset(k+'_M',F,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i,MG); mel.set_material_instance_texture_parameter_value(i,'Page',x); mel.update_material_instance(i); eal.save_loaded_asset(i,False); n+=1
json.dumps(dict(new=n))
