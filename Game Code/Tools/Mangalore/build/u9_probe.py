# Unreal: drop a line on 900 road points and compare the hit with the wanted height
import unreal,json
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); P=json.load(open(R+'SourceFiles/Mangalore/probe.json')); w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); d=[];who={};miss=0;big=[]
for x,y,z,g in P:
    h=unreal.SystemLibrary.line_trace_single(w,unreal.Vector(x*100,-y*100,z*100+250),unreal.Vector(x*100,-y*100,z*100-600),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],unreal.DrawDebugTrace.NONE,True)
    t=h.to_tuple() if h else None
    if not t or not t[0]: miss+=1; continue
    dz=t[5].z/100-z; n=t[9].get_actor_label() if t[9] else '?'; k=n.split('_')[1] if '_' in n else n; who[k]=who.get(k,0)+1; d.append(dz)
    if abs(dz)>.12: big.append((round(x),round(y),round(dz,2),n[:26]))
d.sort(); q=lambda f:round(d[int(f*(len(d)-1))],3); json.dumps(dict(n=len(d),miss=miss,who=who,p2=q(.02),p10=q(.1),p50=q(.5),p90=q(.9),p98=q(.98),big=big[:14],nbig=len(big)))
