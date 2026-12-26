# Unreal: all things whose box is near a place. ARGS: x,y radius(m) [not=MG_I_,..]
import unreal,json
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); x,y=[float(q) for q in ARGS[0].split(',')]; r=float(ARGS[1]); L=[]
for a in eas.get_all_level_actors():
    n=a.get_actor_label()
    if n.startswith(('MG_I_','MG_Ground','SKY_','MG_Water','PEOPLE')): continue
    o,e=a.get_actor_bounds(False)
    if abs(o.x-x*100)<e.x+r*100 and abs(o.y+y*100)<e.y+r*100 and e.x>1:
        c=a.get_component_by_class(unreal.StaticMeshComponent); m=c.static_mesh.get_name() if c and c.static_mesh else a.get_class().get_name(); mt=[(q.get_name() if q else None) for q in c.get_materials()][:4] if c else []
        L.append((n,m,round((o.x-e.x)/100),round((o.x+e.x)/100),round(-(o.y+e.y)/100),round(-(o.y-e.y)/100),round((o.z-e.z)/100,1),round((o.z+e.z)/100,1),mt))
json.dumps(L)
