#!/bin/bash
# saves what was really changed and closes the Unreal editor (never hundreds of meshes that Unreal only marked as changed)
cd "$(dirname "$0")"; cat > /tmp/q.py <<'Q'
import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); U=unreal.EditorLoadingAndSavingUtils
if '/Mangalore/' in w.get_path_name(): unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
D=list(U.get_dirty_content_packages()); P=[p for p in D if not p.get_name().startswith('/Engine/') and (len(D)<60 or '/Meshes/' not in p.get_name() and '/NorthernSky/' not in p.get_name() or '/NorthernSky/Player/' in p.get_name())]
P and U.save_packages(P,True); unreal.SystemLibrary.quit_editor(); 'closing, changed %d, saved %d'%(len(D),len(P))
Q
python mrun.py /tmp/q.py 40 anylevel; for i in $(seq 1 25); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 1}else{exit 0}" && { echo "closed after $i"; exit; }; sleep 2; done; echo "still open"
