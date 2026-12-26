#!/bin/bash
# after chain14: flyover paint without gaps, lamps by dark, new menus for the small first game, are the trees solid now. args: <log> <log of chain14>
cd "$(dirname "$0")"; L="$1"; r(){ echo "== $(date +%H:%M:%S) ${*:2}" | cut -c1-150; timeout $(( $1 + 5 )) python mrun.py "${@:2:1}" "$1" "${@:3}" 2>&1 | cut -c1-1500; }
for i in $(seq 1 400); do grep -q "CHAIN14 DONE" "$2" && break; sleep 4; done
{ for i in $(seq 1 20); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 1}else{exit 0}" && break; sleep 3; done; bash mstart.sh nolevel | tail -1
r 200 u5_mat_roads.py Fly_Paint anylevel | cut -c1-200; r 100 u96_home_hud.py anylevel; r 300 u0_level.py anylevel; r 200 u95_lamps_by_dark.py; r 100 q_solid.py; bash mquit.sh | tail -1; echo "CHAIN15 DONE $(date +%H:%M:%S)"; } > "$L" 2>&1
