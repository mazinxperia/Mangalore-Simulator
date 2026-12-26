# Unreal: clear glass in the clubhouse (Nanite cannot draw see-through surfaces, so it is switched off on every mesh that has one). ARGS: 'look' = only list
import unreal,json,asyncio
eal=unreal.EditorAssetLibrary; ar=unreal.AssetRegistryHelpers.get_asset_registry(); hit=[]; n=0
for d in [x for f in (['/Game/NorthernSky'] if 'home' not in ARGS else ['/Game/Mangalore/Meshes/Home']) for x in ar.get_assets_by_path(f,True)]:
    if str(d.asset_class_path.asset_name)!='StaticMesh': continue
    m=d.get_asset(); n+=1
    if n%150==0: await asyncio.sleep(0)
    s=m.get_editor_property('nanite_settings')
    if not s.get_editor_property('enabled'): continue
    bad=[str(q.material_slot_name) for q in m.get_editor_property('static_materials') if q.material_interface and q.material_interface.get_blend_mode() in(unreal.BlendMode.BLEND_TRANSLUCENT,unreal.BlendMode.BLEND_ADDITIVE,unreal.BlendMode.BLEND_MODULATE)]
    if bad:
        hit.append(m.get_name())
        if 'look' not in ARGS: s.set_editor_property('enabled',False); m.set_editor_property('nanite_settings',s); eal.save_loaded_asset(m,False)
json.dumps(dict(meshes=n,fixed=hit))
