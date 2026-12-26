# Unreal: lamps under the open sky (pool, garden, walls) burn only when it gets dark (tag OutLamp, switched by BP_DayTime); the pool lamps glow softly in the water instead of white spots
import unreal,json
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); o={}
for a in eas.get_all_level_actors():
    l=a.get_actor_label(); k=next((k for k in('LAMP_Pool Lamp','LAMP_Garden Lamp','LAMP_Wall Lamp','LAMP_Wall Light','LAMP_Gate') if l.startswith(k)),None)
    if not k: continue
    t=[str(x) for x in a.get_editor_property('tags')]
    if 'OutLamp' not in t: a.set_editor_property('tags',t+['OutLamp'])
    o[k]=o.get(k,0)+1
    if 'Pool' in k:
        c=a.get_component_by_class(unreal.LocalLightComponent)
        for p,v in dict(intensity=5.,source_radius=10.,specular_scale=.12,attenuation_radius=900.).items():
            try: c.set_editor_property(p,v)
            except Exception as e: o['e_'+p]=str(e)[:60]
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); o['leak']=[d for d in dir(unreal.PostProcessSettings()) if 'leak' in d]; json.dumps(o)
