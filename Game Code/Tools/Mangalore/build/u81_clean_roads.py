# Unreal: roads, footpaths, kerbs and the ground with the surfaces made in Blender (make_walls.py only=ground): grey sun-bleached asphalt, light concrete, soil only along the edges, wet only when it rains (number Wet).
# ARGS: names to make again (none = all)
import unreal
_s=open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build/u5_mat_roads.py',encoding='utf-8').read(); exec(_s[:_s.index("NEWROADS=")]); exec(_s[_s.index("# water after rain"):_s.index("if want('Road_Tar'):")])
def want(n): return not WANT or n in WANT
WT=B+'/Textures/Walls/T_WB_'
def wb(m,s,uv,p,D=True,N=True):
    r={p+'M':m.tx(WT+s+'_M',uv,'LINEAR_COLOR')}
    if N: r[p+'N']=m.tx(WT+s+'_N',uv,'NORMAL')
    if D: r[p+'D']=m.tx(WT+s+'_D',uv,'COLOR')
    return r
def wa(m,s,uv,p): q=wb(m,s,uv,p); q[p+'P']=(q[p+'M'][0],'A'); return q
# soil and dust: a ragged strip along the edge, a thin veil beside it, the lane itself stays clean
SOIL='''float dw=.12+.34*wear+.80*wear*smoothstep(.45,.82,NA.g); float du=saturate(1.12-e/dw+(NB.r-.5)*1.15+(SM.b-.5)*.40); du=max(du,ov); float vl=smoothstep(.46,.80,NS.r*.5+NA.g*.5)*smoothstep(2.6,.1,e)*(.16+.30*wear); float3 so=SD*(.86+.28*NB.b); c=lerp(c,so*1.06,vl); c=lerp(c,so*lerp(1.,SM.r,.6),max(du*.95,ov)); rgh=lerp(rgh,.93,max(du,vl*.6)); nn=lerp(nn,SN.xy,du); H=lerp(H,SM.b,du); lowk+=.12*smoothstep(1.4,.1,e)+.04*wear; lowk-=ov;
'''
TAR='''float old=smoothstep(.52,.80,saturate(wear*1.02+(NA.g-.5)*1.0+(NB.g-.5)*.45)); c=lerp(AD,BD,old)*1.24; H=lerp(AM.b,BM.b,old); nn=lerp(AN.xy,BN.xy,old); rgh=lerp(AM.g,BM.g,old); c*=(.93+.16*tone)*(.84+.32*NA.b)*(.93+.14*NB.r); c*=lerp(1.,lerp(AM.r,BM.r,old),.6);
float wt=1-smoothstep(.16,.50,abs(abs(at-hw*.5)-.78)); c*=1.-.09*wt*(1-jn); rgh=lerp(rgh,max(rgh*.70,.44),wt*.85*(1-jn)); float oil=(1-smoothstep(.05,.42,abs(at-hw*.5)))*smoothstep(.45,.75,NC.b*.4+NB.g*.6); c*=1.-.16*oil*(1-jn);
float2 pu=float2(U.x*.16+tone*7,U.y*.05); float pm=smoothstep(.690,.705,frac(sin(dot(floor(pu*float2(1.7,2.2)),float2(41.3,17.7))+tone*91)*917.3)*.62+NB.r*.30)*step(.35,wear); c=lerp(c,AD*.62,pm*.85); nn=lerp(nn,AN.xy*.7,pm);
'''
for nme,inp in(('Road_Tar',road_in),('Road_Highway',road_old)):
    if want(nme): m=Mat(nme); W=m.world(); u=m.mulc(W,.3125); rain(m,HEAD+TAR+PAINT+SOIL,.55,.56,.640,1.,None,**wb(m,'Asphalt_Road',u,'A'),**wb(m,'Asphalt_Old',m.hl('return W*.2857+float2(.37,.61);','FLOAT2',W=W),'B'),**wb(m,'Soil_Red',u,'S'),**inp(m)); await asyncio.sleep(0)
