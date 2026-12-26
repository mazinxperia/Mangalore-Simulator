# Unreal: all the water. Waves come from a true wind spectrum (Blender/scripts/make_waves.py), the pool gets small ripples, blue glass mosaic and moving light lines. ARGS: sea river stream pool (none = all)
import unreal,sys,json,importlib,asyncio
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import R,B,MT,NOISE,mel,eal,at,SM,MPC,Mat
WANT=[a for a in ARGS if a!='anylevel']; done=[]; WT=B+'/Textures/Walls/T_WB_'
def want(n): return not WANT or n in WANT
def lay(m,t,size,rot,speed):      # one moving layer of waves: size in metres, turned, speed in metres a second
    return m.tx(WT+t,m.hl(f'float c=cos({rot}),s=sin({rot}); float2 q=float2(W.x*c-W.y*s,W.x*s+W.y*c)/{size}; return q-float2(1,.25)*T*{speed/size:.5f};','FLOAT2',W=m.world(),T=m.one('Time')),'LINEAR_COLOR')
TURN='float2 tu(float2 g,float r){ float c=cos(-r),s=sin(-r); return float2(g.x*c-g.y*s,g.x*s+g.y*c); }'
def slope(a,r): c,s=f'cos(-({r}))',f'sin(-({r}))'; return f'float2({a}.x*{c}-{a}.y*{s},{a}.x*{s}+{a}.y*{c})'
def slw(m,sc,ab,g=.2): w=m.e('SingleLayerWaterMaterialOutput'); m.c(m.hl('return lerp(A,B,K);','FLOAT3',A=m.num(sc),B=m.num([.0021,.00125,.00055]),K=m.hl('return W*.8;','FLOAT1',W=m.cp('Wet'))) if g>.15 else m.num(sc),w,'ScatteringCoefficients'); m.c(m.num(ab),w,'AbsorptionCoefficients'); m.c(m.num(g),w,'PhaseG'); m.c(m.num(1.),w,'ColorScaleBehindWater')
def open_water(name,sc,ab,L,amp,foam,rough):
    m=Mat(name,used_with_nanite=False,shading_model=SM.MSM_SINGLE_LAYER_WATER,tangent_space_normal=False); K='abcd'; I={k.upper()+'_':(lay(m,t,z,r,v)[0],'RGBA') for k,(t,z,r,v,_) in zip(K,L)}; S='+'.join(f"{slope(f'(({k.upper()}_.xy)*2-1)',r)}*{w*(.9 if t=='Waves' else .35):.4f}" for k,(t,z,r,v,w) in zip(K,L)); H='+'.join(f'{k.upper()}_.a*{w:.3f}' for k,(t,z,r,v,w) in zip(K,L)); sw=sum(l[4] for l in L)
    n=m.hl(mglib.RIPPLE+f'''float far=saturate(D/45000.); float gust=.65+.75*NA.r; float2 s=({S})*{amp}*gust*lerp(1.,.55,far); NO=normalize(float3(-s,1)); float h=({H})/{sw:.3f}; float dp=max(SD-D,0.); float band=(1.-saturate(dp/lerp(45.,170.,NA.g)))*step(D,38000.); float lace=smoothstep(.40,.66,NB.r*.5+h*.7-.12+band*.45); float f=band*lace*{foam}; f=max(f,smoothstep(.10,.55,A_.b)*{foam*.55}*(1-far)); FO=saturate(f); RO=lerp({rough},.11,far)+FO*.5; SPC=lerp(.255,.14,far); if(RA>.01){{ float2 rp=rr_.f(WW*.8,T)*RA*saturate(1.4-D/2600.); NO=normalize(NO+float3(rp*.55,0)); RO=max(RO,.05+.10*RA*far); }} return float3(.72,.75,.74)*FO;''','FLOAT3',dict(NO='FLOAT3',RO='FLOAT1',FO='FLOAT1',SPC='FLOAT1'),D=m.one('PixelDepth'),RA=m.raining(),WW=m.world(),T=m.one('Time'),SD=m.e('SceneDepthWithoutWater'),NA=m.tx(NOISE,m.hl('return W*.0061+T*float2(.0011,.0007);','FLOAT2',W=m.world(),T=m.one('Time'))),NB=m.tx(NOISE,m.hl('return W*.27+T*float2(.012,-.009);','FLOAT2',W=m.world(),T=m.one('Time'))),**I)
    slw(m,sc,ab); m.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),SPECULAR=(n,'SPC'),NORMAL=(n,'NO'),OPACITY=(n,'FO')); m.done(False); done.append(name)
