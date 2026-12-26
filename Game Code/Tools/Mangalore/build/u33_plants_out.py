# Unreal: step 1 (list): writes where every plant of the first map stands; step 2 (remove): takes out the ones that a27_old_plants.py found on roads, in houses or in the air
import unreal,json,struct,array
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'SourceFiles/Mangalore/'; out={}
L=[(a,c) for a in eas.get_all_level_actors() if a.get_actor_label().startswith('NSC_Plants') or a.get_actor_label().startswith('NSC_City_Trees') for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent)]
if 'remove' in ARGS:
    J=json.load(open(R+'old_plants_out.json')); n=0
    for a,c in L:
        q=J.get(a.get_actor_label()+'|'+c.get_name())
        if q: c.remove_instances(q); n+=len(q)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); out=dict(removed=n)
else:
    f=open(R+'old_plants.bin','wb'); K=[]
    for a,c in L:
        n=c.get_instance_count(); v=array.array('f')
        for i in range(n): t=c.get_instance_transform(i,True).translation; v.extend((t.x,t.y,t.z))
        f.write(v.tobytes()); K.append((a.get_actor_label()+'|'+c.get_name(),n))
    f.close(); json.dump(K,open(R+'old_plants.json','w')); out=dict(parts=len(K),plants=sum(k[1] for k in K))
json.dumps(out)
