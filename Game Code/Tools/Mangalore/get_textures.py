"""Free CC0 surfaces for the Mangalore map: polyhaven.com (checked with md5) and ambientcg.com. args: <folder Blender/assets>"""
import json,os,sys,urllib.request,hashlib,io,zipfile,concurrent.futures as F
A=sys.argv[1]; H={'User-Agent':'scene-asset-research/1.0'}
PH='''cracked_concrete damaged_concrete_floor concrete_floor_worn_001 concrete_floor_damaged_01 road_damaged road_damaged_clean red_mud_stones muddy_tracks brown_mud gravel_road interlocking_concrete_pavers concrete_pavers worn_patterned_pavers patterned_concrete_pavers
 coral_fort_wall_01 coral_fort_wall_02 large_red_bricks mossy_stone_wall old_stone_wall worn_corrugated_iron rusted_shutter worn_shutter worn_cracked_plaster plastered_wall_02 concrete_moss stacked_stone_wall terracotta_floor_tiles coast_sand_01 rock_pitted_mossy concrete_block_wall leaf_scattered_gravel clay_roof_tiles beige_wall_001 excavated_soil_wall slab_tiles'''.split()
AC='''Leaking002 Leaking006 Leaking007 Leaking009 Leaking010A ManholeCover005 ManholeCover008 ManholeCover009 AsphaltDamage001 ScatteredLeaves001 ScatteredLeaves003 ScatteredLeaves005 Smear001 SurfaceImperfections003 Moss002 Fence003'''.split()
def rd(u,t=120): return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=t).read()
def info(k): return json.loads(rd('https://api.polyhaven.com/files/'+k,40))
def get(j):
    f,p=j
    if os.path.exists(p) and os.path.getsize(p)==f['size']: return 0
    os.makedirs(os.path.dirname(p),exist_ok=True); d=rd(f['url']); assert hashlib.md5(d).hexdigest()==f['md5'],p; open(p,'wb').write(d); return len(d)
def acg(k):
    o=f'{A}/ambientcg/{k}'
    if os.path.isdir(o) and len(os.listdir(o))>1: return 0
    try: d=rd(f'https://ambientcg.com/get?file={k}_2K-JPG.zip')
    except Exception as e:
        try: d=rd(f'https://ambientcg.com/get?file={k}_2K-PNG.zip')
        except Exception as e2: print('no',k,str(e2)[:80],flush=True); return 0
    os.makedirs(o,exist_ok=True); z=zipfile.ZipFile(io.BytesIO(d))
    for n in z.namelist():
        b=os.path.basename(n)
        if b.lower().endswith(('.jpg','.png')) and 'NormalDX' not in b: open(f'{o}/{b}','wb').write(z.read(n))
    return len(d)
J=[]
with F.ThreadPoolExecutor(8) as ex:
    for k,d in zip(PH,ex.map(lambda k:(lambda:info(k))() ,PH)):
        for n in('Diffuse','Rough','nor_gl','Displacement','AO'):
            if n in d and '2k' in d[n]: J.append((d[n]['2k']['jpg'],f'{A}/polyhaven/textures/{k}/{k}_{n}_2k.jpg'))
    a=sum(ex.map(get,J)); print('polyhaven files',len(J),'MB',round(a/1e6),flush=True); b=sum(ex.map(acg,AC)); print('ambientcg MB',round(b/1e6),flush=True)
print('ALLDONE')
