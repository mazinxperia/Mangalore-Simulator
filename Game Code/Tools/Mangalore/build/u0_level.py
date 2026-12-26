# Unreal: open the Mangalore level (first time: a copy of the NorthernSky level without the old far city). ARGS: anylevel [new]
import unreal,json,asyncio
eal=unreal.EditorAssetLibrary; les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); LV='/Game/Mangalore/Maps/Mangalore'; made=False
unreal.SystemLibrary.execute_console_command(None,'grass.Enable 0')      # the editor would work out the grass of the whole city (30 GB); the game does it only near the player
if not eal.does_asset_exist(LV): les.save_current_level(); made=bool(eal.duplicate_asset('/Game/NorthernSky/Maps/NorthernSky',LV)); eal.save_asset(LV,False)
if ues.get_editor_world().get_path_name().split('.')[0]!=LV: les.load_level(LV)
await asyncio.sleep(1); gone=0
if made or 'new' in ARGS:
    for a in list(eas.get_all_level_actors()):
        n=a.get_actor_label()
        if n.startswith(('NSC_City_Land','NSC_City_Roads','NSC_City_Houses','NSC_City_Poles','NSC_City_Trees','NSC_Trees_','NSC_Extras')) or n=='GAME_Invisible Walls': eas.destroy_actor(a); gone+=1
    les.save_current_level()
w=ues.get_editor_world(); json.dumps(dict(level=w.get_path_name(),made=made,removed=gone,actors=len(eas.get_all_level_actors())))
