# Unreal: takes slots (clothes, hair) off a MetaHuman design before it is built. ARGS: name=Man off=Outfits,Hair
import unreal,json
eal=unreal.EditorAssetLibrary; sub=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); O=dict(a.split('=') for a in ARGS if '=' in a); c=eal.load_asset('/Game/Mangalore/People/MHC_'+O.get('name','Man')); i=c.internal_collection; d=i.default_instance; o=dict(slots=[str(s) for s in i.get_slot_names()])
for s in O.get('off','').split(','):
    if s:
        try: d.set_single_slot_selection(s,unreal.MetaHumanPaletteItemKey()); o[s]='off'
        except Exception as e: o[s]=str(e)[:200]
o['sel']=[str(q.selection.slot_name)+' '+str(q.selection.selected_item.export_text())[-90:] if hasattr(q,'selection') else str(q)[:200] for q in d.get_slot_selection_data()]
eal.save_loaded_asset(c,False); json.dumps(o)
