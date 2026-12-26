# Unreal: brings in the man's clothes (a50_clothes.py) on the MetaHuman skeleton and makes their surfaces: knitted grey cotton with seams and stitches, ribbed bands, denim with wear, sneakers with a little dust. ARGS: mats = only surfaces
import unreal,sys,json,importlib,asyncio
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib
importlib.reload(mglib)
from mglib import R,B,MT,NOISE,mel,eal,at,SM,BL,tex,Mat
F='Man'; P=B+'/People/Clothes'; J='/Game/NorthernSky/Textures/Assets/T_cotton_jersey_D'; J=J if eal.does_asset_exist(J) else next((a.split('.')[0] for a in eal.list_assets('/Game/NorthernSky/Textures',recursive=True) if a.endswith('T_cotton_jersey_D')),NOISE); mi={}; log=[]
import clothlib
importlib.reload(clothlib)
from clothlib import TRI,BUMP,STITCH,vi,tri
def common(m): return dict(PP=vi(m,'PreSkinnedPosition'),PN=vi(m,'PreSkinnedNormal'),U=m.uv(0),V=(m.vc(),''),WP=m.one('WorldPosition'),N=m.one('VertexNormalWS'))
def cloth(name,code,fuzz,ro,k1=.34,k2=.21,amount=.55):
    m=Mat('MC_'+name,F,shading_model=SM.MSM_CLOTH,used_with_skeletal_mesh=True,used_with_nanite=False,tangent_space_normal=False); n=m.hl('struct Q{ '+BUMP+' }; Q q_; float s=U.x,t=U.y,ao=V.r; float h=0; float3 c; float kn=dot(K,.333); '+code+' NO=q_.bump(WP,N,h); return c;','FLOAT3',dict(NO='FLOAT3'),K=tri(m,J,k1),D=tri(m,NOISE,k2,'MASKS'),G=tri(m,NOISE,.021,'MASKS'),**common(m)); m.out(BASE_COLOR=n,ROUGHNESS=m.num(ro),SPECULAR=m.num(.22),NORMAL=(n,'NO'),SUBSURFACE_COLOR=m.num(fuzz),CUSTOM_DATA0=m.num(amount)); mi['MC_'+name]=m.done(); log.append(name)
cloth('Hoodie',STITCH+'float me=D.r*.55+D.g*.45; c=float3(.030,.0305,.034)*(.66+.75*me)*(.86+.28*G.r); c*=lerp(.42,1.,ao); c*=1-.55*gr; c=lerp(c,float3(.075,.077,.083),row*.8); h=kn*.014-gr*.085+row*.03;',[.030,.031,.034],.93); await asyncio.sleep(0)
cloth('Rib','float rb=sin(s*6.2832/.0043); float rs=smoothstep(-.5,.7,rb); float me=D.r*.55+D.g*.45; c=float3(.027,.0275,.031)*(.66+.75*me)*lerp(.45,1.1,rs)*lerp(.42,1.,ao); h=rb*.032+kn*.010;',[.028,.029,.032],.94); await asyncio.sleep(0)
cloth('Cord','float br=sin((s/.0025+t/.0030)*3.1416)*sin((s/.0025-t/.0030)*3.1416); c=float3(.30,.30,.31)*(.7+.4*saturate(br+.5))*lerp(.5,1.,ao); h=br*.02;',[.12,.12,.12],.8,amount=.3)
cloth('Jeans',STITCH.replace('.0062','.0070')+'float tw=sin((PP.x+PP.y*.6+PP.z)*52.)*.5+.5; float wear=saturate(ao/.62-.62)*1.3; float sl=D.g*.6+D.b*.4; float3 ind=lerp(float3(.0105,.0145,.0265),float3(.070,.088,.122),saturate(wear*.55+(sl-.5)*.42)); c=ind*(.72+.5*tw)*(.8+.45*G.g)*lerp(.5,1.,saturate(ao*1.3)); c*=1-.5*gr; c=lerp(c,float3(.27,.125,.032),row*.85); c=lerp(c,float3(.105,.078,.052),smoothstep(16.,2.,PP.z)*(.25+.5*G.b)*.6); h=tw*.007+sl*.012-gr*.07+row*.03;',[.030,.040,.062],.84,amount=.25); await asyncio.sleep(0)
def plain(name,code,ro,sp=.4):
    m=Mat('MC_'+name,F,used_with_skeletal_mesh=True,used_with_nanite=False,tangent_space_normal=False); n=m.hl('struct Q{ '+BUMP+' }; Q q_; float s=U.x,t=U.y,ao=V.r; float h=0; float3 c; float RR; '+code+' c=lerp(c,float3(.16,.105,.066),smoothstep(5.5,.3,PP.z)*(.28+.6*D.g)*.75); RO=RR; NO=q_.bump(WP,N,h); return c*lerp(.45,1.,ao);','FLOAT3',dict(NO='FLOAT3',RO='FLOAT1'),D=tri(m,NOISE,.09,'MASKS'),K=tri(m,J,.16),**common(m)); m.out(BASE_COLOR=n,ROUGHNESS=(n,'RO'),SPECULAR=m.num(sp),NORMAL=(n,'NO')); mi['MC_'+name]=m.done(); log.append(name)
