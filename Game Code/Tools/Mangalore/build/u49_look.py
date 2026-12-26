# Unreal: shows the level in another time of day in the editor, only for pictures (the numbers in MPC_MG are put back with mode=golden). ARGS: mode=golden|noon|night
import unreal,json,math,asyncio
sys_=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); w=sys_.get_editor_world(); O=dict(a.split('=') for a in ARGS if '=' in a); k=dict(golden=0,noon=1,night=2)[O.get('mode','golden')]; eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); import re
src=open(R+'Tools/Mangalore/build/u44_daytime.py',encoding='utf-8').read(); V=eval(re.search(r'^O=(dict\(.*\))$',src,re.M).group(1)); A={a.get_actor_label():a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(('SKY_','MG_Lamps_'))}; m=unreal.EditorAssetLibrary.load_asset('/Game/Mangalore/Materials/MPC_MG'); L=unreal.LinearColor
for n,v in dict(Night=float(k==2),Noon=float(k==1),Dust=float(k==1),Wet=V['wet'][k],Lamps=V['lamps'][k],Flick=1.).items(): unreal.MaterialLibrary.set_scalar_parameter_value(w,m,n,v)
S=[a for a in A.values() if isinstance(a,unreal.DirectionalLight)][0]; e,a=math.radians(V['el'][k]),math.radians(V['az'][k]); S.set_actor_rotation(unreal.MathLibrary.make_rot_from_x(unreal.Vector(-math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),-math.sin(e))),False); l=S.light_component; l.set_intensity(V['sun'][k]); l.set_light_color(L(V['r'][k],V['g'][k],V['b'][k],1),True)
A['SKY_Sky Light'].light_component.set_intensity(V['sky'][k]); h=A['SKY_Evening Haze'].component; h.set_fog_density(V['fd'][k]); h.set_fog_inscattering_color(L(V['fr'][k],V['fg'][k],V['fb'][k],1)); h.set_directional_inscattering_color(L(V['dr'][k],V['dg'][k],V['db'][k],1)); A['SKY_Noon'].set_editor_property('blend_weight',float(k==1)); A['SKY_Night'].set_editor_property('blend_weight',float(k==2)); n=0
if 'at' in O or k!=2:
    c=unreal.Vector(*[float(q) for q in O['at'].split(',')]) if 'at' in O else None
    for nm,a in A.items():
        if not nm.startswith('MG_Lamps_'): continue
        P=a.get_component_by_class(unreal.InstancedStaticMeshComponent); T=[]
        if c and k==2: T=sorted((P.get_instance_transform(i,True).translation for i in P.get_instances_overlapping_sphere(c,float(a.get_editor_property('Radius')),True)),key=lambda q:(q-c).length())
        for i,q in enumerate(a.get_components_by_class(unreal.LocalLightComponent)):
            on=i<len(T); q.set_visibility(on)
            if on: q.set_world_location(T[i],False,True); q.set_intensity(a.get_editor_property('Strength')); n+=1
LS=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); LS.editor_set_viewport_realtime(True); K=A['SKY_Sky Light'].light_component; await asyncio.sleep(float(O.get('wait','7')))
json.dumps(dict(mode=O.get('mode'),lamps=n,sky=[bool(K.get_editor_property('real_time_capture')),str(K.get_editor_property('mobility')),K.get_editor_property('intensity')]))
