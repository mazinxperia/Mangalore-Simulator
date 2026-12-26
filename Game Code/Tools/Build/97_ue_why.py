# Unreal: what stops the man between two places? ARGS: x,y,z>x,y,z (plan metres, z = floor) ...
import unreal,math,json
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40)); W=lambda x,y,z: unreal.Vector((x*C-y*S)*100,-(x*S+y*C)*100,z*100); out={}
for a in ARGS:
    p,q=[[float(v) for v in t.split(',')] for t in a.split('>')]; r=[]; ig=[]
    for up in(.93,1.1,1.33):
        h=unreal.SystemLibrary.capsule_trace_single_by_profile(w,W(p[0],p[1],p[2]+up),W(q[0],q[1],q[2]+up),32.,91.,'Pawn',False,ig,unreal.DrawDebugTrace.NONE,True)
        if not h: r.append((up,'free')); continue
        t=h.to_tuple(); ac=next((v for v in t if isinstance(v,unreal.Actor)),None); co=next((v for v in t if isinstance(v,unreal.PrimitiveComponent)),None); i=t[5]; n=t[7]; r.append((up,ac.get_actor_label() if ac else '?',co.static_mesh.get_name() if co and hasattr(co,'static_mesh') and co.static_mesh else '',(round((i.x*C-i.y*S)/100,2),round((-i.x*S-i.y*C)/100,2),round(i.z/100,2)),'at start' if t[1] else round(t[2],2)))
    out[a]=r
json.dumps(out)
