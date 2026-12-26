# Unreal: the second coconut palm of the home had no picture on its trunk (plain grey, looked like plastic); coconuts were metal
import unreal,json
P='/Game/NorthernSky/Materials/Plants/'; mel=unreal.MaterialEditingLibrary; t=mel.get_material_instance_texture_parameter_value(unreal.load_asset(P+'MA_palm_a_Palm_Bark'),'Picture'); o=[]
for n in('MA_palm_b_MI_MWPalmTree_Bark_01','MA_palm_b_MI_MWPalmTree_Bark_02'):
    i=unreal.load_asset(P+n); mel.set_material_instance_texture_parameter_value(i,'Picture',t); mel.set_material_instance_scalar_parameter_value(i,'UsePicture',1.); mel.set_material_instance_scalar_parameter_value(i,'Roughness',.9); mel.set_material_instance_vector_parameter_value(i,'Tint',unreal.LinearColor(.92,.90,.86,1)); mel.update_material_instance(i); o.append(unreal.EditorAssetLibrary.save_loaded_asset(i,False))
i=unreal.load_asset(P+'MA_palm_a_Coconut'); mel.set_material_instance_scalar_parameter_value(i,'Metal',0.); mel.update_material_instance(i); o.append(unreal.EditorAssetLibrary.save_loaded_asset(i,False)); json.dumps(dict(saved=o,picture=t.get_name()))
