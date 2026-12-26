# Unreal: the real triangles (low version) of every small thing that is solid -> SourceFiles/Mangalore/solid_shapes.json (points where a walking man would touch it). ARGS: anylevel
import unreal,json,asyncio,time
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'SourceFiles/Mangalore/'; J=json.load(open(R+'inst/index.json')); eal=unreal.EditorAssetLibrary; PL=unreal.ProceduralMeshLibrary; t0=time.time()
KEEP={'Houses','Potholes','Pumps','Piers','Stations','Landmarks','People','PeopleDry','PeopleRain','Extras','MyCars','Rails'}; out={}; bad=[]
M=sorted({q['mesh'] for g,L in J.items() if g not in KEEP for q in L if q.get('coll')})
for i,n in enumerate(M):
    p=n if n.startswith('/') else '/Game/Mangalore/Meshes/'+n
    m=eal.load_asset(p) if eal.does_asset_exist(p) else None
    if not m: bad.append(n); continue
    S=[]
    for s in range(m.get_num_sections(0)):
        v,t,*_=PL.get_section_from_static_mesh(m,0,s); mt=m.get_material(s); S.append(dict(mat=mt.get_name() if mt else '',v=[[round(a.x,1),round(a.y,1),round(a.z,1)] for a in v],t=list(t)))
    b=m.get_bounding_box(); out[n]=dict(lo=list(b.min.to_tuple()),hi=list(b.max.to_tuple()),s=S)
    if i%5==4: await asyncio.sleep(0)
json.dump(out,open(R+'solid_shapes.json','w')); json.dumps(dict(meshes=len(out),missing=bad,empty=[k for k,v in out.items() if not any(s['v'] for s in v['s'])],secs=round(time.time()-t0)))
