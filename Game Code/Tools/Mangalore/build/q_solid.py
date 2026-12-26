# Unreal: are the things that should be solid really solid? A man's body is put into some copies of every kind (solid_test.json)
import unreal,json,collections
B='C:/Users/YOUR-NAME/Documents/Mangalore simulator/Game Project/NorthernSkyCity/SourceFiles/Mangalore/'; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); T=[unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1,unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2]; H=collections.defaultdict(lambda:[0,0,None])
for g,m,x,y,z,s in json.load(open(B+'solid_test.json')):
    n=m.split('/')[-1]; ok=False
    for up in(60.,110.,30.):
        r=unreal.SystemLibrary.capsule_overlap_components(w,unreal.Vector(x,y,z+up),45.,60.,T,unreal.PrimitiveComponent,[]) or []
        if any(getattr(c,'static_mesh',None) and c.static_mesh.get_name()==n for c in r): ok=True; break
    q=H[g+' '+n]; q[0]+=1; q[1]+=ok; q[2]=q[2] or (None if ok else [round(x/100,1),round(-y/100,1),round(z/100,1)])
bad={k:v for k,v in H.items() if v[1]<v[0]}; json.dumps(dict(kinds=len(H),all_solid=len(H)-len(bad),not_solid=bad))
