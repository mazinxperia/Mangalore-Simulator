# Unreal: puts the people of the town in the level (index group People from a53_people_places.py): light copies everywhere, moving people close to you (BP_PeopleGroup). ARGS: many=2 (moving people per kind)
import unreal,json,array,asyncio
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); D=R+'SourceFiles/Mangalore/inst/'; B='/Game/Mangalore'; eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary; O=dict(a.split('=') for a in ARGS if '=' in a); V,Q,T=unreal.Vector,unreal.Quat,unreal.Transform; gc=eal.load_asset(B+'/Player/BP_PeopleGroup').generated_class(); out={}; AN=dict(stand='AN_Idle',sit='AN_SitStool',hand='AN_HandOver',talk='AN_Talk',talk2='AN_Talk'); AN.update(phonel='AN_I_PhoneL',phoner='AN_I_PhoneR',folded='AN_I_Folded',pockets='AN_I_Pockets',behind='AN_I_Behind',old='AN_I_Old',umb='AN_I_Umbrella'); STILL=('phonel','phoner','umb')      # what they hold is part of the light copy, so these stay copies
def add(a,cls): h=sds.k2_gather_subobject_data_for_instance(a)[0]; p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',h); p.set_editor_property('new_class',cls); nh,_=sds.add_new_subobject(p); return SF.get_object(SF.get_data(nh))
[eas.destroy_actor(a) for a in list(eas.get_all_level_actors()) if a.get_actor_label().startswith(('MG_People_','MG_I_People_','MG_I_PeopleDry_','MG_I_PeopleRain_'))]      # one set only: never u10_instances People
J_=json.load(open(D+'index.json'))
for i,(g_,q) in enumerate([(g_,q) for g_ in('People','PeopleDry','PeopleRain') for q in J_.get(g_,[])]):
    n=q['file'][3:]; p,ps=n.split('_'); m=eal.load_asset(f'{B}/Meshes/People/SM_{n}') if eal.does_asset_exist(f'{B}/Meshes/People/SM_{n}') else None
    if not m: out[n]='no mesh'; continue
    a=eas.spawn_actor_from_class(gc,V(0,0,0)); a.set_actor_label(f'MG_People_{g_}_{n}'); a.set_editor_property('tags',dict(PeopleDry=['DryOnly'],PeopleRain=['RainOnly']).get(g_,[])); a.set_folder_path('Mangalore/People'); H=f'{B}/People/MHC_{p}'; w=10+q['cd']; b=array.array('f'); b.frombytes(open(D+q['file']+'.bin','rb').read())
    c=add(a,unreal.InstancedStaticMeshComponent); c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(m); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_editor_property('num_custom_data_floats',q['cd']); c.set_cull_distances(11000,15000); c.set_editor_property('affect_distance_field_lighting',False); c.set_editor_property('can_ever_affect_navigation',False)
    c.add_instances([T(V(b[o],b[o+1],b[o+2]),Q(b[o+3],b[o+4],b[o+5],b[o+6]).rotator(),V(1,1,1)) for o in range(0,len(b),w)],False,True); N=len(b)//w
    for k in range(N):
        for e in range(q['cd']): c.set_custom_data_value(k,e,b[k*w+10+e],k==N-1 and e==q['cd']-1)
    G=[x.split('.')[-1] for x in eal.list_assets(H+'/Grooms',recursive=False)] if eal.does_directory_exist(H+'/Grooms') else []; g=lambda pre:next((eal.load_asset(f'{H}/Grooms/{x}') for x in G if x.startswith(pre) and x+'_Binding' in G),None); bd=lambda pre:next((eal.load_asset(f'{H}/Grooms/{x}_Binding') for x in G if x.startswith(pre) and x+'_Binding' in G),None)
    P=dict(Radius=2300.,Many=0 if ps in STILL else int(O.get('many','2')),Acc=.02*i,Anim=eal.load_asset(f'{B}/People/Anims/{AN[ps]}'),BodyM=eal.load_asset(f'{B}/People/Clothes/SK_{p}'),FaceM=eal.load_asset(f'{H}/Face/SKM_MHC_{p}_FaceMesh'),H1=g('Hair_'),H2=bd('Hair_'),R1=g('Eyebrows_'),R2=bd('Eyebrows_'),D1=g('Beard_'),D2=bd('Beard_'),M1=g('Mustache_'),M2=bd('Mustache_'))
    for k,v in P.items():
        if v is not None: a.set_editor_property(k,v)
    out[g_+' '+n]=N; await asyncio.sleep(0)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(out)
