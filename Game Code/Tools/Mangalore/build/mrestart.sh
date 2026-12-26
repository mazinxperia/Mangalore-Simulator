#!/bin/bash
# saves, closes the Unreal that belongs to this project, starts it again and opens the Mangalore level
cd "$(dirname "$0")"; cat > /tmp/q.py <<'Q'
import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if '/Mangalore/' in w.get_path_name(): unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True); unreal.SystemLibrary.quit_editor(); 'closing'
Q
python mrun.py /tmp/q.py 120 anylevel; for i in $(seq 1 60); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 1}else{exit 0}" && break; sleep 1; done; powershell.exe -NoProfile -Command "Get-Process UnrealEditor -ErrorAction SilentlyContinue | Stop-Process -Force"; sleep 2; bash mstart.sh "$1"
