# Unreal: what is solid at one place? ARGS: x y z (metres, north positive)
import unreal,json
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V=unreal.Vector; x,y,z=[float(a) for a in ARGS[:3]]; x*=100;y*=-100;z*=100; o={}
S=unreal.SystemLibrary; O=unreal.ObjectTypeQuery; T=[getattr(O,'OBJECT_TYPE_QUERY%d'%i) for i in range(1,7)]
def nm(c): m=getattr(c,'static_mesh',None); return (m.get_name() if m else c.get_class().get_name())+'|'+c.get_owner().get_actor_label()
def tr(h,cx):
    q=S.line_trace_multi(w,V(x,y,z+3000),V(x,y,z-3000),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,cx,[],unreal.DrawDebugTrace.NONE,True); return [(nm(k.to_tuple()[10]) if k.to_tuple()[10] else '?',round(k.to_tuple()[4].z,1)) for k in (q or [])]
o['ray simple']=tr(0,False)[:6]; o['ray complex']=tr(0,True)[:6]
for r,h,zz in((34.,60.,125.),(34.,96.,98.),(200.,200.,100.),(600.,600.,100.)): c=S.capsule_overlap_components(w,V(x,y,z+zz),r,h,T,unreal.PrimitiveComponent,[]); o['body %d %d'%(r,h)]=[nm(k) for k in (c or [])][:20]
json.dumps(o)
