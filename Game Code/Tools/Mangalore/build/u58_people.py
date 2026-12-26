# Unreal: the clothes of the town people (a52_people_clothes.py) with checks, stripes, prints and borders that differ from copy to copy. ARGS: mats = only surfaces, P1 P2 ... = bring in these people
import unreal,sys,json,importlib,asyncio,os
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build')
import mglib,clothlib
importlib.reload(mglib); importlib.reload(clothlib)
from mglib import R,B,MT,eal,at,mel
from clothlib import people_cloth
IDS=[a for a in ARGS if a[0]=='P' and a[1:].isdigit()]; mi={}; log=[]; CP=B+'/People/Clothes'
PAL='float3 pal(float x){ float i=floor(x*9.99); return i<1?float3(.50,.49,.46):i<2?float3(.17,.26,.38):i<3?float3(.44,.37,.25):i<4?float3(.13,.14,.16):i<5?float3(.115,.025,.03):i<6?float3(.09,.16,.10):i<7?float3(.30,.165,.035):i<8?float3(.022,.032,.072):i<9?float3(.38,.20,.20):float3(.10,.064,.042); } float3 sil(float x){ float i=floor(x*7.99); float3 q=i<1?float3(.33,.030,.035):i<2?float3(.030,.13,.075):i<3?float3(.035,.060,.21):i<4?float3(.27,.035,.13):i<5?float3(.40,.13,.022):i<6?float3(.030,.17,.19):i<7?float3(.36,.30,.19):float3(.16,.045,.15); float gy=dot(q,float3(.3,.55,.15)); return lerp(q,gy.xxx,.24)*.78; } '
W=dict(
 PC_Shirt='float3 a=q_.pal(R1),b=q_.pal(R2); float2 g=frac(U0/.021); float ck=(step(.84,g.x)+step(.84,g.y))*.5; float st=step(.52,frac(U0.x/.011)); c=R3<.38?a:R3<.72?lerp(a,b*.85+a*.1,ck):lerp(a,a*.70+b*.12,st); c*=.82+.3*D.r; h=kn*.001-gr*.05;',
 PC_ShirtWhite='c=float3(.57,.565,.545)*(.84+.24*D.r); float st=step(.93,frac(U0.x/.014)); c=lerp(c,c*float3(.86,.9,.97),st*step(.5,R1)); h=kn*.001-gr*.05;',
 PC_Trousers='float i=R2; c=i<.3?float3(.030,.031,.036):i<.55?float3(.075,.060,.043):i<.8?float3(.045,.050,.062):float3(.12,.105,.082); c*=.8+.35*D.r; h=kn*.001-gr*.05;',
 PC_Mundu='c=float3(.56,.55,.515)*(.80+.28*D.r); float sl=sin(U0.x*2400.)*sin(U0.y*2400.); c*=.97+.03*sl; c=lerp(c,float3(.34,.27,.18),smoothstep(.62,.95,G.g)*.35); h=kn*.001-gr*.04;',
 PC_Towel='float st=step(.9,frac(U0.y/.05)); c=lerp(float3(.46,.42,.33),q_.pal(R2),st)*(.8+.3*D.r); h=sin(U0.x*900.)*sin(U0.y*900.)*.01;',
 PC_Tee='c=q_.pal(frac(R1+.31))*(.84+.26*D.r); h=kn*.002-gr*.05;',
 PC_Jeans='float tw=sin((U0.x+U0.y)*5200.)*.5+.5; c=lerp(float3(.0105,.0150,.028),float3(.085,.105,.145),saturate(R2*.55+(D.g-.5)*.45))*(.75+.45*tw); c=lerp(c,float3(.25,.12,.035),row*.8); h=tw*.004-gr*.06;',
 PC_Saree='float3 a=q_.sil(R1); float2 g=frac(U0/float2(.085,.085)+float2(0,.5)*step(.5,frac(U0.x/.17)))-.5; float mo=smoothstep(.17,.13,length(g*float2(1.,1.)))-smoothstep(.09,.05,length(g)); float le=step(.90,frac(U0.y/.012)); c=a*(.80+.35*D.r); c=lerp(c,R3<.5?float3(.52,.40,.16):a*1.9+.03,mo*step(.35,R2)*.75); c*=1-.08*le; h=kn*.0009-gr*.03;',
 PC_Border='float z=frac(U0.x/.018); float t2=frac(U0.y/.024); float w2=step(abs(t2-.5),.32*(1-abs(z*2-1))); c=lerp(q_.sil(frac(R1+.43))*.8,float3(.50,.34,.10),.45+.5*w2)*(.8+.3*D.r); h=w2*.012;',
 PC_Blouse='c=q_.sil(frac(R1+.43))*(.72+.3*D.r); h=kn*.001-gr*.05;',
 PC_Kameez='float3 a=q_.sil(frac(R1+.2)); float2 g=frac(U0/.052)-.5; float fl=smoothstep(.30,.24,length(g)*(1.+.35*sin(atan2(g.y,g.x)*5.))); c=lerp(a,R3<.5?float3(.52,.46,.34):q_.sil(R2),fl*step(.3,R3)*.8)*(.8+.32*D.r); h=kn*.001-gr*.04;',
 PC_Leggings='c=lerp(float3(.45,.42,.36),q_.sil(R2)*.6,step(.5,R3))*(.8+.3*D.r); h=kn*.001-gr*.04;',
 PC_Dupatta='c=lerp(q_.sil(R2),float3(.50,.44,.33),.25)*(.82+.3*D.r); float st=step(.86,frac(U0.y/.03)); c=lerp(c,float3(.52,.38,.14),st*.35); h=kn*.0006;',
 PC_Belt='c=float3(.030,.018,.012)*(.8+.4*D.r); h=-gr*.03;')
