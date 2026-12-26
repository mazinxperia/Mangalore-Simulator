# Unreal: write the neutral body, face and the walking body out as FBX + grey textures, to dress them in Blender
import unreal,os,asyncio
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); D=R+'SourceFiles/Player/'; eal=unreal.EditorAssetLibrary; out={}
M='/MetaHumanCharacter/'; L={'Body':M+'Body/IdentityTemplate/SKM_Body','Face':M+'Face/IdentityTemplate/SKM_Face' if eal.does_asset_exist(M+'Face/IdentityTemplate/SKM_Face') else M+'Face/SKM_Face','Manny':'/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple'}
for n,p in L.items():
    a=eal.load_asset(p)
    if not a: out[n]='missing '+p; continue
    t=unreal.AssetExportTask(); t.object=a; t.filename=D+n+'.fbx'; t.automated=True; t.replace_identical=True; t.prompt=False; o=unreal.FbxExportOption(); o.set_editor_property('export_morph_targets',False); o.set_editor_property('level_of_detail',False); o.set_editor_property('collision',False); t.options=o; t.exporter=unreal.SkeletalMeshExporterFBX(); ok=unreal.Exporter.run_asset_export_task(t); out[n]=(ok,os.path.getsize(t.filename) if os.path.exists(t.filename) else 0,a.get_editor_property('skeleton').get_path_name().split('.')[0] if a.get_editor_property('skeleton') else None,[str(m.material_slot_name) for m in a.get_editor_property('materials')][:12]); await asyncio.sleep(0)
for n in('T_Gray_Head_D','T_Gray_Body_D','T_Gray_Body_R','T_Gray_N','T_Gray_Eyes_D','T_SkinMicroNormal'):
    a=eal.load_asset(M+'Textures/'+n)
    if a: t=unreal.AssetExportTask(); t.object=a; t.filename=D+n+'.tga'; t.automated=True; t.replace_identical=True; t.prompt=False; out[n]=(unreal.Exporter.run_asset_export_task(t),(a.blueprint_get_size_x(),a.blueprint_get_size_y()))
out['anims']=[x.split('.')[-1] for x in eal.list_assets('/Game/Characters/Mannequins/Anims',recursive=True)][:60]; out['meshes']=[x.split('.')[-1] for x in eal.list_assets('/Game/Characters/Mannequins/Meshes',recursive=True)]
str(out)
