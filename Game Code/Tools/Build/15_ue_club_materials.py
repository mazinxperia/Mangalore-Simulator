# Unreal: surfaces of the clubhouse after the owner's videos (colours read by eye from the videos). Safe to run again.
import unreal,sys,importlib,json,os,asyncio
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Build')
import nsc_lib
importlib.reload(nsc_lib)
from nsc_lib import R,B,MM,mel,eal,at,tex,S_,V_,T_,LC,inst,imp
lin=lambda c:[(v/255/12.92 if v<=10 else ((v/255+.055)/1.055)**2.4) for v in c]; TD=B+'/Textures/Club'; F=[f[:-4] for f in os.listdir(R+'SourceFiles/Textures/Club') if f.endswith('.png')]; new=[(R+f'SourceFiles/Textures/Club/{f}.png','T_'+f) for f in F if not eal.does_asset_exist(f'{TD}/T_{f}') or 'again' in ARGS]
new and imp(new,TD)
for _,n in new: x=eal.load_asset(f'{TD}/{n}'); x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_DEFAULT); x.set_editor_property('srgb',True); eal.save_loaded_asset(x,False)
await asyncio.sleep(0)
SURF,LAMP,GLASS,ASSET=[eal.load_asset(f'{MM}/{n}') for n in('M_NSC_Surface','M_NSC_Lamp','M_NSC_Glass','M_NSC_Asset')]; clean=lambda s:s.replace(' ','_'); n=0
def surf(name,c,rough,tx_=None,size=2.,amount=.0,mean=None,**k):
    global_=None; i=inst('MI_'+clean(name),SURF,'Surfaces'); V_(i,'Tint',LC(lin(c))); S_(i,'Roughness',rough); S_(i,'Size',size); S_(i,'Amount',amount)
    if tx_: T_(i,'Picture',tex(tx_ if tx_.startswith('/') else f'T_{tx_}_D'))
    if tx_ and not tx_.startswith('/'): T_(i,'PictureNormal',tex(f'T_{tx_}_N')); T_(i,'PictureRough',tex(f'T_{tx_}_R'))
    if mean: V_(i,'MeanInverse',LC([1/v for v in mean]))
    for a,b in dict(dict(NormalStrength=.25,Joint=0,Joint2=0,JointWidth=0,TileVariation=0,Grime=0,Metal=0,Shine=.4),**k).items(): S_(i,a,float(b))
    eal.save_loaded_asset(i,False); return i
M=json.load(open(R+'SourceFiles/Layout/materials.json'))['mean']; P='plastered_wall_04'; pl=dict(tx_=P,size=2.6,mean=M[P])
L=[surf('Club Tile Grey',(112,107,99),.34,TD+'/T_ClubTile',2.4,.62,[.143,.133,.114],Joint=1.2,Joint2=.6,JointWidth=.0016,Shine=.45),
 surf('Club Orange',(166,68,34),.42,amount=.10,**pl),surf('Club Red Gloss',(146,44,28),.18,amount=.05,Shine=.55,**pl),surf('Club Blue Grey',(120,126,144),.50,amount=.12,**pl),surf('Club Cream',(226,206,152),.55,amount=.10,**pl),surf('Club Hall White',(230,226,218),.62,amount=.14,**pl),surf('Wainscot Dark',(84,94,97),.38,amount=.08,**pl),
 surf('Skirting Dark',(44,42,40),.35),surf('Stair Charcoal',(82,82,85),.48,'granite_tile',1.6,.35,M['granite_tile'],NormalStrength=.3),surf('Yoga Floor',(92,72,60),.26,'laminate_floor_02',2.2,.75,M['laminate_floor_02'],NormalStrength=.4),surf('Gym Floor',(204,166,130),.36,'laminate_floor_02',2.2,.42,M['laminate_floor_02'],NormalStrength=.2),surf('Squash Floor',(118,96,80),.42,'laminate_floor_02',1.8,.7,M['laminate_floor_02'],NormalStrength=.3),
 surf('Lift Marble',(196,172,142),.22,'marble_01',1.4,.55,M.get('marble_01')),surf('Column Brown',(112,84,70),.16,Shine=.55),surf('Gypsum Grid',(204,202,198),.8,amount=.2,Joint=.6,Joint2=.6,JointWidth=.012,**pl),surf('Wash Tile Cream',(214,198,172),.30,amount=.12,Joint=1.2,Joint2=.6,JointWidth=.0022,TileVariation=.03,**pl),surf('Cubicle Grey',(124,124,130),.42),surf('Counter Cream',(206,184,150),.30),
 surf('Machine Black',(56,58,60),.38),surf('Machine Grey',(120,122,120),.34,Metal=.5),surf('Pad Black',(38,38,40),.55),surf('TT Table Blue',(46,54,124),.32),surf('Foos Green',(44,122,66),.5),surf('Fan Green',(24,104,48),.30),surf('Cream Plastic',(232,226,208),.4),surf('Extinguisher Red',(190,24,24),.25),surf('Dumbbell Red',(176,30,30),.45),surf('Track Black',(14,14,15),.35)]
def glow(name,c,s): i=inst('MI_'+clean(name),LAMP,'Lamps'); V_(i,'Glow',LC(lin(c))); S_(i,'Strength',float(s)); eal.save_loaded_asset(i,False)
glow('Downlight',(255,240,220),14); glow('Panel Light',(255,248,238),7); glow('Cove Glow',(236,240,140),3.4); glow('Dome White',(228,226,190),.42)
def glass(name,c,o,e,r): i=inst('MI_'+clean(name),GLASS,'Glass'); V_(i,'Tint',LC(lin(c))); S_(i,'Opacity',o); S_(i,'EdgeOpacity',e); S_(i,'Roughness',r); eal.save_loaded_asset(i,False)
glass('Club Glass',(120,150,146),.10,.75,.03); glass('Club Frost',(206,216,214),.62,.9,.6)
for f in F:
    if f.startswith('Sign_'): i=inst('MI_'+f,ASSET,'Surfaces'); T_(i,'Picture',tex(f'{TD}/T_{f}')); S_(i,'UsePicture',1.); V_(i,'Tint',LC((1,1,1))); S_(i,'Roughness',.35); eal.save_loaded_asset(i,False); n+=1
json.dumps(dict(surfaces=len(L),signs=n,textures=len(new)))
