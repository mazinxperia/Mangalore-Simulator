# Unreal: the cars and bikes parked at home (yard, drop-off, parking floors) are still the first models (/Game/NorthernSky/Vehicles/SM_Part_*). They become the rebuilt ones (V2) at the same places, own colours, glass, KA/KL plates; the restricted Tata Nano goes. -> group HomeCars in inst/index.json. ARGS: look = only list
import unreal,json,math,random,struct
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); D=R+'SourceFiles/Mangalore/inst/'; eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); rnd=random.Random(117); o={}; T={}; kill=[]
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        m=c.get_editor_property('static_mesh'); p=m.get_path_name() if m else ''
        if '/NorthernSky/Vehicles/SM_Part_' not in p: continue
        k=m.get_name()[8:]
        if a.get_actor_label().startswith('MG_I_'): o.setdefault('in the city lists',{}).setdefault(k,0); o['in the city lists'][k]+=1; continue
        if isinstance(c,unreal.InstancedStaticMeshComponent): L=[c.get_instance_transform(i,True) for i in range(c.get_instance_count())]
        else: L=[c.get_world_transform()]
        T.setdefault(k,[]).extend(L); kill.append((a,c)); o.setdefault('where',{}).setdefault(a.get_actor_label()[:28],[0,k]); o['where'][a.get_actor_label()[:28]][0]+=len(L)
o['found']={k:len(v) for k,v in T.items()}; o['first']={k:[round(x) for x in (*v[0].translation.to_tuple(),v[0].rotation.rotator().yaw,v[0].scale3d.x*100)] for k,v in T.items()}
MAP=dict(alto='alto',audi='audi',auto='auto',auto_black='auto',bicycle='bic_v',bike_gd='ola',bike_red='pulsar',bike_rx='jawa',bus='bus',duster='duster',honda_city='honda_city',landcruiser='landcruiser',lorry='lorry',mini_truck='minitruck',nano='alto',swift='swift',vespa='vespa')
W,SI,GY,BK,RD,BL,BR=(.66,.66,.64),(.40,.41,.42),(.12,.125,.13),(.012,.012,.013),(.29,.012,.013),(.014,.045,.18),(.13,.070,.040); PAL=[W]*8+[SI]*5+[GY]*4+[RD]*3+[BL]*3+[BK]*2+[BR]*2
if 'look' not in ARGS and T:
    N={}
    for k,L in T.items():
        v=MAP.get(k,'swift')
        for t in L:
            v2=v if not(k=='nano' and rnd.random()<.5) else 'swift'; q=t.rotation; p=t.translation; col=rnd.choice(PAL); s=rnd.uniform(.9,1.06); N.setdefault(v2,[]).append((p.x,p.y,p.z,q.x,q.y,q.z,q.w,1.,1.,1.,*[x*s for x in col]))
    J=json.load(open(D+'index.json')); G=[]
    for v,rows in N.items():
        nc=v in('auto','lorry','jcb'); open(D+f'hc_{v}.bin','wb').write(b''.join(struct.pack('<13f',*(r if not nc else r[:10]+(-1.,-1.,-1.))) for r in rows)); G.append(dict(file=f'hc_{v}',mesh=f'Cars2/SM_V2_{v}',n=len(rows),cd=3,coll=1,shadow=1,far=300))
        if eal.does_asset_exist(f'/Game/Mangalore/Meshes/Cars2/SM_V2_{v}_Glass'):
            for sfx,far,mind in(('_Glass',62,0),('_GlassFar',300,56)): open(D+f'hc_{v}{sfx}.bin','wb').write(b''.join(struct.pack('<10f',*r[:10]) for r in rows)); q=dict(file=f'hc_{v}{sfx}',mesh=f'Cars2/SM_V2_{v}{sfx}',n=len(rows),cd=0,coll=0,shadow=0,far=far); mind and q.update(mind=mind); G.append(q)
    J['HomeCars']=G; json.dump(J,open(D+'index.json','w'),indent=0); done=set()
    for a,c in kill:
        if a in done: continue
        if all('/NorthernSky/Vehicles/SM_Part_' in (x.get_editor_property('static_mesh').get_path_name() if x.get_editor_property('static_mesh') else '/NorthernSky/Vehicles/SM_Part_') for x in a.get_components_by_class(unreal.StaticMeshComponent)): done.add(a)
        else: c.set_visibility(False); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    for a in done: eas.destroy_actor(a)
    o['written']={k:len(v) for k,v in N.items()}; o['old actors out']=len(done); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
json.dumps(o)
