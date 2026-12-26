# Unreal: the moving town people side by side in the open level, to look at their hair (nothing is saved). ARGS: P5 P6 ... | off
import unreal,json
B='/Game/Mangalore'; eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); [eas.destroy_actor(a) for a in list(eas.get_all_level_actors()) if a.get_actor_label().startswith(('HAIR_','SHOW_0','SHOW_1','SHOW_2','SHOW_3','SHOW_4','SHOW_5','SHOW_6','SHOW_7'))]; o={}
L=[a for a in ARGS if a[0]=='P']; T=eal.load_asset(B+'/People/BP_Town') or eal.load_asset(B+'/Player/BP_Town')
for i,p in enumerate(L):
    H=f'{B}/People/MHC_{p}'; G=[x.split('.')[-1] for x in eal.list_assets(H+'/Grooms',recursive=False)]; f=lambda pre:next(((eal.load_asset(f'{H}/Grooms/{x}'),eal.load_asset(f'{H}/Grooms/{x}_Binding')) for x in G if x.startswith(pre) and x+'_Binding' in G),(None,None))
    a=eas.spawn_actor_from_class(T.generated_class(),unreal.Vector((i-(len(L)-1)/2)*70,3000,0)); a.set_actor_label('HAIR_'+p); A=[eal.load_asset(f'{B}/People/Clothes/SK_{p}'),eal.load_asset(f'{H}/Face/SKM_MHC_{p}_FaceMesh'),*f('Hair_'),*f('Eyebrows_'),*f('Beard_'),*f('Mustache_')]; a.call_method('Dress',tuple(A)); h,b=f('Hair_'); d={}
    for k in('hair_groups_lod','hair_groups_cards','hair_groups_meshes'):
        try: d[k]=len(h.get_editor_property(k))
        except Exception as e: d[k]=str(e)[:60]
    try: d['lods']=[[round(l.get_editor_property('screen_size'),3),str(l.get_editor_property('geometry_type')).split('.')[-1][:8],l.get_editor_property('visible')] for l in h.get_editor_property('hair_groups_lod')[0].get_editor_property('lo_ds')]
    except Exception as e: d['lods']=str(e)[:200]
    o[p]=d
json.dumps(o)
