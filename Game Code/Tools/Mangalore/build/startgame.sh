#!/bin/bash
# starts the game without a window in the size of the real screen, but only when no Unreal is open (editor and game together need too much memory and lock each other's files). args: <scratch with rungame.ps1> [extra]
cd "$(dirname "$0")"; powershell.exe -NoProfile -Command "Get-Process UnrealEditor -ErrorAction SilentlyContinue | Where-Object { \$_.MainWindowTitle -eq 'Error' } | Stop-Process -Confirm:\$false"; ok=0;  for i in $(seq 1 35); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 1}else{exit 0}" && ok=1 && break; sleep 2; done
[ $ok == 1 ] || { echo "NOT STARTED: Unreal is still open"; exit 1; }
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$1/rungame.ps1" -extra "-RenderOffscreen -ResX=2560 -ResY=1600 -ForceRes $2"; sleep 25; timeout 45 python gwait.py 42
