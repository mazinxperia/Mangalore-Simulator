"""Download free CC0 files from polyhaven.com into assets/polyhaven.  python scripts/get_polyhaven.py"""
import json,os,urllib.request,hashlib,concurrent.futures as F
R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets','polyhaven'); H={'User-Agent':'scene-asset-research/1.0'}
TEX='''asphalt_04 worn_asphalt aerial_asphalt_01 asphalt_02 red_laterite_soil_stones red_dirt_mud_01 leafy_grass sparse_grass forest_leaves_03 brown_mud_leaves_01 park_dirt dirt_aerial_02 aerial_grass_rock
 gravel_ground_01 plastered_wall_04 worn_mossy_plasterwall white_plaster_rough_02 painted_plaster_wall worn_plaster_wall damaged_plaster peeling_painted_wall blue_plaster_weathered yellow_plaster red_plaster_weathered white_rough_plaster
 concrete_wall_008 concrete_wall_006 clay_roof_tiles_02 clay_roof_tiles_03 roof_tiles_14 corrugated_iron_02 corrugated_iron_03 rusty_corrugated_iron concrete_pavement_02 concrete_pavement_03 brick_pavement_02 grass_concrete_pavement
 herringbone_pavement_02 granite_tile rusty_painted_metal dirty_concrete painted_metal_shutter palm_tree_bark bark_brown_02 weathered_brown_planks marble_01 square_tiles_02
 rough_linen velour_velvet cotton_jersey hessian_230 leather_white brown_leather dirty_carpet poly_wool_herringbone walnut_veneer_02 oak_veneer_01 dark_wood laminate_floor_02 laminate_floor_03 kitchen_wood'''.split()
MOD='''grass_medium_01 grass_medium_02 grass_bermuda_01 weed_plant_02 shrub_01 shrub_02 shrub_03 shrub_04 exterior_aircon_unit fern_02 nettle_plant periwinkle_plant dandelion_01 pachira_aquatica_01 potted_plant_01 potted_plant_02 potted_plant_04
 concrete_road_barrier_02 metal_trash_can jacaranda_tree tree_small_02 island_tree_02 calathea_orbifolia_01 anthurium_botany_01 dry_branches_medium_01 sofa_03 modern_arm_chair_01 modern_coffee_table_01 ceiling_fan stone_01 namaqualand_stones_01'''.split()
SKY={'kloofendal_48d_partly_cloudy_puresky':'8k','belfast_sunset_puresky':'8k','kloppenheim_06_puresky':'8k','qwantani_sunset_puresky':'8k','table_mountain_2_puresky':'4k','qwantani_dusk_2_puresky':'4k','evening_road_01_puresky':'8k','qwantani_moonrise_puresky':'4k','sunflowers_puresky':'8k'}
def info(k): return json.load(urllib.request.urlopen(urllib.request.Request('https://api.polyhaven.com/files/'+k,headers=H),timeout=40))
def get(f,p):
    if os.path.exists(p) and os.path.getsize(p)==f['size']: return 0
    os.makedirs(os.path.dirname(p),exist_ok=True); d=urllib.request.urlopen(urllib.request.Request(f['url'],headers=H),timeout=90).read(); assert hashlib.md5(d).hexdigest()==f['md5'],p; open(p,'wb').write(d); return len(d)
J=[]
with F.ThreadPoolExecutor(8) as ex:
    for k,d in zip(TEX,ex.map(info,TEX)):
        for n in('Diffuse','Rough','nor_gl','Displacement'):
            if n in d and '2k' in d[n]: J.append((d[n]['2k']['jpg'],f'{R}/textures/{k}/{k}_{n}_2k.jpg'))
    for k,d in zip(MOD,ex.map(info,MOD)):
        if 'blend' not in d: print('no model',k); continue
        b=d['blend']['1k']['blend']; J.append((b,f'{R}/models/{k}/{k}_1k.blend')); J+=[(f,f'{R}/models/{k}/{n}') for n,f in b.get('include',{}).items() if '..' not in n]
    for k,d in zip(SKY,ex.map(info,SKY)): J.append((d['hdri'][SKY[k]]['hdr'],f'{R}/hdri/{k}_{SKY[k]}.hdr'))
    print('files',len(J),'downloaded MB',round(sum(ex.map(lambda j:get(*j),J))/1e6))
