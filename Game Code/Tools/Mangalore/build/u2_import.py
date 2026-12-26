# Unreal: bring in .glb files of the Mangalore build, many meshes at the same time. Materials are found by their name. ARGS: file names without .glb, options: folder=Roads nanite=1 fall=0.3 coll=complex|none df=0|1 fulluv=0|1 cards=12
import unreal,json,asyncio,time,os
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); B='/Game/Mangalore'; eal=unreal.EditorAssetLibrary; O=dict(a.split('=',1) for a in ARGS if '=' in a); FS=[a for a in ARGS if '=' not in a and a!='anylevel']; t0=time.time()
fold=O.get('folder','Misc'); fall=float(O.get('fall','1')); nan=O.get('nanite','1')=='1'; coll=O.get('coll','complex'); df=O.get('df','1')=='1'; LOG=R+'Saved/mg_import.log'
pipe=unreal.InterchangeGenericAssetsPipeline(); mp=pipe.get_editor_property('mesh_pipeline'); ma=pipe.get_editor_property('material_pipeline'); cm=pipe.get_editor_property('common_meshes_properties'); bad=[]
def S(o,**k):
    for a,b in k.items():
        try: o.set_editor_property(a,b)
        except Exception as e: bad.append(a+': '+str(e)[:80])
S(pipe,use_source_name_for_asset=False,asset_type_sub_folders=False,scene_name_sub_folder=False)
S(mp,import_static_meshes=True,import_skeletal_meshes=False,build_nanite=nan,nanite_triangle_threshold=0,collision=False,generate_lightmap_u_vs=False,build_reversed_index_buffer=False,distance_field_resolution_scale=float(O.get('dfscale','1')) if df else 0.,max_lumen_mesh_cards=int(O.get('cards','12')),generate_distance_field_as_if_two_sided=O.get('two','0')=='1')
S(cm,recompute_normals=False,recompute_tangents=True,remove_degenerates=False,use_full_precision_u_vs=O.get('fulluv','0')=='1')
S(ma,import_materials=True,search_location=unreal.InterchangeMaterialSearchLocation.ALL_ASSETS,create_new_materials=False,reuse_existing_materials=True)
S(ma.get_editor_property('texture_pipeline'),import_textures=False)
# (no change of Unreal's own defaults here: on 23 Dec 2026 that spread to every loaded mesh and 2,600 files were saved again)
mgr=unreal.InterchangeManager.get_interchange_manager_scripted(); out={}; LS_=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); EM='/Game/Mangalore/Maps/Empty'
if 'stay' not in O:
    if not eal.does_asset_exist(EM): LS_.new_level(EM,False)
    elif unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]!=EM: LS_.save_current_level(); LS_.load_level(EM)
    unreal.SystemLibrary.collect_garbage(); await asyncio.sleep(.2)
try:
    for g in FS:
        f=f'{B}/Meshes/{fold}'; before=set(eal.list_assets(f,recursive=True)) if eal.does_directory_exist(f) else set(); p=unreal.ImportAssetParameters(); p.set_editor_property('is_automated',True); p.set_editor_property('replace_existing',True); p.set_editor_property('override_pipelines',[unreal.SoftObjectPath(pipe.get_path_name())]); t1=time.time()
        ok=mgr.import_asset(f,mgr.create_source_data(R+f'SourceFiles/Mangalore/glb/{g}.glb'),p); await asyncio.sleep(0); now=set(eal.list_assets(f,recursive=True)); n=0; miss={}; info=''; odd=[]
        names=sorted(now-before if now-before else now); n=len(names)-2 if len(names)>2 else 0
        for a in names[:2]:
            m=eal.load_asset(a)
            if not isinstance(m,unreal.StaticMesh): odd.append(a.split('.')[-1]); continue
            n+=1
            if True:
                for s in m.get_editor_property('static_materials'):
                    mi=s.get_editor_property('material_interface'); miss[str(s.material_slot_name)]=mi.get_name() if mi else None
                q=m.get_editor_property('nanite_settings'); info=f"{m.get_name()} nanite {m.get_num_nanite_triangles()} fall {m.get_num_triangles(0)} {q.get_editor_property('fallback_percent_triangles')} coll {m.get_editor_property('body_setup').get_editor_property('collision_trace_flag') if m.get_editor_property('body_setup') else None}"
        eal.save_directory(f,only_if_is_dirty=True,recursive=True); m=None; unreal.SystemLibrary.collect_garbage(); await asyncio.sleep(.1); out[g]=dict(ok=bool(ok),n=n,secs=round(time.time()-t1),mats=miss,info=info,odd=odd[:4]); open(LOG,'a').write(f'FILE {g} n={n} {time.time()-t1:.0f}s total {time.time()-t0:.0f}s\n'); await asyncio.sleep(0)
finally: pass
json.dumps(dict(out=out,bad=bad,secs=round(time.time()-t0)))
