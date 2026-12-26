# Unreal: the surfaces of the rain (drops that fall through the world, splashes on what lies below) and the thunder. Meshes: a101_rain.py -> u2_import.py rain folder=Rain nanite=0 coll=none df=0 fulluv=1. Then u100_moods.py puts them into BP_DayTime.
import unreal,sys,json,importlib
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import R,B,MT,NOISE,mel,eal,at,SM,BL,MPC,RTC,Mat
log=[]
for n in('Thunder_1','Thunder_2','Thunder_3'):
    if not eal.does_asset_exist(f'{B}/Sounds/{n}') or 'again' in ARGS: t=unreal.AssetImportTask(); t.filename=R+f'SourceFiles/Mangalore/sounds/{n}.wav'; t.destination_path=B+'/Sounds'; t.destination_name=n; t.automated=True; t.replace_existing=True; at.import_asset_tasks([t]); w=eal.load_asset(f'{B}/Sounds/{n}'); c=eal.load_asset(B+'/UI/SC_MG_City'); c and w.set_editor_property('sound_class_object',c); eal.save_loaded_asset(w,False); log.append(n)
XWO=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS
def base(name,**k):
    m=Mat(name,used_with_nanite=False,used_with_instanced_static_meshes=False,blend_mode=BL.BLEND_TRANSLUCENT,two_sided=True,translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL,**k); c=m.one('CollectionParameter',collection=MPC,parameter_name='CoverAt'); W=m.e('WorldPosition',world_position_shader_offset=XWO)
    return m,dict(W=W,O=m.one('ObjectPositionWS'),U=m.uv(0),Q=m.uv(1),T=m.one('Time'),E=m.one('CameraPositionWS'),C=c,RA=m.cp('Rain'),WI=m.cp('Wind'))
def rt(m,uv): t=m.e('TextureSample',texture=RTC,sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR,sampler_source=unreal.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS,mip_value_mode=unreal.TextureMipValueMode.TMVM_MIP_LEVEL,const_mip_value=0); m.c(uv,t,'UVs'); return (t,'RGB')
UVC='float kk=1./max((C.z-p.z)*C.w,1.); float2 cu=float2((p.y-C.y)*kk+.5,.5-(p.x-C.x)*kk); '
# ---- drops: every drop keeps its place in the world and falls 8 to 10 m a second; the box of drops repeats round the eye
HD='''float2 k=U*2.-1.; float far_=step(1.5,Q.x); float r1=Q.x-far_*2.,r2=Q.y,r3=frac(r1*37.7+r2*11.3); float3 B=lerp(float3(1000,1000,700),float3(2600,2600,1400),far_); float3 L=W-O-float3(k.x*.4,0,k.y*6.); float3 v=float3(70.*WI*(.7+.6*r3),38.*WI,-(780.+240.*r2)); float3 g=(L+v*T-E)/B; float3 p=E+(frac(g+.5)-.5)*B; '''
m,I=base('M_MG_Rain_Drops'); u=m.hl(HD+UVC+'return cu;','FLOAT2',**I); h=rt(m,u)
w=m.hl(HD+'''float2 a_=abs(CU-.5); float in_=step(max(a_.x,a_.y),.495); float top=C.z-H.r; float dead=max(step(RA,r3*.98),in_*step(p.z,top)); float3 ax=normalize(v); float d=length(p-E); float3 vd=(p-E)/max(d,1.); float3 s=normalize(cross(ax,vd)); float wi=max(.055,d*.00052); float len=lerp(8.,13.,r2)*lerp(1.,1.5,far_); float3 q=p+s*k.x*wi+ax*k.y*len; return (dead>.5?E-float3(0,0,50):q)-W;''','FLOAT3',H=h,CU=u,**I)
m.out(BASE_COLOR=m.num([.75,.80,.86]),EMISSIVE_COLOR=m.num([0.,0.,0.]),ROUGHNESS=m.num(.2),SPECULAR=m.num(.5),OPACITY=m.hl('float x=1.-abs(U.x*2.-1.); float y=smoothstep(0.,.25,U.y)*smoothstep(1.,.6,U.y); return saturate(x*1.6)*y*saturate(.055/max(D*.00052,.055)*1.6)*.42*smoothstep(35.,90.,D);','FLOAT1',U=m.uv(0),D=m.one('PixelDepth')),WORLD_POSITION_OFFSET=w); m.done(False,rain=False); log.append('drops')
# ---- splashes: a small crown for a fifth of a second, then somewhere else
HS='''float2 k=U*2.-1.; float r1=Q.x,r2=Q.y; float3 L=W-O-float3(k.x*3.,0,k.y*2.); float ti=T/(.17+.09*r2)+r1*9.; float n=floor(ti),f=ti-n; float2 j=frac(sin(float2(n*12.9898+r1*78.233,n*39.346+r2*11.135))*43758.5453); const float B=1400.; float2 g=(L.xy+j*B-E.xy)/B; float3 p=float3(E.xy+(frac(g+.5)-.5)*B,E.z-165.); '''
m,I=base('M_MG_Rain_Splash'); u=m.hl(HS+UVC+'return cu;','FLOAT2',**I); h=rt(m,u)
w=m.hl(HS+'''float2 a_=abs(CU-.5); float in_=step(max(a_.x,a_.y),.49)*step(-9e5,C.z); p=float3(C.x-(CU.y-.5)*C.w*H.r,C.y+(CU.x-.5)*C.w*H.r,C.z-H.r); float dead=max(step(RA,frac(r1*53.1)*.98),1.-in_); float3 d=p-E; float l=length(d); float3 s=normalize(cross(float3(0,0,1),d)); float w=(1.4+3.6*f)*(.7+.8*r2),hh=(1.2+4.2*sin(min(f*2.4,1.57)))*(.6+.8*r1); float3 q=p+s*k.x*w+float3(0,0,1)*(U.y*hh+.2); return (dead>.5||p.z<-9e5?E-float3(0,0,50):q)-W;''','FLOAT3',H=h,CU=u,**I)
m.out(BASE_COLOR=m.num([.82,.86,.90]),EMISSIVE_COLOR=m.num([0.,0.,0.]),ROUGHNESS=m.num(.2),SPECULAR=m.num(.5),OPACITY=m.hl('float f=frac(T/(.17+.09*Q.y)+Q.x*9.); float x=abs(U.x*2.-1.),y=U.y; float cr=exp(-pow((x-(.30+.45*y))/.17,2.))*(1.-y)+exp(-pow((x-.12)/.10,2.))*step(y,.85)*.5; float dr=step(.62,frac(sin(dot(floor(float2(U.x*7.,y*6.)),float2(12.9,78.2))+Q.x*99.)*43758.5)); return saturate(cr*(.45+.8*dr))*(1.-f)*.55*smoothstep(900.,250.,D);','FLOAT1',U=m.uv(0),Q=m.uv(1),T=m.one('Time'),D=m.one('PixelDepth')),WORLD_POSITION_OFFSET=w); m.done(False,rain=False); log.append('splashes')
json.dumps(log)
