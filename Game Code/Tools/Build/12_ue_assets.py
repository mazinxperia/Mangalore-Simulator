# Unreal: trees, bushes, cars, people. ARGS = kind (plants, vehicles, people, things)
import unreal,sys,json,os,re,asyncio,importlib,time
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Build')
import nsc_lib
importlib.reload(nsc_lib)
from nsc_lib import R,B,MM,mel,eal,at,MPC,tex,SUB,BL,S_,V_,T_,LC,inst,imp,Mat
K=ARGS[0]; J=json.load(open(R+f'SourceFiles/Layout/assets_{K}.json')); TD=B+'/Textures/Assets'; F=B+'/'+dict(plants='Plants',vehicles='Vehicles',people='People',things='Plants/Ground')[K]
need={t for m in J['materials'].values() for t in(m.get('tex'),m.get('normal')) if t}; new=[(R+f'SourceFiles/Textures/Assets/{t}.png','T_'+t) for t in sorted(need) if not eal.does_asset_exist(f'{TD}/T_{t}')]
for i in range(0,len(new),8): imp(new[i:i+8],TD); await asyncio.sleep(0)
for f,n in new:
    x=eal.load_asset(f'{TD}/{n}')
    if n.endswith('_N'): x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP); x.set_editor_property('srgb',False); x.set_editor_property('flip_green_channel',True)
    elif K in('plants','things'): x.set_editor_property('alpha_coverage_thresholds',unreal.Vector4(0,0,0,.4)); x.set_editor_property('max_texture_size',1024)
    else: x.set_editor_property('max_texture_size',1024)
    eal.save_loaded_asset(x,False)
if not eal.does_asset_exist(MM+'/M_NSC_LeafPicture') or 'remake' in ARGS:
    d=B+'/Textures/Surfaces/T_NSC_Noise'
    m=Mat('M_NSC_LeafPicture',two_sided=True,shading_model=SUB.MSM_TWO_SIDED_FOLIAGE,blend_mode=BL.BLEND_MASKED,opacity_mask_clip_value=.4); r=m.e('PerInstanceRandom'); wp=m.e('WorldPosition'); q=m.tx('Picture','T_plastered_wall_04_D',m.e('TextureCoordinate')); c=m.hlsl('return C*T*(.78+.42*frac(R*7.31))*lerp(float3(1,1,1),float3(1.12,1.02,.8),frac(R*3.7));','FLOAT3',C=(q,'RGB'),T=(m.vec('Tint',(1,1,1,1)),''),R=r)
    wind=m.hlsl('float a=T*1.25+dot(P.xy,float2(.0036,.0029))+R*6.28; float g=.55+.45*sin(T*.33+P.x*.0006+P.y*.0004); return float3(sin(a)+.45*sin(a*2.6),cos(a*.81)+.4*sin(a*2.2),.3*sin(a*1.6))*W*S*g;','FLOAT3',T=m.e('Time'),P=wp,R=r,W=m.par('WindAmount',2.),S=m.e('CollectionParameter',collection=MPC,parameter_name='Wind')); m.out(BASE_COLOR=c,ROUGHNESS=m.num(.55),SPECULAR=m.num(.3),SUBSURFACE_COLOR=m.mul(c,[1.35,1.2,.5]),OPACITY_MASK=(q,'A'),WORLD_POSITION_OFFSET=wind); m.done()
    m=Mat('M_NSC_Asset',two_sided=False); u=m.e('TextureCoordinate'); q=m.tx('Picture','T_plastered_wall_04_D',u); n=m.tx('PictureNormal','T_plastered_wall_04_N',u,'NORMAL'); m.out(BASE_COLOR=m.mul(m.lerp([1,1,1],(q,'RGB'),m.par('UsePicture',0)),(m.vec('Tint',(.5,.5,.5,1)),'')),ROUGHNESS=m.par('Roughness',.5),METALLIC=m.par('Metal',0),SPECULAR=m.par('Shine',.5),NORMAL=m.lerp([0,0,1],(n,'RGB'),m.par('UseNormal',0))); m.done()
    m=Mat('M_NSC_CarPaint',shading_model=SUB.MSM_CLEAR_COAT); r=m.e('PerInstanceRandom'); c=m.hlsl('float k=frac(R*13.7)*9; return k<2.6?float3(.72,.72,.70):k<4.2?float3(.36,.37,.38):k<5.4?float3(.07,.075,.085):k<6.3?float3(.33,.02,.02):k<7.1?float3(.03,.075,.2):k<7.8?float3(.22,.15,.09):float3(.015,.015,.018);','FLOAT3',R=r); m.out(BASE_COLOR=c,ROUGHNESS=m.num(.35),METALLIC=m.num(.35),CUSTOM_DATA0=m.num(1.),CUSTOM_DATA1=m.num(.05)); m.done(); await asyncio.sleep(0)
