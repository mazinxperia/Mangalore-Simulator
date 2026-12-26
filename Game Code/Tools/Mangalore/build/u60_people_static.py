# Unreal: turns a dressed person in a recorded pose into one light mesh, for the many copies in shops, at stalls and on platforms. ARGS: P1_stand P1_sit ... or P1 (all its poses). Needs an editor level (Empty is fine)
import unreal,json,asyncio
eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); B='/Game/Mangalore'; R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); SU,NA,ED,MA=unreal.GeometryScript_SceneUtils,unreal.GeometryScript_NewAssetUtils,unreal.GeometryScript_MeshEdits,unreal.GeometryScript_Materials; AU=unreal.GeometryScript_AssetUtils; ML=unreal.MathLibrary; V=unreal.Vector; out={}
POSE=dict(stand=('AN_Idle',2.),sit=('AN_SitStool',1.),hand=('AN_HandOver',1.35),talk=('AN_Talk',2.2),talk2=('AN_Talk',6.1)); ALL=[q['file'][3:] for q in json.load(open(R+'SourceFiles/Mangalore/inst/index.json'))['People']]; WANT=[n for a in ARGS if a!='anylevel' for n in ALL if n==a or n.startswith(a+'_')]
def flags(m):
    b=m.get_base_material() if m else None
    if not b or not b.get_path_name().startswith('/Game/'): return
    ch=False
    for k in('used_with_nanite','used_with_instanced_static_meshes','used_with_skeletal_mesh'):
        if not b.get_editor_property(k): b.set_editor_property(k,True); ch=True
    if ch: unreal.MaterialEditingLibrary.recompile_material(b); eal.save_loaded_asset(b,False)
def lod(i,t='RENDER_DATA'):
    o=unreal.GeometryScriptCopyMeshFromComponentOptions(); r=unreal.GeometryScriptMeshReadLOD(); r.set_editor_property('lod_type',getattr(unreal.GeometryScriptLODType,t)); r.set_editor_property('lod_index',i); o.set_editor_property('requested_lod',r); return o
for n in WANT:
    p,ps=n.split('_'); an,t=POSE[ps]; H=f'{B}/People/MHC_{p}'; body=eal.load_asset(f'{B}/People/Clothes/SK_{p}'); face=eal.load_asset(f'{H}/Face/SKM_MHC_{p}_FaceMesh'); log=[]
    if not body or not face: out[n]='missing body or face'; continue
    a=eas.spawn_actor_from_class(unreal.SkeletalMeshActor,V(0,0,0)); c=a.skeletal_mesh_component; c.set_skeletal_mesh_asset(body); f=eas.spawn_actor_from_class(unreal.SkeletalMeshActor,V(0,0,0)); d=f.skeletal_mesh_component; d.set_skeletal_mesh_asset(face); d.set_editor_property('disable_post_process_blueprint',True); await asyncio.sleep(.1)
    W=unreal.RelativeTransformSpace.RTS_WORLD; h0=c.get_socket_transform('head',W); q=eal.load_asset(f'{B}/People/Anims/{an}')
    for x in(c,d): x.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    c.override_animation_data(q,False,False,t,0.); c.set_update_animation_in_editor(True); d.set_leader_pose_component(c,True,False); d.set_update_animation_in_editor(True)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_set_viewport_realtime(True)
    for _ in range(40):
        await asyncio.sleep(.1)
        if (c.get_socket_transform('head',W).translation-h0.translation).length()>.3: await asyncio.sleep(.3); break
    h1=c.get_socket_transform('head',W); M=ML.compose_transforms(h0.inverse(),h1); log.append('head moved %.1f cm'%(h1.translation-h0.translation).length()); T=unreal.DynamicMesh(); mats=[]
    def grab(comp,o,keep=None):
        global mats
        m=unreal.DynamicMesh(); SU.copy_mesh_from_component(comp,m,o,True); L=list(comp.get_materials())
        if keep: [MA.delete_triangles_by_material_id(m,i,False) for i,x in enumerate(L) if not x or not any(k in x.get_name() for k in keep)]
        r=ED.append_mesh_with_materials(T,mats,m,L,unreal.Transform()); mats=list(next((x for x in (r if isinstance(r,tuple) else (r,)) if isinstance(x,(unreal.Array,list))),mats+L)); return m.get_triangle_count()
    log.append(grab(c,lod(0))); log.append(grab(d,lod(0),('Skin','EyeL','EyeR')))
    for g in eal.list_assets(H+'/Grooms',recursive=False) if eal.does_directory_exist(H+'/Grooms') else []:
        k=g.split('.')[-1]
        if 'CardsMesh_Group0_LOD' not in k: continue
        base=k.split('_CardsMesh')[0]; best=min((x.split('.')[-1] for x in eal.list_assets(H+'/Grooms',recursive=False) if x.split('.')[-1].startswith(base+'_CardsMesh_Group0_LOD')))
        if k!=best: continue
        s=eal.load_asset(g); m=unreal.DynamicMesh(); AU.copy_mesh_from_static_mesh_v2(s,m,unreal.GeometryScriptCopyMeshFromAssetOptions(),unreal.GeometryScriptMeshReadLOD()) if hasattr(AU,'copy_mesh_from_static_mesh_v2') else AU.copy_mesh_from_static_mesh(s,m,unreal.GeometryScriptCopyMeshFromAssetOptions(),unreal.GeometryScriptMeshReadLOD()); hm=next((eal.load_asset(x) for x in eal.list_assets(H+'/Grooms',recursive=False) if x.split('.')[-1].startswith('MI_WI_'+base) and 'Card' in x),None); r=ED.append_mesh_with_materials(T,mats,m,[hm or x.material_interface for x in s.static_materials],M); mats=list(next((x for x in (r if isinstance(r,tuple) else (r,)) if isinstance(x,(unreal.Array,list))),mats+[hm])); log.append(f'{base} {m.get_triangle_count()}')
    path=f'{B}/Meshes/People/SM_{n}'; o=unreal.GeometryScriptCreateNewStaticMeshAssetOptions(); o.set_editor_property('enable_nanite',True); o.set_editor_property('enable_collision',False); o.set_editor_property('enable_recompute_normals',False)
    if eal.does_asset_exist(path): eal.delete_asset(path)
    r=NA.create_new_static_mesh_asset_from_mesh(T,path,o); sm=eal.load_asset(path); L=[]
    for i,x in enumerate(mats): flags(x); s=unreal.StaticMaterial(); s.set_editor_property('material_interface',x); s.set_editor_property('material_slot_name',f'S{i}_{x.get_name() if x else "none"}'); L.append(s)
    sm.set_editor_property('static_materials',L); eal.save_loaded_asset(sm,False); b=sm.get_bounding_box(); eas.destroy_actor(a); eas.destroy_actor(f); out[n]=dict(tri=T.get_triangle_count(),parts=len(L),box=[round(b.min.z),round(b.max.z),round(b.max.x-b.min.x),round(b.max.y-b.min.y)],log=log); await asyncio.sleep(0)
json.dumps(out)
