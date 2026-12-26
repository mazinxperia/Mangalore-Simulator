# Unreal: surfaces of the prepared free models (SourceFiles/Mangalore/free, made by Blender/scripts/prepare_models.py). Two parents: M_Free (hard things: dust at the foot, wet when it rains, small differences from copy to copy) and M_FreeLeaf (plants: light through the leaves, wind from the colours in the mesh: R random, G flutter, B sway). One child per slot, named like the slot, so the meshes find it by its name.
# ARGS: parents (make the two parents again), names of models (none = all in models.json), again (import pictures again)
import unreal,json,os,sys,importlib,asyncio,struct
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); sys.path.insert(0,R+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import B,MT,mel,eal,at,SM,BL,Mat,NOISE
F=R+'SourceFiles/Mangalore/free/'; TD=B+'/Textures/Free'; MD=B+'/Materials/Free'; W_=[a for a in ARGS if a not in('anylevel','parents','again','files','look','used')]; o=dict(parents=0,pictures=0,children=0,bad=[])
if 'used' in ARGS: W_+=json.load(open(F+'used.json'))      # everything that stands on the map (a69_swap_models.py)
WH,WN,WM='/Engine/EngineMaterials/DefaultWhiteGrid','/Engine/EngineMaterials/DefaultNormal','/Engine/EngineMaterials/DefaultWhiteGrid'
def tp(m,n,kind,uv,d): q=m.e('TextureSampleParameter2D',parameter_name=n,texture=eal.load_asset(d),sampler_type=getattr(unreal.MaterialSamplerType,'SAMPLERTYPE_'+kind),sampler_source=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS); m.c(uv,q,'UVs'); return q
if 'parents' in ARGS or not eal.does_asset_exist(MD+'/M_FreeLeaf'):
    # first small pictures of the right kind, so the parents compile with the same kinds of sampler
    for leaf in(False,True):
        n='M_FreeLeaf' if leaf else 'M_Free'; m=Mat(n,'Free',two_sided=leaf,**(dict(shading_model=SM.MSM_TWO_SIDED_FOLIAGE,blend_mode=BL.BLEND_MASKED,opacity_mask_clip_value=.42) if leaf else {}))
        uv=m.uv(0); D=tp(m,'D','COLOR',uv,B+'/Textures/Walls/T_WB_Soil_Red_D'); N=tp(m,'N','NORMAL',uv,B+'/Textures/Walls/T_WB_Soil_Red_N'); M=tp(m,'M','LINEAR_COLOR',uv,B+'/Textures/Walls/T_WB_Soil_Red_M'); rnd=m.one('PerInstanceRandom'); W=m.one('WorldPosition'); OP=m.one('ObjectPositionWS'); NS=m.tx(NOISE,m.hl('return P.xy*.004+P.z*.0031;','FLOAT2',P=W))
        if leaf:
            c=m.hl('float3 c=D*T; float g=dot(c,float3(.3,.59,.11)); c=lerp(g.xxx,c,SA); c*=(.80+.40*R)*(.86+.28*NS.g); c=lerp(c,c*float3(1.18,.96,.55),smoothstep(.72,1.,R)*.55*DRY); c*=lerp(1.,M.r,.5); return c*lerp(1.,.80,WET);','FLOAT3',D=(D,'RGB'),M=(M,'RGB'),T=m.vec('Tint',(1.,1.,1.)),SA=m.par('Saturation',.90),DRY=m.par('Dry',1.),R=rnd,NS=NS,WET=m.wet())
            wind=m.hl('''float ph=frac(dot(O.xy,float2(.00137,.00211)))*6.283; float w=1.35*WI*(1.-smoothstep(52.,68.,distance(CW,P)*.01)); float gust=.5+.5*sin(T*.37+dot(P.xy,float2(.00021,.00033))); float b=lerp(V.b*V.b,V.g*(.55+.45*V.b),PA); float3 s=float3(.86,.50,0)*(sin(T*1.15+ph)*.55+.45*gust)*b*SW*w; float f=T*(5.5+3.*V.r)+V.r*37.+dot(P.xy,float2(.011,.017)); float3 l=float3(sin(f),cos(f*.83),sin(f*1.31))*V.g*FL*w*(.35+.65*gust); return (s+l)*100.;''','FLOAT3',T=m.one('Time'),P=W,O=OP,V=(m.vc(),''),WI=m.cp('Wind'),SW=m.par('Sway',.10),FL=m.par('Flutter',.012),PA=m.par('Palm',0.),CW=m.one('CameraPositionWS'))
            m.out(BASE_COLOR=c,OPACITY_MASK=(D,'A'),ROUGHNESS=m.hl('return lerp(clamp(M.g,.42,.95),.34,WET*.8);','FLOAT1',M=(M,'RGB'),WET=m.wet()),SPECULAR=m.num(.32),NORMAL=(N,'RGB'),SUBSURFACE_COLOR=m.hl('return C*float3(1.05,1.10,.45)*TR;','FLOAT3',C=c,TR=m.par('Through',.75)),WORLD_POSITION_OFFSET=wind)
        else:
            q=m.hl('''float3 c=D*T; c*=(1.-VA*.5+VA*R)*(1.-.10*VA+.2*VA*NS.r); float h=(P.z-O.z)/100.; float up=saturate(VN.z); float du=saturate(smoothstep(DH,.0,h)*(.25+1.1*NS.g)+up*up*(.10+.45*smoothstep(.45,.75,NS.b)))*DU; float3 soil=float3(.165,.118,.082); c=lerp(c,soil*(.8+.4*NS.r),du); c*=lerp(1.,M.r,.6); float w=WET*saturate(.35+up); RO=lerp(lerp(clamp(M.g*RM,.08,1.),.92,du),.16,w*.75); ME=M.b*(1-du); return c*lerp(1.,.66,w*(1-ME)*saturate(M.g+.2));''','FLOAT3',dict(RO='FLOAT1',ME='FLOAT1'),D=(D,'RGB'),M=(M,'RGB'),T=m.vec('Tint',(1.,1.,1.)),VA=m.par('Vary',.16),R=rnd,NS=NS,P=W,O=OP,VN=m.one('VertexNormalWS'),DU=m.par('Dust',.45),DH=m.par('DustHeight',.35),WET=m.wet(),RM=m.par('RoughMul',1.))
            m.out(BASE_COLOR=q,ROUGHNESS=(q,'RO'),METALLIC=(q,'ME'),SPECULAR=m.num(.45),NORMAL=(N,'RGB'))
        m.done(); o['parents']+=1; await asyncio.sleep(0)
J=[dict(name=f[:-4]) for f in os.listdir(F+'glb') if f.endswith('.glb')] if 'files' in ARGS or not os.path.exists(F+'models.json') else json.load(open(F+'models.json')); J=J if isinstance(J,list) else list(J.values()) if all(isinstance(v,dict) for v in J.values()) else J['models']; J=[q for q in J if q.get('usable',True) and (not W_ or q['name'] in W_)]
def slots(q):
    b=open(F+'glb/'+q['name']+'.glb','rb').read(1<<20); n=struct.unpack('<I',b[12:16])[0]
    if n+20>len(b): b=open(F+'glb/'+q['name']+'.glb','rb').read(n+20)
    return [m['name'] for m in json.loads(b[20:20+n]).get('materials',[])]
todo=[]; TC=unreal.TextureCompressionSettings; S={}
for q in J:
    try: S[q['name']]=slots(q)
    except Exception as e: o['bad'].append(q['name']+' '+str(e)[:50]); continue
    for s in S[q['name']]:
        for k in 'DNM':
            f=f'{F}tex/{s}_{k}.png'
            if os.path.exists(f) and ('again' in ARGS or not eal.does_asset_exist(f'{TD}/T_{s}_{k}')): todo.append((f,f'T_{s}_{k}',k))
for i in range(0,len(todo),24):
    T=[]
    for f,n,k in todo[i:i+24]: t=unreal.AssetImportTask(); t.filename=f; t.destination_path=TD; t.destination_name=n; t.automated=True; t.replace_existing=True; t.save=False; T.append(t)
    at.import_asset_tasks(T)
    for f,n,k in todo[i:i+24]:
        x=eal.load_asset(f'{TD}/{n}')
        if not x: o['bad'].append(n); continue
        w=max(x.blueprint_get_size_x(),x.blueprint_get_size_y()); st=dict(srgb=k=='D',compression_settings=dict(D=TC.TC_DEFAULT,N=TC.TC_NORMALMAP,M=TC.TC_MASKS)[k],lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD if k!='N' else unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP,virtual_texture_streaming=False)
        if k=='D' and n.endswith(('_leaf_D','_leaves_D','_petal_D')): st['do_scale_mips_for_alpha_coverage']=True; st['alpha_coverage_thresholds']=unreal.Vector4(0,0,0,.42)      # thin blades keep their width in the distance (without it all fine grass was invisible)
        for a,b in st.items():
            try: x.set_editor_property(a,b)
            except Exception as e: o['bad'].append(a+str(e)[:40])
        if k!='D' and w>1024: x.set_editor_property('max_texture_size',1024)
        eal.save_loaded_asset(x,False); o['pictures']+=1
    await asyncio.sleep(0)
P1,P2=eal.load_asset(MD+'/M_Free'),eal.load_asset(MD+'/M_FreeLeaf')
for q in J:
    fol=set(q['foliage']) if isinstance(q.get('foliage'),list) else None
    for s in S.get(q['name'],[]):
        p=f'{MD}/{s}'
        if eal.does_asset_exist(p) and 'again' not in ARGS and 'look' not in ARGS: continue
        leaf=s.endswith(('_leaf','_leaves','_petal')) or (fol is not None and (s in fol or s.split('_')[-1] in fol)); i=eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(s,MD,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i,P2 if leaf else P1)
        for k in 'DNM':
            x=eal.load_asset(f'{TD}/T_{s}_{k}') if eal.does_asset_exist(f'{TD}/T_{s}_{k}') else None
            if x: mel.set_material_instance_texture_parameter_value(i,k,x)
        if leaf:      # natural, a little dusty green; every kind may have its own tone
            tone=next((v for k_,v in dict(grass_tall=(.56,.60,.44),grass_clump_green=(.74,.72,.52),grass_uncut=(.66,.70,.52),grass_tuft=(.62,.66,.46),weed_round=(.60,.66,.46),clover=(.70,.74,.56),shrub_a=(.62,.68,.50),periwinkle=(.86,.84,.80),dandelion=(.78,.80,.66)).items() if s.startswith(k_)),(.78,.80,.66)); mel.set_material_instance_vector_parameter_value(i,'Tint',unreal.LinearColor(*tone,1.)); [mel.set_material_instance_scalar_parameter_value(i,k_,v) for k_,v in dict(Saturation=.80,Through=.42).items()]
        mel.update_material_instance(i); eal.save_loaded_asset(i,False); o['children']+=1
    if o['children']%30==0: await asyncio.sleep(0)
json.dumps(o)
