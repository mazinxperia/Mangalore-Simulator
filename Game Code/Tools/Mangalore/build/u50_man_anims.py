# Unreal: the recorded movements (SourceFiles/Player/mocap/out_mh, CMU motion library) on the MetaHuman skeleton, and the walking logic of Unreal's template (idle, walk, run, jump, land, feet on slopes) moved over to it. -> /Game/Mangalore/People/Anims/ABP_Man
import unreal,json,os,asyncio
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); B='/Game/Mangalore/People'; P=B+'/Anims'; SKP=B+'/Common/Female/Medium/NormalWeight/Body/metahuman_base_skel'; SK=eal.load_asset(SKP); o={}; D=R+'SourceFiles/Player/mocap/out_mh/'
if 'bp' not in ARGS:
    T=[]
    for f in sorted(os.listdir(D)):
        if not f.endswith('.fbx'): continue
        u=unreal.FbxImportUI(); u.set_editor_property('import_mesh',False); u.set_editor_property('import_animations',True); u.set_editor_property('import_materials',False); u.set_editor_property('import_textures',False); u.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_ANIMATION); u.set_editor_property('skeleton',SK); d=u.get_editor_property('anim_sequence_import_data')
        for k,v in dict(import_bone_tracks=True,animation_length=unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME,remove_redundant_keys=False,use_default_sample_rate=False,custom_sample_rate=30).items():
            try: d.set_editor_property(k,v)
            except Exception as e: o[k]=str(e)[:80]
        t=unreal.AssetImportTask(); t.filename=D+f; t.destination_path=P; t.destination_name=f[:-4]; t.automated=True; t.replace_existing=True; t.save=True; t.options=u; at.import_asset_tasks([t]); a=eal.load_asset(f'{P}/{f[:-4]}'); o[f[:-4]]=[round(a.get_play_length(),2),a.get_editor_property('skeleton').get_name() if a else ''] if a else 'missing'; await asyncio.sleep(0)
if 'import' not in ARGS:
    src='/Game/Characters/Mannequins/Anims/Unarmed/'; rt=eal.load_asset(P+'/RTG_Manny_to_MH') if eal.does_asset_exist(P+'/RTG_Manny_to_MH') else at.create_asset('RTG_Manny_to_MH',P,unreal.IKRetargeter,unreal.IKRetargetFactory()); c=unreal.IKRetargeterController.get_controller(rt); S,T_=unreal.RetargetSourceOrTarget.SOURCE,unreal.RetargetSourceOrTarget.TARGET; man=eal.load_asset('/Game/NorthernSky/Player/SK_Man'); mh=eal.load_asset(B+'/Clothes/SK_ManClothes')
    for n,m in(('IK_Manny',man),('IK_MH',mh)):
        q=eal.load_asset(f'{P}/{n}') if eal.does_asset_exist(f'{P}/{n}') else at.create_asset(n,P,unreal.IKRigDefinition,unreal.IKRigDefinitionFactory()); k=unreal.IKRigController.get_controller(q); k.set_skeletal_mesh(m); o[n]=[k.apply_auto_generated_retarget_definition(),k.apply_auto_fbik()]; eal.save_loaded_asset(q,False)
    c.set_ik_rig(S,eal.load_asset(P+'/IK_Manny')); c.set_ik_rig(T_,eal.load_asset(P+'/IK_MH')); c.set_preview_mesh(S,man); c.set_preview_mesh(T_,mh)
    o['fn']=[x for x in dir(c) if 'op' in x.lower() and not x.startswith('_')]
    if c.get_num_retarget_ops()==0: c.add_default_ops()
    [c.assign_ik_rig_to_all_ops(a,eal.load_asset(P+b)) for a,b in((S,'/IK_Manny'),(T_,'/IK_MH'))]
    try: c.auto_map_chains(unreal.AutoMapChainType.EXACT,True)
    except Exception as e: o['map']=str(e)[:200]
    try: c.auto_align_all_bones(T_)
    except Exception as e: o['align']=str(e)[:200]
    eal.save_loaded_asset(rt,False)
    if not eal.does_asset_exist(P+'/ABP_Unarmed_MH'):
        ar=unreal.AssetRegistryHelpers.get_asset_registry(); r=unreal.IKRetargetBatchOperation.duplicate_and_retarget([ar.get_asset_by_object_path(src+'ABP_Unarmed.ABP_Unarmed')],man,mh,rt,search='',replace='',prefix='',suffix='_MH',include_referenced_assets=True); o['made']=[str(x.package_name) for x in r]
        for x in r:
            p=str(x.package_name)
            if not p.startswith(P): eal.rename_asset(p,P+'/'+p.split('/')[-1])
eal.save_directory(P,only_if_is_dirty=True,recursive=True); o['all']=[a.split('.')[-1] for a in eal.list_assets(P)]; json.dumps(o)
