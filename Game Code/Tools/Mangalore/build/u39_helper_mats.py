# Unreal: surfaces for the new parts: station boards, sand, birds that fly in circles (moved by the surface itself, so they cost almost nothing), smoke. Textures come from u4_textures.py. ARGS: names to make again
import unreal,sys,json,importlib,asyncio
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import R,B,MT,TX,NOISE,mel,eal,at,SM,BL,tex,MPC,Mat
WANT=[a for a in ARGS if a!='anylevel']; done=[]; F='P'
def want(n): return not WANT or n in WANT
if want('Sign_Station'):
    p=f'{MT}/P/Sign_Station'; i=eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset('Sign_Station',MT+'/P',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i,eal.load_asset(MT+'/P/M_MG_Sign')); mel.set_material_instance_texture_parameter_value(i,'Page',tex('Sign_Station_D')); mel.update_material_instance(i); eal.save_loaded_asset(i,False); done.append('Sign_Station')
if want('P_Sand'):
    m=Mat('P_Sand',F); w=m.world(); n=m.hl('float3 c=float3(.40,.27,.15)*(.70+.35*N.r)*(.85+.3*K.g); c*=lerp(1.,.62,WE); RO=lerp(.95,.75,WE); return c;','FLOAT3',dict(RO='FLOAT1'),N=m.tx(NOISE,m.mulc(w,.7)),K=m.tx(NOISE,m.mulc(w,3.1)),WE=m.wet()); m.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),SPECULAR=m.num(.3),NORMAL=m.tx('brown_mud_N',m.mulc(w,1.6))); m.done(); done.append('P_Sand')
# custom data: 0-2 middle of the circle (cm), 3 radius (cm), 4 speed (cm/s, minus = other way), 5 phase 0..1. Radius 0 = the bird stands still
FLY='''float3 l=W-C; float t=T+P*97.; float R_=max(R,1.); float a=t*S/R_+P*6.2832; float s=sign(S+.001); float wob=sin(t*.23+P*40.)*.18; float rr=R_*(1+wob); float gl=smoothstep(-.2,.5,sin(t*.55+P*9.)); float f=sin(t*FQ+P*20.)*lerp(.16,1.,gl); float wx=max(abs(l.x)-6.,0.); float up=f*wx*.62-abs(f)*wx*.10; float3 q=float3(l.x*(1-.10*abs(f)*saturate(wx/20.)),l.y,l.z+up+f*-2.5);
float bk=.42*s; float3 b=float3(q.x*cos(bk)+q.z*sin(bk),q.y,-q.x*sin(bk)+q.z*cos(bk)); float2 fw=float2(-sin(a),cos(a))*s; float2 rt=float2(fw.y,-fw.x); float3 o=float3(cos(a)*rr,sin(a)*rr,sin(t*.31+P*30.)*R_*.10); float3 w=C+o+float3(rt*b.x*-1.-fw*b.y*-1.,b.z); float3 r=R>1.?w-W:float3(0,0,0); r.z-=NI>.5&&R>1.?60000.:0.; return r;'''
for n,c,ro in(('Bird_Black','.012,.012,.016',.5),('Bird_Brown','.20,.055,.012',.65),('Bird_White','.82,.81,.77',.7),('Bird_Grey','.17,.19,.23',.55),('Bird_Beak','.55,.36,.05',.4)):
    if want(n):
        m=Mat(n,F,used_with_nanite=False,two_sided=True); m.out(BASE_COLOR=m.num([float(q) for q in c.split(',')]),ROUGHNESS=m.num(ro),SPECULAR=m.num(.3),WORLD_POSITION_OFFSET=m.hl(FLY,'FLOAT3',W=m.one('WorldPosition',world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS),C=m.hl('return float3(A,B,C);','FLOAT3',A=m.pid(0),B=m.pid(1),C=m.pid(2)),R=m.pid(3),S=m.pid(4),P=m.pid(5),T=m.one('Time'),NI=m.cp('Night'),FQ=m.num(11. if n!='Bird_Brown' else 5.))); m.done(); done.append(n); await asyncio.sleep(0)
if want('P_Smoke'):
    # steam: every sheet rises, grows, turns to the eye and fades (glb/smoke.glb, SourceFiles a54_smoke.py)
    m=Mat('P_Smoke',F,blend_mode=BL.BLEND_TRANSLUCENT,translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL,used_with_nanite=False,two_sided=True); ph=m.hl('return frac(T*.15+K.x+R*7.3);','FLOAT1',T=m.one('Time'),K=m.uv(1),R=m.pid(0,.3)); vi=m.e('VertexInterpolator'); m.c(ph,vi,'VS')
    t=m.tx('Smoke_M',m.hl('float k=floor(frac(K.x*6.+R*13.)*15.99); return (clamp(U,.02,.98)+float2(fmod(k,4.),floor(k/4.)))*.25;','FLOAT2',U=m.uv(0),K=m.uv(1),R=m.pid(0,.3)),'MASKS',clamp=True)
    m.out(BASE_COLOR=m.num([.62,.62,.62]),OPACITY=m.hl('return S.r*smoothstep(0.,.18,P)*pow(1.-P,1.3)*.34*smoothstep(60.,240.,D);','FLOAT1',S=t,P=vi,D=m.one('PixelDepth')),WORLD_POSITION_OFFSET=m.hl('float3 l=W-O; float a=(P*1.3+R*6.)*.7; float2 q=(U-.5)*float2(1.,-1.); q=float2(q.x*cos(a)-q.y*sin(a),q.x*sin(a)+q.y*cos(a)); float s=lerp(16.,78.,P); float3 v=normalize(C-O); float3 r=normalize(cross(float3(0,0,1),v)); float3 u=cross(v,r); float3 c=O+float3(sin(T*.6+R*20.+P*3.)*9.*P+26.*P*P,cos(T*.5+R*11.+P*2.)*8.*P+14.*P*P,P*165.); return c+(r*q.x+u*q.y)*s-W;','FLOAT3',W=m.one('WorldPosition',world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS),O=m.one('ObjectPositionWS'),C=m.one('CameraPositionWS'),T=m.one('Time'),U=m.uv(0),P=ph,R=m.pid(0,.3)))
    m.done(False); done.append('P_Smoke')
json.dumps(done)
