# Unreal (only looks): what the lawn at the home gate is made of
import unreal,json
W=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V=unreal.Vector; o=[]
for x,y in((-52,95),(-50,88),(-45,97),(-30,95),(5,55),(20,45),(-10,60),(12,30)):
    r=unreal.SystemLibrary.line_trace_single(W,V(x*100,-y*100,3000),V(x*100,-y*100,-1500),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],unreal.DrawDebugTrace.NONE,True)
    if not r: o.append((x,y,None)); continue
    t=r.to_tuple(); a=t[9]; c=t[10]; o.append((x,y,round(t[4].z/100,2),a.get_actor_label() if a else None,type(a).__name__,c.get_name() if c else None,[m.get_name() if m else None for m in c.get_materials()][:5] if c and hasattr(c,'get_materials') else None))
json.dumps(o)
