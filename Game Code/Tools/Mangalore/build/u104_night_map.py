# Unreal: the map of all lamp light again (T_MG_Night_M.png from a102_lamps_better.py), and which animation programs have a place for single movements
import unreal,json
B='/Game/Mangalore/Textures'; R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); at=unreal.AssetToolsHelpers.get_asset_tools(); eal=unreal.EditorAssetLibrary; x=eal.load_asset(B+'/T_MG_Night_M'); keep={k:x.get_editor_property(k) for k in('srgb','compression_settings','lod_group','address_x','address_y','max_texture_size','mip_gen_settings')}
t=unreal.AssetImportTask(); t.filename=R+'SourceFiles/Mangalore/tex/T_MG_Night_M.png'; t.destination_path=B; t.destination_name='T_MG_Night_M'; t.automated=True; t.replace_existing=True; t.save=False; at.import_asset_tasks([t]); x=eal.load_asset(B+'/T_MG_Night_M'); [x.set_editor_property(k,v) for k,v in keep.items()]; eal.save_loaded_asset(x,False); o=dict(keep={k:str(v)[-40:] for k,v in keep.items()})
for p in('/Game/Mangalore/People/Anims/ABP_Man','/Game/Mangalore/People/Anims/ABP_ManEye','/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed'):
    a=eal.load_asset(p); pre=a.get_path_name(); o[p.split('/')[-1]]=sorted({type(n).__name__ for n in unreal.ObjectIterator(unreal.EdGraphNode) if n.get_path_name().startswith(pre) and 'AnimGraphNode' in type(n).__name__})
json.dumps(o)
