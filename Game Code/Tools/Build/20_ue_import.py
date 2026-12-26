# Unreal: bring in groups of shapes. ARGS = group names. Folder and look are set here, materials are matched by name.
import unreal,json,re,asyncio
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); B='/Game/NorthernSky'; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools()
FOLD=dict(Towers_Floors='Towers/Floors',Towers_Corners='Towers/Corners',Towers_Roof='Towers/Roof',Towers_Sign='Towers/Sign',Towers_Rooms='Towers/Rooms',Towers_Lights='Towers/Lights',Towers_Balcony='Towers/Balcony',Lobby='Lobby',Flat14='Flat14',Clubhouse='Clubhouse/Building',ClubRooms='Clubhouse/Rooms',Pool='Clubhouse/Pool',Plants='Plants/Simple',City_Land='City/Land',City_Roads='City/Roads',City_Highway='City/Highway',City_Houses='City/Houses',City_Poles='City/Poles',City_Shops='City/Shops',City_Trees='City/Trees',Extras='City/Extras',Game='Lobby/Moving'); GL=('Rail_Glass','Window_Glass','Frosted_Glass','Cabinet_Glass','Shower_Glass','Net_','Fence_Mesh','Pool_Water','Canopy_Sheet','Sheer_Curtain')
MI={}
for d in('City','Surfaces','Lamps','Glass','Plants'):
    for p in eal.list_assets(f'{B}/Materials/{d}'): MI[p.split('.')[-1]]=p.split('.')[0]
pipe=unreal.InterchangeGenericAssetsPipeline(); mp=pipe.get_editor_property('mesh_pipeline'); pipe.get_editor_property('material_pipeline').set_editor_property('import_materials',False)
for k,v in(('import_static_meshes',True),('combine_static_meshes',False),('build_nanite',True),('collision',False),('import_collision',False),('generate_lightmap_u_vs',False),('remove_degenerates',True)):
    try: mp.set_editor_property(k,v)
    except Exception as e: pass
mgr=unreal.InterchangeManager.get_interchange_manager_scripted(); out={}
for g in ARGS:
    f=f'{B}/'+FOLD.get(g,'Compound/'+g); p=unreal.ImportAssetParameters(); p.set_editor_property('is_automated',True); p.set_editor_property('replace_existing',True); p.set_editor_property('override_pipelines',[unreal.SoftObjectPath(pipe.get_path_name())])
    ok=mgr.import_asset(f,mgr.create_source_data(R+f'SourceFiles/Models/{g}.glb'),p); await asyncio.sleep(0); n=0; miss=set(); tri=0
    for a in eal.list_assets(f,recursive=True):
        m=eal.load_asset(a)
        if not isinstance(m,unreal.StaticMesh): continue
        nm=m.get_name(); q=f'{f}/{nm}'
        if a.split('.')[0]!=q: eal.does_asset_exist(q) and eal.delete_asset(q); eal.rename_asset(a.split('.')[0],q); m=eal.load_asset(q)
        sm=list(m.get_editor_property('static_materials')); glass=False       # list(): Unreal arrays give copies
        for s in sm:
            k=str(s.material_slot_name)
            if k in MI: s.set_editor_property('material_interface',eal.load_asset(MI[k])); glass|=any(x in k for x in GL)
            else: miss.add(k)
        m.set_editor_property('static_materials',sm)
        ns=m.get_editor_property('nanite_settings'); ns.set_editor_property('enabled',not glass); ns.set_editor_property('fallback_relative_error',0.); ns.set_editor_property('fallback_percent_triangles',1.); m.set_editor_property('nanite_settings',ns)
        bs=m.get_editor_property('body_setup'); bs and (bs.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE),bs.set_editor_property('double_sided_geometry',True)); tri+=m.get_num_triangles(0); eal.save_loaded_asset(m,False); n+=1
        if n%10==0: await asyncio.sleep(0)
    for d in eal.list_assets(f,recursive=True,include_folder=True):
        if d.endswith('/') and not eal.list_assets(d,recursive=True): eal.delete_directory(d)
    out[g]=dict(ok=bool(ok),shapes=n,triangles=tri,missing=sorted(miss)[:6])
json.dumps(out)
