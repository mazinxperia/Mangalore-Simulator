# Unreal: bring in the surfaces (SourceFiles/Mangalore/tex). ARGS: [pattern] only names with this text; [new] also replace what is there
import unreal,os,json,asyncio,time
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); D=R+'SourceFiles/Mangalore/tex/'; B='/Game/Mangalore/Textures'; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); pat=[a for a in ARGS if a not in('new','anylevel')]; t0=time.time(); LOG=R+'Saved/mg_import.log'
F=[f for f in sorted(os.listdir(D)) if (not pat or any(p in f for p in pat)) and ('new' in ARGS or not eal.does_asset_exist(f'{B}/{f.rsplit(".",1)[0]}'))]; n=0
for i in range(0,len(F),6):
    T=[]
    for f in F[i:i+6]: t=unreal.AssetImportTask(); t.filename=D+f; t.destination_path=B; t.destination_name=f.rsplit('.',1)[0]; t.automated=True; t.replace_existing=True; t.save=False; T.append(t)
    at.import_asset_tasks(T)
    for f in F[i:i+6]:
        k=f.rsplit('.',1)[0]; x=eal.load_asset(f'{B}/{k}')
        if not x: continue
        if k.endswith('_N'): x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP); x.set_editor_property('srgb',False); x.set_editor_property('lod_group',unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP)
        elif k.endswith('_M'): x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS); x.set_editor_property('srgb',False)
        eal.save_loaded_asset(x,False); n+=1
    await asyncio.sleep(0); open(LOG,'a').write(f'TEX {n}/{len(F)} {time.time()-t0:.0f}s\n')
json.dumps(dict(done=n,of=len(F),secs=round(time.time()-t0)))