plain('Shoe','float toe=smoothstep(.215,.219,s); float hl=smoothstep(.066,.062,s); float ln=smoothstep(.0018,.0006,min(abs(s-.217),min(abs(s-.064),abs(s-.120)))); float st=smoothstep(.0007,.0002,min(abs(s-.2205),abs(s-.0605)))*step(frac(t*260.),.6); c=float3(.60,.60,.585)*(.88+.2*D.r); c=lerp(c,float3(.085,.088,.096),hl*.95); c*=1-.45*ln; c=lerp(c,float3(.35,.35,.34),st*.6); RR=lerp(.55,.72,D.g); h=dot(K,.333)*.012-ln*.06;',.5)
plain('Sole','float g=smoothstep(.0009,.0003,abs(t-.018)); c=float3(.66,.655,.63)*(.85+.22*D.r)*(1-.4*g); RR=.68; h=-g*.05;',.6)
plain('Lace','float br=sin(PP.x*30.)*sin(PP.y*30.); c=float3(.70,.70,.69)*(.85+.2*br); RR=.85; h=br*.01;',.8)
if 'mats' not in ARGS:
    SK=B+'/People/Common/Female/Medium/NormalWeight/Body/metahuman_base_skel'; o=unreal.FbxImportUI(); o.set_editor_property('import_mesh',True); o.set_editor_property('import_as_skeletal',True); o.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_SKELETAL_MESH); o.set_editor_property('import_animations',False); o.set_editor_property('import_materials',False); o.set_editor_property('import_textures',False); o.set_editor_property('create_physics_asset',False); o.set_editor_property('skeleton',eal.load_asset(SK)); d=o.get_editor_property('skeletal_mesh_import_data')
    for k,v in dict(vertex_color_import_option=unreal.VertexColorImportOption.REPLACE,normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS,update_skeleton_reference_pose=False,use_t0_as_ref_pose=False,import_meshes_in_bone_hierarchy=False).items(): d.set_editor_property(k,v)
    t=unreal.AssetImportTask(); t.filename=R+'SourceFiles/Player/mh/Man_Clothes.fbx'; t.destination_path=P; t.destination_name='SK_ManClothes'; t.automated=True; t.replace_existing=True; t.save=True; t.options=o; at.import_asset_tasks([t]); await asyncio.sleep(0)
m=eal.load_asset(P+'/SK_ManClothes'); L=[]; mi['MC_Body']=eal.load_asset(B+'/People/MHC_Man/Body/Materials/MI_Body_Baked_VT')
if m:
    for s in m.get_editor_property('materials'): n=unreal.SkeletalMaterial(); k=str(s.material_slot_name); n.set_editor_property('material_slot_name',k); n.set_editor_property('material_interface',mi.get(k) or s.material_interface); L.append(n)
    m.set_editor_property('materials',L); eal.save_loaded_asset(m,False); b=m.get_bounds()
json.dumps(dict(made=log,slots=[str(s.material_slot_name)+'='+(s.material_interface.get_name() if s.material_interface else 'none') for s in L],skeleton=m.skeleton.get_name() if m else '',height=round(b.box_extent.z*2,1) if m else 0,jersey=J))
