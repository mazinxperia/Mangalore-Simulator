# Unreal: grass that grows by itself on the whole landscape near the player (landscape grass types). Pieces from a67_grass_patches.py, places from a66_grass_field.py (distance to roads, houses, rails, water) and from the ground surface itself (no grass on bare soil and paving). The weight is a distance: 1/3 = the edge, 1/2 = one metre away; every kind has its own smallest value, so big pieces stay off roads and houses.
# Order: u87_free_surfaces.py files <plants>; u2_import.py grass_patches folder=Grass df=0 coll=none cards=0; then this; then u6_mat_ground.py M_MG_Ground (puts the output into the ground surface). ARGS: density=1.0 far=1.0
import unreal,json
O=dict(a.split('=') for a in ARGS if '=' in a); K,FR=float(O.get('density',1)),float(O.get('far',1)); eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); B='/Game/Mangalore'; D=B+'/Grass'; R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); o={}
T=B+'/Textures/T_MG_GrassField'
if not eal.does_asset_exist(T) or 'field' in ARGS: t=unreal.AssetImportTask(); t.filename=R+'SourceFiles/Mangalore/tex/T_MG_GrassField.png'; t.destination_path=B+'/Textures'; t.destination_name='T_MG_GrassField'; t.automated=True; t.replace_existing=True; at.import_asset_tasks([t]); x=eal.load_asset(T); [x.set_editor_property(k,v) for k,v in dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_ALPHA,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP,max_texture_size=8192).items()]; eal.save_loaded_asset(x,False)
x=eal.load_asset(T)      # always the sharp picture: with streaming the weeds stood on the roads
if not x.get_editor_property('never_stream'): x.set_editor_property('never_stream',True); x.set_editor_property('mip_gen_settings',unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS); eal.save_loaded_asset(x,False)
def F(v): q=unreal.PerPlatformFloat(); q.set_editor_property('default',float(v)); return q
def I(v): q=unreal.PerPlatformInt(); q.set_editor_property('default',int(v)); return q
def iv(a,b): q=unreal.FloatInterval(); q.set_editor_property('min',a); q.set_editor_property('max',b); return q
#           pieces                              copies on 10 x 10 m, seen to (m), smallest and biggest weight, size
KIND=dict(Meadow=[(['Meadow_0','Meadow_1','Meadow_2'],56.,52.,.47,1.01,1.15,1.9)],Rough=[(['Rough_0','Rough_1','Rough_2'],46.,60.,.48,1.01,1.15,2.0)],Short=[(['Short_0','Short_1'],60.,42.,.46,1.01,1.0,1.6)],Dry=[(['Dry_0','Dry_1'],46.,45.,.47,1.01,1.0,1.8)],Edge=[(['Edge_0','Edge_1','Edge_2','Edge_3','Edge_4','Edge_5'],330.,26.,.375,.56,.9,2.1)],
  Bush=[(['Free/bush_broadleaf_a','Free/bush_broadleaf_b','Free/bush_broadleaf_c','Free/bush_roundleaf_a','Free/bush_roundleaf_b','Free/bush_roundleaf_c'],4.2,95.,.52,1.01,.75,1.75)],Leaves=[(['Free/leaf_litter_pile'],7.,42.,.50,1.01,.35,.70),(['Free/branch_dry_a','Free/branch_dry_b','Free/branch_dry_c'],5.,28.,.45,1.01,.7,1.5)])
for n,L in KIND.items():
    p=f'{D}/GT_{n}'; g=eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset('GT_'+n,D,unreal.LandscapeGrassType,None); V=[]
    for names,den,far,a,b,s0,s1 in L:
        for m in names:
            q=unreal.GrassVariety(); me=eal.load_asset(f'{B}/Meshes/Grass/SM_G_{m}' if '/' not in m else f'{B}/Meshes/{m}'); flat='litter' in m; me or o.setdefault('missing',[]).append(m)
            for k,v in dict(grass_mesh=me,grass_density=F(den*K/len(names)),use_grid=True,placement_jitter=1.,start_cull_distance=I(far*FR*78),end_cull_distance=I(far*FR*100),allowed_density_range=iv(a,b),scaling=unreal.GrassScaling.FREE if flat else unreal.GrassScaling.UNIFORM,scale_x=iv(s0,s1),scale_y=iv(s0,s1),scale_z=iv(.07,.13) if flat else iv(1.,1.),random_rotation=True,align_to_surface=True,cast_dynamic_shadow=True,cast_contact_shadow=False,affect_distance_field_lighting=False,instance_world_position_offset_disable_distance=2000,shadow_cache_invalidation_behavior=unreal.ShadowCacheInvalidationBehavior.STATIC,receives_decals=False,use_landscape_lightmap=False).items():
                try: q.set_editor_property(k,v)
                except Exception as e: o[k]=str(e)[:90]
            V.append(q)
    g.set_editor_property('grass_varieties',V); g.set_editor_property('enable_density_scaling',True); eal.save_loaded_asset(g,False); o[n]=len(V)
json.dumps(o)
