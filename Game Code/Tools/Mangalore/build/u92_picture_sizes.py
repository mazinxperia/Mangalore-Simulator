# Unreal: pictures of the free models no bigger than the eye can see: small things 1024/512 points, bigger than 2.5 m 2048/1024. All copies of a model lie on the whole map, so Unreal always asks for the full size of every picture. Vehicles get a plain box as solid shape (nobody walks through an auto rickshaw). ARGS: cars (only the boxes)
import unreal,json,struct,asyncio
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); F=R+'SourceFiles/Mangalore/free/'; eal=unreal.EditorAssetLibrary; M=json.load(open(F+'models.json')); M=M if isinstance(M,list) else M.get('models',list(M.values())); D={q['name']:q for q in M}; big={}; o=dict(changed=0,cars=[],bad=[])
if 'cars' not in ARGS:
    for k in json.load(open(F+'used.json')):
        b=open(F+'glb/'+k+'.glb','rb').read(1<<20); m=struct.unpack('<I',b[12:16])[0]; b=open(F+'glb/'+k+'.glb','rb').read(m+20) if m+20>len(b) else b
        for s in json.loads(b[20:20+m]).get('materials',[]): big[s['name']]=max(big.get(s['name'],0),max(D[k]['size']))
    for i,(s,z) in enumerate(big.items()):
        for k in 'DNM':
            p=f'/Game/Mangalore/Textures/Free/T_{s}_{k}'
            if not eal.does_asset_exist(p): continue
            t=eal.load_asset(p); w=2048 if z>2.5 else 1024; w=w if k=='D' else w//2
            z_=int(max(t.blueprint_get_size_x(),t.blueprint_get_size_y())); o.setdefault('seen',0); o['seen']+=1
            if z_>w: t.set_editor_property('max_texture_size',w); eal.save_loaded_asset(t,False); o['changed']+=1
        if i%4==0: await asyncio.sleep(0)
    o['surfaces']=len(big)
S=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); J=json.load(open(R+'SourceFiles/Mangalore/inst/index.json')); seen=set()
for q in J['Vehicles']:
    p=q['mesh'] if q['mesh'].startswith('/') else '/Game/Mangalore/Meshes/'+q['mesh']
    if p in seen: continue
    seen.add(p); m=eal.load_asset(p)
    if not isinstance(m,unreal.StaticMesh): continue
    if S.get_simple_collision_count(m)==0:
        S.add_simple_collisions(m,unreal.ScriptCollisionShapeType.BOX); b=m.get_editor_property('body_setup'); b.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX); eal.save_loaded_asset(m,False)
    o['cars'].append([p.split('/')[-1],S.get_simple_collision_count(m)]); await asyncio.sleep(0)
json.dumps(o)
