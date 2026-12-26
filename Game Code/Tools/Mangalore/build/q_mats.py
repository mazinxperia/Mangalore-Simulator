# Unreal: which things use certain surfaces? ARGS: words that the surface name must contain
import unreal,json,collections
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W=[a for a in ARGS if a!='anylevel']; o=collections.defaultdict(lambda:[0,[]])
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.MeshComponent):
        for i,m in enumerate(c.get_materials()):
            if m and any(w in m.get_path_name() for w in W):
                k=m.get_name(); o[k][0]+=1; b=a.get_actor_bounds(False)[0]
                if len(o[k][1])<7: o[k][1].append([a.get_actor_label()[:46],c.get_class().get_name()[:10],i,round(b.x/100),round(-b.y/100),round(b.z/100,1)])
r={}
for k in o:
    m=next(q for q in [unreal.load_asset(p) for p in unreal.EditorAssetLibrary.list_assets('/Game/NorthernSky/Materials/Lamps',True)] if q.get_name()==k) if unreal.EditorAssetLibrary.does_asset_exist('/Game/NorthernSky/Materials/Lamps/'+k) else None
    if m and isinstance(m,unreal.MaterialInstanceConstant): r[k]=dict(parent=m.get_base_material().get_name(),v=[(str(p.parameter_info.name),[round(x,2) for x in(p.parameter_value.r,p.parameter_value.g,p.parameter_value.b)]) for p in m.vector_parameter_values][:3],s=[(str(p.parameter_info.name),round(p.parameter_value,2)) for p in m.scalar_parameter_values][:4])
json.dumps(dict(uses=o,made=r))
