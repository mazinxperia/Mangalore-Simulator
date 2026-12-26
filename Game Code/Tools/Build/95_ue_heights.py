# Unreal: height map of an area (plan metres). ARGS x0,x1,y0,y1,step top1 top2 ...  -> Saved/Shots/heights.json (first floor found below each top, and what it belongs to)
import unreal,math,json,asyncio
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40)); V=unreal.Vector; SL=unreal.SystemLibrary; Q=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ND=unreal.DrawDebugTrace.NONE
x0,x1,y0,y1,st=[float(v) for v in ARGS[0].split(',')]; W=lambda x,y,z: V((x*C-y*S)*100,-(x*S+y*C)*100,z*100); out={}; names=[]; n=0
for top in [float(v) for v in ARGS[1:]]:
    G=[]
    for j in range(int((y1-y0)/st)+1):
        row=[]
        for i in range(int((x1-x0)/st)+1):
            h=SL.line_trace_single(w,W(x0+i*st,y0+j*st,top),W(x0+i*st,y0+j*st,top-12),Q,True,[],ND,True); n+=1
            if not h: row.append(None); continue
            t=h.to_tuple(); a=next((v for v in t if isinstance(v,unreal.Actor)),None); l=a.get_actor_label() if a else '?'; l in names or names.append(l); row.append((round(t[4].z/100,2),names.index(l)))
        G.append(row)
        if j%20==0: await asyncio.sleep(0)
    out[top]=G
json.dump(dict(x0=x0,y0=y0,st=st,names=names,maps=out),open(R+'Saved/Shots/heights.json','w')); json.dumps(dict(traces=n,names=names))
