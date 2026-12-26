# Unreal: takes out single trees, vehicles, stalls, poles that block a road completely (list from u35_sweep.py). Run again after a full loading round.
import unreal,json,math
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'SourceFiles/Mangalore/'; B=json.load(open(R+'sweep_out.json'))['blocked']; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); L={}; out={}
for q in B:
    if q[3].startswith(('MG_I_Trees','MG_I_Vehicles','MG_I_Life','MG_I_Poles','MG_I_Extras','MG_I_Pumps_x')): L.setdefault((q[3],q[4]),[]).append(q)
for a in eas.get_all_level_actors():
    n=a.get_actor_label()
    if not any(k[0]==n for k in L): continue
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m=c.static_mesh.get_name() if c.static_mesh else ''; P=L.get((n,m))
        if not P: continue
        kill=set()
        for q in P:
            I=c.get_instances_overlapping_sphere(unreal.Vector(q[0]*100,-q[1]*100,q[2]*100+100),160.,True)
            best=sorted((math.hypot((t:=c.get_instance_transform(i,True).translation).x-q[0]*100,t.y+q[1]*100),i) for i in I)[:1]
            kill|={i for d,i in best if d<600}
        if kill: c.remove_instances(sorted(kill)); out[m]=len(kill)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(out)
