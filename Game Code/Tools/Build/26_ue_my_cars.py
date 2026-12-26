# Unreal: the three family cars. Good paint (pearl, metallic), glass, lamps, chrome. ARGS: cars (etios brv kwid)
import unreal,sys,json,os,asyncio,importlib
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Build')
import nsc_lib
importlib.reload(nsc_lib)
from nsc_lib import R,B,MM,mel,eal,at,SUB,BL,S_,V_,LC,inst,Mat
F=B+'/Vehicles/MyCars'; lin=lambda c:[(v/255/12.92 if v<=10 else ((v/255+.055)/1.055)**2.4) for v in c]
if not eal.does_asset_exist(MM+'/M_NSC_MyPaint') or 'remake' in ARGS:
    m=Mat('M_NSC_MyPaint',shading_model=SUB.MSM_CLEAR_COAT); f=m.e('Fresnel',exponent=3.2,base_reflect_fraction=.02); c=m.lerp((m.vec('Tint',(.5,.5,.5,1)),''),(m.vec('Pearl',(.9,.9,.95,1)),''),m.mul((f,''),m.par('PearlAmount',.35))); m.out(BASE_COLOR=c,ROUGHNESS=m.par('Roughness',.38),METALLIC=m.par('Metal',.35),CUSTOM_DATA0=m.num(1.),CUSTOM_DATA1=m.num(.03)); m.done(); await asyncio.sleep(0)
PAINT=eal.load_asset(MM+'/M_NSC_MyPaint'); ASSET=eal.load_asset(MM+'/M_NSC_Asset'); out={}
LOOK=dict(paint=None,glass=((9,11,13),.05,0),light=((214,220,226),.10,.1),taillight=((120,10,12),.12,0),amber=((190,96,20),.15,0),chrome=((205,208,212),.12,1),rim=((150,153,158),.30,.9),tyre=((16,16,17),.85,0),plastic=((22,23,25),.55,0),black=((8,8,9),.25,0),plate=((232,232,226),.5,0),inside=((40,38,36),.8,0),silver=((168,170,174),.35,.7))
COL=dict(etios=dict(Tint=(112,116,121),Pearl=(178,182,188),PearlAmount=.45,Metal=.62,Roughness=.36),brv=dict(Tint=(236,235,229),Pearl=(255,250,238),PearlAmount=.6,Metal=.12,Roughness=.30),kwid=dict(Tint=(92,52,34),Pearl=(176,104,66),PearlAmount=.5,Metal=.55,Roughness=.36))
for car in [a for a in ARGS if a in COL]:
    J=json.load(open(R+f'SourceFiles/Layout/mycar_{car}.json')); MI={}
    for s in J['slots']:
        kind=s.split('_',2)[1]
        if kind=='paint': i=inst(f'MY_{car}_paint',PAINT,'Assets'); C=COL[car]; [V_(i,k,LC(lin(C[k]))) for k in('Tint','Pearl')]; [S_(i,k,C[k]) for k in('PearlAmount','Metal','Roughness')]
        else: c,r,me=LOOK[kind]; i=inst(f'MY_{kind}',ASSET,'Assets'); V_(i,'Tint',LC(lin(c))); S_(i,'Roughness',r); S_(i,'Metal',float(me))
        eal.save_loaded_asset(i,False); MI[s]=i
    pipe=unreal.InterchangeGenericAssetsPipeline(); mp=pipe.get_editor_property('mesh_pipeline'); pipe.get_editor_property('material_pipeline').set_editor_property('import_materials',False)
    for a,b in(('combine_static_meshes',True),('build_nanite',True),('collision',False),('generate_lightmap_u_vs',False)):
        try: mp.set_editor_property(a,b)
        except Exception: pass
    mgr=unreal.InterchangeManager.get_interchange_manager_scripted(); p=unreal.ImportAssetParameters(); p.set_editor_property('is_automated',True); p.set_editor_property('replace_existing',True); p.set_editor_property('override_pipelines',[unreal.SoftObjectPath(pipe.get_path_name())]); Q=f'{F}/SM_MyCar_{car}'; T=F+'/_new_'+car; mgr.import_asset(T,mgr.create_source_data(R+f'SourceFiles/Models/MyCar_{car}.glb'),p); await asyncio.sleep(0)
    for a in eal.list_assets(T,recursive=True):
        if isinstance(eal.load_asset(a),unreal.StaticMesh): eal.does_asset_exist(Q) and eal.delete_asset(Q); eal.rename_asset(a.split('.')[0],Q)
    eal.does_directory_exist(T) and eal.delete_directory(T); m=eal.load_asset(Q); L=list(m.get_editor_property('static_materials')); miss=[]
    for s in L:
        k=str(s.material_slot_name)
        if k in MI: s.set_editor_property('material_interface',MI[k])
        else: miss.append(k)
    m.set_editor_property('static_materials',L); ns=m.get_editor_property('nanite_settings'); ns.set_editor_property('enabled',True); m.set_editor_property('nanite_settings',ns); SM=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); SM.get_simple_collision_count(m)==0 and SM.add_simple_collisions(m,unreal.ScriptCollisionShapeType.NDOP26); eal.save_loaded_asset(m,False); b=m.get_bounding_box(); out[car]=dict(size=[round((getattr(b.max,q)-getattr(b.min,q))/100,2) for q in 'xyz'],low=round(b.min.z/100,2),missing=miss)
json.dumps(out)
