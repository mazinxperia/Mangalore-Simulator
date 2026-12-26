# Unreal: things the editor repairs silently but a finished exe does not: solid (Nanite) meshes with a material that is not allowed on them. Glass meshes: Nanite off; solid materials: flag on. ARGS fix=1
import unreal
F='fix=1' in str(globals().get('ARGS','')); eal=unreal.EditorAssetLibrary; AR=unreal.AssetRegistryHelpers.get_asset_registry()
MU=unreal.MaterialUsage; mel=unreal.MaterialEditingLibrary
flt=lambda c:AR.get_assets(unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath('/Script/Engine',c)],package_paths=['/Game'],recursive_paths=True))
nan={str(a.package_name) for a in flt('StaticMesh') if str(a.get_tag_value('NaniteEnabled')).lower()=='true'}
op=unreal.AssetRegistryDependencyOptions(True,True,False,False,False)
refs=lambda p:[str(q) for q in (AR.get_referencers(p,op) or [])]
bad=[]; done=[]; ms=flt('Material')
for a in ms:
    m=a.get_asset()
    if not m or m.get_editor_property('used_with_nanite'): continue
    # the material itself and everything made from it
    seen={str(a.package_name)}; todo=list(seen); me=[]
    while todo:
        for r in refs(todo.pop()):
            if r in nan: me.append(r)
            elif r not in seen and ('/MI_' in r or '/Materials' in r): seen.add(r); todo.append(r)
    if not me: continue
    glass=m.get_editor_property('blend_mode') not in(unreal.BlendMode.BLEND_OPAQUE,unreal.BlendMode.BLEND_MASKED); bad.append((m.get_name(),'glass' if glass else 'solid',len(me),[x.rsplit('/',1)[1] for x in me[:4]]))
    if F:
        if not glass: mel.set_material_usage(m,MU.MATUSAGE_NANITE); mel.recompile_material(m); eal.save_loaded_asset(m,False); done.append(m.get_name())
        else:
            for x in me:
                s=eal.load_asset(x); allm=[k.material_interface for k in s.get_editor_property('static_materials')]
                if all(k and k.get_base_material()==m for k in allm): n=s.get_editor_property('nanite_settings'); n.enabled=False; unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_nanite_settings(s,n,True); eal.save_loaded_asset(s,False); done.append(s.get_name())
                else: done.append('MIXED '+s.get_name())
'nanite meshes %d, materials %d, wrong: %s | repaired: %s'%(len(nan),len(ms),bad,done)
