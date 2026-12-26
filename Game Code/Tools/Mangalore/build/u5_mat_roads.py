# Unreal: roads, footpaths, kerbs, soil and water after rain. ARGS: names to make again (none = all)
import unreal,sys,json,importlib,asyncio
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import R,B,MT,TX,NOISE,mel,eal,at,SM,BL,tex,MPC,Mat
WANT=[a for a in ARGS if a not in('anylevel','oldroads')]; done=[]
NEWROADS=('Road_Tar','Road_Highway','Road_Concrete','Road_Pavers','Road_Mud','Footpath','Kerb','Kerb_Yellow','Median_Soil','Road_Edge','Pothole')      # made by u81_clean_roads.py now; the old ones here only with 'oldroads'
def want(n): return (not WANT or n in WANT) and (n not in NEWROADS or 'oldroads' in ARGS)
# water after rain: film everywhere, puddles where it is flat and low. needs c,rgh,nn (normal xy), H height 0..1, W, sl slope, lowk extra
RAIN='''
float film=saturate(.62+1.1*(NA.b-.5))*WET; float pk=NP.r*.62+NP.g*.38+lowk+(.5-H)*.14-saturate((sl-.022)*16.)*.6; float PQ=PT-.135*RA; float pud=smoothstep(PQ,PQ+.10,pk)*WET; float rim=smoothstep(PQ-.12,PQ,pk)*WET;
c*=lerp(1.,DARK,film); c*=lerp(1.,.72,rim); float3 mudw=float3(.082,.052,.030)*(.75+.5*NA.r); c=lerp(c,lerp(c*.42,mudw,MUD),pud*.92); rgh=lerp(lerp(rgh,max(rgh*.45,.24-.11*RA),film),.035,pud); rgh=lerp(rgh,.16,rim*(1-pud)*.7); nn=lerp(nn,RP*.05,pud); if(RA>.01&&PD<2600.){ float2 rp=rr_.f(W,TT)*RA*saturate(1.6-PD/1700.); nn+=rp*(pud*.62+film*(1-pud)*.10); }
RO=rgh; SP=lerp(.42,.28,pud); NO=normalize(VN+float3(nn*NK*1.45,0)); return c;'''
def rain(m,code,mud,dark,pt,nk,mats,**inp):
    W=m.world(); t=m.one('Time'); r1=m.tx(NOISE,m.hl('return W*.35+T*float2(.011,.007);','FLOAT2',W=W,T=t)); 
    n=m.hl(mglib.RIPPLE+'float3 c; float rgh=.85; float2 nn=0; float H=.5; float lowk=0; float sl=sqrt(saturate(1-VN.z*VN.z));\n'+code+RAIN.replace('MUD',str(mud)).replace('DARK',str(dark)).replace('PT',str(pt)).replace('NK',str(nk)),'FLOAT3',dict(RO='FLOAT1',SP='FLOAT1',NO='FLOAT3'),W=W,VN=m.one('VertexNormalWS'),WET=m.wet(),NA=m.tx(NOISE,m.mulc(W,.0131)),NB=m.tx(NOISE,m.mulc(W,.113)),NC=m.tx(NOISE,m.mulc(W,.61)),NP=m.tx(NOISE,m.mulc(W,.047)),RP=m.hl('return R.xy-.5;','FLOAT2',R=r1),TT=t,RA=m.raining(),PD=m.one('PixelDepth'),**inp); m.m.set_editor_property('tangent_space_normal',False); m.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),SPECULAR=(n,'SP'),NORMAL=(n,'NO')); m.done(tall=False); done.append(m.m.get_name())
