# Unreal: the three family cars at home, side by side at the lawn inside the gate, noses to the yard: grey Etios (real model), white SUV and brown small car. Wheels stand on the real ground (four rays per car). Written into inst/index.json as group MyCars. ARGS: look = only say what is under the places
import unreal,json,math,struct
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); D=R+'SourceFiles/Mangalore/inst/'; W=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V=unreal.Vector; o={}
def ground(x,y,top=14.):
    r=unreal.SystemLibrary.line_trace_multi(W,V(x*100,-y*100,top*100),V(x*100,-y*100,-1500),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],unreal.DrawDebugTrace.NONE,True) if False else unreal.SystemLibrary.line_trace_single(W,V(x*100,-y*100,top*100),V(x*100,-y*100,-1500),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],unreal.DrawDebugTrace.NONE,True)
    if not r: return None,None
    t=r.to_tuple(); return t[4].z/100,(t[9].get_actor_label() if t[9] else None)
CARS=[('etios',-60.29,104.9,196.4,2.50,.74,(.105,.108,.112)),('duster',-61.03,107.55,194.6,2.67,.78,(.70,.70,.68)),('swift',-61.70,110.2,195.9,2.45,.74,(.085,.040,.022))]      # north end of the yard, backs to the lawn (the first place was across the wall of the ramp); rows={}
for n,x,y,yaw,wb,tr,col in CARS:
    a=math.radians(yaw); c,s=math.cos(a),math.sin(a); P=[]
    for u,v in((wb/2,tr),(wb/2,-tr),(-wb/2,tr),(-wb/2,-tr)): z,l=ground(x+u*c-v*s,y+u*s+v*c); P.append((z,l))
    o[n]=[(None if z is None else round(z,3),l) for z,l in P]
    if any(z is None for z,_ in P): continue
    f=(P[0][0]+P[1][0])/2; b=(P[2][0]+P[3][0])/2; l=(P[0][0]+P[2][0])/2; r=(P[1][0]+P[3][0])/2; pitch=math.degrees(math.atan2(f-b,wb)); roll=math.degrees(math.atan2(l-r,2*tr)); q=unreal.Rotator(roll=roll,pitch=pitch,yaw=-yaw).quaternion(); rows[n]=[x*100,-y*100,(f+b)/2*100-.6,q.x,q.y,q.z,q.w,1.,1.,1.,*col]
if 'look' not in ARGS and rows:
    J=json.load(open(D+'index.json')); L=[]
    for n,r in rows.items():
        open(D+f'my_{n}.bin','wb').write(struct.pack('<13f',*r)); L.append(dict(file='my_'+n,mesh=f'Cars2/SM_V2_{n}',n=1,cd=3,coll=1,shadow=1,far=600)); open(D+f'my_{n}_g.bin','wb').write(struct.pack('<10f',*r[:10])); L.append(dict(file=f'my_{n}_g',mesh=f'Cars2/SM_V2_{n}_Glass',n=1,cd=0,coll=0,shadow=0,far=600))
    J['MyCars']=L; json.dump(J,open(D+'index.json','w'),indent=0); o['written']=len(L)
json.dumps(o)
