# Unreal: one more person for the streets, made from a base person: skin, eyes, body, hair, beard; asks Epic's service for bones and skin, builds and writes the body as .fbx for the clothes. ARGS: id=P1 base=Jorge u=.70 v=.80 h=168 fat=.6 hair=Hair_S_Casual beard= must= brow=Eyebrows_M_Natural grey=0 q=MEDIUM
import unreal,json,asyncio,time,re
eal=unreal.EditorAssetLibrary; sub=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); O=dict(a.split('=',1) for a in ARGS if '=' in a); n=O['id']; d='/Game/Mangalore/People/MHC_'+n; o={}; t0=time.time(); G='/MetaHumanCharacter/Optional/Grooms/Bindings/'; R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOGF=R+'Saved/Logs/NorthernSkyCity.log'
if not eal.does_asset_exist(d): eal.duplicate_asset('/MetaHumanCharacter/Optional/Presets/'+O['base'],d)
c=eal.load_asset(d)
if not sub.is_object_added_for_editing(c): sub.try_add_object_to_edit(c)
s=c.skin_settings; k=s.skin; k.u=float(O.get('u','.7')); k.v=float(O.get('v','.8')); s.skin=k; sub.commit_skin_settings(c,s)
e=c.eyes_settings
for q in('eye_left','eye_right'): x=e.get_editor_property(q); i=x.iris; i.primary_color_u=.30; i.primary_color_v=.93; i.secondary_color_u=.32; i.secondary_color_v=.86; x.iris=i; e.set_editor_property(q,x)
sub.commit_eyes_settings(c,e); B={str(q.name).lower().replace(' ','_'):q for q in sub.get_body_constraints(c)}
for a,b in(('height','h'),('fat','fat'),('muscularity','mus'),('waist','waist'),('hip','hip'),('chest','chest')):
    if b in O: B[a].is_active=True; B[a].target_measurement=float(O[b])
sub.set_body_constraints(c,list(B.values())); sub.commit_body_state(c); L=c.internal_collection; I=L.default_instance
for slot,key,fold in(('Hair','hair','Hair'),('Beard','beard','Beards'),('Mustache','must','Mustaches'),('Eyebrows','brow','Eyebrows'),('Outfits','',''),('Peachfuzz','','')):
    v=O.get(key,'') if key else ''
    if v: it=L.try_add_item_from_wardrobe_item(slot,eal.load_asset(f'{G}{fold}/WI_{v}')); I.set_single_slot_selection(slot,it)
    elif key!='brow': I.set_single_slot_selection(slot,unreal.MetaHumanPaletteItemKey())
try:
    sub.assemble_for_preview(c); gr=float(O.get('grey','0')); hit=0
    for p in I.get_instance_parameter_item_paths():
        for q in I.get_instance_parameters(item_path=p):
            m=str(q.name)
            if m in('Melanin','hairMelanin'): q.set_float(value=max(.02,.95-.93*gr)); hit+=1
            elif 'White' in m or 'white' in m: q.set_float(value=gr); hit+=1
    o['haircolour']=hit
except Exception as x: o['haircolour']=str(x)[:160]
def log_has(w,t): return any(w in l for l in open(LOGF,errors='ignore').read()[-60000:].split('\n') if t in l)
p=unreal.MetaHumanCharacterAutoRiggingRequestParams(); p.blocking=False; p.report_progress=False; p.rig_type=unreal.MetaHumanRigType.JOINTS_ONLY; sub.request_auto_rigging(c,p); t=unreal.MetaHumanCharacterTextureRequestParams()
for i in range(60):
    await asyncio.sleep(1.); tail=open(LOGF,errors='ignore').read()[-40000:]; a=tail.rfind('Requesting Auto-Rigging for MHC_'+n); b=tail.rfind('Auto-Rigging finished')
    if a>=0 and b>a: break
o['rig']=i; t.blocking=False; t.report_progress=False; sub.request_texture_sources(c,t)
for i in range(60):
    await asyncio.sleep(1.); tail=open(LOGF,errors='ignore').read()[-40000:]; a=tail.rfind('Requesting texture sources for MHC_'+n)
    if a>=0 and tail.find('body textures finished',a)>0 and tail.find('face textures finished',a)>0: break
o['tex']=i; o['can']=str(sub.can_build_meta_human(c)); eal.save_loaded_asset(c,False); o['secs']=round(time.time()-t0); json.dumps(o)
