# Unreal: the green around the compound. Real trees near, simple canopy far away. All copies share a few shapes.
import unreal,sys,os,re,math,asyncio,array,json,random,importlib
sys.path.insert(0,unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Build')
import nsc_lib
importlib.reload(nsc_lib)
from nsc_lib import R,B,MM,mel,eal,S_,V_,LC,inst
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary
i=inst('MI_Canopy_Far',eal.load_asset(MM+'/M_NSC_Leaf'),'Plants'); V_(i,'Tint',LC((.040,.062,.018))); S_(i,'WindAmount',0.); mel.update_material_instance(i); eal.save_loaded_asset(i,False)
CL=[eal.load_asset(f'{B}/City/Extras/SM_Canopy_Clump_{k}') for k in(1,2,3)]
for c in CL: c.set_material(0,i); eal.save_loaded_asset(c,False)
def add(a,mesh,tr,far,wind):
    h=sds.k2_gather_subobject_data_for_instance(a)[0]; p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',h); p.set_editor_property('new_class',unreal.InstancedStaticMeshComponent); nh,_=sds.add_new_subobject(p); c=SF.get_object(SF.get_data(nh)); c.set_mobility(unreal.ComponentMobility.STATIC); c.set_static_mesh(mesh); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_editor_property('affect_distance_field_lighting',False); c.set_editor_property('world_position_offset_disable_distance',wind)
    if far: c.set_cast_shadow(False)
    c.add_instances(tr,False,True); return len(tr)
[eas.destroy_actor(a) for a in eas.get_all_level_actors() if a.get_actor_label().startswith('NSC_Trees_')]
D=R+'SourceFiles/Layout/trees/'; ALT={'Part_jacaranda':'Part_island_tree'}; far=[[],[],[]]; rep={}; rnd=random.Random(3); V=unreal.Vector; Q=unreal.Quat; T=unreal.Transform; n=0
for f in sorted(os.listdir(D)):
    a=array.array('f'); s=os.path.getsize(D+f)//4; a.fromfile(open(D+f,'rb'),s); k=f[:-4]; base=re.sub(r'_m$','',k); base=ALT.get(base,base); near=[]; mid=[]; grp='Tree_Group' in k
    for j in range(0,s,10):
        x,y,z=a[j],a[j+1],a[j+2]; r=math.hypot(x,y)/100
        if r>1250 or grp: yaw=rnd.uniform(0,360); q=(rnd.uniform(.95,1.3) if grp else rnd.uniform(.38,.55)); far[rnd.randrange(3)].append(T(V(x,y,z-60),unreal.Rotator(0,0,yaw),V(q,q,q*rnd.uniform(.85,1.2))))
        else: (near if r<450 else mid).append(T(V(x,y,z),Q(a[j+3],a[j+4],a[j+5],a[j+6]).rotator(),V(a[j+7],a[j+8],a[j+9])))
        n+=1
        if n%12000==0: await asyncio.sleep(0)
    if not near and not mid: continue
    m=eal.load_asset(f'{B}/Plants/SM_{base}') if eal.does_asset_exist(f'{B}/Plants/SM_{base}') else eal.load_asset(f'{B}/City/Trees/SM_{base}_S')
    if not m: rep[k]='no shape'; continue
    act=eas.spawn_actor_from_class(unreal.Actor,V(0,0,0)); act.set_actor_label('NSC_Trees_'+k); act.set_folder_path('NorthernSky/City/Trees'); 
    if near: add(act,m,near,False,6000)
    if mid: add(act,m,mid,True,1)
    rep[k]=(len(near),len(mid)); await asyncio.sleep(0)
act=eas.spawn_actor_from_class(unreal.Actor,V(0,0,0)); act.set_actor_label('NSC_Trees_Far_Canopy'); act.set_folder_path('NorthernSky/City/Trees')
for c,l in zip(CL,far): add(act,c,l,True,1); await asyncio.sleep(0)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(total=n,far=sum(map(len,far)),near=sum(v[0] for v in rep.values() if isinstance(v,tuple)),mid=sum(v[1] for v in rep.values() if isinstance(v,tuple)),bad=[k for k,v in rep.items() if not isinstance(v,tuple)]))
