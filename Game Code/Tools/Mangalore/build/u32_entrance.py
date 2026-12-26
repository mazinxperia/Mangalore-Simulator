# Unreal: the new end of the entrance road goes in, its old pieces go out; the backs of the old big boards get rusty metal (only in the Mangalore level)
import unreal,json
eal=unreal.EditorAssetLibrary; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); OLD=set(json.load(open(R+'SourceFiles/Mangalore/entrance_old.json'))); gone=0; bk=0; n=0; rust=eal.load_asset(next(p.split('.')[0] for p in eal.list_assets('/Game/NorthernSky/Materials',recursive=True) if p.endswith('.MI_Galvanised')))
for a in list(eas.get_all_level_actors()):
    l=a.get_actor_label()
    if l.startswith('MG_Entrance_'): eas.destroy_actor(a); continue
    if l.startswith('NSC_Gate_Entrance'):
        c=a.get_component_by_class(unreal.StaticMeshComponent)
        if c and c.static_mesh and c.static_mesh.get_name() in OLD: eas.destroy_actor(a); gone+=1
    elif l in('NSC_City_Shops_Billboard A (Namma Mangaluru)','NSC_City_Shops_Billboard B (sale)','NSC_City_Shops_Inspire Board'):
        c=a.get_component_by_class(unreal.StaticMeshComponent)
        for i,s in enumerate(c.static_mesh.get_editor_property('static_materials')):
            if s.get_editor_property('material_interface').get_name()=='MI_White_Board': c.set_material(i,rust); bk+=1
# every old actor held all pieces of its kind: the pieces that stay stand as single actors now
import re
back=0
for p in eal.list_assets('/Game/NorthernSky/Compound/Gate',recursive=True):
    n=p.split('.')[-1]
    if re.match(r'SM_Entrance_(Road_cream_pavers|Centre_Line|Footpath_pink|Kerb_Left|Kerb_Right)_S\d+$',n) and n not in OLD and n not in('SM_Entrance_Kerb_Left_S15','SM_Entrance_Centre_Line_S16','SM_Entrance_Centre_Line_S17'):      # these three float above the plaza at the gate
        q=eal.load_asset(p)
        if isinstance(q,unreal.StaticMesh): b=eas.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,0,0)); b.set_actor_label('MG_Entrance_'+n[3:]); b.set_folder_path('Mangalore/Entrance'); b.static_mesh_component.set_static_mesh(q); back+=1
m=eal.load_asset('/Game/Mangalore/Meshes/Props/SM_Entrance_End'); a=eas.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,0,0)); a.set_actor_label('MG_Entrance_End'); a.set_folder_path('Mangalore/Props'); a.static_mesh_component.set_static_mesh(m); a.static_mesh_component.set_editor_property('affect_distance_field_lighting',False)
hb=eal.load_asset('/Game/Mangalore/Meshes/Props/SM_Home_Boards')
if hb: b=eas.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,0,0)); b.set_actor_label('MG_Entrance_Boards'); b.set_folder_path('Mangalore/Entrance'); b.static_mesh_component.set_static_mesh(hb)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); json.dumps(dict(old_removed=gone,of=len(OLD),backs=bk,new=m.get_num_triangles(0),kept_pieces=back))
