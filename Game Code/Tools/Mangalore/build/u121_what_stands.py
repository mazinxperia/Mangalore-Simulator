# Unreal: which parts stand at a place. ARGS: x,y in metres (y north) [r=1.0]; looks at the triangles of the single meshes (not the copies)
import unreal,json
O=dict(a.split('=') for a in ARGS if '=' in a); x,y=[float(v) for v in next(a for a in ARGS if ',' in a).split(',')]; r=float(O.get('r','1.')); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); out=[]
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if isinstance(c,unreal.InstancedStaticMeshComponent): continue
        m=c.get_editor_property('static_mesh')
        if not m: continue
        o,e,_=unreal.SystemLibrary.get_component_bounds(c)
        if abs(o.x/100-x)<e.x/100+r and abs(-o.y/100-y)<e.y/100+r and o.z+e.z>-640 and o.z-e.z<-500: out.append([a.get_actor_label(),m.get_name(),[round(v/100,2) for v in(o.x,-o.y,o.z)],[round(v/50,2) for v in(e.x,e.y,e.z)],m.get_num_triangles(0)])
out.sort(key=lambda q:q[3][0]*q[3][1]); json.dumps(out[:40])