if 'mats' in ARGS or not eal.does_asset_exist(MT+'/People2/PC_Shirt'):
    clothlib.BUMP=clothlib.BUMP if 'pal(' in clothlib.BUMP else clothlib.BUMP+' '+PAL
    for k,c in W.items(): mi[k]=people_cloth(k,c,ro=.86 if k in('PC_Saree','PC_Border','PC_Dupatta') else .92,amount=.45 if k in('PC_Saree','PC_Dupatta') else .3); log.append(k); await asyncio.sleep(0)
    for k,c,ro in(('PC_Sandal','float3(.050,.030,.020)*(.7+.5*N.r)',.65),('PC_Button','float3(.42,.40,.36)',.35)):
        m=mglib.Mat(k,'People2',used_with_skeletal_mesh=True); m.out(BASE_COLOR=m.hl(f'return {c};','FLOAT3',N=m.tx(mglib.NOISE,m.mulc(m.uv(0),9.))),ROUGHNESS=m.num(ro)); mi[k]=m.done(); log.append(k)
for p in IDS:
    f=R+f'SourceFiles/Player/mh/{p}_Clothes.fbx'
    if not os.path.exists(f): log.append('no file '+p); continue
    o=unreal.FbxImportUI(); [o.set_editor_property(a,b) for a,b in dict(import_mesh=True,import_as_skeletal=True,mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH,import_animations=False,import_materials=False,import_textures=False,create_physics_asset=False,skeleton=eal.load_asset(B+'/People/Common/Female/Medium/NormalWeight/Body/metahuman_base_skel')).items()]; d=o.get_editor_property('skeletal_mesh_import_data'); [d.set_editor_property(a,b) for a,b in dict(vertex_color_import_option=unreal.VertexColorImportOption.REPLACE,normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS,update_skeleton_reference_pose=False,use_t0_as_ref_pose=False,import_meshes_in_bone_hierarchy=False).items()]
    t=unreal.AssetImportTask(); t.filename=f; t.destination_path=CP; t.destination_name='SK_'+p; t.automated=True; t.replace_existing=True; t.save=True; t.options=o; at.import_asset_tasks([t]); m=eal.load_asset(f'{CP}/SK_{p}'); L=[]
    for s in m.get_editor_property('materials'):
        k=str(s.material_slot_name); n=unreal.SkeletalMaterial(); n.set_editor_property('material_slot_name',k); k='PC_ShirtWhite' if p=='P3' and k=='PC_Shirt' else k; x=eal.load_asset(f'{B}/People/MHC_{p}/Body/Materials/MI_Body_Baked_VT') or eal.load_asset(f'{B}/People/MHC_{p}/Body/Materials/MI_Body_Baked') if k=='PC_Body' else eal.load_asset(f'{MT}/People2/{k}'); n.set_editor_property('material_interface',x or s.material_interface); L.append(n)
        if not x: log.append(p+' no surface '+k)
    m.set_editor_property('materials',L); eal.save_loaded_asset(m,False); log.append(f'{p} {len(L)} parts'); await asyncio.sleep(0)
json.dumps(log)
