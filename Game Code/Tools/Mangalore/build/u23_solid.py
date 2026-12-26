# Unreal: are walls and houses solid? short lines through 600 wall pieces and towards 600 houses
import unreal,json,random
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); D=json.load(open(R+'SourceFiles/Mangalore/solid.json')); w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V=unreal.Vector; S=unreal.SystemLibrary; o={}
for k,L in D.items():
    hit=0; far=[]
    for a,b in L:
        h=S.sphere_trace_single(w,V(a[0]*100,-a[1]*100,a[2]*100),V(b[0]*100,-b[1]*100,b[2]*100),20.,unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[],unreal.DrawDebugTrace.NONE,True); t=h.to_tuple() if h else None
        if t and t[0]: hit+=1
        else: far.append((round(a[0]),round(a[1])))
    o[k]=dict(solid=f'{hit} of {len(L)}',open=far[:6])
json.dumps(o)
