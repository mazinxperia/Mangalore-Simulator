# Unreal: the lawn at home is no longer billiard green: darker, a little brown. Prints the old colour. ARGS: r,g,b (linear)
import unreal,json
eal=unreal.EditorAssetLibrary; mel=unreal.MaterialEditingLibrary; m=eal.load_asset('/Game/NorthernSky/Materials/Surfaces/MI_Lawn'); C=[float(v) for v in next((a for a in ARGS if ',' in a),'.085,.105,.032').split(',')]
o=[round(v,3) for v in mel.get_material_instance_vector_parameter_value(m,'Tint').to_tuple()]; mel.set_material_instance_vector_parameter_value(m,'Tint',unreal.LinearColor(*C)); mel.update_material_instance(m); eal.save_loaded_asset(m,False); json.dumps(dict(old=o,new=C))
