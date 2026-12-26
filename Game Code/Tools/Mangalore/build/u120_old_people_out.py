# Unreal: which actors hold standing people, and (ARGS: out) the older double set goes: every actor with people meshes that is not one of the groups People, PeopleDry, PeopleRain, Vehicles (drivers)
import unreal,json,collections
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); C=collections.OrderedDict(); K=('MG_I_People_','MG_I_PeopleDry_','MG_I_PeopleRain_','MG_I_Vehicles_'); kill=[]
for a in eas.get_all_level_actors():
    n=0;k=0
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m=c.get_editor_property('static_mesh')
        if m and '/Meshes/People/' in m.get_path_name(): n+=c.get_instance_count(); k+=1
    if n: l=a.get_actor_label(); C[l+' | '+str(a.get_folder_path())]=[k,n,len(a.get_components_by_class(unreal.InstancedStaticMeshComponent))]; (not l.startswith(K)) and kill.append((a,k,len(a.get_components_by_class(unreal.InstancedStaticMeshComponent))))
o=dict(actors=C)
if 'out' in ARGS:
    g=0
    for a,k,t in kill:
        if k==t: eas.destroy_actor(a); g+=1
        else:
            for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
                m=c.get_editor_property('static_mesh')
                if m and '/Meshes/People/' in m.get_path_name(): c.clear_instances(); g+=1
    o['gone']=g; unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
json.dumps(o)
