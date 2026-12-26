#!/bin/bash
# start like the player (menu, first entry), then the hard test. args: <scratch> <secs> [city = start right in the city]
cd "$(dirname "$0")"; S="$1"; for i in $(seq 1 30); do tasklist //FI "IMAGENAME eq UnrealEditor.exe" //NH | grep -q Unreal || break; sleep 3; done
if [ "$3" == city ]; then bash startgame.sh "$S" > "$S/sg.log" 2>&1; else powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$S/runmenu.ps1" -extra "-RenderOffscreen -ResX=2560 -ResY=1600 -ForceRes"; sleep 28; python gwait.py 60; python g5_see.py "$S" wait=2 tap=Enter | tail -1; sleep 24; fi
python gwait.py 60; python stress.py "$2"; grep -a "GPU crash detected\|Shader Hash = \|Function = \|Bringing World /Game/Mangalore/Maps/Mangalore" ../../../Saved/Logs/NorthernSkyCity.log | tail -4 | cut -c1-150; date +%H:%M:%S
