# Unreal: the ground (grass, fallen leaves, red soil, paved yards, wet low spots) and the river, sea, streams. ARGS: names to make again
import unreal,sys,json,importlib,asyncio
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import R,B,MT,TX,NOISE,mel,eal,at,SM,BL,tex,MPC,Mat
WANT=[a for a in ARGS if a!='anylevel']; done=[]
def want(n): return not WANT or n in WANT
WB=B+'/Textures/Walls/T_WB_'; gm=eal.load_asset(TX+'GroundMask')
if gm.get_editor_property('srgb') or str(gm.get_editor_property('compression_settings')).find('BC7')<0: gm.set_editor_property('srgb',False); gm.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_BC7); gm.set_editor_property('address_x',unreal.TextureAddress.TA_CLAMP); gm.set_editor_property('address_y',unreal.TextureAddress.TA_CLAMP); eal.save_loaded_asset(gm,False)
unreal.SystemLibrary.execute_console_command(None,'grass.Enable 0')
if want('M_MG_Ground'):
    m=Mat('M_MG_Ground'); W=m.world(); u=m.mulc; t=m.one('Time'); mk=m.tx('GroundMask',m.hl('return W/10160.+.5;','FLOAT2',W=W),'LINEAR_COLOR',clamp=True)[0]; far=m.tx('/Game/NorthernSky/Textures/Surfaces/T_Land_Colour',m.hl('return W/13600.+.5;','FLOAT2',W=W),'LINEAR_COLOR',clamp=True); r1=m.tx(NOISE,m.hl('return W*.35+T*float2(.011,.007);','FLOAT2',W=W,T=t))
    n=m.hl('''float n=NA.r*.55+NB.g*.45; float sl=sqrt(saturate(1-VN.z*VN.z)); float can=smoothstep(.26,.58,MK.r+(n-.5)*.85); float bare=smoothstep(.42,.68,MK.g+.05+(NB.r-.5)*1.0+(NA.g-.5)*.35+(SM_.b-.5)*.22+(.5-GM.g)*.18); float pav=smoothstep(.44,.54,MK.b+(NB.b-.5)*.30); float wetl=MA;
float3 g1=G*float3(.42,.60,.25); float3 g2=G2*float3(.72,.84,.46); g1=lerp(g1,dot(g1,float3(.3,.55,.15))*float3(.90,1.,.50),.30); g2=lerp(g2,dot(g2,float3(.3,.55,.15))*float3(1.02,1.,.62),.30); float3 g=lerp(g1,g2,smoothstep(.40,.66,NA.g)); g=lerp(g,G2*float3(.80,.75,.50),smoothstep(.60,.82,NB.r*.6+NA.b*.4)*.55); g*=.56+.60*NB.b; g=lerp(g,dot(g,float3(.3,.55,.15))*float3(.92,1.,.62),.22); float3 l=lerp(L1*float3(.70,.62,.54),L2*float3(.80,.72,.60),smoothstep(.4,.6,NA.b)); l=lerp(l,g*.8,smoothstep(.50,.70,NB.g)*.55);
float3 s=lerp(S,S2,smoothstep(.50,.74,NA.r)*.7); s*=(.84+.32*NC.g)*lerp(1.,SM_.r,.5); float3 p=P*float3(.58,.53,.47)*(.72+.42*NB.r); p=lerp(p,float3(.045,.052,.020),smoothstep(.55,.75,NB.g)*.55); p=lerp(p,s,smoothstep(.40,.68,NC.b*.35+NB.r*.65)*.75);
float3 c=lerp(g,l,can); c=lerp(c,s,bare); c=lerp(c,p,pav); float rgh=.95; float2 nn=lerp(lerp(GN.xy*1.7,LN.xy*1.8,can),SN.xy*1.9,bare); nn=lerp(nn,PN.xy*.8,pav); float H=lerp(lerp(GM.g,.5,can),SM_.b,max(bare,pav*.5));
float film=saturate(.55+1.1*(NA.b-.5))*WET; float pk=NP.r*.62+NP.g*.38+wetl*.16+(.5-H)*.16-saturate((sl-.03)*14.)*.6-(1-max(bare,pav))*.10; float pud=smoothstep(.62,.70,pk)*WET; float rim=smoothstep(.50,.62,pk)*WET; c*=lerp(1.,.62,film); c*=lerp(1.,.74,rim*max(bare,pav)); float3 mud=float3(.072,.044,.025)*(.75+.5*NA.r); c=lerp(c,lerp(c*.42,mud,lerp(.8,.35,pav)),pud*.92); rgh=lerp(lerp(rgh,.52,film*max(bare,pav)),.035,pud); nn=lerp(nn,RP*.05,pud);
float hw=PZ+15.6; float sb=smoothstep(2.5,.9,hw+(NB.r-.5)*1.4); float3 shore=lerp(s*float3(.62,.60,.58),SA*float3(1.05,1.,.92)*(.8+.35*NB.g),smoothstep(-3700.,-4300.,W.x)); shore*=lerp(1.,.55,smoothstep(.75,.1,hw)); c=lerp(c,shore,sb*.94*(1-pav)); rgh=lerp(rgh,lerp(.9,.35,smoothstep(.75,.1,hw)),sb); c=lerp(c,float3(.016,.020,.014),smoothstep(-.05,-1.2,hw)*.93);
float f=smoothstep(9000,60000,D); float3 fc=max(FC*.36-float3(.024,.016,.032),float3(.004,.006,.003))*1.05; fc=lerp(fc,float3(.80,1.10,.42)*dot(fc,float3(.35,.45,.2)),.55); c=lerp(c,c*.45+fc*.55,f*.8);
RO=rgh; SP=lerp(.22,.28,pud); NO=normalize(VN+float3(nn*lerp(1.,.35,f),0)); return c;''','FLOAT3',dict(RO='FLOAT1',SP='FLOAT1',NO='FLOAT3'),W=W,VN=m.one('VertexNormalWS'),WET=m.wet(),D=m.one('PixelDepth'),MK=(mk,'RGB'),MA=(mk,'A'),FC=far,NA=m.tx(NOISE,u(W,.0117)),NB=m.tx(NOISE,u(W,.103)),NC=m.tx(NOISE,u(W,.57)),NP=m.tx(NOISE,u(W,.041)),RP=m.hl('return R.xy-.5;','FLOAT2',R=r1),
     G=m.tx('leafy_grass_D',u(W,.43)),GN=m.tx('leafy_grass_N',u(W,.43)),GM=m.tx('leafy_grass_M',u(W,.43)),G2=m.tx('sparse_grass_D',u(W,.31)),L1=m.tx('brown_mud_leaves_01_D',u(W,.44)),LN=m.tx('brown_mud_leaves_01_N',u(W,.44)),L2=m.tx('forest_leaves_03_D',u(W,.40)),S=m.tx(WB+'Soil_Red_D',u(W,.3125),'COLOR'),SN=m.tx(WB+'Soil_Red_N',u(W,.3125),'NORMAL'),SM_=m.tx(WB+'Soil_Red_M',u(W,.3125),'LINEAR_COLOR'),S2=m.tx(WB+'Soil_Gravel_D',u(W,.27),'COLOR'),SA=m.tx('coast_sand_01_D',u(W,.37)),PZ=m.hl('return P.z/100.;','FLOAT1',P=m.one('WorldPosition')),P=m.tx(WB+'Concrete_Road_D',u(W,.3125),'COLOR'),PN=m.tx(WB+'Concrete_Road_N',u(W,.3125),'NORMAL'))
    # where the automatic grass stands (u89_grass.py): the same soil, leaves and paving as in the colour above; the numbers are distances, see there
    if eal.does_asset_exist(B+'/Grass/GT_Meadow'):
        fd=m.tx(B+'/Textures/T_MG_GrassField',m.hl('return W/10160.+.5;','FLOAT2',W=W),'ALPHA',clamp=True); la=m.e('TextureSample',texture=eal.load_asset(NOISE),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS,sampler_source=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS,mip_value_mode=unreal.TextureMipValueMode.TMVM_MIP_LEVEL,const_mip_value=6); m.c(u(W,.0117),la,'UVs')      # calm noise: Unreal keeps one value per 1.25 m, kinds that change faster cancel each other out
        q=m.hl('''float3 L=(NA-.5)*2.4+.5; float can=smoothstep(.30,.60,MK.r+(L.b-.5)*.25); float bare=smoothstep(.48,.80,MK.g+(L.r-.5)*.35); float pav=smoothstep(.46,.60,MK.b+(L.g-.5)*.12); float f=FD.r*6.-2.; float shore=smoothstep(-13.4,-14.6,PZ);
float e=min(FD.r,1.28-bare*1.0-pav*1.4-can*.25-shore*1.5); e=min(e,1.); float d=step(.80,L.b+bare*.12); float r=(1-d)*step(.56,L.g+.10*smoothstep(3.2,1.2,f)); float k=(1-d)*(1-r)*step(L.r,.42); float g=(1-d)*(1-r)*(1-k); RO=r*e; SO=k*e; DO=d*e; EO=FD.r<.62?min(FD.r,1.10-pav*1.3-bare*.50-shore):0.; BO=smoothstep(.50,.60,L.g*.6+L.r*.4+.06*r)*min(FD.r,1.15-pav*1.4-bare*.5-shore*1.5); LO=min(FD.r,.30+can*.55-pav*1.2-shore)*step(.30,can); return g*e;''','FLOAT1',dict(RO='FLOAT1',SO='FLOAT1',DO='FLOAT1',EO='FLOAT1',BO='FLOAT1',LO='FLOAT1'),FD=fd,MK=(mk,'RGB'),NA=(la,'RGB'),PZ=m.hl('return P.z/100.;','FLOAT1',P=m.one('WorldPosition')))
        go=m.e('LandscapeGrassOutput'); L=[]
        for k in('Meadow','Rough','Short','Dry','Edge','Bush','Leaves'): gi=unreal.GrassInput(); gi.set_editor_property('name',k); gi.set_editor_property('grass_type',eal.load_asset(f'{B}/Grass/GT_{k}')); L.append(gi)
        go.set_editor_property('grass_types',L); [m.c((q,o_),go,k) for k,o_ in(('Meadow',''),('Rough','RO'),('Short','SO'),('Dry','DO'),('Edge','EO'),('Bush','BO'),('Leaves','LO'))]; done.append('grass')
    m.m.set_editor_property('tangent_space_normal',False); m.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),SPECULAR=(n,'SP'),NORMAL=(n,'NO')); G_=m.done(tall=False); done.append('ground')
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if isinstance(a,unreal.Landscape): a.set_editor_property('landscape_material',G_); done.append('on landscape')
await asyncio.sleep(0)
def water(name,sc,ab,rp,sp,rough):
    m=Mat(name,used_with_nanite=False,shading_model=SM.MSM_SINGLE_LAYER_WATER,tangent_space_normal=False); W=m.world(); t=m.one('Time'); f=lambda k,vx,vy:m.tx(NOISE,m.hl(f'return W*{k}+T*float2({vx},{vy});','FLOAT2',W=W,T=t)); a,b,c,d=f(.012,.0011,.0007),f(.047*rp,-.0021*sp,.0034*sp),f(.19*rp,.0072*sp,-.0051*sp),f(.83*rp,-.013*sp,.016*sp)
    n=m.hl('float f=saturate(1-D/60000.); float2 k=(A.xy-.5)*.035+(B.yz-.5)*.055+(C.xy-.5)*(.045+.05*f)+(E.yz-.5)*.07*f; k*=.55+.9*A.b; return normalize(float3(k,1));','FLOAT3',A=a,B=b,C=c,E=d,D=m.one('PixelDepth')); w=m.e('SingleLayerWaterMaterialOutput'); m.c(m.num(sc),w,'ScatteringCoefficients'); m.c(m.num(ab),w,'AbsorptionCoefficients'); m.c(m.num(.2),w,'PhaseG'); m.c(m.num(1.),w,'ColorScaleBehindWater'); m.out(BASE_COLOR=m.num([0.,0.,0.]),ROUGHNESS=m.num(rough),SPECULAR=m.num(.255),NORMAL=n,OPACITY=m.num(0.)); m.done(False); done.append(name)
# water is made by u82_water.py now
def want(n): return n in WANT and 'oldwater' in ARGS
if want('Water_River'): water('Water_River',[.0105,.0078,.0040],[.0030,.0036,.0068],1.,1.,.055); await asyncio.sleep(0)
if want('Water_Stream'): water('Water_Stream',[.020,.0125,.0062],[.0050,.0074,.0125],2.6,1.9,.05); await asyncio.sleep(0)
if want('Water_Sea'): water('Water_Sea',[.0030,.0042,.0040],[.0072,.0032,.0026],.55,1.3,.07)
json.dumps(done)
