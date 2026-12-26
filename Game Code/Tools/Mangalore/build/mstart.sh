#!/bin/bash
# starts Unreal with the project (if it is not open), waits until it answers, opens the Mangalore level (or stays with "nolevel")
cd "$(dirname "$0")"; P="$(cygpath -w "$(cd ../../.. && pwd)")"
powershell.exe -NoProfile -Command "Get-Process UnrealEditor -ErrorAction SilentlyContinue | Where-Object { \$_.MainWindowTitle -eq 'Error' } | Stop-Process -Confirm:\$false"      # DEADGAME: a crashed game keeps hanging with a window called Error
mkdir -p ../../../Saved/Autosaves_old; if ! powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 0}else{exit 1}"; then [ -f ../../../Saved/Autosaves/PackageRestoreData.json ] && mv -f ../../../Saved/Autosaves/PackageRestoreData.json "../../../Saved/Autosaves_old/restore_$(date +%s).json"; fi
powershell.exe -NoProfile -Command "if(-not (Get-Process UnrealEditor -ErrorAction SilentlyContinue)){ Start-Process -FilePath 'C:\Users\YOUR-NAME\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' -ArgumentList '\"$P\NorthernSkyCity.uproject\" -nosplash -ExecCmds=\"grass.Enable 0\"' -WindowStyle Minimized }"
(powershell.exe -NoProfile -ExecutionPolicy Bypass -File quiet.ps1 -secs 75 >/dev/null 2>&1 &)      # the user does not want Unreal over the whole screen
 echo "import unreal; 'awake'" > /tmp/w.py; for i in $(seq 1 90); do r=$(python mrun.py /tmp/w.py 20 anylevel 2>&1); [[ "$r" == *awake* ]] && break; sleep 3; done; echo "answer: $r after $i"
[ "$1" == nolevel ] || python mrun.py u0_level.py 400 anylevel
