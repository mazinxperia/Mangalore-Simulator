# Unreal: the whole user interface of the game (menus, settings, small map, big map, loading picture), all in /Game/Mangalore/UI. Runs the parts u86a to u86f one after the other; can run again and again.
# python mrun.py u86_ui.py 900 anylevel            everything
# ARGS: only=cf   only the parts c and f       man=on|off  the settings of the man go into BP_Man (nothing said = the variables that exist there)       menu=/Game/...  the menu level       pictures, surfaces  import and make them again
# Before it (only when places, icons or sounds change, without Unreal): a86_ui_data.py, a86_ui_icons.py, a86_ui_sounds.py with <pylib>
import unreal,ast,inspect,json,traceback
_B=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/Mangalore/build/'; _only=next((a[5:] for a in ARGS if a.startswith('only=')),'abcdef'); _R={}
for _f in('u86a_base','u86b_parts','u86c_apply','u86d_pages','u86e_screen','u86f_rules'):
    if _f[3] not in _only: continue
    try:
        _r=eval(compile(open(_B+_f+'.py',encoding='utf-8').read(),_f,'exec',flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT),globals())
        if inspect.iscoroutine(_r): await _r
        _R[_f]=dict(done=len(done),problems=log)
    except Exception as _e: _t=traceback.format_exc(); _R[_f]=dict(stopped=_t[:700]+' ... '+_t[-400:],problems=[str(x)[:900] for x in globals().get('log',[])][-6:]); break
json.dumps(_R,indent=0)
