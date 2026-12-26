# Unreal: one main material for boards, one light instance per page
import unreal,sys,json,importlib
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import R,B,MT,TX,NOISE,mel,eal,at,SM,BL,tex,MPC,Mat
m=Mat('M_MG_Sign','P'); w=m.world3(); t=m.tx('Sign_00_D',m.uv(0),'COLOR',par='Page',clamp=True); n=m.hl('float3 c=T*.86; float d=smoothstep(.55,.85,NA.r*.5+NB.g*.5); c=lerp(c,c*.55+float3(.03,.02,.012),d*.6); c=lerp(c,dot(c,float3(.3,.55,.15))*float3(1.08,1.,.86)+.012,.26); c=lerp(c,float3(.16,.105,.062),smoothstep(.50,.90,NB.b*.6+NA.g*.4)*.40); EM=T*V.r*.80*L; RO=lerp(.38,.75,d); return c;','FLOAT3',dict(RO='FLOAT1',EM='FLOAT3'),T=t,V=(m.vc(),''),L=m.lamps(),NA=m.tx(NOISE,m.hl('return float2(W.x+W.y,W.z)*.35;','FLOAT2',W=w)),NB=m.tx(NOISE,m.hl('return float2(W.x-W.y,W.z)*1.1;','FLOAT2',W=w))); m.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),EMISSIVE_COLOR=(n,'EM'),SPECULAR=m.num(.4)); M=m.done(); done=[]
for a in eal.list_assets(B+'/Textures'):
    k=a.split('.')[-1]
    if k.startswith('T_MG_Sign_'):
        n=k[5:-2]; p=f'{MT}/P/{n}'; i=eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(n,MT+'/P',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i,M); mel.set_material_instance_texture_parameter_value(i,'Page',eal.load_asset(a)); mel.update_material_instance(i); eal.save_loaded_asset(i,False); done.append(n)
json.dumps(done)
