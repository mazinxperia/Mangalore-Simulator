"""Copies the surface pictures we need (smaller) into SourceFiles/Textures and writes SourceFiles/Layout/materials.json"""
import sys,json,os,re
sys.path.insert(0,sys.argv[2]); import numpy as np
from PIL import Image,ImageFilter
ROOT=sys.argv[1]; BL=sys.argv[3]; T=BL+'/assets/polyhaven/textures/'; O=ROOT+'/SourceFiles/Textures/'; inv=json.load(open(ROOT+'/SourceFiles/Layout/inventory.json'))
BIG={'plastered_wall_04','dirty_concrete','grass_concrete_pavement','marble_01','brick_pavement_02','leafy_grass','granite_tile','asphalt_04','red_dirt_mud_01'}
SETS=['plastered_wall_04','dirty_concrete','granite_tile','marble_01','weathered_brown_planks','walnut_veneer_02','dark_wood','oak_veneer_01','laminate_floor_02','concrete_wall_008','concrete_pavement_02','concrete_pavement_03','brick_pavement_02','grass_concrete_pavement','leafy_grass','brown_mud_leaves_01','rusty_painted_metal','corrugated_iron_02','rough_linen','cotton_jersey','brown_leather','velour_velvet','poly_wool_herringbone','dirty_carpet','worn_mossy_plasterwall','asphalt_04','clay_roof_tiles_02','red_dirt_mud_01']
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); MEAN={}
for s in SETS:
    d=T+s+'/'
    if not os.path.isdir(d): print('missing',s); continue
    n=2048 if s in BIG else 1024
    for k,o in(('Diffuse','D'),('nor_gl','N'),('Rough','R')):
        f=f'{d}{s}_{k}_2k.jpg'
        if not os.path.exists(f): print('no',f); continue
        i=Image.open(f); i=i.convert('L' if o=='R' else 'RGB').resize((n if o!='R' else 1024,)*2,Image.LANCZOS)
        if o=='D': MEAN[s]=[round(float(v),4) for v in lin(np.asarray(i,np.float32)[::7,::7].reshape(-1,3)/255).mean(0)]
        i.save(f'{O}T_{s}_{o}.png')
