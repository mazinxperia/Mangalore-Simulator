# Unreal: what is at a place? ARGS: x,y[,z] ... : lists road tiles near and what a line from above hits
import unreal,json
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V=unreal.Vector; T1=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ND=unreal.DrawDebugTrace.NONE; S=unreal.SystemLibrary; out={}
AC=[a for a in eas.get_all_level_actors() if a.get_actor_label().startswith('MG_Road')]
for p in [a for a in ARGS if ',' in a]:
    q=[float(v) for v in p.split(',')]; x,y=q[:2]; L=[]
    for a in AC:
        o,e=a.get_actor_bounds(False)
        if abs(o.x-x*100)<e.x+500 and abs(o.y+y*100)<e.y+500: m=a.static_mesh_component.static_mesh; L.append((a.get_actor_label(),m.get_name(),m.get_num_triangles(0),m.get_num_nanite_triangles(),round((o.z-e.z)/100,1),round((o.z+e.z)/100,1),str(a.static_mesh_component.get_collision_enabled())[-20:],str(m.get_editor_property('body_setup').get_editor_property('collision_trace_flag'))[-30:]))
    h=S.line_trace_multi(w,V(x*100,-y*100,20000),V(x*100,-y*100,-5000),T1,True,[],ND,True); out[p]=dict(tiles=L,hits=[(t.to_tuple()[9].get_actor_label(),round(t.to_tuple()[5].z/100,2)) for t in (h or [])])
json.dumps(out)
