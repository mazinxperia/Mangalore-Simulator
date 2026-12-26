# Unreal: the small first game (PLAY ONLY NORTHERNSKY) gets the new screen with menus too (BP_ScreenUI). ARGS: old = the first screen again
import unreal,json
eal=unreal.EditorAssetLibrary; g=eal.load_asset('/Game/NorthernSky/Player/BP_Game'); d=unreal.get_default_object(g.generated_class()); was=d.get_editor_property('hud_class'); h=eal.load_asset('/Game/NorthernSky/Player/BP_Screen' if 'old' in ARGS else '/Game/Mangalore/UI/BP_ScreenUI'); d.set_editor_property('hud_class',h.generated_class())
await call_tool('BlueprintToolsets.BlueprintToolset.CompileBlueprint',blueprint=g); eal.save_loaded_asset(g,False); json.dumps(dict(was=str(was.get_name()) if was else None,now=unreal.get_default_object(g.generated_class()).get_editor_property('hud_class').get_name()))
