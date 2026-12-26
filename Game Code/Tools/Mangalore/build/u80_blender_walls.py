# Unreal: the walls made in Blender (Blender/scripts/make_walls.py) on all houses and compound walls. Real Mangalore: mostly clean paint, mould only at the top edge, under ledges and near the ground.
# ARGS: import = load the pictures again, or names of surfaces to make again (none = pictures if missing + all surfaces)
import unreal,sys,json,importlib,asyncio,os
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import R,B,MT,NOISE,mel,eal,at,Mat
SRC='C:/Users/YOUR-NAME/Documents/Mangalore simulator/Blender Models/Free Models/Walls made in Blender/'; WT=B+'/Textures/Walls'; WANT=[a for a in ARGS if a not in('anylevel','import','again')]; done=[]; new=[]
SETS='Paint_Clean Paint_Old Paint_Peel Mould_Wall Cement_Plaster Laterite_New Laterite_Old Concrete_Block Stone_Cladding Concrete_Cast Tiles_Glazed Granite_Panels Asphalt_Road Asphalt_Old Concrete_Road Soil_Red Soil_Gravel Pavers'.split()
for n in [f'T_WB_{s}_{k}' for s in SETS for k in 'DNM']+['T_WB_Rain_Marks','T_WB_Waves','T_WB_Ripples','T_WB_Caustics']:
    if eal.does_asset_exist(f'{WT}/{n}') and 'again' not in ARGS: continue
    if not os.path.exists(SRC+n+'.png'): continue
    t=unreal.AssetImportTask(); t.filename=SRC+n+'.png'; t.destination_path=WT; t.destination_name=n; t.automated=True; t.replace_existing=True; t.save=False; at.import_asset_tasks([t]); x=eal.load_asset(f'{WT}/{n}'); k=n[-1]
    x.set_editor_property('srgb',k=='D'); x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP if k=='N' else unreal.TextureCompressionSettings.TC_DEFAULT if k=='D' else unreal.TextureCompressionSettings.TC_BC7); x.set_editor_property('lod_group',unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if k=='N' else unreal.TextureGroup.TEXTUREGROUP_WORLD); x.set_editor_property('max_texture_size',4096); x.set_editor_property('flip_green_channel',False)
    if k=='D': x.set_editor_property('compression_no_alpha',True)
    eal.save_loaded_asset(x,False); new.append(n); await asyncio.sleep(0)
def want(n): return ('import' not in ARGS) and (not WANT or n in WANT)
def tx(m,s,k,uv,kind): return m.tx(f'{WT}/T_WB_{s}_{k}',uv,kind)
def wall(m,s,uv,p,D=True):                       # one Blender wall: colour, normal, masks (paint left sits in the alpha)
    q=tx(m,s,'M',uv,'LINEAR_COLOR'); r={p+'N':tx(m,s,'N',uv,'NORMAL'),p+'M':q,p+'P':(q[0],'A')}
    if D: r[p+'D']=tx(m,s,'D',uv,'COLOR')
    return r
def rain(m,u,t,s,k=1.):                           # the rain marks: once measured from the top edge, once from the ground
    a=m.tx(f'{WT}/T_WB_Rain_Marks',m.hl(f'return float2(U.x*{.3125*k}+S*5.7,clamp(T.y*.3125,.004,.985));','FLOAT2',U=u,S=s,T=t),'LINEAR_COLOR'); b=m.tx(f'{WT}/T_WB_Rain_Marks',m.hl(f'return float2(U.x*{.3125*k}+S*3.3,clamp(1.-T.x*.3125,.015,.996));','FLOAT2',U=u,S=s,T=t),'LINEAR_COLOR'); return dict(RT=a,RD=(a[0],'A'),RG=b)
