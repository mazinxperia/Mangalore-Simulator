# Unreal: what lies at a place? every thing whose box contains the point, smallest first. ARGS: x y z (metres) size (largest half size in metres)
import unreal,json
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); x,y,z,M=[float(a) for a in ARGS[:4]]; o=[]
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        m=c.static_mesh
        if not m: continue
        b,e,_=unreal.SystemLibrary.get_component_bounds(c); 
        if abs(b.x/100-x)<e.x/100+.6 and abs(-b.y/100-y)<e.y/100+.6 and abs(b.z/100-z)<e.z/100+.6 and max(e.x,e.y)<M*100: o.append([a.get_actor_label()[:56],m.get_name()[:46],c.get_class().get_name()[:9],[round(b.x/100,1),round(-b.y/100,1),round(b.z/100,2)],[round(e.x/100,1),round(e.y/100,1),round(e.z/100,2)],[q.get_name()[:24] for q in c.get_materials() if q][:3]])
o.sort(key=lambda q:q[4][0]+q[4][1]); json.dumps(o[:30])
