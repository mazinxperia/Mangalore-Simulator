# Unreal: bring the man in on the walking skeleton and give him skin, cloth and hair surfaces
import unreal,sys,asyncio,importlib,json
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Build')
import nsc_lib
importlib.reload(nsc_lib)
from nsc_lib import R,B,MM,mel,eal,at,tex,SUB,BL,S_,V_,T_,LC,inst,Mat
lin=lambda *c:[(v/255/12.92 if v<=10 else ((v/255+.055)/1.055)**2.4) for v in c]
P=B+'/Player'; o=unreal.FbxImportUI(); o.set_editor_property('import_mesh',True); o.set_editor_property('import_as_skeletal',True); o.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_SKELETAL_MESH); o.set_editor_property('import_animations',False); o.set_editor_property('import_materials',False); o.set_editor_property('import_textures',False); o.set_editor_property('create_physics_asset',True); o.set_editor_property('skeleton',eal.load_asset('/Game/Characters/Mannequins/Meshes/SK_Mannequin')); d=o.get_editor_property('skeletal_mesh_import_data'); d.set_editor_property('vertex_color_import_option',unreal.VertexColorImportOption.REPLACE); d.set_editor_property('normal_import_method',unreal.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS); d.set_editor_property('update_skeleton_reference_pose',False); d.set_editor_property('use_t0_as_ref_pose',False)
t=unreal.AssetImportTask(); t.filename=R+'SourceFiles/Player/SK_Man.fbx'; t.destination_path=P; t.destination_name='SK_Man'; t.automated=True; t.replace_existing=True; t.save=True; t.options=o; at.import_asset_tasks([t]); await asyncio.sleep(0)
def master(name,shading,build,**k): m=Mat(name,shading_model=shading,used_with_skeletal_mesh=True,used_with_morph_targets=False,**k); build(m); return m.done()
def base(m): vc=m.e('VertexColor'); return m.mul((vc,''),(m.vec('Tint',(1,1,1,1)),''))
def skin(m): c=base(m); m.out(BASE_COLOR=c,ROUGHNESS=m.par('Roughness',.50),SPECULAR=m.num(.35),SUBSURFACE_COLOR=m.mul(c,[.30,.10,.06]),OPACITY=m.num(.9))
def cloth(m):
    c=base(m); uv=m.mul(m.e('TextureCoordinate'),m.par('Weave',9)); q=m.tx('Picture','T_cotton_jersey_D',uv); n=m.tx('PictureNormal','T_cotton_jersey_N',uv,'NORMAL'); m.out(BASE_COLOR=m.mul(c,m.hlsl('return lerp(1,D/max(dot(D,.333),.02)*(.55+.9*dot(D,.333)/.45*.5),.55);','FLOAT3',D=(q,'RGB'))),ROUGHNESS=m.num(.9),SPECULAR=m.num(.18),NORMAL=m.hlsl('return normalize(float3(N.xy*S,N.z));','FLOAT3',N=(n,'RGB'),S=m.par('NormalStrength',.8)),CUSTOM_DATA0=m.num(.55),SUBSURFACE_COLOR=m.mul(c,.35))
def hair(m): c=base(m); m.out(BASE_COLOR=c,ROUGHNESS=m.num(.58),SPECULAR=m.num(.22),SUBSURFACE_COLOR=m.mul(c,.6))
def plain(m): m.out(BASE_COLOR=base(m),ROUGHNESS=m.par('Roughness',.5),SPECULAR=m.num(.45))
SK=master('M_NSC_Skin',SUB.MSM_SUBSURFACE,skin); CL=master('M_NSC_Clothes',SUB.MSM_CLOTH,cloth); HA=master('M_NSC_Hair',SUB.MSM_TWO_SIDED_FOLIAGE,hair,two_sided=True); PL=master('M_NSC_PersonPlain',SUB.MSM_DEFAULT_LIT,plain); await asyncio.sleep(0)
D={'Skin':(SK,(.80,.86,.92),{}),'Eye':(PL,(1,1,1),{'Roughness':.08}),'Shirt':(CL,lin(116,132,146),{'Weave':9}),'Jeans':(CL,lin(48,60,84),{'Weave':14,'NormalStrength':1.2}),'Shoe':(PL,lin(222,220,214),{'Roughness':.62}),'Sole':(PL,lin(232,230,224),{'Roughness':.7}),'Lace':(PL,lin(236,234,228),{'Roughness':.9}),'Hair':(HA,lin(26,19,16),{})}
mi={}
for k,(p,c,s) in D.items(): i=inst('MP_Man_'+k,p,'Assets'); V_(i,'Tint',LC(c)); [S_(i,a,float(b)) for a,b in s.items()]; mel.update_material_instance(i); eal.save_loaded_asset(i,False); mi['MP_'+k]=i
m=eal.load_asset(P+'/SK_Man'); L=[]
for s in m.get_editor_property('materials'): n=unreal.SkeletalMaterial(); n.set_editor_property('material_slot_name',s.material_slot_name); n.set_editor_property('material_interface',mi.get(str(s.material_slot_name),s.material_interface)); n.set_editor_property('uv_channel_data',s.get_editor_property('uv_channel_data')) if False else None; L.append(n)
m.set_editor_property('materials',L); eal.save_loaded_asset(m,False); b=m.get_bounds(); json.dumps(dict(skeleton=m.get_editor_property('skeleton').get_name(),slots=[str(s.material_slot_name) for s in L],height=round(b.box_extent.z*2/100,2),files=[a.split('.')[-1] for a in eal.list_assets(P)]))
