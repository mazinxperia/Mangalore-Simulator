# Unreal: where are the hands in a move, seen on the real man? Compares the baked moves (_MH), Epic's own moves played directly (skeletons that share moves) and a new bake without turned bones
import unreal,json,asyncio
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); B='/Game/Mangalore/People'; P=B+'/Anims'; U='/Game/Characters/Mannequins/Anims/Unarmed/'; o={}
SK=eal.load_asset(B+'/Common/Female/Medium/NormalWeight/Body/metahuman_base_skel'); w=eal.load_asset(U+'Walk/MF_Unarmed_Walk_Fwd'); src=w.get_editor_property('skeleton'); o['skeletons']=[SK.get_name(),src.get_path_name()]
try: SK.add_compatible_skeleton(src); eal.save_loaded_asset(SK,False); o['shared']=True
except Exception as e: o['shared']=str(e)[:200]
if 'bake' in ARGS:
    rt=eal.load_asset(P+'/RTG_Test') if eal.does_asset_exist(P+'/RTG_Test') else at.create_asset('RTG_Test',P,unreal.IKRetargeter,unreal.IKRetargetFactory()); c=unreal.IKRetargeterController.get_controller(rt); S,T_=unreal.RetargetSourceOrTarget.SOURCE,unreal.RetargetSourceOrTarget.TARGET; c.set_ik_rig(S,eal.load_asset(P+'/IK_Manny')); c.set_ik_rig(T_,eal.load_asset(P+'/IK_MH')); c.set_preview_mesh(S,eal.load_asset('/Game/NorthernSky/Player/SK_Man')); c.set_preview_mesh(T_,eal.load_asset(B+'/Clothes/SK_ManClothes'))
    if c.get_num_retarget_ops()==0: c.add_default_ops()
    [c.assign_ik_rig_to_all_ops(a,eal.load_asset(P+b)) for a,b in((S,'/IK_Manny'),(T_,'/IK_MH'))]; c.auto_map_chains(unreal.AutoMapChainType.EXACT,True); eal.save_loaded_asset(rt,False)
    ar=unreal.AssetRegistryHelpers.get_asset_registry(); r=unreal.IKRetargetBatchOperation.duplicate_and_retarget([ar.get_asset_by_object_path(U+x) for x in('MM_Idle.MM_Idle','Walk/MF_Unarmed_Walk_Fwd.MF_Unarmed_Walk_Fwd')],eal.load_asset('/Game/NorthernSky/Player/SK_Man'),eal.load_asset(B+'/Clothes/SK_ManClothes'),rt,search='',replace='',prefix='',suffix='_T',include_referenced_assets=False); o['bake']=[str(x.package_name) for x in r]
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); a=eas.spawn_actor_from_class(unreal.SkeletalMeshActor,unreal.Vector(0,0,0)); k=a.skeletal_mesh_component; k.set_skeletal_mesh_asset(eal.load_asset(B+'/Clothes/SK_ManClothes')); k.set_update_animation_in_editor(True); k.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
L=dict(baked_idle=P+'/EP_Idle',baked_walk=P+'/MF_Unarmed_Walk_Fwd_MH',old_idle=P+'/AN_Idle',direct_idle=U+'MM_Idle',direct_walk=U+'Walk/MF_Unarmed_Walk_Fwd',direct_jog=U+'Jog/MF_Unarmed_Jog_Fwd')
if 'bake' in ARGS: L.update(new_idle=o['bake'][0],new_walk=o['bake'][1])
for n,p in L.items():
    s=eal.load_asset(p)
    if not isinstance(s,unreal.AnimSequence): o[n]='missing'; continue
    k.set_animation(s); k.set_position(.4,False); k.stop(); await asyncio.sleep(.35); g=lambda b:[round(q) for q in k.get_socket_location(b).to_tuple()]; o[n]={b:g(b) for b in('head','upperarm_l','lowerarm_l','hand_l','hand_r','pelvis','foot_l','foot_r')}
eas.destroy_actor(a); json.dumps(o)