def road_in(m): return dict(NS=m.tx(NOISE,m.hl('return float2(U.x*.62+V.r*7.,U.y*.021);','FLOAT2',U=m.uv(0),V=(m.vc(),''))),U=m.uv(0),E=m.uv(1),V=(m.vc(),''),VA=(m.vc(),'A'))
def road_old(m): u=m.uv(0); return dict(NS=m.tx(NOISE,m.hl('return float2(U.x*.62,U.y*.021);','FLOAT2',U=u)),U=m.hl('return float2(U.x-4.,U.y);','FLOAT2',U=u),E=m.hl('return float2(min(U.x,8.-U.x),4.);','FLOAT2',U=u),V=m.num([.40,.25,0.]),VA=m.num(.24))
HEAD='float tone=V.r,code=floor(V.g*8+.5),jn=V.b,wear=VA,e=max(E.x,0),hw=E.y,at=abs(U.x),ov=saturate(-E.x*7.);\n'      # ov: the bank of earth beside the road (a4_road_mesh.py shoulder)
DUST='''float tr=smoothstep(.43,.70,NS.r*.55+NS.g*.45+(NA.g-.5)*.95+wear*.20-.03)*(1-.3*jn); c=lerp(c,S*float3(.92,.80,.69)*(.62+.6*NS.b),tr*.60); rgh=lerp(rgh,.92,tr*.7); H=lerp(H,SH,tr*.6); nn=lerp(nn,SN.xy,tr*.5); float wt=1-smoothstep(.14,.40,abs(abs(at-hw*.5)-.78)); c*=1-.17*wt; c*=.76+.48*NA.b; float dw=.25+.55*wear+1.7*wear*smoothstep(.35,.75,NA.g); float du=saturate(1.25-e/dw+(NB.r-.5)*1.3+(SH-.5)*.35); du=saturate(du+saturate((NA.r-.55)*2.2)*(NB.b)*.42*wear); du=max(du,ov); float3 so=S*float3(1.0,.92,.86); c=lerp(c,so,max(du*.93,ov)); rgh=lerp(rgh,.93,du); nn=lerp(nn,SN.xy,du); H=lerp(H,SH,du); lowk+=.13*smoothstep(1.6,.1,e)+.06*wear; lowk-=ov;
'''
PAINT='''float L=0; if(code>.5){ float dash=step(frac(U.y/7.5),.40); float mid=(1-smoothstep(.055,.072,at))*dash; float edge=(1-smoothstep(.05,.066,abs(at-(hw-.36))))*step(3.0,hw); L=code<2.5?max(mid,edge):mid*.85; L*=(1-jn)*smoothstep(.30,.52,NC.r*.5+NB.g*.5+(1-wear)*.34)*.92; float3 pc=float3(.60,.59,.55); if(code>1.5&&code<2.5&&U.x<0&&at>hw*.5) pc=float3(.62,.36,.045); c=lerp(c,pc*(.72+.4*NC.g),L); rgh=lerp(rgh,.62,L); }
'''
if want('Road_Tar'):
    m=Mat('Road_Tar'); W=m.world(); u=m.mulc; rain(m,HEAD+'''float old=saturate(wear*1.25+(NA.g-.5)*1.3+(NB.g-.5)*.5); float3 a=lerp(A*float3(.40,.375,.345),C2*1.05,smoothstep(.40,.68,NA.r)); c=lerp(a,BB*float3(.60,.565,.52),smoothstep(.42,.72,old)); H=lerp(.55,BM.g,smoothstep(.42,.72,old)); nn=lerp(AN.xy,BN.xy*1.2,smoothstep(.42,.72,old)); c*=.70+.55*tone; rgh=.88;
float2 pu=float2(U.x*.16+tone*7,U.y*.05); float pm=smoothstep(.63,.655,frac(sin(dot(floor(pu*float2(1.7,2.2)),float2(41.3,17.7))+tone*91)*917.3)*.62+NB.r*.30)*step(.35,wear); c=lerp(c,float3(.027,.025,.023)*(.8+.6*NC.r),pm*.88); nn=lerp(nn,CN.xy*1.3,pm);
'''+PAINT+DUST,.55,.52,.635,.85,None,A=m.tx('asphalt_04_D',u(W,.31)),AN=m.tx('asphalt_04_N',u(W,.31)),BB=m.tx('asphalt_02_D',u(W,.27)),BN=m.tx('asphalt_02_N',u(W,.27)),BM=m.tx('asphalt_02_M',u(W,.27)),C2=m.tx('worn_asphalt_D',u(W,.42)),CN=m.tx('worn_asphalt_N',u(W,.42)),S=m.tx('red_mud_stones_D',u(W,.36)),SN=m.tx('red_mud_stones_N',u(W,.36)),SH=(m.tx('red_mud_stones_M',u(W,.36))[0],'G'),**road_in(m)); await asyncio.sleep(0)
if want('Road_Highway'):
    m=Mat('Road_Highway'); W=m.world(); u=m.mulc; rain(m,HEAD+'''float old=saturate(wear*1.25+(NA.g-.5)*1.3+(NB.g-.5)*.5); float3 a=lerp(A*float3(.40,.375,.345),C2*1.05,smoothstep(.40,.68,NA.r)); c=lerp(a,BB*float3(.60,.565,.52),smoothstep(.42,.72,old)); H=lerp(.55,BM.g,smoothstep(.42,.72,old)); nn=lerp(AN.xy,BN.xy*1.2,smoothstep(.42,.72,old)); c*=.70+.55*tone; rgh=.88;
float2 pu=float2(U.x*.16+tone*7,U.y*.05); float pm=smoothstep(.63,.655,frac(sin(dot(floor(pu*float2(1.7,2.2)),float2(41.3,17.7))+tone*91)*917.3)*.62+NB.r*.30)*step(.35,wear); c=lerp(c,float3(.027,.025,.023)*(.8+.6*NC.r),pm*.88); nn=lerp(nn,CN.xy*1.3,pm);
'''+PAINT+DUST,.55,.52,.635,.85,None,A=m.tx('asphalt_04_D',u(W,.31)),AN=m.tx('asphalt_04_N',u(W,.31)),BB=m.tx('asphalt_02_D',u(W,.27)),BN=m.tx('asphalt_02_N',u(W,.27)),BM=m.tx('asphalt_02_M',u(W,.27)),C2=m.tx('worn_asphalt_D',u(W,.42)),CN=m.tx('worn_asphalt_N',u(W,.42)),S=m.tx('red_mud_stones_D',u(W,.36)),SN=m.tx('red_mud_stones_N',u(W,.36)),SH=(m.tx('red_mud_stones_M',u(W,.36))[0],'G'),**road_old(m)); await asyncio.sleep(0)
if want('Road_Concrete'):
    m=Mat('Road_Concrete'); W=m.world(); u=m.mulc; rain(m,HEAD+'''float old=saturate(wear*1.15+(NA.g-.5)*1.5+(NB.g-.5)*.6); float3 a=A*float3(1.02,.97,.90); float3 b=BB*float3(1.55,1.50,1.42); c=lerp(a,b,smoothstep(.30,.75,NA.r*.6+NB.b*.4)); float ck=smoothstep(.52,.80,old); c=lerp(c,CK*float3(.98,.95,.92),ck*.85); H=lerp(AM.g*.5+.3,CM.g,ck); nn=lerp(AN.xy*.8,CN.xy,ck); c*=.74+.42*tone; rgh=.86;
float slab=frac(U.y/4.5); float j1=1-smoothstep(.008,.016,min(slab,1-slab)*4.5); float j2=(1-smoothstep(.008,.018,at))*step(2.6,hw); float J=max(j1,j2)*(1-jn); float id=frac(sin(floor(U.y/4.5)*12.9+sign(U.x)*4.1*step(2.6,hw)+tone*77)*4371.7); c*=lerp(1.,.86+.26*id,1-jn); c=lerp(c,float3(.045,.034,.025),J*.85); nn*=1-J; c*=1-.20*(1-smoothstep(.10,.55,abs(at-hw*.48)))*(1-jn);
'''+PAINT+DUST,.55,.64,.64,.8,None,A=m.tx('dirty_concrete_D',u(W,.25)),AN=m.tx('dirty_concrete_N',u(W,.25)),AM=m.tx('dirty_concrete_M',u(W,.25)),BB=m.tx('concrete_floor_damaged_01_D',u(W,.21)),CK=m.tx('cracked_concrete_D',u(W,.22)),CN=m.tx('cracked_concrete_N',u(W,.22)),CM=m.tx('cracked_concrete_M',u(W,.22)),S=m.tx('red_mud_stones_D',u(W,.36)),SN=m.tx('red_mud_stones_N',u(W,.36)),SH=(m.tx('red_mud_stones_M',u(W,.36))[0],'G'),**road_in(m)); await asyncio.sleep(0)
if want('Road_Pavers'):
    m=Mat('Road_Pavers'); u0=m.uv(0); W=m.world(); u=m.mulc; rain(m,HEAD+'''float k=step(.5,tone); float3 g1=A*lerp(float3(1.1,1.05,1.),float3(1.5,.62,.48),step(.5,frac(floor(U.y/1.2)*.5+floor((U.x+hw)/1.2)*.5))*step(.3,tone)); float3 g2=BB*float3(1.15,1.02,.95); c=lerp(g1,g2,k); H=lerp(AM.g,BM.g,k); nn=lerp(AN.xy,BN.xy,k)*1.2; c*=.75+.4*NA.r; c=lerp(c,float3(.055,.062,.022),saturate((.36-H)*3.5)*smoothstep(.45,.75,NA.g)); rgh=.84;
'''+DUST,.5,.60,.65,1.,None,A=m.tx('concrete_pavers_D',u(u0,.62)),AN=m.tx('concrete_pavers_N',u(u0,.62)),AM=m.tx('concrete_pavers_M',u(u0,.62)),BB=m.tx('interlocking_concrete_pavers_D',u(u0,.55)),BN=m.tx('interlocking_concrete_pavers_N',u(u0,.55)),BM=m.tx('interlocking_concrete_pavers_M',u(u0,.55)),S=m.tx('red_mud_stones_D',u(W,.36)),SN=m.tx('red_mud_stones_N',u(W,.36)),SH=(m.tx('red_mud_stones_M',u(W,.36))[0],'G'),**road_in(m)); await asyncio.sleep(0)
if want('Road_Mud'):
    m=Mat('Road_Mud'); W=m.world(); u=m.mulc; rain(m,HEAD+'''float t2=smoothstep(.25,.0,abs(at-.72)); float3 a=S*float3(.95,.86,.80); float3 b=G*float3(.62,.46,.38); c=lerp(a,b,smoothstep(.38,.66,NA.r*.5+NB.g*.5)); H=SH; nn=SN.xy*1.2; c*=1-.22*t2; float br=smoothstep(.40,.72,NB.b*.55+NC.g*.45); float gm=smoothstep(.34,.12,at)*smoothstep(.52,.70,NB.r)*.45+smoothstep(.42,.02,e+(NC.r-.5)*.5)*br*.75; float3 gc=GR*float3(.40,.40,.22); gc=lerp(gc,dot(gc,float3(.3,.55,.15))*float3(1.15,.98,.62),.35+.3*NOON); c=lerp(c,gc,saturate(gm)); rgh=.93; lowk+=.16*t2+.05; lowk-=ov;
''',.75,.58,.60,1.2,None,S=m.tx('red_mud_stones_D',u(W,.36)),SN=m.tx('red_mud_stones_N',u(W,.36)),SH=(m.tx('red_mud_stones_M',u(W,.36))[0],'G'),G=m.tx('gravel_road_D',u(W,.33)),GR=m.tx('leafy_grass_D',u(W,.42)),NOON=m.cp('Noon'),**road_in(m)); await asyncio.sleep(0)
if want('Footpath'):
    m=Mat('Footpath'); W=m.world(); u=m.mulc; u0=m.uv(0); rain(m,'''float tone=V.r,wear=VA; float2 q=U; float slab=step(.52,tone); float chk=step(.5,frac(floor(q.x/.9)*.5+floor(q.y/.45)*.5)); float3 pv=P1*lerp(float3(1.25,1.18,1.1),float3(1.65,.60,.46),chk); float fr=frac(q.x/.62); float j=1-smoothstep(.012,.03,min(fr,1-fr)*.62); float id=frac(sin(floor(q.x/.62)*17.3+tone*50)*3711.7); float3 sb=C1*float3(1.18,1.13,1.05)*(.62+.6*id); sb=lerp(sb,float3(.02,.018,.014),j); c=lerp(pv,sb,slab); H=lerp(PM.g,.5,slab); nn=lerp(PN.xy*1.1,CN.xy*(1-j),slab); c*=.72+.5*NA.g; float mo=smoothstep(.50,.72,NB.g*.6+NA.b*.4)*saturate(1.2-H*1.1); c=lerp(c,float3(.052,.062,.020),mo*.75); float du=smoothstep(.42,.75,NB.r*.55+NA.r*.45)*.75; c=lerp(c,S*float3(1,.9,.84),du); rgh=.86;
''',.45,.60,.60,1.,None,U=u0,V=(m.vc(),''),VA=(m.vc(),'A'),P1=m.tx('concrete_pavers_D',u(u0,.62)),PN=m.tx('concrete_pavers_N',u(u0,.62)),PM=m.tx('concrete_pavers_M',u(u0,.62)),C1=m.tx('dirty_concrete_D',u(W,.31)),CN=m.tx('dirty_concrete_N',u(W,.31)),S=m.tx('red_mud_stones_D',u(W,.36))); await asyncio.sleep(0)
def kerb(n,cols):
    m=Mat(n); W=m.world(); u0=m.uv(0); w3=m.world3(); rain(m,f'''float wear=VA; float st=step(.5,frac(U.x/1.5)); float3 pa=lerp({cols[0]},{cols[1]},st); float3 co=C1*float3(1.1,1.05,.98); float pw=smoothstep(.30,.52,NC.r*.45+NB.g*.55-{cols[2]}+.30*(1-wear)); c=lerp(co,pa*(.70+.45*NC.g),pw); float gr=smoothstep(.45,.75,NB.b*.6+NC.b*.4); c=lerp(c,float3(.060,.036,.020),gr*.65); rgh=.8; sl=.5;
''',.5,.70,.9,.3,None,U=u0,V=(m.vc(),''),VA=(m.vc(),'A'),C1=m.tx('dirty_concrete_D',m.mulc(u0,.5)))
if want('Kerb'): kerb('Kerb',('float3(.60,.60,.57)','float3(.030,.030,.032)','.10')); await asyncio.sleep(0)
if want('Kerb_Yellow'): kerb('Kerb_Yellow',('float3(.64,.36,.030)','float3(.026,.026,.028)','.02')); await asyncio.sleep(0)
if want('Median_Soil'):
    m=Mat('Median_Soil'); W=m.world(); u=m.mulc; rain(m,'''c=lerp(G*float3(.60,.80,.36),S*float3(.95,.86,.80),smoothstep(.40,.62,NB.r*.6+NA.g*.4)); nn=GN.xy; rgh=.94;
''',.7,.6,.72,1.2,None,G=m.tx('leafy_grass_D',u(W,.42)),GN=m.tx('leafy_grass_N',u(W,.42)),S=m.tx('red_mud_stones_D',u(W,.36))); await asyncio.sleep(0)
if want('Road_Edge'):
    m=Mat('Road_Edge'); W=m.world(); u0=m.uv(0); rain(m,'''c=lerp(C1*float3(.6,.55,.5),S*float3(.8,.72,.66),smoothstep(.35,.6,NB.r)); rgh=.93; sl=.5;
''',.5,.62,.9,.2,None,C1=m.tx('dirty_concrete_D',m.mulc(u0,.5)),S=m.tx('red_mud_stones_D',m.mulc(u0,.5))); await asyncio.sleep(0)
if want('Bridge_Concrete'):
    m=Mat('Bridge_Concrete'); W=m.world(); u0=m.uv(0); rain(m,'''c=C1*float3(1.18,1.13,1.06); float st=smoothstep(.35,.85,L.r)*.75*smoothstep(.75,.35,abs(VN.z)); c*=1-st; c=lerp(c,float3(.045,.052,.020),smoothstep(.55,.8,NB.g)*.5); nn=0; rgh=.88; sl=.5;
''',.4,.72,.95,.2,None,C1=m.tx('dirty_concrete_D',m.mulc(u0,.3)),L=m.tx('Leaks_M',m.hl('return float2(U.x*.27,-U.y*.45);','FLOAT2',U=u0))); await asyncio.sleep(0)
for FN_ in('Fly_Paint','Fly_Stripe'):
    if not want(FN_): continue
    #      # Pumpwell flyover: really painted purple, but by hand, years ago: faded, streaked by rain, dusty, concrete showing through
    m=Mat(FN_); W=m.world(); u0=m.hl('return abs(N.z)>.7?W:float2(W.y,P.z/100.);','FLOAT2',W=W,N=m.one('VertexNormalWS'),P=m.one('WorldPosition'));      # the flyover runs north to south; its edge has no picture coordinates of its own
    rain(m,('''float kk=frac(W.y/9.6); float3 pa=(kk<.25?float3(.100,.055,.150):kk<.5?float3(.300,.300,.270):kk<.75?float3(.100,.215,.390):float3(.300,.300,.270))*(.76+.48*NB.b)*(.84+.32*NA.g);''' if FN_=='Fly_Stripe' else '''float3 pa=float3(.112,.062,.132)*(.76+.48*NB.b)*(.84+.32*NA.g);''')+''' float st=smoothstep(.35,.85,L.r)*smoothstep(.75,.35,abs(VN.z)); float off=saturate(smoothstep(.58,.74,NC.r*.40+NB.g*.60)*.60+st*.40); float2 pg=float2(U.x/1.62+.5*fmod(floor(abs(U.y)/.86),2.),U.y/.86); float2 pe=(.5-abs(frac(pg)-.5))*float2(1.62,.86); float fd=saturate(1-D/9000.); float jo=(1-smoothstep(.008,.022,min(pe.x,pe.y)))*fd*step(.5,abs(VN.z)<.35?1.:0.); float ph=frac(sin(dot(floor(pg),float2(41.3,17.7)))*917.3); pa*=.90+.20*ph; c=lerp(pa,C1*float3(1.02,.98,.92),off); c*=1-jo*.62; c*=1-st*.50; c=lerp(c,S*float3(.95,.85,.75),.14+.26*smoothstep(.45,.75,NA.b)); nn=0; rgh=.88; sl=.5;
''',.4,.72,.95,.2,None,C1=m.tx('dirty_concrete_D',m.mulc(u0,.3)),S=m.tx('red_mud_stones_D',m.mulc(u0,.4)),L=m.tx('Leaks_M',m.hl('return float2(U.x*.27,-U.y*.45);','FLOAT2',U=u0)),U=u0,D=m.one('PixelDepth')); await asyncio.sleep(0)
if want('Pothole'):
    m=Mat('Pothole'); W=m.world(); u=m.mulc; rain(m,'''float d=V.r; float3 tar=T1*float3(.75,.75,.78)*(.6+.6*NC.r); float3 gr=G*float3(.62,.52,.44); float3 mu=S*float3(.72,.60,.52); c=lerp(tar,gr,smoothstep(.15,.45,d+(NC.g-.5)*.4)); c=lerp(c,mu,smoothstep(.5,.8,d+(NB.g-.5)*.5)); nn=TN.xy*1.4; rgh=.92; sl=.4;
''',.7,.58,.95,1.2,None,V=(m.vc(),''),T1=m.tx('worn_asphalt_D',u(W,.6)),TN=m.tx('worn_asphalt_N',u(W,.6)),G=m.tx('brown_mud_D',u(W,.7)),S=m.tx('red_mud_stones_D',u(W,.5))); await asyncio.sleep(0)
if want('Puddle_Water'):
    m=Mat('Puddle_Water'); W=m.world(); t=m.one('Time'); a=m.tx(NOISE,m.hl('return W*.42+T*float2(.013,.008);','FLOAT2',W=W,T=t)); b=m.tx(NOISE,m.hl('return W*1.7-T*float2(.021,.017);','FLOAT2',W=W,T=t)); n=m.tx(NOISE,m.mulc(W,.09)); m.m.set_editor_property('tangent_space_normal',False); m.out(BASE_COLOR=m.hl('return lerp(float3(.070,.044,.025),float3(.034,.026,.018),smoothstep(.35,.65,N.r));','FLOAT3',N=n),ROUGHNESS=m.num(.035),SPECULAR=m.num(.28),NORMAL=m.hl('return normalize(float3((A.xy-.5)*.045+(B.yz-.5)*.02,1));','FLOAT3',A=a,B=b)); m.done(False); done.append('Puddle_Water')
if 'Fly_Paint' in done:      # onto the pieces of the old highway
    f=eal.load_asset(MT+'/Fly_Paint')
    for q in eal.list_assets(B+'/Meshes/OldHW',False):
        a=eal.load_asset(q); ch=False
        if not isinstance(a,unreal.StaticMesh): continue
        for i,k in enumerate(a.static_materials):
            w_=str(k.material_slot_name)+(k.material_interface.get_name() if k.material_interface else '')
            if 'Purple' in w_ or 'Fly_Paint' in w_: a.set_material(i,f); ch=True
            elif 'Stripe' in w_ or 'Striped_Parapet' in a.get_name(): a.set_material(i,eal.load_asset(MT+'/Fly_Stripe')); ch=True
        if ch: eal.save_loaded_asset(a,False); done.append(a.get_name())
json.dumps(done)
