# Unreal: surfaces of the new cars (a57_new_cars.py): deep paint with clear coat in any colour (numbers 0-2 of a copy), dark real glass, lamps, chrome, rubber, seats; road dust low on the body. Pictures of single cars come from car_<name>.json. ARGS: names of cars
import unreal,sys,json,importlib,asyncio,os
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import R,B,MT,TX,NOISE,mel,eal,at,SM,BL,tex,Mat
F='Cars'; done=[]
def dust(m): w=m.one('WorldPosition'); return dict(W=w,O=m.one('ObjectPositionWS'),V=m.one('VertexNormalWS'),N=m.tx(NOISE,m.hl('return float2(W.x+W.z*.7,W.y+W.z*.7)*.0071;','FLOAT2',W=w)))
DU='float h=(W.z-O.z)/100.; float k=saturate(.05+.75*(N.r*.6+N.g*.4-.45)+.16*saturate(V.z)+smoothstep(.75,.08,h)*(.22+.6*N.b)); '
def surf(n,col,ro,me=0.,sp=.5,am=.55,coat=False,**k):
    m=Mat(n,F,**(dict(shading_model=SM.MSM_CLEAR_COAT) if coat else {}),**k); q=m.hl(DU+f'float3 c={col}; float d=k*{am}; RO=lerp({ro},.88,d); CC=1.-d; return lerp(c,float3(.185,.115,.066)*(.7+.6*N.b),d*.9);','FLOAT3',dict(RO='FLOAT1',CC='FLOAT1'),C=(m.vc(),''),P=m.hl('return A<0.?float3(.52,.52,.51):float3(A,B,C);','FLOAT3',A=m.pid(0,-1.),B=m.pid(1,.5),C=m.pid(2,.5)),**dust(m)); m.out(BASE_COLOR=q,ROUGHNESS=(q,'RO'),METALLIC=m.num(me),SPECULAR=m.num(sp))
    if coat: m.out(CUSTOM_DATA0=(q,'CC'),CUSTOM_DATA1=m.num(.05))
    m.done(); done.append(n)
if not eal.does_asset_exist(MT+'/Cars/V_Paint') or 'mats' in ARGS:
    surf('V_Paint','P*(.92+.16*N.r)','.32',me=.15,coat=True); await asyncio.sleep(0)
    for a in(('V_Glass','float3(.0085,.010,.0105)','.035',0.,.75,.28),('V_Red','float3(.30,.006,.006)','.08',0.,.6,.4),('V_Orange','float3(.50,.14,.010)','.10',0.,.6,.4),('V_Lamp','float3(.66,.67,.66)','.07',.45,.7,.35),('V_Chrome','float3(.55,.55,.56)','.17',1.,.5,.5),('V_Alloy','float3(.36,.36,.37)','.33',1.,.5,.6),('V_Rubber','float3(.013,.013,.013)','.78',0.,.3,.7),('V_Plate','lerp(float3(.62,.62,.60),C,.2)','.45',0.,.5,.6),('V_Inside','lerp(C,float3(.10,.09,.08),.45)*.6','.8',0.,.3,.2),('V_Black','lerp(C,float3(.012,.012,.013),.6)','.50',0.,.4,.3),('V_Grey','C*.85','.5',0.,.45,.6)): surf(*a); await asyncio.sleep(0)
for c in [a for a in ARGS if a not in('mats','anylevel')]:
    for n,q in json.load(open(R+f'SourceFiles/Mangalore/car_{c}.json'))['pictures'].items():
        if c=='auto':      # one painted picture: find paint, glass, hood, rubber, seat by their colour; the body colour comes from the copy
            m=Mat(n,F,shading_model=SM.MSM_CLEAR_COAT); t=m.tx(q['tex'][5:-4],m.uv(0),'COLOR'); x=m.hl(DU+'''float l=dot(T,float3(.3,.55,.15)); float mx=max(T.r,max(T.g,T.b)),mn=min(T.r,min(T.g,T.b)); float sat=(mx-mn)/max(mx,.004);
float gr=saturate((min(T.g,T.b)-T.r)*14.); float mau=smoothstep(1.20,1.27,T.r/max(T.g,.001))*step(T.r,T.g*1.65)*step(T.g*.74,T.b)*(1.-smoothstep(.42,.54,sat))*smoothstep(.03,.06,l)*(1.-smoothstep(.26,.36,l)); float gl=max(mau,(1.-smoothstep(.16,.30,sat))*smoothstep(.055,.085,l)*(1.-smoothstep(.20,.30,l))); float ye=smoothstep(.45,.65,sat)*smoothstep(.10,.22,l)*step(T.b,T.g)*step(T.g,T.r*1.05); float re=smoothstep(.70,.85,sat)*step(T.g*2.2,T.r)*step(.03,T.r)*step(T.g,T.b*1.7); float dk=1.-smoothstep(.012,.03,l);
float3 body=(A<0.?float3(.014,.115,.062):float3(A,B,C))*(.45+l*6.5); float3 c=lerp(T,body,gr); c=lerp(c,float3(.012,.013,.014)+l*.05,gl); c=lerp(c,T*float3(1.,.80,.42)*1.05,ye*(1.-gr));
RO=lerp(.62,.30,gr); RO=lerp(RO,.05,gl); RO=lerp(RO,.60,ye); RO=lerp(RO,.34,re); RO=lerp(RO,.74,dk); float d=k*(gl>.5?.25:.6); RO=lerp(RO,.88,d); CC=saturate(gr+gl)*(1.-d); return lerp(c,float3(.185,.115,.066)*(.7+.6*N.b),d*.8);''','FLOAT3',dict(RO='FLOAT1',CC='FLOAT1'),T=t,A=m.pid(0,-1.),B=m.pid(1,.5),C=m.pid(2,.5),**dust(m)); m.out(BASE_COLOR=x,ROUGHNESS=(x,'RO'),METALLIC=m.num(0.),SPECULAR=m.num(.5),CUSTOM_DATA0=(x,'CC'),CUSTOM_DATA1=m.num(.05)); m.done(); done.append(n); await asyncio.sleep(0); continue
        m=Mat(n,F); t=m.tx(q['tex'][5:-4],m.uv(0),'COLOR'); x=m.hl(DU+f'float d=k*.6; RO=lerp({max(q["ro"],.18):.2f},.88,d); return lerp(T,float3(.185,.115,.066)*(.7+.6*N.b),d*.85);','FLOAT3',dict(RO='FLOAT1'),T=t,**dust(m)); m.out(BASE_COLOR=x,ROUGHNESS=(x,'RO'),METALLIC=m.num(min(q['me'],.6)),SPECULAR=m.num(.5)); m.done(); done.append(n); await asyncio.sleep(0)
json.dumps(done)
