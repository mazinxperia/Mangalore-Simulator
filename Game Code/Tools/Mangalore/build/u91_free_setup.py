# Unreal: settings of the free models on the map. Leaves keep their mass in the distance (Nanite "preserve area"), trees get a solid trunk only, small plants block nothing, hard things block as they are. ARGS: names (none = used.json)
import unreal,json,asyncio
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); F=R+'SourceFiles/Mangalore/free/'; eal=unreal.EditorAssetLibrary; T=json.load(open(F+'trunks.json')); M=json.load(open(F+'models.json')); M=M if isinstance(M,list) else M.get('models',list(M.values())); D={q['name']:q for q in M}; N=[a for a in ARGS if a!='anylevel'] or json.load(open(F+'used.json')); o=dict(done=0,missing=[],bad=[]); SP=getattr(unreal,'NaniteShapePreservation',None); o['kinds']=[x for x in dir(SP) if x.isupper()] if SP else None
for i,n in enumerate(N):
    p=f'/Game/Mangalore/Meshes/Free/{n}'; m=eal.load_asset(p) if eal.does_asset_exist(p) else None
    if not isinstance(m,unreal.StaticMesh): o['missing'].append(n); continue
    leaf=bool(D.get(n,{}).get('foliage')); ns=m.get_editor_property('nanite_settings'); ch=False
    if leaf and SP and ns.get_editor_property('shape_preservation')!=SP.PRESERVE_AREA: ns.set_editor_property('shape_preservation',SP.PRESERVE_AREA); m.set_editor_property('nanite_settings',ns); ch=True
    b=m.get_editor_property('body_setup')
    if leaf and b:
        try:
            g=b.get_editor_property('agg_geom'); L=[]
            if n in T: x,y,r=T[n]; r=min(r,.38); k=unreal.KSphylElem(); k.set_editor_property('center',unreal.Vector(x*100,-y*100,150.)); k.set_editor_property('radius',r*100); k.set_editor_property('length',300.-2*r*100); L=[k]
            g.set_editor_property('sphyl_elems',L); b.set_editor_property('agg_geom',g); b.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX); ch=True
        except Exception as e: o['bad'].append(n+' '+str(e)[:90])
    if ch: eal.save_loaded_asset(m,False)
    o['done']+=1
    if i%3==0: await asyncio.sleep(0)
json.dumps(o)
