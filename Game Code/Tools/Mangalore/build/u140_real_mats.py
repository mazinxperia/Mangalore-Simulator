# Unreal: surfaces of the real buildings (Factory/game/r2_build.py, r3_tex.py). One main surface for all scans (colour and age sit in the points: rgb = root of the paint colour, a = age), plain, metal, lamps, letters, signs, glass. ARGS: pics = load the pictures again
import unreal,sys,json,importlib,asyncio,os
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import R,B,MT,NOISE,mel,eal,at,Mat,BL
S=R+'SourceFiles/Mangalore/real/'; T=B+'/Textures/Real'; SC=json.load(open(S+'scans.json')); SG=sorted(set(json.load(open(S+'signs.json')).values())); WT=B+'/Textures/Walls'; done=[]; new=0; F='Real'; TC=unreal.TextureCompressionSettings; tasks=[]
N_=[f'T_R_{k}_{c}' for k in SC for c in 'DNM']+SG
for n in N_:
    if eal.does_asset_exist(f'{T}/{n}') and 'pics' not in ARGS: continue
    t=unreal.AssetImportTask(); t.filename=S+f'tex/{n}.png'; t.destination_path=T; t.destination_name=n; t.automated=True; t.replace_existing=True; t.save=False; tasks.append((n,t))
for i in range(0,len(tasks),24):
    at.import_asset_tasks([t for _,t in tasks[i:i+24]]); await asyncio.sleep(0)
    for n,_ in tasks[i:i+24]:
        x=eal.load_asset(f'{T}/{n}'); k=n[-1] if n.startswith('T_R_') else 'S'
        for a,b in dict(srgb=k in 'DS',compression_settings=TC.TC_NORMALMAP if k=='N' else TC.TC_MASKS if k=='M' else TC.TC_BC7 if k=='S' else TC.TC_DEFAULT,lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if k=='N' else unreal.TextureGroup.TEXTUREGROUP_WORLD,flip_green_channel=False).items(): x.set_editor_property(a,b)
        eal.save_loaded_asset(x,False); new+=1
    await asyncio.sleep(0)
q=open(R+'Tools/Mangalore/build/u80_blender_walls.py',encoding='utf-8').read(); g=dict(WT=WT); exec(q[q.index('def rain('):q.index('def out(')],g); rain,MARKS=g['rain'],g['MARKS']; V=lambda m:(m.vc(),''); OU=dict(RO='FLOAT1',NO='FLOAT3')
def nn(m): w=m.world3(); return dict(NA=m.tx(NOISE,m.hl('return float2((W.x+W.y)*.07,W.z*.07);','FLOAT2',W=w)),NB=m.tx(NOISE,m.hl('return float2((W.x-W.y)*.27,W.z*.27);','FLOAT2',W=w)))
if True:
    m=Mat('M_R_Scan',F); k0='white_stucco'; u=m.hl('return float2(U.x,-U.y)/S;','FLOAT2',U=m.uv(0),S=m.par('Size',2.2)); tx=lambda c,kind:m.tx(f'{T}/T_R_{k0}_{c}',u,kind,par='P'+c)
    n=m.hl('''float3 L=V.rgb*V.rgb; float own=step(dot(L,1.),.004); float g=dot(D,float3(.2126,.7152,.0722))/ME; float lm=dot(L,float3(.2126,.7152,.0722)); float3 c=L*(g*K+1.-K); c=lerp(c,D*lm/ME,.12); c=lerp(c,D,own); c*=lerp(.87,1.02,smoothstep(.30,.70,NA.g)); float AO=M.r; RO=M.g; NO=N;
'''+MARKS.replace('STR','.85')+'return min(c,.80);','FLOAT3',OU,V=V(m),AG=(m.vc(),'A'),D=tx('D','COLOR'),N=tx('N','NORMAL'),M=tx('M','MASKS'),ME=m.par('Mean',.66),K=m.par('Struct',.5),T=m.uv(1),**rain(m,m.hl('return float2(W.x+W.y,0);','FLOAT2',W=m.world3()),m.uv(1),m.num(.31),1.3),**nn(m)); m.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),SPECULAR=m.num(.35),NORMAL=(n,'NO')); MS=m.done(); done.append('M_R_Scan'); await asyncio.sleep(0)
def plain(name,code,GRAIN=0,**k):
    m=Mat(name,F); n=m.hl('float3 c=V.rgb*V.rgb; RO=clamp(A,.05,.95); EM=0.; float k=NA.r*.55+NB.b*.45; '+code+' return min(c,.80);','FLOAT3',dict(RO='FLOAT1',EM='FLOAT3'),V=V(m),A=(m.vc(),'A'),LP=m.lamps(),**nn(m)); m.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),EMISSIVE_COLOR=(n,'EM'),**k); GRAIN and m.out(NORMAL=m.hl('return normalize(float3(N.xy*.55,1.));','FLOAT3',N=m.tx(WT+'/T_WB_Cement_Plaster_N',m.mulc(m.uv(0),.3125),'NORMAL'))); m.done(); done.append(name)
