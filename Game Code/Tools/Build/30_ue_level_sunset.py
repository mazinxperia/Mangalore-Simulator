# Unreal: the level and the evening: sky picture, low sun, soft sky light, golden haze, camera look. Safe to run again.
import unreal,math,asyncio
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); B='/Game/NorthernSky'; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); mel=unreal.MaterialEditingLibrary; les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LV=B+'/Maps/NorthernSky'
if not eal.does_asset_exist(LV): les.new_level(LV,False)
elif unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]!=LV: les.load_level(LV)
[eas.destroy_actor(a) for a in eas.get_all_level_actors() if a.get_actor_label().startswith('SKY_')]
t=unreal.AssetImportTask(); t.filename=R+'SourceFiles/Textures/Sky_Sunset.hdr'; t.destination_path=B+'/Textures/Sky'; t.destination_name='T_Sky_Sunset'; t.automated=True; t.replace_existing=True; at.import_asset_tasks([t]); sky=eal.load_asset(B+'/Textures/Sky/T_Sky_Sunset'); sky.set_editor_property('max_texture_size',2048); eal.save_loaded_asset(sky,False)
p=B+'/Materials/Main/M_NSC_Sky'; m=eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset('M_NSC_Sky',B+'/Materials/Main',unreal.Material,unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(m)
for k,v in dict(shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True,is_sky=True).items(): m.set_editor_property(k,v)
e=lambda c,**k:(lambda n:([n.set_editor_property(a,b) for a,b in k.items()],n)[1])(mel.create_material_expression(m,getattr(unreal,'MaterialExpression'+c)))
v=e('CameraVectorWS'); neg=e('Multiply',const_b=-1.); mel.connect_material_expressions(v,'',neg,'A'); s=e('TextureSampleParameterCube',parameter_name='Sky',texture=sky,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR); mel.connect_material_expressions(neg,'',s,'UVs' if 'UVs' in [str(x) for x in mel.get_material_expression_input_names(s)] else 'Coordinates'); q=e('ScalarParameter',parameter_name='Brightness',default_value=1.); x=e('Multiply'); mel.connect_material_expressions(s,'RGB',x,'A'); mel.connect_material_expressions(q,'',x,'B'); mel.connect_material_property(x,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR); mel.recompile_material(m); eal.save_loaded_asset(m,False)
def sp(c,n,loc=(0,0,0),rot=None): a=eas.spawn_actor_from_class(c,unreal.Vector(*loc),rot or unreal.Rotator(0,0,0)); a.set_actor_label('SKY_'+n); a.set_folder_path('Sky and Light'); return a
d=sp(unreal.StaticMeshActor,'Sunset Dome'); c=d.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(eal.load_asset('/Engine/BasicShapes/Sphere')); c.set_material(0,m); d.set_actor_scale3d(unreal.Vector(16000,16000,16000)); c.set_cast_shadow(False); c.set_collision_profile_name('NoCollision'); d.set_actor_enable_collision(False)
for k in('affect_distance_field_lighting','affect_dynamic_indirect_lighting'): c.set_editor_property(k,False)
az,el=math.radians(283),math.radians(3.2); to=unreal.Vector(math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)); su=sp(unreal.DirectionalLight,'Sun (almost gone)',(0,0,5000),unreal.MathLibrary.make_rot_from_x(to*-1.)); l=su.light_component; l.set_mobility(unreal.ComponentMobility.MOVABLE)
for k,v in dict(intensity=2.6,light_color=unreal.Color(r=255,g=132,b=58),light_source_angle=1.6,atmosphere_sun_light=False,dynamic_shadow_distance_movable_light=20000.).items(): l.set_editor_property(k,v)
sl=sp(unreal.SkyLight,'Sky Light',(0,0,8000)).light_component; sl.set_mobility(unreal.ComponentMobility.MOVABLE)
for k,v in dict(source_type=unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP,cubemap=sky,intensity=1.65,cubemap_resolution=256,lower_hemisphere_is_black=True,lower_hemisphere_color=unreal.LinearColor(.05,.035,.03,1)).items(): sl.set_editor_property(k,v)
fg=sp(unreal.ExponentialHeightFog,'Evening Haze',(0,0,-2000)).component
for k,v in dict(fog_density=.0045,fog_height_falloff=.03,fog_max_opacity=.72,start_distance=6000.,fog_cutoff_distance=780000.,fog_inscattering_luminance=unreal.LinearColor(.30,.15,.09,1),directional_inscattering_luminance=unreal.LinearColor(.85,.34,.09,1),directional_inscattering_exponent=6.,directional_inscattering_start_distance=8000.).items():
    try: fg.set_editor_property(k,v)
    except Exception as x_: unreal.log_warning('fog '+k)
pp=sp(unreal.PostProcessVolume,'Camera Look'); pp.set_editor_property('unbound',True); st=pp.get_editor_property('settings')
for k,v in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL,auto_exposure_bias=0.55,auto_exposure_apply_physical_camera_exposure=False,bloom_intensity=.55,vignette_intensity=.22,motion_blur_amount=0.,film_slope=.9,color_saturation=unreal.Vector4(1.06,1.06,1.06,1),lumen_scene_lighting_quality=1.,lumen_final_gather_quality=1.,lumen_reflection_quality=1.).items():
    try: st.set_editor_property('override_'+k,True); st.set_editor_property(k,v)
    except Exception as x_: unreal.log_warning('pp '+k+str(x_)[:80])
pp.set_editor_property('settings',st); les.save_current_level(); f'level {LV}, actors {len(eas.get_all_level_actors())}, sky {sky.get_class().get_name()}'