LEAF,ASSET,PAINT,GLASS=[eal.load_asset(f'{MM}/{n}') for n in('M_NSC_LeafPicture','M_NSC_Asset','M_NSC_CarPaint','M_NSC_Asset')]; FLAT=eal.load_asset(MM+'/M_NSC_Leaf'); MI={}
CP=re.compile(r'Swift_Pe|material_6$|material_9$|carroceria004|standard21|Paint|paint|body_color|Body')
for k,e in J['materials'].items():
    done=f"{B}/Materials/{'Plants' if K in('plants','things') else 'Assets'}/{k}"
    if eal.does_asset_exist(done) and 'remake' not in ARGS: MI[k]=eal.load_asset(done); continue
    leaf=e['leaf'] and K in('plants','things') or (e['alpha'] and K in('plants','things')); par=LEAF if leaf and e['tex'] else FLAT if leaf else PAINT if K=='vehicles' and CP.search(k) and not e['tex'] else ASSET; i=inst(k,par,'Plants' if K in('plants','things') else 'Assets')
    if par is LEAF: T_(i,'Picture',tex(f"{TD}/T_{e['tex']}"))
    elif par is FLAT: V_(i,'Tint',LC(e['tint']))
    elif par is ASSET:
        V_(i,'Tint',LC([.012,.015,.018] if e.get('glass') else e['tint'])); S_(i,'Roughness',.06 if e.get('glass') else max(.08,e['rough'])); S_(i,'Metal',e['metal'])
        if e['tex']: T_(i,'Picture',tex(f"{TD}/T_{e['tex']}")); S_(i,'UsePicture',1.)
        if e.get('normal'): T_(i,'PictureNormal',tex(f"{TD}/T_{e['normal']}")); S_(i,'UseNormal',1.)
    if 'remake' in ARGS: mel.update_material_instance(i)
    eal.save_loaded_asset(i,False); MI[k]=i
await asyncio.sleep(0)
pipe=unreal.InterchangeGenericAssetsPipeline(); mp=pipe.get_editor_property('mesh_pipeline'); pipe.get_editor_property('material_pipeline').set_editor_property('import_materials',False)
for a,b in(('combine_static_meshes',False),('build_nanite',True),('collision',False),('generate_lightmap_u_vs',False)):
    try: mp.set_editor_property(a,b)
    except Exception: pass
mgr=unreal.InterchangeManager.get_interchange_manager_scripted(); p=unreal.ImportAssetParameters(); p.set_editor_property('is_automated',True); p.set_editor_property('replace_existing',True); p.set_editor_property('override_pipelines',[unreal.SoftObjectPath(pipe.get_path_name())]); have=sum(eal.does_asset_exist(f"{F}/{v['mesh']}") for v in J['assets'].values()); (have<len(J['assets']) or 'reimport' in ARGS) and mgr.import_asset(F,mgr.create_source_data(R+f'SourceFiles/Models/Assets_{K}.glb'),p); n=0; miss=set(); t0=time.time(); left=0
VOX=getattr(unreal,'NaniteShapePreservation',None); names={v['mesh'] for v in J['assets'].values()}
for a in eal.list_assets(F,recursive=True):
    nm=a.split('.')[-1]
    if nm not in names: continue
    if time.time()-t0>70: left+=1; continue
    m=eal.load_asset(a)
    if eal.get_metadata_tag(m,'nsc')=='3' and 'remake' not in ARGS: n+=1; continue
    q=f'{F}/{nm}'
    if a.split('.')[0]!=q: eal.does_asset_exist(q) and eal.delete_asset(q); eal.rename_asset(a.split('.')[0],q); m=eal.load_asset(q)
    lf=False
    SL=list(m.get_editor_property('static_materials'))
    for s in SL:
        k=str(s.material_slot_name)
        if k in MI: s.set_editor_property('material_interface',MI[k]); lf|=J['materials'][k]['leaf'] or J['materials'][k]['alpha']
        else: miss.add(k)
    m.set_editor_property('static_materials',SL)
    ns=m.get_editor_property('nanite_settings'); ns.set_editor_property('enabled',True)
    if lf and K in('plants','things') and VOX: ns.set_editor_property('shape_preservation',getattr(VOX,'VOXELIZE',None) or VOX.PRESERVE_AREA)
    m.set_editor_property('nanite_settings',ns); eal.set_metadata_tag(m,'nsc','3'); eal.save_loaded_asset(m,False); n+=1; await asyncio.sleep(0)
json.dumps(dict(left=left,kind=K,shapes=n,materials=len(MI),pictures=len(need),missing=sorted(miss)[:5]))
