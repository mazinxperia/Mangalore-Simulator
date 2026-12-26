# Unreal: every shape in the project gets its right surface (matched by slot name). Says what is still missing. Safe to run again.
import unreal,json,asyncio,time
B='/Game/NorthernSky'; eal=unreal.EditorAssetLibrary; MI={}
for d in('City','Surfaces','Lamps','Glass','Plants','Assets'):
    for p in eal.list_assets(f'{B}/Materials/{d}'): MI[p.split('.')[-1]]=p.split('.')[0]
fixed=0; miss={}; t0=time.time(); left=0; tot=0
for f in ARGS or ['City','Compound','Towers','Lobby','Flat14','Clubhouse','Plants']:
    for a in eal.list_assets(f'{B}/{f}',recursive=True):
        if time.time()-t0>85: left+=1; continue
        m=eal.load_asset(a)
        if not isinstance(m,unreal.StaticMesh): continue
        tot+=1; ch=False
        SL=list(m.get_editor_property('static_materials'))
        for s in SL:
            k=str(s.material_slot_name); cur=s.material_interface.get_name() if s.material_interface else ''
            if cur==k or cur.startswith(k+'_Lit'): continue
            if k in MI: s.set_editor_property('material_interface',eal.load_asset(MI[k])); ch=True
            elif cur in('WorldGridMaterial',''): miss[k]=miss.get(k,0)+1
        if ch: m.set_editor_property('static_materials',SL); eal.save_loaded_asset(m,False); fixed+=1
        if tot%12==0: await asyncio.sleep(0)
json.dumps(dict(shapes=tot,fixed=fixed,left=left,missing=miss))
