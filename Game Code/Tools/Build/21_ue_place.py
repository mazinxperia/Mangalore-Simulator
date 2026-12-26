# Unreal: put every copy at its real place. ARGS = group names. One actor per shape; many copies share one instanced mesh.
import unreal,json,re,asyncio,os,math
_c,_s=math.cos(math.radians(-40)),math.sin(math.radians(-40)); PLANT=((-68.2*_c-37.4*_s)*100,-(-68.2*_s+37.4*_c)*100,-609.)          # plant whose pot was moved 1.55 m
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); J=json.load(open(R+'SourceFiles/Layout/placements.json')); B='/Game/NorthernSky'; eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SF=unreal.SubobjectDataBlueprintFunctionLibrary; IX={}
for a in eal.list_assets(B,recursive=True): IX[a.split('.')[-1]]=a.split('.')[0]
AS={}
for f in os.listdir(R+'SourceFiles/Layout'):
    if f.startswith('assets_'): AS.update({k:v['mesh'] for k,v in json.load(open(R+'SourceFiles/Layout/'+f))['assets'].items()})
AS['Part jacaranda']=AS.get('Part island_tree','')
SKIP=re.compile(r'Traffic Cones|^Corridor and Lift Lobby|^Bed Set|^Lamp TV|^TV glow'); NOSH=('Rail_Glass','Window_Glass','Net','Fence_Mesh')
GP=json.load(open(R+'SourceFiles/Layout/game_places.json')) if os.path.exists(R+'SourceFiles/Layout/game_places.json') else None
def moved(n,v):
    """pieces of Tower A that are now moving parts"""
    if not GP: return False
    d=(v[0]**2+v[1]**2)**.5
    if n.startswith('Real Layered Almond Tree') and v[2]<-600: x,y=v[0]/100*.76604+v[1]/100*.64279,v[0]/100*.64279-v[1]/100*.76604; return -61.<x<-45. and 23.<y<28.5          # trees that stood in the lane to the lower parking
    x,y=v[0]/100*.76604+v[1]/100*.64279,v[0]/100*.64279-v[1]/100*.76604
    if n.startswith('Areca') and -65.6<x<-45 and 33<y<47 and v[2]<-400: return True                                        # stood where the club hall is now
    if -62.6<x<-48 and 29.8<y<38.3 and -40<v[2]<500 and re.match(r'Real |Red |Yellow|Areca|Meadow|Lawn|Wild|Leaf',n): return True             # pool washrooms and entrance on G floor
    if 83.1<x<86.7 and -54.7<y<-51.5 and v[2]<200 and re.match(r'Real |Red |Yellow|Areca|Meadow|Lawn|Wild|Leaf',n): return True             # way into the basketball court
    if n.startswith('Part ') and v[2]<-600: x,y=v[0]/100*.76604+v[1]/100*.64279,v[0]/100*.64279-v[1]/100*.76604; return -44.<x<-37. and 22.<y<29.          # way into the lower parking stays free
    if n=='Lift Hall and Corridors': return abs(v[2]-GP['top'])<5 and d<50
    if n.startswith('Lift Cabin'): return d<900
    if n.startswith('Flat 3 BHK'): f=GP['flat']; return abs(v[0]-f[0])<5 and abs(v[1]-f[1])<5 and abs(sum(a*b for a,b in zip(v[3:7],f[3:7])))>.999
    return False
def T(v): return unreal.Transform(unreal.Vector(*v[:3]),unreal.Quat(*v[3:7]).rotator(),unreal.Vector(*v[7:10]))
def add(actor,cls):
    h=sds.k2_gather_subobject_data_for_instance(actor)[0]; p=unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle',h); p.set_editor_property('new_class',cls); nh,_=sds.add_new_subobject(p); return SF.get_object(SF.get_data(nh))
rep={}; n=0
for g in ARGS:
    tag=f'NSC_{g}_'; [eas.destroy_actor(a) for a in eas.get_all_level_actors() if a.get_actor_label().startswith(tag)]; na=ni=0; miss=[]
    for name,L in J['place'].get(g,{}).items():
        ps=J['parts'].get(name); base=name.replace('~m',''); soft=False
        if not ps and AS.get(base) in IX: ps=[AS[base]]; soft=IX[AS[base]].startswith(B+'/Plants')
        if not ps or SKIP.search(name): (miss.append(name) if not ps and name not in J['assets'] else None); continue
        a=eas.spawn_actor_from_class(unreal.Actor,unreal.Vector(0,0,0)); a.set_actor_label(tag+name); a.set_folder_path('NorthernSky/'+g.replace('_','/')); na+=1; L=[[v[0]-155*.76604,v[1]-155*.64279,*v[2:]] if name.startswith('Areca') and math.dist(v[:3],PLANT)<60 else v for v in L]; tr=[T(v) for v in L if not moved(name,v)]
        for p in ps:
            if p not in IX: miss.append(p); continue
            me=eal.load_asset(IX[p]); c=add(a,unreal.InstancedStaticMeshComponent); c.set_mobility(unreal.ComponentMobility.STATIC); c.set_static_mesh(me); c.add_instances(tr,False,True); ni+=len(tr); see=re.search(r'_G\d*x*$',p)
            if see or g=='Towers_Lights': c.set_cast_shadow(False); c.set_editor_property('affect_distance_field_lighting',not see)
            if soft: c.set_editor_property('world_position_offset_disable_distance',5500); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_editor_property('affect_distance_field_lighting',False)
            if g.startswith('City'): c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            n+=1
            if n%15==0: await asyncio.sleep(0)
    rep[g]=dict(actors=na,copies=ni,missing=miss[:5])
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(rep)
