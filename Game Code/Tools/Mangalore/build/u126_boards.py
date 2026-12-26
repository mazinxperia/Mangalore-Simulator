# Unreal: the painted sheets of the folding boards (a120_boards.py): 16 offers out of one picture, front and back different, faded by the sun, dusty at the foot, wet in the rain. ARGS: again = picture again
import unreal,json,sys,importlib
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); sys.path.insert(0,R+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import B,MT,TX,mel,eal,at,SM,BL,Mat,NOISE
p=B+'/Textures/T_MG_Boards_D'
if not eal.does_asset_exist(p) or 'again' in ARGS: t=unreal.AssetImportTask(); t.filename=R+'SourceFiles/Mangalore/tex/T_MG_Boards_D.png'; t.destination_path=B+'/Textures'; t.destination_name='T_MG_Boards_D'; t.automated=True; t.replace_existing=True; t.save=False; at.import_asset_tasks([t]); x=eal.load_asset(p); x.set_editor_property('srgb',True); x.set_editor_property('compression_no_alpha',True); eal.save_loaded_asset(x,False)
m=Mat('Board_Ads'); r=m.one('PerInstanceRandom'); w=m.one('WorldPosition'); N=m.tx(NOISE,m.hl('return float2(W.x+W.y,W.z)*.013+R*9.;','FLOAT2',W=w,R=r))
u=m.hl('float i=floor(frac(R*13.37+S.x*1.31)*15.99); return (float2(fmod(i,4.),floor(i/4.))+clamp(U,.006,.994))/4.;','FLOAT2',U=m.uv(0),S=m.uv(1),R=r); t=m.tx('Boards_D',u,'COLOR')
n=m.hl('float g=dot(T,float3(.3,.59,.11)); float old=frac(R*5.7); float3 c=lerp(T,g.xxx,.10+.25*old); c=lerp(c,c*.86+.07,old*.6); float d=smoothstep(.45,.85,N.r)*(.10+.25*old)+smoothstep(.75,1.,U.y)*(.15+.45*N.g); c=lerp(c,float3(.19,.13,.085),saturate(d)*.75); RO=lerp(.42,.85,saturate(d)); RO=lerp(RO,.18,WET*.7); return c*.80*lerp(1.,.8,WET);','FLOAT3',dict(RO='FLOAT1'),T=t,N=N,R=r,U=m.uv(0),WET=m.wet())
m.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),SPECULAR=m.num(.45)); m.done(); json.dumps(['Board_Ads'])
