# Unreal: river and sea in one, streams, far land, far tree crowns (they shrink away near the player, there the real trees stand), rail steel
import unreal,sys,json,importlib,asyncio
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import R,B,MT,TX,NOISE,mel,eal,at,SM,BL,tex,MPC,Mat
WANT=[a for a in ARGS if a!='anylevel']; done=[]; want=lambda n:not WANT or n in WANT; OT='/Game/NorthernSky/Textures/Surfaces/'
if want('Far_Leaf'):
    m=Mat('Far_Leaf','P',two_sided=True); W=m.world(); off=m.hl('float d=distance(C.xy,O.xy); float k=1.-smoothstep(30000.,37000.,d); return float3(O.xy-P.xy,-2600.)*k;','FLOAT3',C=m.one('CameraPositionWS'),O=m.hl('return float3(A,B,0);','FLOAT3',A=m.pid(0,0.),B=m.pid(1,0.)),P=m.one('WorldPosition')); n=m.hl('float r=frac(V.r*5.3+R*7.7); float3 a=lerp(float3(.030,.052,.012),float3(.062,.088,.020),r); a=lerp(a,float3(.075,.080,.026),step(.86,frac(R*13.1))*.7); a=lerp(a,dot(a,float3(.3,.55,.15)),.18)*.92*lerp(.42,1.18,V.g); a=lerp(a,float3(.085,.070,.055),V.b); return a*(.70+.55*N.r);','FLOAT3',V=(m.vc(),''),R=m.one('PerInstanceRandom'),N=m.tx(NOISE,m.mulc(W,.19)),VN=m.one('VertexNormalWS')); m.out(BASE_COLOR=n,ROUGHNESS=m.num(.92),SPECULAR=m.num(.12),WORLD_POSITION_OFFSET=off); m.done(); done.append('Far_Leaf')
if want('Far_Land'):
    m=Mat('Far_Land','P'); W=m.world(); a=m.tx(OT+'T_Land_Colour',m.hl('return W/13600.+.5;','FLOAT2',W=W),'LINEAR_COLOR',clamp=True); b=m.tx(OT+'T_Far_Colour',m.hl('return W/132000.+.5;','FLOAT2',W=W),'LINEAR_COLOR',clamp=True); m.out(BASE_COLOR=m.hl('float e=max(abs(W.x),abs(W.y)); float3 s=max(A*.36-float3(.024,.016,.032),float3(.004,.006,.003))*1.05; s=lerp(s,float3(.80,1.10,.42)*dot(s,float3(.35,.45,.2)),.6); float3 f=F*float3(.27,.33,.27); f=lerp(f,float3(.80,1.10,.55)*dot(f,float3(.35,.45,.2)),.5); return lerp(s,f,smoothstep(6000.,6750.,e));','FLOAT3',A=a,F=b,W=W),ROUGHNESS=m.num(.95),SPECULAR=m.num(.1)); m.done(tall=False); done.append('Far_Land'); await asyncio.sleep(0)
def water(name,sc,ab,rp,sp,rough,sea=False):
    m=Mat(name,used_with_nanite=False,shading_model=SM.MSM_SINGLE_LAYER_WATER,tangent_space_normal=False); W=m.world(); t=m.one('Time'); f=lambda k,vx,vy:m.tx(NOISE,m.hl(f'return W*{k}+T*float2({vx},{vy});','FLOAT2',W=W,T=t)); a,b,c,d=f(.012,.0011,.0007),f(.047*rp,-.0021*sp,.0034*sp),f(.19*rp,.0072*sp,-.0051*sp),f(.83*rp,-.013*sp,.016*sp)
    n=m.hl('float f=saturate(1-D/60000.); float2 k=(A.xy-.5)*.035+(B.yz-.5)*.055+(C.xy-.5)*(.045+.05*f)+(E.yz-.5)*.07*f; k*=.55+.9*A.b; return normalize(float3(k,1));','FLOAT3',A=a,B=b,C=c,E=d,D=m.one('PixelDepth')); w=m.e('SingleLayerWaterMaterialOutput'); S_,A_=m.num(sc),m.num(ab)
    if sea: k=m.hl('return smoothstep(-4100.,-6200.,W.x);','FLOAT1',W=W); S_=m.hl('return lerp(A,float3(.0030,.0046,.0044),K);','FLOAT3',A=S_,K=k); A_=m.hl('return lerp(A,float3(.0072,.0030,.0024),K);','FLOAT3',A=A_,K=k)
    m.c(S_,w,'ScatteringCoefficients'); m.c(A_,w,'AbsorptionCoefficients'); m.c(m.num(.2),w,'PhaseG'); m.c(m.num(1.),w,'ColorScaleBehindWater'); m.out(BASE_COLOR=m.num([0.,0.,0.]),ROUGHNESS=m.num(rough),SPECULAR=m.num(.255),NORMAL=n,OPACITY=m.num(0.)); m.done(False); done.append(name)
if want('Water_River'): water('Water_River',[.0105,.0078,.0040],[.0030,.0036,.0068],1.,1.,.055,True); await asyncio.sleep(0)
if want('Rail_Steel'): m=Mat('Rail_Steel','P'); W=m.world(); m.out(BASE_COLOR=m.hl('return lerp(float3(.42,.41,.40),float3(.16,.08,.05),smoothstep(.5,.8,N.g)*.7);','FLOAT3',N=m.tx(NOISE,m.mulc(W,.9))),METALLIC=m.num(.8),ROUGHNESS=m.num(.32)); m.done(); done.append('Rail_Steel')
json.dumps(done)
