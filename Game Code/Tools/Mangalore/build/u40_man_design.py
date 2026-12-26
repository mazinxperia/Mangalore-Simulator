# Unreal: the player's face and body, designed from one of Epic's invented base people (Mateo): darker warm skin, dark brown eyes, 176 cm, eyebrows, short beard. Asset /Game/Mangalore/People/MHC_Man
import unreal,json
eal=unreal.EditorAssetLibrary; sub=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); d='/Game/Mangalore/People/MHC_Man'; o={}
if not eal.does_asset_exist(d): eal.duplicate_asset('/MetaHumanCharacter/Optional/Presets/Mateo',d)
c=eal.load_asset(d); G='/MetaHumanCharacter/Optional/Grooms/Bindings/'
if not sub.is_object_added_for_editing(c): sub.try_add_object_to_edit(c)
try:
    s=c.skin_settings; k=s.skin; o['uv_before']=(round(k.u,3),round(k.v,3)); k.u=.72; k.v=.90; k.roughness=1.02; s.skin=k; sub.commit_skin_settings(c,s)
except Exception as e: o['skin']=str(e)[:200]
try:
    e=c.eyes_settings; o['eye']=e.export_text()[:260]
    for q in('eye_left','eye_right'):
        x=e.get_editor_property(q); i=x.iris; i.primary_color_u=.30; i.primary_color_v=.93; i.secondary_color_u=.32; i.secondary_color_v=.86; x.iris=i; e.set_editor_property(q,x)
    sub.commit_eyes_settings(c,e)
except Exception as x: o['eyes']=str(x)[:200]
try:
    B={str(q.name).lower().replace(' ','_'):q for q in sub.get_body_constraints(c)}; o['body']={n:round(q.target_measurement,1) for n,q in B.items()}
    B['height'].is_active=True; B['height'].target_measurement=176.; sub.set_body_constraints(c,list(B.values())); sub.commit_body_state(c)
except Exception as x: o['bodyerr']=str(x)[:200]
for slot,p in [a.split('=') for a in ARGS if '=' in a]:
    try: w=eal.load_asset(G+p); key=c.internal_collection.try_add_item_from_wardrobe_item(slot,w); c.internal_collection.default_instance.try_add_slot_selection(unreal.MetaHumanPipelineSlotSelection(slot_name=slot,selected_item=key)); o[slot]='on'
    except Exception as x: o[slot]=str(x)[:160]
eal.save_loaded_asset(c,False); json.dumps(o)
