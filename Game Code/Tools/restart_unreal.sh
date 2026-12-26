#!/bin/bash
# saves the level, closes the Unreal that is open with this project, opens it again and waits until it answers
cd "$(dirname "$0")"; P="$(cygpath -w "$(cd .. && pwd)")"
cat > /tmp/q.py <<'Q'
import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True); unreal.SystemLibrary.quit_editor(); 'closing'
Q
python uerun.py /tmp/q.py 40 anylevel
for i in $(seq 1 30); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue | Where-Object { \$_.MainWindowTitle -like 'NorthernSkyCity*' -or \$_.MainWindowTitle -eq '' }){exit 1}else{exit 0}" && break; sleep 1; done
powershell.exe -NoProfile -Command "Start-Process -FilePath 'C:\Users\YOUR-NAME\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' -ArgumentList '\"$P\NorthernSkyCity.uproject\"'"; echo opened
