# Unreal: the people who walk through the streets (PEOPLE_MG_*, BP_Person) become the new town people: own clothes, face, hair, recorded walk. They still sleep when you are far away. ARGS: none. Run after u16_people.py
import unreal,json,ast
B='/Game/Mangalore'; eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); X=eal.load_asset('/Game/NorthernSky/Blueprints/BP_Person'); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary; BT='BlueprintToolsets.BlueprintToolset.'; DS='BlueprintToolsets.BlueprintDslToolset.'; log=[]; n=0
def comps(): return {str(SF.get_variable_name(SF.get_data(h))):h for h in sds.k2_gather_subobject_data_for_blueprint(X)}
C=comps(); mesh=next(k for k,h in C.items() if isinstance(SF.get_object(SF.get_data(h)),unreal.SkeletalMeshComponent) and k!='Face')
for nme,cl,pa in(('Face',unreal.SkeletalMeshComponent,mesh),('Hair',unreal.GroomComponent,'Face'),('Brows',unreal.GroomComponent,'Face'),('Beard',unreal.GroomComponent,'Face'),('Must',unreal.GroomComponent,'Face')):
    if nme in C: continue
    p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',C[pa]); p.set_editor_property('new_class',cl); p.set_editor_property('blueprint_context',X); h,e=sds.add_new_subobject(p); sds.rename_subobject(h,unreal.Text(nme)); C=comps()
f=SF.get_object(SF.get_data(C['Face'])); f.set_collision_profile_name('NoCollision'); f.set_editor_property('disable_post_process_blueprint',True)
r=await call_tool(DS+'Read',assetPath=X.get_path_name()); src=str(r)
if src.startswith('{'):
    try: src=json.loads(src)['returnValue']
    except Exception: src=ast.literal_eval(src)['returnValue']
if 'SetLeaderPoseComponent' not in src:
    i=src.index('(event `self.ReceiveBeginPlay`'); j=src.index('\n',i); d=0
    for k,ch in enumerate(src[i:]):
        d+=(ch=='(')-(ch==')')
        if d==0: end=i+k+1; break
    ev=src[i:end]; ev=ev[:-1]+'\n  (if (`KismetSystemLibrary.IsValid` (`SkeletalMeshComponent.GetSkeletalMeshAsset` :`self` (`self.Face`)))\n    (`SkinnedMeshComponent.SetLeaderPoseComponent` :`self` (`self.Face`) :`NewLeaderBoneComponent` (`self.Mesh`) :`bForceUpdate` true)))'
    try: await call_tool(DS+'Write',assetPath=X.get_path_name(),dsl=ev)
    except Exception as e: log.append('write '+str(e)[:900])
try: await call_tool(BT+'CompileBlueprint',blueprint=X)
except Exception as e: log.append('compile '+str(e)[:600])
eal.save_loaded_asset(X,False); abp=eal.load_asset(B+'/People/Anims/ABP_Man').generated_class(); IDS=['P2','P4','P5','P6','P8','P3','P1','P7','P2','P5','P4','P6']; have={}
for p in set(IDS):
    H=f'{B}/People/MHC_{p}'
    if not eal.does_asset_exist(f'{B}/People/Clothes/SK_{p}'): continue
    G=[x.split('.')[-1] for x in eal.list_assets(H+'/Grooms',recursive=False)] if eal.does_directory_exist(H+'/Grooms') else []; g=lambda pre:next(((eal.load_asset(f'{H}/Grooms/{x}'),eal.load_asset(f'{H}/Grooms/{x}_Binding')) for x in G if x.startswith(pre) and x+'_Binding' in G),None); have[p]=(eal.load_asset(f'{B}/People/Clothes/SK_{p}'),eal.load_asset(f'{H}/Face/SKM_MHC_{p}_FaceMesh'),dict(Hair=g('Hair_'),Brows=g('Eyebrows_'),Beard=g('Beard_'),Must=g('Mustache_')))
for a in eas.get_all_level_actors():
    l=a.get_actor_label()
    if not l.startswith('PEOPLE_MG'): continue
    p=[q for q in IDS if q in have][n%len([q for q in IDS if q in have])]; bd,fc,gr=have[p]; m=a.get_editor_property('mesh'); m.set_editor_property('override_materials',[]); m.set_skeletal_mesh_asset(bd); m.set_editor_property('anim_class',abp); m.set_editor_property('relative_scale3d',unreal.Vector(1,1,1)); m.set_custom_primitive_data_float(0,(n*.6180339)%1.); m.set_editor_property('ld_max_draw_distance',11000.)
    for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
        if c.get_name().startswith('Face'): c.set_skeletal_mesh_asset(fc); c.set_editor_property('ld_max_draw_distance',9000.)
    for c in a.get_components_by_class(unreal.GroomComponent):
        q=gr.get(next((k for k in gr if c.get_name().startswith(k)),''))
        if q: c.set_groom_asset(q[0]); c.set_binding_asset(q[1])
        c.set_editor_property('ld_max_draw_distance',4500.)
    a.get_editor_property('character_movement').set_editor_property('max_walk_speed',62. if p in('P3','P7') else 100.+(n*37)%28); n+=1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(log=log,walkers=n,kinds=sorted(have)))
