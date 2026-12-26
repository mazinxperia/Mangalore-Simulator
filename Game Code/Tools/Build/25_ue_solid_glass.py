# Unreal: thin one-sided shapes (glass, railings, nets, signs) stop the man from both sides. Safe to run again. ARGS: folders (default all buildings)
import unreal,json,asyncio,time
B='/Game/NorthernSky'; eal=unreal.EditorAssetLibrary; n=t=0; t0=time.time(); left=0; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ch=set()
for f in [a for a in ARGS if a!='again'] or ['Clubhouse','Towers','Lobby','Flat14','Compound']:
    for a in eal.list_assets(f'{B}/{f}',recursive=True):
        if time.time()-t0>75: left+=1; continue
        m=eal.load_asset(a)
        if not isinstance(m,unreal.StaticMesh): continue
        t+=1; b=m.get_editor_property('body_setup')
        if not b or b.get_editor_property('double_sided_geometry'): continue
        b.set_editor_property('double_sided_geometry',True); m.modify(); m.post_edit_change() if hasattr(m,'post_edit_change') else None; eal.save_loaded_asset(m,False); n+=1; ch.add(m.get_outermost())
        if n%15==0: await asyncio.sleep(0)
# the new rule only counts after the shape is loaded again: restart Unreal (fast), or ARGS 'again' (slow)
if 'again' not in ARGS: ch=set()
if 'again' in ARGS: ch={eal.load_asset(a).get_outermost() for f in ARGS if f!='again' for a in eal.list_assets(f'{B}/{f}',recursive=True) if isinstance(eal.load_asset(a),unreal.StaticMesh)}
L=list(ch)
for i in range(0,len(L),60): unreal.EditorLoadingAndSavingUtils.reload_packages(L[i:i+60],unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE); await asyncio.sleep(0)
json.dumps(dict(shapes=t,changed=n,loaded_again=len(L),left=left))
