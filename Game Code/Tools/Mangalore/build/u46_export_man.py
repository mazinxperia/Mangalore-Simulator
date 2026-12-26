# Unreal: writes the MetaHuman body and head of a person as .fbx (SourceFiles/Player/mh) so clothes can be made on them in Blender. ARGS: name=Man
import unreal,json
eal=unreal.EditorAssetLibrary; R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); O=dict(a.split('=') for a in ARGS if '=' in a); n=O.get('name','Man'); o={}
for k in('Body','Face'):
    m=eal.load_asset(f'/Game/Mangalore/People/MHC_{n}/{k}/SKM_MHC_{n}_{k}Mesh'); t=unreal.AssetExportTask(); t.object=m; t.filename=R+f'SourceFiles/Player/mh/{n}_{k}.fbx'; t.automated=True; t.prompt=False; t.replace_identical=True; p=unreal.FbxExportOption(); p.level_of_detail=False; p.collision=False; p.vertex_color=False; p.export_morph_targets=False; t.options=p
    o[k]=dict(ok=unreal.Exporter.run_asset_export_task(t),skeleton=m.skeleton.get_path_name(),slots=[str(s.material_slot_name) for s in m.materials],lods=unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).get_lod_count(m),height=round(m.get_bounds().box_extent.z*2,1))
json.dumps(o)
