# Unreal: dark brown eyes for the town people (their eye pictures were green, grey or light brown). First "out" (writes the pictures to Saved/eyes), then a73_brown_eyes.py, then "in". ARGS: out|in P1 ..
import unreal,json,os
B='/Game/Mangalore/People'; eal=unreal.EditorAssetLibrary; D=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Saved/eyes/'; os.makedirs(D,exist_ok=True); o={}; at=unreal.AssetToolsHelpers.get_asset_tools()
for p in [a for a in ARGS if a[0]=='P']:
    for s in('L','R'):
        a=f'{B}/MHC_{p}/Face/Baked/T_EyeIris{s}_BC'; t=eal.load_asset(a); f=D+f'{p}_{s}'
        if not t: o[p+s]='missing'; continue
        if 'out' in ARGS: e=unreal.AssetExportTask(); e.object=t; e.filename=f+'.png'; e.automated=True; e.replace_identical=True; e.prompt=False; e.exporter=unreal.TextureExporterPNG(); o[p+s]=[unreal.Exporter.run_asset_export_task(e),t.get_editor_property('srgb'),str(t.get_editor_property('compression_settings'))[:40]]
        else:
            q={k:t.get_editor_property(k) for k in('srgb','compression_settings','lod_group','virtual_texture_streaming')}; i=unreal.AssetImportTask(); i.filename=f+'_brown.png'; i.destination_path=a.rsplit('/',1)[0]; i.destination_name=a.rsplit('/',1)[1]; i.automated=True; i.replace_existing=True; i.save=False; at.import_asset_tasks([i]); t=eal.load_asset(a); [t.set_editor_property(k,v) for k,v in q.items()]; o[p+s]=eal.save_loaded_asset(t,False)
json.dumps(o)