if want('Road_Concrete'):
    m=Mat('Road_Concrete'); W=m.world(); u=m.mulc(W,.3125); rain(m,HEAD+'''c=AD*.70; H=AM.b; nn=AN.xy; rgh=AM.g; c*=(.90+.18*tone)*(.84+.32*NA.b); float st=smoothstep(.50,.80,NA.r*.45+NB.g*.55)*(.25+.45*wear); c=lerp(c,c*float3(.62,.58,.52),st);
float slab=frac(U.y/4.5); float j1=1-smoothstep(.006,.014,min(slab,1-slab)*4.5); float j2=(1-smoothstep(.006,.016,at))*step(2.6,hw); float J=max(j1,j2)*(1-jn); float id=frac(sin(floor(U.y/4.5)*12.9+sign(U.x)*4.1*step(2.6,hw)+tone*77)*4371.7); c*=lerp(1.,.90+.18*id,1-jn); c=lerp(c,float3(.060,.052,.042),J*.9); nn*=1-J; float dt_=abs(abs(at-hw*.5)-.76); float wt=(1-smoothstep(.10,.40,dt_))*(1-saturate(jn))*saturate(.35+wear); float pat=smoothstep(.43,.71,.65*NA.g+.35*NB.r); float pol=wt*lerp(.35,1.,pat); float fix=step(.86,id)*(1-jn); c*=lerp(1.,.80,fix); c=lerp(c,c*float3(1.06,1.0,.92),pat*.6); c*=.90+.16*pat; c*=1.-.13*pol; float gut=smoothstep(.9,.1,e)*(.4+.6*NB.g); c*=1.-.24*gut; nn*=lerp(1.,1.7,max(fix,pat*.6)); rgh=clamp(rgh-.16*pol+.07*(pat-.5)+.05*fix,.46,.95); c*=lerp(1.,AM.r,.6);
'''+PAINT+SOIL,.60,.62,.645,.9,None,**wb(m,'Concrete_Road',u,'A'),**wb(m,'Soil_Red',u,'S'),**road_in(m)); await asyncio.sleep(0)
TINT='float3 RED=float3(.262,.116,.087),GRY=float3(.300,.292,.272),YEL=float3(.352,.262,.130); '
if want('Road_Pavers'):
    m=Mat('Road_Pavers'); W=m.world(); v=m.mulc(m.uv(0),.3125); rain(m,HEAD+TINT+'''float chk=step(.5,frac(floor(U.y/1.2)*.5+floor((U.x+hw)/1.2)*.5)); float3 t=tone<.34?RED:tone<.67?lerp(GRY,RED,chk):GRY; c=lerp(AD*.62,AD*t*1.60,AP)*(.84+.32*NA.r); H=AM.b; nn=AN.xy; rgh=AM.g; c*=lerp(1.,AM.r,.7);
'''+SOIL,.55,.62,.65,1.1,None,**wa(m,'Pavers',v,'A'),**wb(m,'Soil_Red',m.mulc(W,.3125),'S'),**road_in(m)); await asyncio.sleep(0)
if want('Road_Mud'):
    m=Mat('Road_Mud'); W=m.world(); u=m.mulc(W,.3125); rain(m,HEAD+'''float t2=smoothstep(.30,.0,abs(at-.74)); float gv=smoothstep(.40,.64,NA.r*.5+NB.g*.5+.10*t2); c=lerp(SD,GD,gv*.75); H=lerp(SM.b,GM.b,gv); nn=lerp(SN.xy,GN.xy,gv); c*=(1-.10*t2)*(.84+.32*NA.b); c*=lerp(1.,lerp(SM.r,GM.r,gv),.6); float br=smoothstep(.40,.70,NB.b*.55+NC.g*.45); float gm=smoothstep(.38,.12,at)*smoothstep(.48,.66,NB.r)*.70+smoothstep(.50,.02,e+(NC.r-.5)*.5)*br*.85; float3 gc=LG*float3(.44,.60,.26); c=lerp(c,gc,saturate(gm)); rgh=.94; lowk+=.16*t2+.05; lowk-=ov;
''',.75,.60,.61,1.2,None,**wb(m,'Soil_Red',u,'S'),**wb(m,'Soil_Gravel',m.hl('return W*.2857+float2(.13,.71);','FLOAT2',W=W),'G'),LG=m.tx('leafy_grass_D',m.mulc(W,.42)),**road_in(m)); await asyncio.sleep(0)
if want('Footpath'):
    m=Mat('Footpath'); W=m.world(); u0=m.uv(0); rain(m,TINT+'''float tone=V.r,wear=VA; float2 q=U; float slab=step(.60,tone); float chk=step(.5,frac(floor(q.x/.8)*.5+floor(q.y/.4)*.5)); float3 t=tone<.22?lerp(RED,YEL,chk*.9):tone<.42?lerp(GRY,RED,chk):RED; float3 pv=lerp(AD*.62,AD*t*1.60,AP); float fr=frac(q.x/.62); float j=1-smoothstep(.010,.026,min(fr,1-fr)*.62); float id=frac(sin(floor(q.x/.62)*17.3+tone*50)*3711.7); float3 sb=CD*(.54+.28*id); sb=lerp(sb,float3(.030,.026,.020),j);
c=lerp(pv,sb,slab); H=lerp(AM.b,CM.b,slab); nn=lerp(AN.xy,CN.xy*(1-j),slab); c*=(.84+.32*NA.g)*lerp(1.,lerp(AM.r,CM.r,slab),.7); float mo=smoothstep(.58,.80,NB.g*.6+NA.b*.4)*saturate(1.2-H*1.1)*wear; c=lerp(c,float3(.075,.088,.035),mo*.55); float du=smoothstep(.56,.84,NB.r*.55+NA.r*.45)*(.15+.55*wear); c=lerp(c,SD,du); rgh=lerp(lerp(AM.g,CM.g,slab),.92,du);
''',.50,.62,.62,1.05,None,U=u0,V=(m.vc(),''),VA=(m.vc(),'A'),**wa(m,'Pavers',m.mulc(u0,.3125),'A'),**wb(m,'Concrete_Road',m.mulc(W,.3125),'C'),SD=m.tx(WT+'Soil_Red_D',m.mulc(W,.3125),'COLOR')); await asyncio.sleep(0)
def kerb(n,cols):
    m=Mat(n); u0=m.uv(0); m.cache['W']=m.hl('return U;','FLOAT2',U=u0); W=m.world(); rain(m,f'''float wear=VA; float st=step(.5,frac(U.x/1.5)); float3 pa=lerp({cols[0]},{cols[1]},st); float3 co=CD*.80; float pw=smoothstep(.30,.50,NC.r*.40+NB.g*.45+CM.b*.15-{cols[2]}+.34*(1-wear)); c=lerp(co,pa*(.82+.26*NC.g),pw); float gr=smoothstep(.55,.85,NB.b*.6+NC.b*.4)*(.3+.6*wear); c=lerp(c,float3(.120,.090,.062),gr*.55); rgh=.78; nn=CN.xy*.6; sl=.5;
''',.5,.74,.9,.5,None,U=u0,V=(m.vc(),''),VA=(m.vc(),'A'),**wb(m,'Concrete_Road',m.mulc(u0,.3125),'C'))
if want('Kerb'): kerb('Kerb',('float3(.60,.60,.57)','float3(.030,.030,.032)','.08')); await asyncio.sleep(0)
if want('Kerb_Yellow'): kerb('Kerb_Yellow',('float3(.62,.37,.045)','float3(.028,.028,.030)','.02')); await asyncio.sleep(0)
if want('Median_Soil'):
    m=Mat('Median_Soil'); W=m.world(); rain(m,'''float g=smoothstep(.36,.58,NB.r*.6+NA.g*.4); c=lerp(LG*float3(.46,.64,.27),SD*lerp(1.,SM.r,.6),g*.8); nn=lerp(LN.xy,SN.xy,g); H=lerp(.6,SM.b,g); rgh=.94;
''',.7,.62,.72,1.2,None,LG=m.tx('leafy_grass_D',m.mulc(W,.42)),LN=m.tx('leafy_grass_N',m.mulc(W,.42)),**wb(m,'Soil_Red',m.mulc(W,.3125),'S')); await asyncio.sleep(0)
if want('Road_Edge'):
    m=Mat('Road_Edge'); W=m.world(); rain(m,'''c=lerp(BD*1.1,SD,smoothstep(.40,.62,NB.r)); rgh=.93; sl=.5;
''',.5,.64,.9,.2,None,BD=m.tx(WT+'Asphalt_Old_D',m.mulc(m.uv(0),.3125),'COLOR'),SD=m.tx(WT+'Soil_Red_D',m.mulc(m.uv(0),.3125),'COLOR')); await asyncio.sleep(0)
if want('Pothole'):
    m=Mat('Pothole'); W=m.world(); u=m.mulc(W,.3125); rain(m,'''float d=V.r; c=lerp(BD*1.05,GD,smoothstep(.12,.42,d+(NC.g-.5)*.4)); c=lerp(c,SD*.80,smoothstep(.62,.88,d+(NB.g-.5)*.5)); nn=lerp(BN.xy,GN.xy,smoothstep(.12,.42,d))*1.2; H=GM.b; rgh=.92; sl=.4; c*=lerp(1.,GM.r,.6);
''',.7,.60,.95,1.2,None,V=(m.vc(),''),**wb(m,'Asphalt_Old',u,'B'),**wb(m,'Soil_Gravel',u,'G'),SD=m.tx(WT+'Soil_Red_D',u,'COLOR')); await asyncio.sleep(0)
json.dumps(done)
