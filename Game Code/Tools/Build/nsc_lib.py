# shared helpers for the Unreal scripts
import unreal,json,re,os
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); B='/Game/NorthernSky'; TX=B+'/Textures/Surfaces/'; MM=B+'/Materials/Main'; mel=unreal.MaterialEditingLibrary; eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); MPC=eal.load_asset(MM+'/MPC_NSC')
def tex(n): return eal.load_asset(n if n.startswith('/') else TX+n)
SUB=unreal.MaterialShadingModel; BL=unreal.BlendMode
S_=mel.set_material_instance_scalar_parameter_value; V_=mel.set_material_instance_vector_parameter_value; T_=mel.set_material_instance_texture_parameter_value; LC=lambda v:unreal.LinearColor(v[0],v[1],v[2],1)
def inst(name,parent,folder):
    p=f'{B}/Materials/{folder}'; i=eal.load_asset(f'{p}/{name}') if eal.does_asset_exist(f'{p}/{name}') else at.create_asset(name,p,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i,parent); return i
def imp(files,dest):
    T=[]
    for f,n in files: t=unreal.AssetImportTask(); t.filename=f; t.destination_path=dest; t.destination_name=n; t.automated=True; t.replace_existing=True; t.save=False; T.append(t)
    at.import_asset_tasks(T)
class Mat:
    def __init__(s,name,**k):
        p=f'{MM}/{name}'; s.m=eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(name,MM,unreal.Material,unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(s.m); s.x=-200
        for a,b in dict(used_with_nanite=True,used_with_instanced_static_meshes=True,**k).items(): s.m.set_editor_property(a,b)
    def e(s,cls,**k):
        s.x-=20; n=mel.create_material_expression(s.m,getattr(unreal,'MaterialExpression'+cls),-1800+(-s.x*7)%1600,(-s.x*3)%1200)
        for a,b in k.items(): n.set_editor_property(a,b)
        return n
    def c(s,a,b,pin='',out=''):
        if isinstance(a,tuple): a,out=a
        mel.connect_material_expressions(a,out,b,pin); return b
    def num(s,v): return s.e('Constant',r=float(v)) if isinstance(v,(int,float)) else s.e('Constant3Vector',constant=unreal.LinearColor(*v)) if isinstance(v,(list,)) else v
    def op(s,cls,a,b): n=s.e(cls); s.c(s.num(a),n,'A'); s.c(s.num(b),n,'B'); return n
    def mul(s,a,b): return s.op('Multiply',a,b)
    def add(s,a,b): return s.op('Add',a,b)
    def lerp(s,a,b,t): n=s.e('LinearInterpolate'); s.c(s.num(a),n,'A'); s.c(s.num(b),n,'B'); s.c(s.num(t),n,'Alpha'); return n
    def par(s,n,v): return s.e('ScalarParameter',parameter_name=n,default_value=float(v))
    def vec(s,n,v): return s.e('VectorParameter',parameter_name=n,default_value=unreal.LinearColor(*v))
    def tx(s,n,t,uv,kind='COLOR'): q=s.e('TextureSampleParameter2D',parameter_name=n,texture=tex(t),sampler_type=getattr(unreal.MaterialSamplerType,'SAMPLERTYPE_'+kind),sampler_source=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS); s.c(uv,q,'UVs'); return q
    def hlsl(s,code,out,**inp):
        n=s.e('Custom',code=code,output_type=getattr(unreal.CustomMaterialOutputType,'CMOT_'+out)); I=[]
        for k in inp: i=unreal.CustomInput(); i.set_editor_property('input_name',k); I.append(i)
        n.set_editor_property('inputs',I)
        for k,v in inp.items(): s.c(s.num(v),n,k)
        return n
    def lamp(s): return s.e('CollectionParameter',collection=MPC,parameter_name='LampScale')
    def out(s,**k):
        for p,v in k.items():
            v,o=(v if isinstance(v,tuple) else (v,'')); mel.connect_material_property(v,o,getattr(unreal.MaterialProperty,'MP_'+p.upper()))
    def done(s): mel.layout_material_expressions(s.m); r=mel.recompile_material(s.m); eal.save_loaded_asset(s.m,False); return s.m
