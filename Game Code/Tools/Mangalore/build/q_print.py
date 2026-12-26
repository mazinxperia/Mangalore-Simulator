# Unreal: compiles exact copies of surfaces and keeps the compiler's files (Saved/ShaderDebugInfo), to find a shader by its fingerprint. The copies are deleted with "off". ARGS: material paths under /Game/ | off
import unreal,json,asyncio
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); c=lambda s: unreal.SystemLibrary.execute_console_command(w,s); eal=unreal.EditorAssetLibrary; o=[]; T='/Game/Mangalore/Temp_Print'
if 'off' in ARGS: o=[eal.does_directory_exist(T) and eal.delete_directory(T)]
else:
    [c(s) for s in('r.DumpShaderDebugInfo 1','r.DumpShaderDebugShortNames 1','r.ShaderCompiler.JobCache 0','r.ShaderCompiler.JobCacheDDC 0')]
    L=open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Saved/print_list.txt').read().split() if 'list' in ARGS else ['/Game/'+a for a in ARGS if a!='anylevel']
    for n in L:
        if eal.does_asset_exist(T+'/X_'+n.split('/')[-1]): continue
        m=eal.duplicate_asset(n,T+'/X_'+n.split('/')[-1])
        if m: isinstance(m,unreal.Material) and unreal.MaterialEditingLibrary.recompile_material(m); o.append(m.get_name())
        await asyncio.sleep(.1)
json.dumps(o)
