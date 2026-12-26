# Unreal: printed foil packets of the snack strips (a124_snacks.py, draw_packets.ps1). ARGS: again = picture again
import unreal,json,sys,importlib
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); sys.path.insert(0,R+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import B,MT,TX,mel,eal,at,SM,BL,Mat,NOISE
p=B+'/Textures/T_MG_Packets_D'
if not eal.does_asset_exist(p) or 'again' in ARGS: t=unreal.AssetImportTask(); t.filename=R+'SourceFiles/Mangalore/tex/T_MG_Packets_D.png'; t.destination_path=B+'/Textures'; t.destination_name='T_MG_Packets_D'; t.automated=True; t.replace_existing=True; t.save=False; at.import_asset_tasks([t]); x=eal.load_asset(p); x.set_editor_property('srgb',True); x.set_editor_property('compression_no_alpha',True); eal.save_loaded_asset(x,False)
m=Mat('Packet_Ads'); r=m.one('PerInstanceRandom'); u=m.hl('float i=floor(frac(R*7.713+floor(S.x)*.1731)*15.99); return (float2(fmod(i,4.),floor(i/4.))+clamp(U,.012,.988))/4.;','FLOAT2',U=m.uv(0),S=m.uv(1),R=r); t=m.tx('Packets_D',u,'COLOR'); N=m.tx(NOISE,m.hl('return U*1.7+S.x*.37+R*5.;','FLOAT2',U=m.uv(0),S=m.uv(1),R=r))
n=m.hl('float band=step(.92,abs(U.y*2.-1.)); RO=lerp(.24+.22*N.r,.36,band); ME=lerp(.10,.55,band); return T*.82;','FLOAT3',dict(RO='FLOAT1',ME='FLOAT1'),T=t,U=m.uv(0),N=N); m.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),METALLIC=(n,'ME'),SPECULAR=m.num(.55)); m.done(rain=False); json.dumps(['Packet_Ads'])
