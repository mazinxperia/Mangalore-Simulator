# Unreal: where can the man really walk? Spreads out from the start over every floor, 0.4 m steps, with his real body size and step height.
# ARGS: seconds [seed x,y,z plan ...]   Writes Saved/Shots/walk_map.json: cells, drops (falls deeper than 0.6 m) and holes (no floor at all)
import unreal,math,json,time,asyncio
from collections import deque
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40)); V=unreal.Vector; SL=unreal.SystemLibrary; Q=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ND=unreal.DrawDebugTrace.NONE
LIM=float(ARGS[0]) if ARGS else 50; WALLS='walls' in ARGS; ARGS=[a for a in ARGS if a!='walls']; OUT=next((a[4:] for a in ARGS if a.startswith('out=')),'walk_map.json'); ARGS=[a for a in ARGS if not a.startswith('out=')]; SEED=[tuple(float(v) for v in a.split(',')) for a in ARGS[1:]] or [(46,-8,.1)]; ST=.4; T0=time.time()
W=lambda x,y,z: V((x*C-y*S)*100,-(x*S+y*C)*100,z*100)
def floor(x,y,z,deep=40.):
    h=SL.line_trace_single(w,W(x,y,z+.44),W(x,y,z-deep),Q,True,[],ND,True)
    if not h: return None
    t=h.to_tuple(); return t[4].z/100,t[7].z if hasattr(t[7],'z') else 1.
def fits(a,b): # body between two places, lifted by one step
    m=min(a[2],b[2])+.44                                               # low walls: he cannot step over anything higher than 42 cm
    if SL.line_trace_single(w,W(a[0],a[1],m),W(b[0],b[1],m),Q,True,[],ND,True): return False
    for up,hh in((1.27,60.),(1.0,79.)):                                   # second try: lower, for places with little room above (stairs)
        z=max(a[2],b[2])+up; h=SL.capsule_trace_single_by_profile(w,W(a[0],a[1],z),W(b[0],b[1],z),30.,hh,'Pawn',False,[],ND,True) if WALLS else SL.capsule_trace_single(w,W(a[0],a[1],z),W(b[0],b[1],z),30.,hh,Q,False,[],ND,True)
        if not h: return True
    return False
seen={}; EDGE={}; q=deque(); drops=[]; holes=[]; n=0
for s in SEED:
    f=floor(*s)
    if f: k=(round(s[0]/ST),round(s[1]/ST),round(f[0]*2)); seen[k]=f[0]; q.append((k,f[0]))
while q and time.time()-T0<LIM:
    kk,z=q.popleft(); i,j,_=kk; a=(i*ST,j*ST,z); n+=1; mask=0
    if n%1500==0: await asyncio.sleep(0)
    for bit,(di,dj) in enumerate(((1,0),(-1,0),(0,1),(0,-1))):
        x,y=(i+di)*ST,(j+dj)*ST; f=floor(x,y,z)
        if not f:
            if fits(a,(x,y,z)): holes.append((round(x,1),round(y,1),round(z,2)))
            continue
        k=(i+di,j+dj,round(f[0]*2))
        if f[0]-z>.40 or not fits(a,(x,y,max(f[0],z))): continue
        if z-f[0]<.6: mask|=1<<bit
        if k in seen or (k[0],k[1],k[2]+1) in seen or (k[0],k[1],k[2]-1) in seen: continue
        if z-f[0]>.6:
            drops.append((round(x,1),round(y,1),round(z,2),round(f[0],2)))
            if z-f[0]>1.3: continue
        seen[k]=f[0]; q.append((k,f[0]))
    EDGE[kk]=mask
json.dump(dict(step=ST,edges=[EDGE.get(k,0) for k in seen],cells=[(k[0],k[1],round(z,2)) for k,z in seen.items()],drops=drops,holes=holes,left=len(q)),open(R+'Saved/Shots/'+OUT,'w')); json.dumps(dict(cells=len(seen),area=round(len(seen)*ST*ST),left=len(q),drops=len(drops),holes=len(holes),secs=round(time.time()-T0)))
