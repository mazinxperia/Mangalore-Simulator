# Unreal: what is solid at a place? ARGS: x,y plan metres ... (looks down from 6 m above the podium)
import unreal,math,json
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40)); out={}
for a in ARGS:
    x,y=[float(v) for v in a.split(',')][:2]; top=float(a.split(',')[2]) if a.count(',')>1 else 6.; X,Y=(x*C-y*S)*100,-(x*S+y*C)*100; r=[]
    for cx in(False,True):
        ig=[]; z=top*100
        for _ in range(4):
            h=unreal.SystemLibrary.line_trace_single(w,unreal.Vector(X,Y,z),unreal.Vector(X,Y,-1500),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,cx,ig,unreal.DrawDebugTrace.NONE,True)
            if not h: break
            t=h.to_tuple(); ac=next((v for v in t if isinstance(v,unreal.Actor)),None); lo=t[4]; r.append((('complex ' if cx else 'simple ')+(ac.get_actor_label() if ac else '?'),round(lo.z/100,2))); z=lo.z-2
            if len(r)>7: break
    b=unreal.SystemLibrary.capsule_overlap_actors(w,unreal.Vector(X,Y,95),32,88,[unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1,unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2],None,[]); out[a]=dict(down=r,inside=[q.get_actor_label() for q in (b or [])][:8])
json.dumps(out,indent=0)