W_='Waves'; P_='Ripples'
if want('sea'): open_water('Water_Sea',[.000045,.00020,.00031],[.0080,.0022,.0014],((W_,41.,.45,3.2,.80),(W_,17.,-.25,1.9,.70),(W_,6.1,1.05,.95,.45),(P_,3.4,2.1,.40,.55)),1.15,1.,.045); await asyncio.sleep(0)
if want('river'): open_water('Water_River',[.00013,.00030,.00025],[.0062,.0029,.0034],((W_,23.,.6,.9,.42),(W_,8.7,-.5,.6,.40),(P_,5.2,1.3,.30,.70),(P_,2.1,-1.,.20,.55)),.62,.35,.035); await asyncio.sleep(0)
if want('stream'): open_water('Water_Stream',[.00042,.00052,.00034],[.0064,.0050,.0084],((W_,7.,.2,.5,.30),(P_,3.6,-.6,.35,.75),(P_,1.7,1.5,.22,.60),(P_,.9,.4,.15,.35)),.60,.25,.04); await asyncio.sleep(0)
if want('pool'):
    M='/Game/NorthernSky/Materials'; f=lambda n:next((a.split('.')[0] for a in eal.list_assets(M,recursive=True) if a.endswith('.'+n)),None); d='Water'
    m=Mat('M_MG_Pool_Water',used_with_nanite=False,shading_model=SM.MSM_SINGLE_LAYER_WATER,tangent_space_normal=False); a,b,c=lay(m,P_,2.5,.3,.11),lay(m,P_,1.37,-1.1,.08),lay(m,P_,5.3,2.,.16)
    n=m.hl(f"float2 s=({slope('(A_.xy*2-1)',.3)}*.62+{slope('(B_.xy*2-1)',-1.1)}*.45+{slope('(C_.xy*2-1)',2.)}*.55)*.35*.85; return normalize(float3(-s,1));",'FLOAT3',A_=a,B_=b,C_=c); slw(m,[.00012,.00046,.00062],[.0034,.00075,.00030],.1); m.out(BASE_COLOR=m.num([0.,0.,0.]),ROUGHNESS=m.num(.03),SPECULAR=m.num(.255),NORMAL=n,OPACITY=m.num(0.)); m.done(False); done.append('M_MG_Pool_Water')
    t=Mat('M_MG_Pool_Tile',used_with_nanite=True,used_with_instanced_static_meshes=True); q=t.hl('float3 n=abs(N); return n.z>.6?P.xy/100.:(n.x>n.y?P.yz/100.:P.xz/100.);','FLOAT2',P=t.one('WorldPosition'),N=t.one('VertexNormalWS')); lt=lambda k,vx,vy:t.tx(WT+'Caustics',t.hl(f'float3 p=P/100.; return (p.xy+p.z*float2(.45,.32))*{k}+T*float2({vx},{vy});','FLOAT2',P=t.one('WorldPosition'),T=t.one('Time')),'LINEAR_COLOR')
    n=t.hl('''float2 g=Q/.0253; float2 id=floor(g),f=frac(g); float w=max(length(ddx(g)),length(ddy(g))); float sharp=saturate(1.35-w*1.1); float r=frac(sin(dot(id,float2(12.9898,78.233)))*43758.5453),r2=frac(r*37.7); float3 a=lerp(float3(.010,.072,.270),float3(.030,.190,.470),r); a=lerp(a,float3(.080,.330,.560),step(.86,r2)); a=lerp(a,float3(.006,.040,.170),step(r2,.14)); float2 e=min(f,1-f); float jo=1-smoothstep(.045,.085,min(e.x,e.y)); float3 c=lerp(a*(.92+.16*NB.r),float3(.33,.40,.44),jo*.75); c=lerp(float3(.062,.185,.385),c,sharp); float ca=min(CA.r,CB.r)*1.5+CA.r*CB.r*1.2; c*=.62+1.55*ca; RO=lerp(.30,lerp(.10,.55,jo),sharp); return c;''','FLOAT3',dict(RO='FLOAT1'),Q=q,NB=t.tx(NOISE,t.mulc(q,.31)),CA=lt(.40,.021,.013),CB=lt(.317,-.017,.019)); t.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),SPECULAR=t.num(.5)); t.done(False); done.append('M_MG_Pool_Tile')
    for inst,par in(('MI_Pool_Water','M_MG_Pool_Water'),('MI_Pool_Mosaic','M_MG_Pool_Tile')):
        p=f(inst)
        if p: i=eal.load_asset(p); mel.set_material_instance_parent(i,eal.load_asset(MT+'/'+par)); mel.update_material_instance(i); eal.save_loaded_asset(i,False); done.append(inst+' -> '+par)
        else: done.append('missing '+inst)
json.dumps(done)
