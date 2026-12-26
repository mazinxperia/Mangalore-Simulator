# ARGS: name, eye x,y,z, target x,y,z (Blender metres; prefix p: = plan metres), fov
import unreal,asyncio,math,os
R=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); D=R+'Saved/Shots/'; os.makedirs(D,exist_ok=True); eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); C,S=math.cos(math.radians(-40)),math.sin(math.radians(-40)); out=[]
def P(t):
    pl=t.startswith('p:'); x,y,z=[float(v) for v in t.replace('p:','').split(',')]
    if pl: x,y=x*C-y*S,x*S+y*C
    return unreal.Vector(x*100,-y*100,z*100)
for a in ARGS:
    n,e,t,f=a.split('|'); e,t=P(e),P(t); r=unreal.MathLibrary.find_look_at_rotation(e,t); c=eas.spawn_actor_from_class(unreal.CameraActor,e,r); c.set_actor_label('TMP_Cam'); c.camera_component.set_field_of_view(float(f)); c.camera_component.set_editor_property('constrain_aspect_ratio',False); ues.set_level_viewport_camera_info(e,r); fn=D+n+'.png'
    if os.path.exists(fn): os.remove(fn)
    await asyncio.sleep(1.5); unreal.AutomationLibrary.take_high_res_screenshot(1280,720,fn,c,False,False,unreal.ComparisonTolerance.LOW,'',1.0)
    for _ in range(60):
        await asyncio.sleep(.25)
        if os.path.exists(fn) and os.path.getsize(fn)>1000: break
    await asyncio.sleep(.3); eas.destroy_actor(c); out.append((n,os.path.exists(fn)))
str(out)