MARKS='''float dt=T.y,h=T.x; float run=RT.r*smoothstep(3.1,1.2,dt); c=lerp(c,c*float3(.46,.435,.39),run*(.10+.78*AG)*STR); c=lerp(c,float3(.062,.062,.052),saturate(RT.g*1.15)*smoothstep(.12,.95,AG)*.88*STR); c=lerp(c,c*float3(.40,.375,.33),RD*AG*.42*STR);
c=lerp(c,lerp(float3(.135,.098,.070),float3(.070,.075,.048),smoothstep(.35,.75,AG+NB.b*.3)),saturate(RG.b*1.1)*(.16+.60*AG)*STR); c*=lerp(1.,.80,smoothstep(.38,.0,h)); c*=lerp(1.,AO,.55);
'''
def out(m,n,sp=.35): m.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),SPECULAR=m.num(sp),NORMAL=m.hl('return normalize(float3(A.xy*1.15,A.z));','FLOAT3',A=(n,'NO'))); m.done(); done.append(m.m.get_name())
OU=dict(RO='FLOAT1',NO='FLOAT3')
# ---- houses: uv0 = metres on the wall, uv1.x = height over the ground, uv1.y = distance under the top edge, custom data 6 = age, 7 = seed
def hu(m,k=1.): return m.hl(f'return float2(U.x,-U.y)*{.3125*k}+float2(S*7.3,S*3.1);','FLOAT2',U=m.uv(0),S=m.pid(7,.37))
def hn(m): return dict(NA=m.tx(NOISE,m.hl('return U*.061+float2(S*7.3,S*3.1);','FLOAT2',U=m.uv(0),S=m.pid(7,.37))),NB=m.tx(NOISE,m.hl('return U*.23+float2(S*14.6,S*6.2);','FLOAT2',U=m.uv(0),S=m.pid(7,.37))),T=m.uv(1),AG=m.pid(6,.5))
def col(m,i,d): return m.hl('return float3(A,B,C);','FLOAT3',A=m.pid(i,d[0]),B=m.pid(i+1,d[1]),C=m.pid(i+2,d[2]))
CALM='float gy=dot(CO,float3(.3,.55,.15)); float3 k=lerp(CO,gy.xxx*float3(1.04,1.,.93),.26); k=lerp(k,k*1.10+.03,step(AG,.55)); '      # paint colours a little calmer and lighter, as the sun bleaches them
PAINTS=CALM+'''float wo=smoothstep(.46,.60,AG+(NA.r-.5)*.30); float wp=smoothstep(.80,.90,AG+(NB.g-.5)*.42+(NA.b-.5)*.30); float3 c=lerp(AD,k*AD*1.325,AP); c=lerp(c,lerp(BD,k*BD*1.42,BP),wo); c=lerp(c,lerp(CD,k*CD*1.46,CP),wp); c*=(.70+.20*NA.g)*(.93+.14*NB.r); c=lerp(c,dot(c,float3(.3,.55,.15))*float3(.98,.94,.84),.10+.12*smoothstep(.45,.75,NA.b)); float AO=lerp(lerp(AM.r,BM.r,wo),CM.r,wp); RO=lerp(lerp(AM.g,BM.g,wo),CM.g,wp); NO=lerp(lerp(AN,BN,wo),CN,wp);
'''
def paint(name,colr,s=1.):
    m=Mat(name,'H'); u=hu(m); n=m.hl(PAINTS+MARKS.replace('STR',str(s))+'return c;','FLOAT3',OU,CO=colr(m),**wall(m,'Paint_Clean',u,'A'),**wall(m,'Paint_Old',u,'B'),**wall(m,'Paint_Peel',u,'C'),**rain(m,m.uv(0),m.uv(1),m.pid(7,.37)),**hn(m)); out(m,n)
if want('H_Wall'): paint('H_Wall',lambda m:col(m,0,(.62,.56,.42)),1.3); await asyncio.sleep(0)
if want('H_Wall2'): paint('H_Wall2',lambda m:m.hl('float h=frac(S*37.7); float3 k=h<.18?float3(.20,.095,.070):h<.34?float3(.20,.198,.190):h<.48?float3(.36,.25,.155):h<.60?float3(.165,.185,.205):h<.72?float3(.32,.285,.21):h<.84?float3(.42,.36,.22):float3(.185,.21,.165); return lerp(k,B,.34);','FLOAT3',S=m.pid(7,.37),B=col(m,3,(.6,.58,.52))),1.2); await asyncio.sleep(0)
if want('H_Trim'): paint('H_Trim',lambda m:col(m,3,(.60,.58,.53)),1.15); await asyncio.sleep(0)
def single(name,s,tint='float3(1,1,1)',st=.8,spec=.35,k=1.):
    m=Mat(name,'H'); u=hu(m,k); n=m.hl(f'float3 c=AD*{tint}*(.86+.28*NA.g); float AO=AM.r; RO=AM.g; NO=AN; '+MARKS.replace('STR',str(st))+'return c;','FLOAT3',OU,S_=m.pid(7,.37),**wall(m,s,u,'A'),**rain(m,m.uv(0),m.uv(1),m.pid(7,.37)),**hn(m)); out(m,n,spec)
