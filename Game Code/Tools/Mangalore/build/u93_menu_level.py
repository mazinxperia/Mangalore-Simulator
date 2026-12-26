# Unreal: the tiny level the game starts in (black, only the menu), and the city with the new screen (BP_ScreenUI) instead of the old map drawing (BP_ScreenMG). ARGS: old = the old screen again
import unreal,json
eal=unreal.EditorAssetLibrary; les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); M='/Game/Mangalore/Maps/Menu'; U='/Game/Mangalore/UI/'; o={}
if eal.does_asset_exist(U+'BP_MenuRules'):
    if not eal.does_asset_exist(M): o['made']=les.new_level(M,False)
    else: les.load_level(M)
    w=ues.get_editor_world(); w.get_world_settings().set_editor_property('default_game_mode',eal.load_asset(U+'BP_MenuRules').generated_class()); o['saved']=les.save_current_level(); o['rules']=w.get_world_settings().get_editor_property('default_game_mode').get_name()
g=eal.load_asset('/Game/Mangalore/Player/BP_GameMG'); h=eal.load_asset(U+'BP_ScreenUI' if 'old' not in ARGS and eal.does_asset_exist(U+'BP_ScreenUI') else '/Game/Mangalore/Player/BP_ScreenMG'); unreal.get_default_object(g.generated_class()).set_editor_property('hud_class',h.generated_class())
await call_tool('BlueprintToolsets.BlueprintToolset.CompileBlueprint',blueprint=g); eal.save_loaded_asset(g,False); o['screen']=unreal.get_default_object(g.generated_class()).get_editor_property('hud_class').get_name(); json.dumps(o)
