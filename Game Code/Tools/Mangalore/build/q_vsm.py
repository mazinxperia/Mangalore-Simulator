# Unreal editor test: hides groups of things one after the other and takes a picture of the shadow counter each time (nothing is saved). ARGS: x y z yaw
import unreal,json,asyncio,os
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); w=ues.get_editor_world(); D=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Saved/Shots/'; c=lambda s: unreal.SystemLibrary.execute_console_command(w,s)
A=[(a,a.get_actor_label()) for a in eas.get_all_level_actors()]; ues.set_level_viewport_camera_info(unreal.Vector(-67200-250,-64600+150,90+200),unreal.Rotator(0,-4,-55)); [c(s) for s in('r.ShaderPrint 1','r.Shadow.Virtual.ShowStats 1','r.Shadow.Virtual.UseReceiverMaskDirectional 0')]
G=[('base',()),('ground',('MG_Ground',)),('trees',('MG_I_Trees','MG_I_YardTrees','MG_I_Median','MG_I_Extras','MG_I_Green','NSC_Plants')),('people',('MG_I_People','MG_I_Life','PEOPLE_','MG_Town')),('details',('MG_I_Details','MG_Birds','MG_I_Smoke')),('signs',('MG_Sign','MG_RoadSign')),('copies',('MG_I_',)),('nsc',('NSC_','GAME_'))]; H=[]; n={}
try:
    for k,P in G[:1]:
        q=[a for a,l in A if P and l.startswith(P) and a not in H]; [a.set_is_temporarily_hidden_in_editor(True) for a in q]; H+=q; n[k]=len(q); await asyncio.sleep(4.5); f=D+f'vsm_{k}.png'; os.path.exists(f) and os.remove(f); unreal.AutomationLibrary.take_high_res_screenshot(1280,720,f); await asyncio.sleep(2.5)
finally:
    [a.set_is_temporarily_hidden_in_editor(False) for a in H]; [c(s) for s in('r.Shadow.Virtual.ShowStats 0','r.ShaderPrint 0')]
json.dumps(n)
