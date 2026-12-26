import unreal,json
eal=unreal.EditorAssetLibrary; B='/Game/Mangalore/People'; P=B+'/Anims/'; U='/Game/Characters/Mannequins/Anims/Unarmed/'; X=unreal.AnimPoseExtensions; o={}
def op(m): q=unreal.AnimPoseEvaluationOptions(); q.set_editor_property('optional_skeletal_mesh',eal.load_asset(m)); return q
man=op(B+'/Clothes/SK_ManClothes'); gray=op('/Game/NorthernSky/Player/SK_Man')
for n,p,e in(('Epic on his own figure',U+'MM_Idle',gray),('Epic walk own figure',U+'Walk/MF_Unarmed_Walk_Fwd',gray),('baked idle',P+'EP_Idle',man),('baked walk',P+'MF_Unarmed_Walk_Fwd_MH',man),('new bake idle','/Game/MM_Idle_T',man),('new bake walk','/Game/MF_Unarmed_Walk_Fwd_T',man),('direct idle',U+'MM_Idle',man),('direct walk',U+'Walk/MF_Unarmed_Walk_Fwd',man),('old recording',P+'AN_Idle',man)):
    s=eal.load_asset(p)
    if not isinstance(s,unreal.AnimSequence): o[n]='missing'; continue
    try: q=X.get_anim_pose_at_time(s,.4,e); r=X.get_bone_pose(q,'root',unreal.AnimPoseSpaces.WORLD).translation; o[n]={b:[round(v) for v in (X.get_bone_pose(q,b,unreal.AnimPoseSpaces.WORLD).translation-r).to_tuple()] for b in('head','upperarm_l','lowerarm_l','hand_l','hand_r','pelvis','foot_l')}
    except Exception as x: o[n]=str(x)[:120]
json.dumps(o)
