# Unreal: which things count as moving for the shadows although they stand still (they force the shadows to be drawn again every frame)
import unreal,json,collections
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); C=collections.defaultdict(lambda:[0,0,0.,set()])
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.PrimitiveComponent):
        try:
            if not c.get_editor_property('cast_shadow') or not c.get_editor_property('visible') and not isinstance(c,unreal.InstancedStaticMeshComponent): continue
            b=str(c.get_editor_property('shadow_cache_invalidation_behavior')).split('.')[-1].split(':')[0]; mo=str(c.get_editor_property('mobility')).split('.')[-1].split(':')[0]; r=unreal.SystemLibrary.get_component_bounds(c)[2]; n=c.get_instance_count() if isinstance(c,unreal.InstancedStaticMeshComponent) else 1
            k=(type(c).__name__,mo,b,a.get_actor_label().rstrip('0123456789')[:34]); q=C[k]; q[0]+=1; q[1]+=n; q[2]=max(q[2],r/100); 
            if len(q[3])<4: q[3].add((c.get_editor_property('static_mesh').get_name() if hasattr(c,'static_mesh') and c.get_editor_property('static_mesh') else c.get_name())[:26])
        except Exception as e: C[('error',type(c).__name__,str(e)[:60],'')][0]+=1
L=[(*k,q[0],q[1],round(q[2]),sorted(q[3])) for k,q in C.items()]; L.sort(key=lambda z:-z[6] if len(z)>6 else 0); f=open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Saved/q_shadow.txt','w'); [f.write(' | '.join(map(str,l))+'\n') for l in L]; f.close(); json.dumps(dict(n=len(L)))
