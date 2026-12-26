# helpers for cloth surfaces inside Unreal (used by u48_man_clothes.py and u58_people.py): patterns sit on the unmoved cloth, small heights make light and shade
import unreal
from mglib import B,MT,NOISE,mel,eal,SM,Mat
J='/Game/NorthernSky/Textures/Surfaces/T_cotton_jersey_D'
TRI='float3 w=pow(abs(PN),4.); w/=dot(w,1.); '
BUMP='float3 bump(float3 P,float3 N,float h){ float3 dx=ddx(P),dy=ddy(P); float hx=ddx(h),hy=ddy(h); float3 a=cross(dy,N),b=cross(N,dx); float d=dot(dx,a); return normalize(abs(d)*N-sign(d)*(hx*a+hy*b)); }'
STITCH='float gr=smoothstep(.0036,.0004,s); float row=smoothstep(.0009,.0003,abs(s-.0062))*step(frac(t*230.),.62)*smoothstep(.02,.012,s); '
def vi(m,k):
    """only the corner points know the unmoved place, so it is handed over to the pixels"""
    if 'vi'+k not in m.cache: q=m.e('VertexInterpolator'); m.c(m.one(k),q,'VS' if 'VS' in [str(x) for x in mel.get_material_expression_input_names(q)] else ''); m.cache['vi'+k]=q
    return m.cache['vi'+k]
def tri(m,t,k,kind=None):
    p,n=vi(m,'PreSkinnedPosition'),vi(m,'PreSkinnedNormal'); s=[m.tx(t,m.hl(f'return P.{ax}*{k};','FLOAT2',P=p),kind) for ax in('yz','xz','xy')]; return m.hl(TRI+'return A*w.x+B*w.y+C*w.z;','FLOAT3',PN=n,A=s[0],B=s[1],C=s[2])
def seed(m):
    """0..1, the same for a copy (its second number) and for the moving person that takes its place (first number of the part)"""
    return m.hl('return A<0.?C:A;','FLOAT1',A=m.pid(1,-1.),C=m.e('ScalarParameter',parameter_name='Seed',default_value=.37,use_custom_primitive_data=True,primitive_data_index=0))
def people_cloth(name,code,ro=.9,fuzz=.5,amount=.35,k1=.30,k2=.13,F='People2',two=True,hide=True):
    """code gives c (colour) and h (height, cm) from: U0 cloth metres, s,t seam distance and place along it, ao, kn knit, D,G noise, R seed"""
    m=Mat(name,F,shading_model=SM.MSM_CLOTH,two_sided=two,used_with_skeletal_mesh=True,tangent_space_normal=False)
    n=m.hl('struct Q{ '+BUMP+' }; Q q_; float2 U0=UA; float s=UB.x,t=UB.y,ao=V.r; float h=0; float3 c=.5; float kn=dot(K,.333); float R1=frac(R*7.31),R2=frac(R*13.7),R3=frac(R*29.1); '+STITCH+code+' c*=lerp(.42,1.,ao); FZ=c*'+str(fuzz)+'; float3 NN=TS>0?N:-N; NO=q_.bump(WP,NN,h); return c;','FLOAT3',dict(NO='FLOAT3',FZ='FLOAT3'),K=tri(m,J,k1),D=tri(m,NOISE,k2,'MASKS'),G=tri(m,NOISE,.021,'MASKS'),UA=m.uv(0),UB=m.uv(1),V=(m.vc(),''),WP=m.one('WorldPosition'),N=m.one('VertexNormalWS'),TS=m.one('TwoSidedSign'),R=seed(m))
    m.out(BASE_COLOR=n,ROUGHNESS=m.num(ro),SPECULAR=m.num(.25),NORMAL=(n,'NO'),SUBSURFACE_COLOR=(n,'FZ'),CUSTOM_DATA0=m.num(amount),WORLD_POSITION_OFFSET=alive(m)); return m.done()
def alive(m):
    """copies breathe a little; a copy whose place is taken by a moving person sinks away (its first number is 1)"""
    return m.hl('float h=saturate((W.z-O.z-70.)/90.); float b=sin(T*1.55+R*40.); float3 o=float3(sin(T*.43+R*17.)*.9,cos(T*.37+R*23.)*.9,b*.25)*h*I; o.z-=H>.5?300000.:0.; return o;','FLOAT3',W=m.one('WorldPosition',world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS),O=m.one('ObjectPositionWS'),T=m.one('Time'),R=m.pid(1,-1.),H=m.pid(0,0.),I=m.hl('return A<0.?0.:1.;','FLOAT1',A=m.pid(1,-1.)))