# soft noise for large shade changes and rain streaks (tiles without a seam)
def tn(n,beta,seed): r=np.random.default_rng(seed); f=np.fft.fftfreq(n); k=np.hypot(*np.meshgrid(f,f)); k[0,0]=1; a=np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*k**(-beta/2))); a=(a-a.mean())/a.std(); return np.clip(a*.18+.5,0,1)
Image.fromarray((np.stack([tn(512,2.4,1),tn(512,1.5,2),tn(512,3.2,3)],2)*255).astype(np.uint8)).save(O+'T_NSC_Noise.png')
pal=np.array(json.load(open(ROOT+'/SourceFiles/Layout/goods_palette.json')))[:,:3] if os.path.exists(ROOT+'/SourceFiles/Layout/goods_palette.json') else np.ones((1,3)); enc=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,0)**(1/2.4)-.055); im=np.zeros((4,64,3)); im[:,:len(pal)]=enc(pal); Image.fromarray((im*255).clip(0,255).astype(np.uint8)).save(O+'T_ShopGoods.png')
def row(name,cols): im=np.repeat(np.repeat(np.array(cols,np.uint8)[None],4,0),max(1,64//len(cols)),1); Image.fromarray(im).save(O+name)
row('T_Curtains.png',[(226,216,196),(206,190,164),(178,152,120),(232,228,220),(150,120,96),(196,176,160),(128,70,60),(128,138,150)]); row('T_Laundry.png',[(196,42,44),(236,236,232),(38,80,150),(222,178,52),(60,130,96),(220,120,150),(70,70,80),(140,190,214)])
# ------------------------------------------------------------------ materials
M=inv['materials']; use={m for o in inv['objects'] if o['t']=='MESH' and ('/TOWER' in o['c'] or '/2 COMPOUND' in o['c']) for m in o['mats']}
L=lambda *c:[round(float(v),4) for v in lin(np.array(c,float)/255)]
OV={ # surfaces whose colour sits deep inside the Blender nodes: name -> (colour, picture, size, extra)
'Bench Stone':((206,200,186),'granite_tile',1.1,{}),'Bench Timber':((122,58,42),'weathered_brown_planks',1.2,{}),'Club Tile Grey':((168,170,168),'granite_tile',1.6,{'joint':.6}),'Coping Stone':((196,182,150),'granite_tile',1.3,{}),'Core':((120,118,112),'dirty_concrete',3.,{}),'Concrete Plain':((186,180,168),'plastered_wall_04',2.6,{'grime':.3}),'Dark Metal':((46,54,60),'rusty_painted_metal',1.6,{'rough':.45,'metal':.4,'amount':.3}),'Deck Tile':((150,140,126),'granite_tile',1.6,{'joint':.6,'rough':.5}),'Deck Timber':((150,112,84),'weathered_brown_planks',2.,{}),
'Entrance Pavers':((190,164,140),'brick_pavement_02',1.9,{'amount':1.,'rough':.8}),'Grass Block Paving':(None,'grass_concrete_pavement',2.4,{'rough':.9}),'Granite':((74,72,72),'granite_tile',1.4,{'joint':.8,'rough':.28}),'Kerb Pink':((190,140,126),'dirty_concrete',2.,{}),'Louvre':((206,205,198),'plastered_wall_04',2.,{}),'Path Cream':((206,184,152),'dirty_concrete',2.8,{'grime':0}),'Path Terracotta':((178,112,90),'dirty_concrete',2.4,{}),'Pergola Steel':((74,88,98),'rusty_painted_metal',1.4,{'rough':.42,'metal':.4,'amount':.3}),'Planter Soil':((96,66,46),'brown_mud_leaves_01',1.7,{'amount':1.}),'Soil':((86,60,42),'brown_mud_leaves_01',1.4,{'amount':1.}),'Roof Tile':((196,174,140),'dirty_concrete',2.6,{'joint':.4}),'Rug Pattern':((112,118,130),'dirty_carpet',.9,{'amount':1.}),'Screen White':((240,238,232),'plastered_wall_04',2.,{'amount':.3,'rough':.5}),'Shaft Dark':((24,24,26),None,1,{}),'Slate Strip':((104,108,112),'granite_tile',1.4,{'joint':.6}),'Slate Tiles':((78,88,98),'concrete_wall_008',1.8,{'joint':.6,'joint2':.4,'rough':.4,'var':.28,'normal':1.}),'Terracotta':((168,88,56),None,1,{}),'Wood':((112,66,40),'walnut_veneer_02',1.1,{}),'Art Paper':((214,196,168),None,1,{}),'Art Teal':((40,96,104),None,1,{}),'Bath Tile Beige':((206,190,164),None,1,{'joint':.3,'rough':.18}),'Bath Tile White':((232,230,224),None,1,{'joint':.3,'rough':.1}),'Gym Floor':((150,110,72),'laminate_floor_02',2.2,{'rough':.35}),'Picture Grey':((120,120,118),'dirty_concrete',.5,{'amount':1.,'rough':.25}),'Squash Floor':((206,168,122),'oak_veneer_01',1.6,{'rough':.35}),'Stone Wall Beige':((196,176,146),'concrete_wall_008',1.6,{'joint':.5,'rough':.45}),'Vitrified Tile':((222,216,204),'marble_01',2.4,{'joint':.6,'rough':.08,'amount':.4}),'Room Tile':((214,206,192),None,1,{'joint':.6}),'Pool Mosaic':((30,74,150),None,1,{'joint':.05,'rough':.15,'var':.35,'jw':.004}),'Turf':((104,134,48),'leafy_grass',1.2,{'amount':.7}),'Lawn':((84,112,44),'leafy_grass',1.6,{'amount':.9}),'Green Roof':((86,104,46),'leafy_grass',1.8,{'amount':1.}),'Club Wood Floor':(None,'laminate_floor_02',2.2,{'rough':.34}),'Skating Concrete':((206,190,164),'concrete_pavement_03',2.6,{'rough':.6}),'Parking Floor':((150,148,142),'dirty_concrete',3.2,{'rough':.5}),'Parking Ceiling':((190,188,182),'concrete_wall_008',3.4,{}),
'Marble Cream':((226,208,172),'marble_01',2.2,{'joint':.8,'rough':.09,'amount':.6}),'Marble Dark Brown':((62,46,36),'marble_01',1.8,{'joint':.8,'rough':.1,'amount':.9}),'Stair Granite':((56,53,52),'granite_tile',1.,{'rough':.18}),'Shop Floor':((226,228,224),'marble_01',2.6,{'joint':.6,'rough':.1,'amount':.3}),'Tile Grey':((124,121,114),'granite_tile',1.5,{'joint':.6,'rough':.38}),'Roof Beige Tile':((206,180,142),'dirty_concrete',2.6,{'joint':.4,'rough':.72}),'Slat Wood':((48,39,33),'dark_wood',.9,{'rough':.42}),'Door Walnut':((76,48,33),'walnut_veneer_02',1.1,{'rough':.36}),'Corrugated Sheet':((168,172,172),'corrugated_iron_02',2.2,{'metal':.6,'rough':.5}),'Ramp Concrete':((158,132,122),'concrete_pavement_02',3.,{'rough':.85}),'Old Concrete':((158,150,138),'worn_mossy_plasterwall',3.4,{'grime':.5}),'Lobby Textured':((236,230,216),'plastered_wall_04',.9,{'normal':1.6,'amount':.3}),'Wallpaper Chevron':((206,198,184),'rough_linen',.5,{})}
EXT={'White Paint':.28,'Balcony White':.10,'Olive Paint':.3,'Red Paint':.10,'Sage Wall':.26,'Sage Canopy':.24,'Clubhouse White':.24,'Soffit':.1}
TILEALIAS={'leather_white':'brown_leather'}; NOTTEX=re.compile(r'^(bush|tree_small|ac1|Real|Part)')
GL={'Rail Glass':((168,206,196),.20,.04),'Window Glass':((40,52,54),.38,.03),'Frosted Glass':((176,196,192),.80,.35),'Cabinet Glass':((200,212,210),.12,.04),'Shower Glass':((190,214,210),.14,.04),'Net Blue':((64,158,226),.30,.9),'Net Dark':((34,44,62),.34,.9),'Net Roof':((58,152,226),.12,.9),'Fence Mesh':((120,132,118),.3,.6),'Canopy Sheet':((214,220,218),.62,.4),'Sheer Curtain':((236,232,222),.55,.9)}
STR={'Lamp Warm':9,'Lamp Neutral':9,'Lamp Cool':8,'Lamp TV':5,'LED Line':16,'Balcony Lamp':14,'Stair Lamp':14,'Corridor Lamp':60,'Tunnel Lamp':22,'LED Hexagon':14,'Lift Lamp':12,'Lift Digits':8,'Exit Lamp':4,'Shop LED':18,'Shop Sign Lit':6,'Letter Silver Lit':9,'Letter Blue Lit':12,'Sign Light':10,'Garden Lamp':28,'Street Lamp':30,'Pool Lamp':24,'Parking Lamp':16,'Club Light Panel':10,'Club Spot':30,'Gold Cove':5,'Home Cove':6,'Home LED':10,'Home Spot':30,'Bulb Amber':18,'Screen On':3,'Table Lamp Light':8}
R=[]
for m in sorted(use):
    if NOTTEX.match(m): continue
    x=M[m]; e=dict(name=m)
    if m in GL: c,a,r=GL[m]; e.update(type='glass',tint=L(*c),opacity=a,rough=r)
    elif m=='Pool Water': e.update(type='water')
    elif x.get('emit') and (m in STR): e.update(type='lamp',tint=x.get('base') or L(230,228,222),glow=x['emit'],strength=STR[m])
    elif m in('Curtain','Laundry'): e.update(type='cloth',picture='T_Curtains' if m=='Curtain' else 'T_Laundry')
    elif m=='Shop Goods': e.update(type='goods')
    elif m=='Rubber Waves': e.update(type='waves')
    elif m.startswith(('Leaf','Flower')): e.update(type='leaf',tint=x['avg'] or L(110,140,60))
    else:
        t=x['tex'][0] if x.get('tex') else (None,None); s=TILEALIAS.get(t[0],t[0]); sz=t[1] or 1.; am=.6; own=False; b=x.get('avg') or x.get('base') or x.get('mix6'); ex={}
        if m in OV: c,s,sz,ex=OV[m]; b=L(*c) if c else None; am=.7
        if b is None: own=True; am=1.
        e.update(type='surface',tint=b or [1,1,1],tex=s,size=sz,amount=ex.get('amount',am),own=own,rough=ex.get('rough',x.get('rough') if x.get('rough') is not None else .7),metal=ex.get('metal',x.get('metal') or 0),joint=ex.get('joint',0),joint2=ex.get('joint2',ex.get('joint',0)),jw=ex.get('jw',.0018 if ex.get('joint') else 0),var=ex.get('var',.05 if ex.get('joint') else 0),normal=ex.get('normal',.7),grime=ex.get('grime',EXT.get(m,0)))
        if s and s not in MEAN: print('no picture for',m,s); e['tex']=None
        if m in('Lift Steel',): e.update(rough=.28,metal=1)
    R.append(e)
json.dump(dict(materials=R,mean=MEAN),open(ROOT+'/SourceFiles/Layout/materials.json','w'),indent=0); import collections; print('materials',len(R),collections.Counter(e['type'] for e in R)); print('MB',round(sum(os.path.getsize(O+f) for f in os.listdir(O))/1e6))
