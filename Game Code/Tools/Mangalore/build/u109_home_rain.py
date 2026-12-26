# Unreal: the NorthernSky home (towers, clubhouse, compound) gets the weather of the streets: wet in rain (dry under roofs), rain streaks and dark spots on what stands outside. Works on the one main surface M_NSC_Surface; number Outdoor per surface. ARGS: k=1
import unreal,sys,json,importlib
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import SM,Mat,NOISE,mel,eal
MP=unreal.MaterialProperty; o={}
class Old(Mat):
    def __init__(s,m): s.m=m; s.i=0; s.cache={}
for path in('/Game/NorthernSky/Materials/Main/M_NSC_Surface','/Game/NorthernSky/Materials/Main/M_NSC_Asset'):
    m=eal.load_asset(path); h=Old(m); g=lambda q:(mel.get_material_property_input_node(m,q),mel.get_material_property_input_node_output_name(m,q)); b,r=g(MP.MP_BASE_COLOR),g(MP.MP_ROUGHNESS); n=path.split('/')[-1]
    if not b[0]: o[n]='no colour'; continue
    if isinstance(b[0],unreal.MaterialExpressionCustom) and ('float run=' in str(b[0].get_editor_property('code'))): o[n]='already wet'; continue
    if n=='M_NSC_Surface':
        P,N=h.one('WorldPosition'),h.one('VertexNormalWS'); A=h.tx(NOISE,h.hl('return float2((P.x+P.y)*.0102,P.z*.00040+(P.x-P.y)*.00007);','FLOAT2',P=P),'MASKS'); B=h.tx(NOISE,h.hl('return abs(N.z)>.5?P.xy*.0017:float2((P.x+P.y)*.0017,P.z*.0013);','FLOAT2',P=P,N=N),'MASKS')
        c=h.hl('''/*AGE*/ float sd=saturate(1.-abs(N.z)*3.),up=saturate(N.z*3.-2.); float s=smoothstep(.50,.80,A.r*.62+B.g*.38)*smoothstep(.30,.62,B.r); float3 al=dot(C,float3(.3,.55,.15))*float3(.40,.41,.36); float3 d=lerp(C,al,O*sd*s*.62); float sp=smoothstep(.50,.78,B.r*.45+A.g*.20+B.b*.35); d=lerp(d,d*float3(.66,.64,.58),O*up*sp*.70); d*=1.+O*(B.g-.5)*.22; return d;''','FLOAT3',C=b,A=A,B=B,N=N,O=h.par('Outdoor',0)); h.out(BASE_COLOR=c)
    h.addwet(porous=.66,smooth=.20); mel.recompile_material(m); eal.save_loaded_asset(m,False); o[n]='wet'
W=dict(Stone_Wall_Beige=.6,Old_Concrete=.9,Concrete_Plain=.7,Coping_Stone=.8,Core=.4,Column_Brown=.35,Club_Wall=.35,Clubhouse_White=.45,Sage_Wall=.45,Roof_Tile=.5,Roof_Beige_Tile=.5,Green_Roof=.4,Path_Cream=.65,Path_Terracotta=.65,Entrance_Pavers=.7,Kerb_Pink=.8,Ramp_Concrete=.7,Grass_Block_Paving=.6,Deck_Tile=.35,Balcony_White=.4,Court_Grey_Green=.5,Court_Mint=.5,Court_Mint_Band=.45,Skating_Concrete=.7,Bench_Stone=.7,Tunnel_Brown=.35,Parking_Floor=.45,Gate_Blue=.3,Fence_Blue=.3,Fence_Green=.3,Fence_Navy=.3,Pergola_Blue=.3,Pergola_Steel=.3,Louvre=.3,Rail_White=.3,Yellow_Paint=.35,White_Paint=.3,White_Paint_Line=.4,Soffit=.25,Corrugated_Sheet=.6,Terracotta=.4,Slate_Tiles=.3); k=0
for n,v in W.items():
    p='/Game/NorthernSky/Materials/Surfaces/MI_'+n
    if eal.does_asset_exist(p):
        i=eal.load_asset(p)
        if isinstance(i,unreal.MaterialInstanceConstant): mel.set_material_instance_scalar_parameter_value(i,'Outdoor',v); mel.update_material_instance(i); eal.save_loaded_asset(i,False); k+=1
o['outdoor surfaces']=k; json.dumps(o)
