# Unreal: leaves that let light through, bark, coconuts. ARGS: names to make again
import unreal,sys,json,importlib,asyncio
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import R,B,MT,TX,NOISE,mel,eal,at,SM,BL,tex,MPC,Mat
WANT=[a for a in ARGS if a!='anylevel']; done=[]; want=lambda n:not WANT or n in WANT
SWAY='float2 D_=float2(.83,.56); float ph=dot(W.xy,D_); float gu=.5+.32*sin(.18*ph-.72*T)+.18*sin(.071*ph-.27*T+.9); float st=clamp(WI,0.,1.8)*(1.-smoothstep(52.,68.,distance(CW,W*100.)/100.)); float hh=saturate(LZ.z/1100.); float be=17.*hh*hh*(.25+.75*gu)*(.60+.40*sin(1.15*T+ph*.31)); float3 sw=float3(D_*be+float2(-D_.y,D_.x)*be*.22*sin(.83*T+ph*.2),-be*.06)*st; '
def swayin(m): return dict(W=m.world3(),T=m.one('Time'),WI=m.one('CollectionParameter',collection=MPC,parameter_name='Wind'),CW=m.one('CameraPositionWS'),LZ=m.one('LocalPosition'))
def leaf(name,a,b,y,sss,rib,ro=.42,sway=(3.5,1.3)):
    m=Mat(name,'T',two_sided=True,shading_model=SM.MSM_TWO_SIDED_FOLIAGE,tangent_space_normal=False); W=m.world3(); t=m.one('Time'); r=m.one('PerInstanceRandom')
    n=m.hl(f'''float k=V.r; float3 c=lerp(float3({a}),float3({b}),k); c=lerp(c,float3({y}),step(.93,frac(k*7.7+R*3.1))*.75); c*=.62+.66*frac(k*13.3); float gy=dot(c,float3(.3,.55,.15)); c=lerp(c,gy*float3(1.15,1.02,.42),.10+.42*frac(R*5.3)); c*=.74+.46*R; float rb=1-smoothstep(.0,.10,abs(U.x-.5)); c=lerp(c,c*1.45+float3(.012,.018,.002),rb*{rib}); SS=c*float3({sss})*float3(1.55,1.25,.75); RO={ro}+.18*frac(k*5.); return c;''','FLOAT3',dict(SS='FLOAT3',RO='FLOAT1'),V=(m.vc(),''),U=m.uv(0),R=r)
    w=m.hl(f'float p=dot(W.xy,float2(.13,.17)); float g=.6+.4*sin(T*.21+W.x*.021+W.y*.017); float3 o=float3(sin(T*1.13+p),sin(T*.97+p*1.3+1.),0)*{sway[0]}*g+float3(sin(T*4.1+W.x*2.3+W.z*1.7),sin(T*3.7+W.y*2.1),sin(T*4.7+W.x*1.9+W.y*2.7))*{sway[1]}*V.g*g; return o*saturate(W.z*.0+1.)*WI;','FLOAT3',W=W,T=t,V=(m.vc(),''),WI=m.one('CollectionParameter',collection=MPC,parameter_name='Wind'))
    if name=='Leaf_Palm': w=m.hl(SWAY+'float3 fl=float3(sin(T*4.3+V.b*21.+ph),sin(T*3.6+V.b*17.),sin(T*4.9+V.b*25.+V.r*9.))*float3(1.6,1.6,2.6)*V.g*V.g*(.35+.65*gu)*st; return sw+fl;','FLOAT3',V=(m.vc(),''),**swayin(m))
    m.out(BASE_COLOR=n,SUBSURFACE_COLOR=(n,'SS'),ROUGHNESS=(n,'RO'),SPECULAR=m.num(.45),NORMAL=m.one('VertexNormalWS'),WORLD_POSITION_OFFSET=w); m.done(); done.append(name)
for a in(('Leaf_Palm','.040,.082,.014','.085,.125,.022','.26,.20,.045','1.0,1.15,.35',.0,.36),('Leaf_Mango','.018,.046,.012','.040,.080,.018','.11,.10,.02','.9,1.15,.35',.35,.34),('Leaf_Jack','.016,.040,.012','.036,.072,.016','.20,.13,.02','.8,1.1,.35',.30,.30),('Leaf_Neem','.034,.072,.014','.070,.112,.022','.20,.17,.03','1.1,1.25,.35',.15,.48),('Leaf_Teak','.050,.085,.020','.095,.120,.030','.22,.15,.04','1.1,1.15,.4',.40,.5)):
    if want(a[0]): leaf(*a); await asyncio.sleep(0)
def solid(name,code,**inp):
    m=Mat(name,'T'); W=m.world3(); n=m.hl(code,'FLOAT3',dict(RO='FLOAT1'),R=m.one('PerInstanceRandom'),V=(m.vc(),''),U=m.uv(0),N=m.tx(NOISE,m.hl('return float2(W.x+W.y,W.z)*.35;','FLOAT2',W=W)),**{k:m.tx(t,m.hl(f'return U*float2({u});','FLOAT2',U=m.uv(0))) for k,(t,u) in inp.items() if not t.endswith('_N')}); m.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),SPECULAR=m.num(.35))
    for k,(t,u) in inp.items():
        if t.endswith('_N'): q=m.tx(t,m.hl(f'return U*float2({u});','FLOAT2',U=m.uv(0))); m.out(NORMAL=m.hl('return normalize(float3(A.xy*1.3,A.z));','FLOAT3',A=q))
    if name in('Leaf_Stem','Leaf_Dead','Coconut','Bark_Palm'): m.out(WORLD_POSITION_OFFSET=m.hl(SWAY+'return sw;','FLOAT3',**swayin(m)))
    m.done(); done.append(name)
if want('Leaf_Stem'): solid('Leaf_Stem','RO=.45; return lerp(float3(.11,.14,.03),float3(.16,.15,.05),N.r);')
if want('Leaf_Dead'): solid('Leaf_Dead','RO=.85; return lerp(float3(.15,.085,.035),float3(.24,.16,.075),V.r)*(.7+.5*N.r);')
if want('Coconut'): solid('Coconut','RO=.4; return lerp(float3(.10,.16,.025),float3(.30,.21,.04),step(.6,frac(R*9.3)))*(.6+.7*N.g);')
if want('Bark_Palm'): solid('Bark_Palm','RO=.88; float ring=smoothstep(.40,.5,abs(frac(U.y*8.+N.r*.3)-.5)); float3 c=D*float3(1.0,.98,.94)*(.75+.5*N.g); c*=1-.38*ring; c=lerp(c,float3(.055,.062,.030),smoothstep(.5,.8,N.b)*.45); return c;',D=('palm_tree_bark_D','1.,.7'),Q=('palm_tree_bark_N','1.,.7')); await asyncio.sleep(0)
if want('Bark_Tree'): solid('Bark_Tree','RO=.9; float3 c=D*float3(1.1,1.06,1.)*(.7+.55*N.g); c=lerp(c,float3(.060,.072,.030),smoothstep(.45,.75,N.b)*.6); return c;',D=('bark_brown_02_D','1.,.9'),Q=('bark_brown_02_N','1.,.9'))
json.dumps(done)
