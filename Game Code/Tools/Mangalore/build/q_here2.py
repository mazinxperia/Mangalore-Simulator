# Unreal: how does a man's body land here? ARGS: x y z (metres, north positive)
import unreal,json
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V=unreal.Vector; x,y,z=[float(a) for a in ARGS[:3]]; x*=100;y*=-100;z*=100; o={}
S=unreal.SystemLibrary
def nm(c): m=getattr(c,'static_mesh',None); return (m.get_name() if m else c.get_class().get_name())+'|'+c.get_owner().get_actor_label()
def one(h): 
    if h is None: return None
    t=h.to_tuple(); return dict(block=t[0],pen=t[1],loc=[round(t[4].x),round(t[4].y),round(t[4].z,1)],imp=[round(t[5].x),round(t[5].y),round(t[5].z,1)],n=[round(t[6].x,2),round(t[6].y,2),round(t[6].z,2)],inn=[round(t[7].x,2),round(t[7].y,2),round(t[7].z,2)],what=nm(t[10]) if t[10] else None)
ig=[]
for k in range(3):
    h=S.capsule_trace_single(w,V(x,y,z+400),V(x,y,z-300),34.,96.,unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,False,ig,unreal.DrawDebugTrace.NONE,True); q=one(h); o['fall %d'%k]=q
    if not q or not h.to_tuple()[10]: break
    ig.append(h.to_tuple()[10].get_owner())
a=[q for q in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if q.get_actor_label()=='MG_Road_Road_11_14'][0]; m=a.static_mesh_component.static_mesh; b=m.get_editor_property('body_setup'); o['mesh']=[str(b.get_editor_property('collision_trace_flag')),str(b.get_editor_property('double_sided_geometry')),str(m.get_bounding_box().min),str(m.get_bounding_box().max)]
p=unreal.load_asset('/Game/NorthernSky/Player/BP_Man') ; c=unreal.get_default_object(p.generated_class()).capsule_component; o['man']=[c.get_unscaled_capsule_radius(),c.get_unscaled_capsule_half_height()]
json.dumps(o)
