# Unreal, without Play: a shape as big as the man slides along every road (middle; when blocked also left and right half). Finds things in the way, steps too high, holes. -> sweep_out.json
import unreal,json,array,asyncio,time,math
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'SourceFiles/Mangalore/'; f=open(R+'sweep.bin','rb'); A=array.array('f'); A.frombytes(f.read()); f.close(); n=len(A)//8; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V=unreal.Vector; S=unreal.SystemLibrary; T=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ND=unreal.DrawDebugTrace.NONE; bad=[]; hole=[]; step=[]; side=0; km=0.; t0=time.time()
def slide(a,b,o):
    p=V((a[0]+a[3]*o)*100,-(a[1]+a[4]*o)*100,a[2]*100+136); q=V((b[0]+b[3]*o)*100,-(b[1]+b[4]*o)*100,b[2]*100+136); h=S.capsule_trace_single(w,p,q,33.,87.,T,True,[],ND,True); t=h.to_tuple() if h else None; return None if not t or not t[0] else t
def floor(a,o):
    x,y=(a[0]+a[3]*o)*100,-(a[1]+a[4]*o)*100; h=S.line_trace_single(w,V(x,y,a[2]*100+80),V(x,y,a[2]*100-250),T,True,[],ND,True); t=h.to_tuple() if h else None; return t[5].z/100 if t and t[0] else None
pf=None; a=None
for i in range(n):
    b=A[i*8:i*8+8]; fl=floor(b,0.)
    if fl is None: hole.append((round(b[0],1),round(b[1],1),round(b[2],1)))
    if a is not None and a[6]==b[6]:
        d=math.hypot(a[0]-b[0],a[1]-b[1])
        if d<5:
            km+=d/1000; t=slide(a,b,0.)
            if t:
                o=a[5]*.55
                if slide(a,b,o) and slide(a,b,-o): c=t[10]; m=c.static_mesh.get_name() if c and hasattr(c,'static_mesh') and c.static_mesh else ''; bad.append((round(b[0],1),round(b[1],1),round(b[2],1),t[9].get_actor_label() if t[9] else '?',m,int(b[6])))
                else: side+=1
            if fl is not None and pf is not None and abs((fl-pf)-(b[2]-a[2]))>.45: step.append((round(b[0],1),round(b[1],1),round(b[2],1),round((fl-pf)-(b[2]-a[2]),2)))
    a=b; pf=fl
    if i%3000==2999: await asyncio.sleep(0)
json.dump(dict(blocked=bad,hole=hole,step=step),open(R+'sweep_out.json','w')); json.dumps(dict(points=n,km=round(km),blocked=len(bad),walk_around=side,holes=len(hole),steps=len(step),secs=round(time.time()-t0)))
