# Unreal: Blender's film look (AgX, Very High Contrast) on all three camera looks, softer sun with more bounced light. The table T_WB_FilmLook comes from Blender/scripts/make_film_look.py and needs exactly these film numbers.
import unreal,json
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); P='/Game/Mangalore/Textures/Walls'; N='T_WB_FilmLook'; o={}
if 'again' in ARGS or not eal.does_asset_exist(f'{P}/{N}'):
    t=unreal.AssetImportTask(); t.filename='C:/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/Free Models/Walls made in Blender/'+N+'.png'; t.destination_path=P; t.destination_name=N; t.automated=True; t.replace_existing=True; at.import_asset_tasks([t]); x=eal.load_asset(f'{P}/{N}')
    for k,v in dict(srgb=False,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,compression_settings=unreal.TextureCompressionSettings.TC_EDITOR_ICON,lod_group=unreal.TextureGroup.TEXTUREGROUP_COLOR_LOOKUP_TABLE,filter=unreal.TextureFilter.TF_BILINEAR,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP,never_stream=True).items(): x.set_editor_property(k,v)
    eal.save_loaded_asset(x,False)
L=eal.load_asset(f'{P}/{N}'); V=unreal.Vector4; F=dict(film_slope=.62,film_toe=.30,film_shoulder=.20,film_black_clip=0.,film_white_clip=0.,blue_correction=0.,expand_gamut=0.,tone_curve_amount=1.,color_grading_lut=L,color_grading_intensity=1.,color_contrast=V(1,1,1,1),color_contrast_shadows=V(1,1,1,1),color_contrast_midtones=V(1,1,1,1),color_contrast_highlights=V(1,1,1,1),color_gain=V(1,1,1,1),color_gain_shadows=V(1,1,1,1),color_gain_midtones=V(1,1,1,1),color_gain_highlights=V(1,1,1,1),color_gamma=V(1,1,1,1),color_offset=V(0,0,0,0),color_saturation=V(1.06,1.06,1.06,1),color_saturation_shadows=V(1,1,1,1),color_saturation_midtones=V(1,1,1,1),color_saturation_highlights=V(1,1,1,1),local_exposure_highlight_contrast_scale=.80,local_exposure_shadow_contrast_scale=.74,lumen_skylight_leaking=.035,lumen_full_skylight_leaking_distance=500.,local_exposure_detail_strength=1.08,white_temp=6500.,white_tint=0.)
for a in eas.get_all_level_actors():
    n=a.get_actor_label()
    if isinstance(a,unreal.PostProcessVolume) and n.startswith('SKY_'):
        s=a.get_editor_property('settings')
        for k,v in F.items():
            try: s.set_editor_property('override_'+k,True); s.set_editor_property(k,v)
            except Exception as e: o[k]=str(e)[:70]
        a.set_editor_property('settings',s); o[n]='film look'
    if isinstance(a,unreal.DirectionalLight): c=a.light_component; c.set_editor_property('indirect_lighting_intensity',2.); c.set_editor_property('light_source_angle',.85); o[n]='softer, more bounce'
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(o)
