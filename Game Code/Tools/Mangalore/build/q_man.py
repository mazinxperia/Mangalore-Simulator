# Unreal: facts about the man: parts, clothes surfaces, head height, true speed of every move (how fast the standing foot goes back under the body)
import unreal,json,math
eal=unreal.EditorAssetLibrary; P='/Game/Mangalore/People/Anims'; X=unreal.AnimPoseExtensions; op=unreal.AnimPoseEvaluationOptions(); W=unreal.AnimPoseSpaces.WORLD; o={}
M=eal.load_asset('/Game/NorthernSky/Player/BP_Man'); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary
o['parts']=[f"{SF.get_variable_name(SF.get_data(h))}:{type(SF.get_object(SF.get_data(h))).__name__}" for h in sds.k2_gather_subobject_data_for_blueprint(M)]
sk=eal.load_asset('/Game/Mangalore/People/Clothes/SK_ManClothes'); o['clothes']=[]
for m in sk.get_editor_property('materials'):
    i=m.get_editor_property('material_interface'); b=i.get_base_material() if i else None; o['clothes'].append([str(m.get_editor_property('material_slot_name')),i.get_path_name().split('.')[0] if i else None,b.get_name() if b else None,str(b.get_editor_property('blend_mode')).split('.')[-1][6:20] if b else None])
bb=sk.get_bounds(); o['size']=[round(q,1) for q in (bb.origin.z-bb.box_extent.z,bb.origin.z+bb.box_extent.z)]
for n in ['MM_Idle_MH','MF_Unarmed_Walk_Fwd_MH','MF_Unarmed_Walk_Bwd_MH','MF_Unarmed_Walk_Left_MH','MF_Unarmed_Walk_Right_MH','MF_Unarmed_Walk_Fwd_Left_MH','MF_Unarmed_Walk_Bwd_Left_MH','MF_Unarmed_Jog_Fwd_MH','MF_Unarmed_Jog_Bwd_MH','MF_Unarmed_Jog_Left_MH','MF_Unarmed_Jog_Fwd_Left_MH']:
    s=eal.load_asset(P+'/'+n)
    if not isinstance(s,unreal.AnimSequence): o[n]='missing '+str(type(s).__name__); continue
    T=s.get_play_length(); N=48; R=[]; F={'l':[],'r':[]}; H=[]
    for i in range(N+1):
        p=X.get_anim_pose_at_time(s,min(T*i/N,T-1e-4),op); R.append(X.get_bone_pose(p,'root',W).translation); H.append(X.get_bone_pose(p,'head',W).translation)
        for k in 'lr': F[k].append(X.get_bone_pose(p,'ball_'+k,W).translation)
    dt=T/N; v=[]
    for k in 'lr':
        z0=min(q.z for q in F[k])
        for a,b,ra,rb in zip(F[k],F[k][1:],R,R[1:]):
            if a.z<z0+2.0 and b.z<z0+2.0: v.append((((b.x-rb.x)-(a.x-ra.x))/dt,((b.y-rb.y)-(a.y-ra.y))/dt))
    v.sort(key=lambda q:math.hypot(*q)); m=v[len(v)//2] if v else (0,0)
    o[n]=dict(sec=round(T,2),root=[round(R[-1].x-R[0].x),round(R[-1].y-R[0].y)],foot=[round(m[0]),round(m[1])],head=[round(sum(q.x-r.x for q,r in zip(H,R))/len(H),1),round(sum(q.y-r.y for q,r in zip(H,R))/len(H),1),round(sum(q.z for q in H)/len(H),1),'up/down %.1f'%(max(q.z for q in H)-min(q.z for q in H))],rootmotion=s.get_editor_property('enable_root_motion'),marks=len(unreal.AnimationLibrary.get_animation_sync_markers(s)))
b=eal.load_asset(P+'/BS_Idle_Walk_Run_MH'); o['blend']=[[str(b.get_axis_parameter(i).get_editor_property(k)) for k in('display_name','min','max')] for i in(0,1)] if hasattr(b,'get_axis_parameter') else str([d for d in dir(b) if 'axis' in d or 'param' in d])
a=eal.load_asset(P+'/ABP_Man'); o['abp']=a.get_editor_property('target_skeleton').get_name()
json.dumps(o)
