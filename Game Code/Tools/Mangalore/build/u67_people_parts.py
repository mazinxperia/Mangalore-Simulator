# Unreal: skins of the town people under short names (PS_P1_Body, _Face, _EyeL, _EyeR, _Hair, _Brow) that the light copies use, and their hair and brow cards written as .fbx (SourceFiles/Player/mh) for a56_pose_people.py. ARGS: P1 P2 ...
import unreal,json,asyncio,sys,importlib
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib,clothlib
importlib.reload(mglib); importlib.reload(clothlib)
eal=unreal.EditorAssetLibrary; mel=unreal.MaterialEditingLibrary; B='/Game/Mangalore'; D=B+'/Materials/PeopleSkin'; R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); out={}; seen={}
def base_ok(m):
    b=m.get_base_material(); p=b.get_path_name()
    if p in seen: return seen[p]
    ch=False
    if p.startswith('/Game/'):
        for k in('used_with_nanite','used_with_instanced_static_meshes','used_with_skeletal_mesh'):
            if not b.get_editor_property(k): b.set_editor_property(k,True); ch=True
        if ch: mel.recompile_material(b); eal.save_loaded_asset(b,False)
    seen[p]=('own' if p.startswith('/Game/') else 'plugin')+(' +flags' if ch else ''); return seen[p]
# hair of the light copies: a solid hair shape with fine strands (the cards of the near people need Unreal's hair system)
m=mglib.Mat('M_TownHair','PeopleSkin',used_with_skeletal_mesh=True,tangent_space_normal=False,two_sided=True); pp=clothlib.vi(m,'PreSkinnedPosition'); C=m.vec('Colour',(.012,.009,.007))
q=m.hl('struct Q{ '+clothlib.BUMP+' }; Q q_; float s=A.r*.6+A.g*.4,t=B.r*.5+B.b*.5; float h=(s-.5)*.09+(t-.5)*.05; NO=q_.bump(W,N,h); return C*(.45+1.1*s)*(.7+.6*t);','FLOAT3',dict(NO='FLOAT3'),A=m.tx(mglib.NOISE,m.hl('float a=atan2(P.x,P.y+1.); return float2(a*2.6,P.z*.012);','FLOAT2',P=pp)),B=m.tx(mglib.NOISE,m.hl('float a=atan2(P.x,P.y+1.); return float2(a*7.1,P.z*.021);','FLOAT2',P=pp)),W=m.one('WorldPosition'),N=m.one('VertexNormalWS'),C=C); m.out(BASE_COLOR=q,NORMAL=(q,'NO'),ROUGHNESS=m.num(.48),SPECULAR=m.num(.42)); TH=m.done()
GREY=dict(P1=.10,P3=.85,P7=.62)
for p in [a for a in ARGS if a[0]=='P' and a[1:].isdigit()]:
    H=f'{B}/People/MHC_{p}'; A=[]
    for sub in('/Body','/Face','/Grooms'):
        if eal.does_directory_exist(H+sub): A+=[a.split('.')[0] for a in eal.list_assets(H+sub,recursive=True)]
    f=lambda *k:next((a for a in A if all(q in a for q in k)),None); o={}
    W=dict(Body=f('/Body/Materials/MI_Body_Baked'),Face=f('/Face/Materials/MI_Face_Skin_Baked_LOD1') or f('/Face/Materials/MI_Face_Skin'),EyeL=f('/Face/Materials/MI_EyeL'),EyeR=f('/Face/Materials/MI_EyeR'),Hair='own')
    for k,s in W.items():
        d=f'{D}/PS_{p}_{k}'
        if not s: o[k]='missing'; continue
        if k=='Hair':
            i=eal.load_asset(d) if eal.does_asset_exist(d) and isinstance(eal.load_asset(d),unreal.MaterialInstanceConstant) and eal.load_asset(d).get_base_material()==TH else None
            if not i: eal.does_asset_exist(d) and eal.delete_asset(d); i=unreal.AssetToolsHelpers.get_asset_tools().create_asset(f'PS_{p}_Hair',D,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i,TH)
            g=GREY.get(p,0.); mel.set_material_instance_vector_parameter_value(i,'Colour',unreal.LinearColor(.012+.36*g,.0095+.35*g,.0075+.335*g,1)); mel.update_material_instance(i); eal.save_loaded_asset(i,False); o[k]='strands'; continue
        if eal.does_asset_exist(d): eal.delete_asset(d)
        m=eal.duplicate_asset(s,d); o[k]=s.split('/')[-1]+' '+base_ok(m); eal.save_loaded_asset(m,False)
    for k,pre in(('Hair','Hair_'),):
        L=sorted(a for a in A if f'/Grooms/{pre}' in a and '_Helmet_LOD' in a); g=L[0] if L else None
        if not g: continue
        t=unreal.AssetExportTask(); t.object=eal.load_asset(g); t.filename=R+f'SourceFiles/Player/mh/{p}_{k}.fbx'; t.automated=True; t.prompt=False; t.replace_identical=True; q=unreal.FbxExportOption(); q.level_of_detail=False; q.collision=False; q.vertex_color=True; t.options=q; o[k+'_fbx']=[unreal.Exporter.run_asset_export_task(t),t.object.get_num_triangles(0)]
    out[p]=o; await asyncio.sleep(0)
json.dumps(out)
