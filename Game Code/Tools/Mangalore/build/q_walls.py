# Unreal: is something solid standing in the roads? A man's body (34 cm wide, from 65 cm to 185 cm above the road) is put on every point of walk_points.bin. ARGS: [from] [count]
import unreal,json,struct,time,collections
B='C:/Users/YOUR-NAME/Documents/Mangalore simulator/Game Project/NorthernSkyCity/SourceFiles/Mangalore/'; d=open(B+'walk_points.bin','rb').read(); n=len(d)//12; a0=int(ARGS[0]) if ARGS else 0; cnt=int(ARGS[1]) if len(ARGS)>1 else n
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); T=[unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1,unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2]; K=unreal.SystemLibrary.capsule_overlap_components; pc=unreal.PrimitiveComponent; C=collections.Counter(); ex={}; bad=[]; t=time.time(); V=unreal.Vector
for i in range(a0,min(n,a0+cnt)):
    x,y,z=struct.unpack_from('<3f',d,i*12); r=K(w,V(x,y,z+125.),34.,60.,T,pc,[])
    if r:
        for c in r:
            m=getattr(c,'static_mesh',None); k=(m.get_name() if m else c.get_class().get_name())+'|'+c.get_owner().get_actor_label(); C[k]+=1; ex.setdefault(k,[round(x),round(y),round(z)])
        bad.append(i)
    if time.time()-t>55: break
json.dump(bad,open(B+'walk_bad.json','w')); json.dumps(dict(points=i+1-a0,of=n,secs=round(time.time()-t,1),bad=len(bad),first=[k for k in ex][:3],what=[(k,v,ex[k]) for k,v in C.most_common(60)]))
