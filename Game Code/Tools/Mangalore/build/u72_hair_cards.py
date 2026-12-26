# Unreal: hair, brows and beards of the town people. Close to the camera Unreal wanted single hairs, but these light people only have hair cards, so they were bald within 8 m. Now every distance step gets its own hair cards (the meshes were there, only step 3 was connected). ARGS: P1 .. P8 [look]
import unreal,json,asyncio
B='/Game/Mangalore/People'; eal=unreal.EditorAssetLibrary; o={}; T=unreal.GroomGeometryType
for p in [a for a in ARGS if a[0]=='P']:
    for x in [x.split('.')[-1] for x in eal.list_assets(f'{B}/MHC_{p}/Grooms',recursive=False)]:
        h=eal.load_asset(f'{B}/MHC_{p}/Grooms/{x}')
        if not isinstance(h,unreal.GroomAsset): continue
        try:
            C=[(c.get_editor_property('group_index'),c.get_editor_property('lod_index')) for c in h.get_editor_property('hair_groups_cards')]; G=h.get_editor_property('hair_groups_lod'); n=0; N=[]
            for g in G:
                L=g.get_editor_property('lo_ds'); M=[]
                for l in L:
                    if l.get_editor_property('geometry_type')==T.STRANDS: l.set_editor_property('geometry_type',T.CARDS); n+=1
                    M.append(l)
                g.set_editor_property('lo_ds',M); N.append(g)
            if n and 'look' not in ARGS: h.set_editor_property('hair_groups_lod',N); eal.save_loaded_asset(h,False)
            K=list(h.get_editor_property('hair_groups_cards')); have={(c.get_editor_property('group_index'),c.get_editor_property('lod_index')) for c in K}; NEW=[c.copy() for c in K]; add=[]
            for c in K:
                g=c.get_editor_property('group_index'); nm=c.get_editor_property('imported_mesh').get_path_name().split('.')[0]; base=nm[:nm.rindex('_LOD')]
                for l in(0,1,2,4):
                    if (g,l) in have: continue
                    m=eal.load_asset(f'{base}_LOD{max(l,1)}') or c.get_editor_property('imported_mesh'); e=c.copy(); e.set_editor_property('lod_index',l); e.set_editor_property('imported_mesh',m); NEW.append(e); add.append(l)
            if add and 'look' not in ARGS: h.set_editor_property('hair_groups_cards',NEW); eal.save_loaded_asset(h,False)
            MI=[y.split('.')[-1] for y in eal.list_assets(f'{B}/MHC_{p}/Grooms',recursive=False) if y.split('.')[-1].startswith('MI_') and x in y]; Q=[]; use={}     # the coloured material of this person instead of the brown standard hair
            for q in h.get_editor_property('hair_groups_materials'):
                sl=str(q.get_editor_property('slot_name')); w='_Cards' if 'card' in sl.lower() else '_Helmet' if 'helmet' in sl.lower() or 'mesh' in sl.lower() else ''; y=next((m for m in MI if m.endswith(w or '_Hair')),None) or next((m for m in MI if m.endswith('_Cards')),None) or (MI[0] if MI else None)
                if y: q.set_editor_property('material',eal.load_asset(f'{B}/MHC_{p}/Grooms/{y}'))
                Q.append(q); use[sl]=y
            if 'look' not in ARGS: h.set_editor_property('hair_groups_materials',Q); eal.save_loaded_asset(h,False)
            o[p+' '+x]=dict(changed=n,added=add,use=use)
        except Exception as e: o[p+' '+x]=str(e)[:160]
        await asyncio.sleep(0)
json.dumps(o)
