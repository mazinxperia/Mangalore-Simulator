# Unreal: painted name strips on the bus shelters (a121_bus_names.py, draw_bus_names.ps1). ARGS: again = picture again
import unreal,json,sys,importlib
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); sys.path.insert(0,R+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import B,MT,TX,mel,eal,at,SM,BL,Mat,NOISE
p=B+'/Textures/T_MG_Bus_Names_D'
if not eal.does_asset_exist(p) or 'again' in ARGS: t=unreal.AssetImportTask(); t.filename=R+'SourceFiles/Mangalore/tex/T_MG_Bus_Names_D.png'; t.destination_path=B+'/Textures'; t.destination_name='T_MG_Bus_Names_D'; t.automated=True; t.replace_existing=True; t.save=False; at.import_asset_tasks([t]); x=eal.load_asset(p); x.set_editor_property('srgb',True); x.set_editor_property('compression_no_alpha',True); eal.save_loaded_asset(x,False)
m=Mat('Bus_Sign'); w=m.one('WorldPosition'); N=m.tx(NOISE,m.hl('return float2(W.x+W.y,W.z*1.4)*.011;','FLOAT2',W=w)); u=m.hl('return float2(U.x,(floor(K+.5)+clamp(U.y,.03,.97))/16.);','FLOAT2',U=m.uv(0),K=m.pid(0,0.)); t=m.tx('Bus_Names_D',u,'COLOR')
n=m.hl('float d=smoothstep(.45,.80,N.r)*.32+smoothstep(.55,.85,N.b)*.18; float3 c=lerp(T*.80,float3(.26,.19,.13),d); RO=lerp(lerp(.45,.85,d),.2,WET*.6); return c;','FLOAT3',dict(RO='FLOAT1'),T=t,N=N,WET=m.wet()); m.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),SPECULAR=m.num(.45)); m.done(); json.dumps(['Bus_Sign'])
