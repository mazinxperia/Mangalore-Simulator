# Unreal: life in the houses around: some windows lit, painted windows further away; softer rain marks, calmer roof colours, lighter nets
import unreal,sys,asyncio,importlib
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Build')
import nsc_lib
importlib.reload(nsc_lib)
from nsc_lib import R,B,MM,mel,eal,tex,SUB,BL,S_,V_,T_,LC,inst,Mat
m=Mat('M_NSC_HouseGlass'); r=m.e('PerInstanceRandom'); w=m.hlsl('float k=frac(R*17.31); float on=step(k,.30); float t=frac(R*53.7); float3 c=t<.62?float3(1,.56,.24):t<.86?float3(1,.74,.46):float3(.62,.80,1); return c*on*(.45+1.1*frac(R*91.3));','FLOAT3',R=r); m.out(BASE_COLOR=m.num([.012,.016,.02]),ROUGHNESS=m.num(.09),SPECULAR=m.num(.6),EMISSIVE_COLOR=m.mul(w,m.lamp())); g=m.done()
i=inst('MI_R_Glass',g,'City'); mel.update_material_instance(i); eal.save_loaded_asset(i,False)
H=eal.load_asset(MM+'/M_NSC_House'); i=inst('MI_R_Wall_Lit',H,'City'); T_(i,'Picture',tex('T_plastered_wall_04_D')); T_(i,'PictureNormal',tex('T_plastered_wall_04_N')); S_(i,'Size',2.6); S_(i,'Grime',.3); S_(i,'PaintedWindows',1.); mel.update_material_instance(i); eal.save_loaded_asset(i,False); lit=i
for n,gr,t in(('MI_R_Wall',.22,(1,1,1)),('MI_R_Trim',.2,(1,1,1)),('MI_R_Tiles',.35,(.62,.70,.74)),('MI_R_Boundary',.4,(1,1,1))): i=eal.load_asset(f'{B}/Materials/City/{n}'); S_(i,'Grime',gr); V_(i,'Tint',LC(t)); mel.update_material_instance(i); eal.save_loaded_asset(i,False)
n=0
for a in eal.list_assets(B+'/City/Houses'):
    if 'Buildings_900' in a or 'Buildings_1_9' in a:
        x=eal.load_asset(a)
        for k,s in enumerate(x.static_materials):
            if str(s.material_slot_name)=='MI_R_Wall' and s.material_interface!=lit: x.set_material(k,lit); n+=1; eal.save_loaded_asset(x,False); await asyncio.sleep(0)
m=Mat('M_NSC_Net',blend_mode=BL.BLEND_TRANSLUCENT,two_sided=True,translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL); m.out(BASE_COLOR=(m.vec('Tint',(.1,.3,.7,1)),''),ROUGHNESS=m.par('Roughness',.9),SPECULAR=m.num(0.),OPACITY=m.hlsl('return min(O*.42/max(abs(dot(N,V)),.08),.5);','FLOAT1',O=m.par('Opacity',.3),N=m.e('PixelNormalWS'),V=m.e('CameraVectorWS'))); m.done()
f'lit house walls {n}'
