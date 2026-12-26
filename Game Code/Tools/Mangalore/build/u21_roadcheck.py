# Unreal: is every road free to walk? a ball as wide as a man at chest height every 3 m, and the floor under it. writes SourceFiles/Mangalore/roadcheck_out.json
import unreal,json,asyncio,time
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); P=json.load(open(R+'SourceFiles/Mangalore/roadcheck.json')); w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V=unreal.Vector; T1=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ND=unreal.DrawDebugTrace.NONE; S=unreal.SystemLibrary; hit={}; H=[]; low=[]; no=0; t0=time.time()
for i,(x,y,z) in enumerate(P):
    h=S.sphere_trace_single(w,V(x*100,-y*100,z*100+165),V(x*100,-y*100,z*100+75),30.,T1,True,[],ND,True); t=h.to_tuple() if h else None
    if t and t[0]: n=t[9].get_actor_label() if t[9] else '?'; c=t[10].static_mesh.get_name() if t[10] and hasattr(t[10],'static_mesh') and t[10].static_mesh else ''; H.append((x,y,z,n,c)); k=n.split('_0')[0]; hit[k]=hit.get(k,0)+1
    h=S.line_trace_single(w,V(x*100,-y*100,z*100+60),V(x*100,-y*100,z*100-250),T1,True,[],ND,True); t=h.to_tuple() if h else None
    if not t or not t[0]: no+=1; low.append((x,y,z,'none'))
    elif abs(t[5].z/100-z)>.25: low.append((x,y,z,round(t[5].z/100-z,2),t[9].get_actor_label() if t[9] else '?'))
    if i%4000==3999: await asyncio.sleep(0)
json.dump(dict(hit=H,floor=low),open(R+'SourceFiles/Mangalore/roadcheck_out.json','w')); json.dumps(dict(points=len(P),blocked=len(H),by=dict(sorted(hit.items(),key=lambda q:-q[1])[:12]),floor_off=len(low),no_floor=no,secs=round(time.time()-t0)))
