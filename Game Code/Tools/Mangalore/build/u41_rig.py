# Unreal: asks Epic's MetaHuman service for face bones and skin pictures (you must be signed in; only the made-up face shape is sent). ARGS: names (asset /Game/Mangalore/People/MHC_<name>), res=2k|4k
import unreal,json,asyncio,time
eal=unreal.EditorAssetLibrary; sub=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); O=dict(a.split('=') for a in ARGS if '=' in a); o={}; t0=time.time()
for n in [a for a in ARGS if '=' not in a and a!='anylevel']:
    c=eal.load_asset('/Game/Mangalore/People/MHC_'+n); q={}
    if not sub.is_object_added_for_editing(c): sub.try_add_object_to_edit(c)
    st=lambda: str(sub.get_rigging_state(c)) if hasattr(sub,'get_rigging_state') else '?'
    q['state0']=st()
    p=unreal.MetaHumanCharacterAutoRiggingRequestParams(); p.blocking=False; p.report_progress=False; p.rig_type=unreal.MetaHumanRigType.JOINTS_ONLY; sub.request_auto_rigging(c,p)
    for i in range(35):
        await asyncio.sleep(1.)
        if 'RIGGED' in st().upper() and 'UN' not in st().upper().split('RIGGED')[0][-3:]: break
    q['rig']=st(); q['rig_s']=round(time.time()-t0)
    t=unreal.MetaHumanCharacterTextureRequestParams(); t.blocking=False; t.report_progress=False; sub.request_texture_sources(c,t)
    for i in range(45):
        await asyncio.sleep(1.)
        if c.has_high_resolution_textures: break
    q['hires']=bool(c.has_high_resolution_textures); q['can']=str(sub.can_build_meta_human(c)); q['secs']=round(time.time()-t0); eal.save_loaded_asset(c,False); o[n]=q
o['fn']=[x for x in dir(sub) if 'rig' in x or 'texture' in x or 'state' in x]; json.dumps(o)