plain('R_Plain','c*=.86+.24*k; RO=saturate(RO+.26*(k-.45));',GRAIN=1); plain('R_Letter','EM=c*LP*.55; c*=.92+.12*k;'); plain('R_Lamp','EM=c*(.55+2.2*LP); RO=.5;'); await asyncio.sleep(0)
m=Mat('R_Metal',F); n=m.hl('float3 c=V.rgb*V.rgb; float k=NA.r*.55+NB.b*.45; RO=clamp(A+.18*(k-.4),.08,.9); return c*(.85+.25*k);','FLOAT3',dict(RO='FLOAT1'),V=V(m),A=(m.vc(),'A'),**nn(m)); m.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),METALLIC=m.num(.8)); m.done(); done.append('R_Metal')
m=Mat('M_R_Sign',F); t=m.tx(f'{T}/{SG[0]}',m.uv(0),'COLOR',par='Page',clamp=True); n=m.hl('float d=smoothstep(.55,.88,NA.r*.5+NB.g*.5); float3 c=T*(.84-.20*d); EM=T*V.r*.50*L; RO=lerp(.34,.62,d); return c;','FLOAT3',dict(RO='FLOAT1',EM='FLOAT3'),T=t,V=V(m),L=m.lamps(),**nn(m)); m.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),EMISSIVE_COLOR=(n,'EM')); MG=m.done(); done.append('M_R_Sign'); await asyncio.sleep(0)
m=Mat('R_ShopGlass',F,used_with_nanite=False,blend_mode=BL.BLEND_TRANSLUCENT,translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING,two_sided=False); n=m.hl('float fr=pow(1.-saturate(dot(C,N)),4.); float d=smoothstep(.45,.9,NA.r*.6+NB.g*.4)*.10; OP=saturate(.10+(1.-V.g)*.45+d+fr*.55); RO=.045+d*2.; return lerp(V.rgb*V.rgb*.10,float3(.22,.19,.15),d*3.);','FLOAT3',dict(OP='FLOAT1',RO='FLOAT1'),V=V(m),C=m.one('CameraVectorWS'),N=m.one('VertexNormalWS'),**nn(m)); m.out(BASE_COLOR=n,OPACITY=(n,'OP'),ROUGHNESS=(n,'RO'),SPECULAR=m.num(.9)); m.done(False,rain=False); done.append('R_ShopGlass'); await asyncio.sleep(0)
q=open(R+'Tools/Mangalore/build/u7_mat_houses.py',encoding='utf-8').read(); h=dict(Mat=Mat,F=F,done=done,NOISE=NOISE,unreal=unreal); exec(q[q.index('def glass('):q.index("if want('H_Glass')")],h)
for n,t in (('R_GlassBlue','float3(.012,.040,.080)'),('R_GlassGreen','float3(.010,.042,.030)'),('R_GlassMirror','float3(.050,.060,.066)')): h['glass'](n,.18,.0,t,.045); await asyncio.sleep(0)
def inst(n,par,tex={},num={}):
    p=f'{MT}/{F}/{n}'; i=eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(n,f'{MT}/{F}',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i,par); [mel.set_material_instance_texture_parameter_value(i,a,eal.load_asset(f'{T}/{b}')) for a,b in tex.items()]; [mel.set_material_instance_scalar_parameter_value(i,a,b) for a,b in num.items()]; mel.update_material_instance(i); eal.save_loaded_asset(i,False)
for i,(k,v) in enumerate(SC.items()): inst('R_'+k,MS,{'P'+c:f'T_R_{k}_{c}' for c in 'DNM'},dict(Size=v['size'],Mean=v['mean'],Struct=v['k'])); i%6==5 and await asyncio.sleep(0)
for i,n in enumerate(SG): inst('MI_'+n if 0 else n+'_M',MG,dict(Page=n)); i%20==19 and await asyncio.sleep(0)
json.dumps(dict(pictures=new,surfaces=done,scans=len(SC),signs=len(SG)))
