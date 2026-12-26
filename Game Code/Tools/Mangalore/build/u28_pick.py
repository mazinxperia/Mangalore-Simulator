# Unreal: what is at a pixel of a picture? ARGS: name|x,y,z|tx,ty,tz|fov (from mcam.py) then u,v pairs (0..1 of the picture)
import unreal,json,math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V=unreal.Vector; S=unreal.SystemLibrary; out={}; cam=None
for a in ARGS:
    if '|' in a:
        n,c,t,f=a.split('|')[:4]; c=[float(q) for q in c.split(',')]; t=[float(q) for q in t.split(',')]; cam=(V(c[0]*100,-c[1]*100,c[2]*100),V(t[0]*100,-t[1]*100,t[2]*100),float(f)); continue
    if a=='anylevel': continue
    u,v=[float(q) for q in a.split(',')]; r=unreal.MathLibrary.find_look_at_rotation(cam[0],cam[1]); F,Rr,U=unreal.MathLibrary.get_forward_vector(r),unreal.MathLibrary.get_right_vector(r),unreal.MathLibrary.get_up_vector(r); h=math.tan(math.radians(cam[2]/2)); d=F+Rr*((u*2-1)*h)+U*((1-v*2)*h*9/16); e=cam[0]+d*300000
    L=[]
    for rad in (0,30):
        x=(S.line_trace_multi(w,cam[0],e,unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],unreal.DrawDebugTrace.NONE,True) if rad==0 else S.sphere_trace_multi(w,cam[0],e,30.,unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],unreal.DrawDebugTrace.NONE,True))
        for q in (x or [])[:4]: t=q.to_tuple(); m=t[10].static_mesh.get_name() if t[10] and hasattr(t[10],'static_mesh') and t[10].static_mesh else ''; L.append((rad,t[9].get_actor_label() if t[9] else '?',m,round(t[5].x/100,1),round(-t[5].y/100,1),round(t[5].z/100,1)))
    # without collision: boxes along the line
    B=[]
    out[a]=L
json.dumps(out)
