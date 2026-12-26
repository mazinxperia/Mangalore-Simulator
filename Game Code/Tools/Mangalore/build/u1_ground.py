# Unreal: the landscape (8129 x 8129, 1.25 m) from the height file. Safe to run again (heights are replaced). ARGS: [new] makes it again
import unreal,json,asyncio,time
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LS=unreal.get_editor_subsystem(unreal.LandscapeEditorSubsystem); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); eal=unreal.EditorAssetLibrary; t0=time.time()
L=[a for a in eas.get_all_level_actors() if isinstance(a,unreal.Landscape)]
if 'new' in ARGS: [eas.destroy_actor(a) for a in L]; L=[]
if not L:
    m=eal.load_asset('/Game/Mangalore/Materials/M_MG_Ground') if eal.does_asset_exist('/Game/Mangalore/Materials/M_MG_Ground') else None
    a=LS.create_landscape(unreal.Vector(0,0,0),unreal.Rotator(0,0,0),unreal.Vector(125,125,50),unreal.IntPoint(32,32),2,127,m); a.set_actor_label('MG_Ground'); a.set_folder_path('Mangalore/Ground')
else: a=L[0]
b=a.get_edit_layers(); n=str(b[0].get_layer_name()) if b else 'Layer'
await asyncio.sleep(.5); LS.import_heightmap_from_file(a,n,R+'SourceFiles/Mangalore/mangalore_height.r16')
for _ in range(20): await asyncio.sleep(.25)
o,e=a.get_actor_bounds(False); json.dumps(dict(layer=n,res=str(LS.get_landscape_resolution(a)),loc=str(a.get_actor_location()),bounds=[str(o),str(e)],secs=round(time.time()-t0,1)))