if want('H_Plinth'): single('H_Plinth','Cement_Plaster','lerp(float3(1.,1.,1.),float3(.86,.72,.62),step(.72,frac(S_*11.3)))',1.1); await asyncio.sleep(0)
if want('H_Block'): single('H_Block','Concrete_Block'); await asyncio.sleep(0)
if want('H_Stone'): single('H_Stone','Stone_Cladding','lerp(float3(1.12,1.12,1.12),float3(1.20,1.06,.90),step(.5,frac(S_*5.9)))',.45); await asyncio.sleep(0)
def two(m,u,ins,code,st): n=m.hl(code+MARKS.replace('STR',str(st))+'return c;','FLOAT3',OU,**wall(m,'Laterite_New',u,'A'),**wall(m,'Laterite_Old',u,'B'),**ins); out(m,n)
LAT='float wo=smoothstep(.40,.62,AG+(NA.r-.5)*.40+(NB.g-.5)*.22); float3 c=lerp(AD,BD,wo)*(.84+.32*NA.g); float AO=lerp(AM.r,BM.r,wo); RO=lerp(AM.g,BM.g,wo); NO=lerp(AN,BN,wo); '
if want('H_Laterite'): m=Mat('H_Laterite','H'); two(m,hu(m),dict(**rain(m,m.uv(0),m.uv(1),m.pid(7,.37)),**hn(m)),LAT,.6); await asyncio.sleep(0)
# ---- compound walls: colour and age sit in the vertex colour, places come from the world
def wn(m): w=m.world3(); return dict(NA=m.tx(NOISE,m.hl('return float2((W.x+W.y)*.07,W.z*.07);','FLOAT2',W=w)),NB=m.tx(NOISE,m.hl('return float2((W.x-W.y)*.27,W.z*.27);','FLOAT2',W=w)),T=m.uv(1),AG=(m.vc(),'A'))
def wu(m): return m.hl('return float2(U.x,-U.y)*.3125;','FLOAT2',U=m.uv(0))
def wr(m): return rain(m,m.hl('return float2(W.x+W.y,0);','FLOAT2',W=m.world3()),m.uv(1),m.num(.31),1.3)
if want('W_Plaster'):
    m=Mat('W_Plaster','P'); u=wu(m); n=m.hl(CALM+'''float wo=smoothstep(.34,.52,AG+(NA.r-.5)*.34); float wm=smoothstep(.52,.74,AG+(NB.g-.5)*.30+(NA.b-.5)*.30); float3 c=lerp(AD,k*AD*1.325,AP); c=lerp(c,lerp(BD,k*BD*1.42,BP),wo); c=lerp(c,lerp(CD,k*CD*1.52,CP),wm); c*=.88+.24*NA.g; float AO=lerp(lerp(AM.r,BM.r,wo),CM.r,wm); RO=lerp(lerp(AM.g,BM.g,wo),CM.g,wm); NO=lerp(lerp(AN,BN,wo),CN,wm);
'''+MARKS.replace('STR','1.1')+'return c;','FLOAT3',OU,CO=(m.vc(),''),**wall(m,'Paint_Clean',u,'A'),**wall(m,'Paint_Old',u,'B'),**wall(m,'Mould_Wall',u,'C'),**wr(m),**wn(m)); out(m,n); await asyncio.sleep(0)
if want('W_Laterite'): m=Mat('W_Laterite','P'); two(m,wu(m),dict(**wr(m),**wn(m)),LAT,.55); await asyncio.sleep(0)
if want('W_Block'):
    m=Mat('W_Block','P'); n=m.hl('float3 c=AD*(.84+.32*NA.g); float AO=AM.r; RO=AM.g; NO=AN; '+MARKS.replace('STR','.9')+'return c;','FLOAT3',OU,**wall(m,'Concrete_Block',wu(m),'A'),**wr(m),**wn(m)); out(m,n)
json.dumps(dict(pictures=len(new),surfaces=done))
