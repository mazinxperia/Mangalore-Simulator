# Unreal: the walking logic of the new man: stand 0, slow walk 107, walk 175, run 345, fast run 480 cm/s from recorded movements; foot marks keep the steps of all speeds together. -> People/Anims/ABP_Man
import unreal,json
eal=unreal.EditorAssetLibrary; P='/Game/Mangalore/People/Anims'; L=unreal.AnimationLibrary; X=unreal.AnimPoseExtensions; o={}; BT='BlueprintToolsets.BlueprintToolset.'
for a in list(eal.list_assets('/Game',recursive=False)):
    n=a.split('.')[-1]
    if n.endswith('_MH'): eal.rename_asset(a.split('.')[0],P+'/'+('ABP_Man' if n.startswith('ABP') else n))
b=eal.load_asset(P+'/BS_Idle_Walk_Run_MH'); c=b.get_controller(); A=lambda n:eal.load_asset(P+'/AN_'+n); op=unreal.AnimPoseEvaluationOptions()
for n in('WalkCalm','Walk175','Run','RunFast','Walk'):
    s=A(n); T=s.get_play_length(); Y={'l':[],'r':[]}; N=60
    for i in range(N):
        p=X.get_anim_pose_at_time(s,T*i/N,op); pv=X.get_bone_pose(p,'pelvis',unreal.AnimPoseSpaces.WORLD).translation
        for k in'lr': q=X.get_bone_pose(p,'foot_'+k,unreal.AnimPoseSpaces.WORLD).translation; Y[k].append((q.y-pv.y,q.x-pv.x))
    ax=0 if max(v[0] for v in Y['l'])-min(v[0] for v in Y['l'])>max(v[1] for v in Y['l'])-min(v[1] for v in Y['l']) else 1; L.remove_all_animation_sync_markers(s) if hasattr(L,'remove_all_animation_sync_markers') else None
    if 'Foot' not in [str(t) for t in L.get_animation_notify_track_names(s)]: L.add_animation_notify_track(s,'Foot',unreal.LinearColor(1,1,1,1))
    for k in'lr': v=[q[ax] for q in Y[k]]; t=T*v.index(max(v))/N; L.add_animation_sync_marker(s,'Foot'+k.upper(),t,'Foot'); o.setdefault(n,[]).append(round(t/T,2))
    o[n].append('xy'[1-ax] if False else ax); eal.save_loaded_asset(s,False)
c.clear_samples(); d=b.get_axis_parameter(1); d.set_editor_property('min',0.); d.set_editor_property('max',480.); d.set_editor_property('grid_num',12); d.set_editor_property('snap_to_grid',False); o['axis']=c.set_axis_parameter(1,d); r=[]
for D in(-180.,0.,180.):
    for n,v in(('Idle',0.),('WalkCalm',107.),('Walk175',175.),('Run',345.),('RunFast',480.)): r.append(c.add_animation_sample(A(n),unreal.Vector(D,v,0)))
o['samples']=r
for k,v in dict(target_weight_interpolation_speed_per_sec=5.,target_weight_interpolation_ease_in_out=True).items():
    try: b.set_editor_property(k,v)
    except Exception as e: o[k]=str(e)[:100]
eal.save_loaded_asset(b,False)
if eal.does_asset_exist(P+'/MM_Idle_MH'): o['idle']=eal.consolidate_assets(A('Idle'),[eal.load_asset(P+'/MM_Idle_MH')])
m=eal.load_asset(P+'/ABP_Man')
try: await call_tool(BT+'CompileBlueprint',blueprint=m)
except Exception as e: o['compile']=str(e)[:600]
eal.save_loaded_asset(m,False); o['skel']=m.get_editor_property('target_skeleton').get_name() if m else ''; eal.save_directory(P,only_if_is_dirty=True,recursive=True); o['left']=[a.split('.')[-1] for a in eal.list_assets(P) if 'ABP' in a or 'BS_' in a or 'MM_' in a]; json.dumps(o)
