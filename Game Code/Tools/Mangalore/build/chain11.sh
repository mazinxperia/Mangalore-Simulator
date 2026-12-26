#!/bin/bash
# waits until the editor is free, then: weathered flyover, bridge, ground, solid check of the vehicles. args: <log>
cd "$(dirname "$0")"; L="$1"; r(){ echo "== $(date +%H:%M:%S) ${*:2}" | cut -c1-150; timeout $(( $1 + 5 )) python mrun.py "${@:2:1}" "$1" "${@:3}" 2>&1 | cut -c1-700; }
{ for i in $(seq 1 200); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 1}else{exit 0}" && break; sleep 5; done; echo "free $(date +%H:%M:%S)"; bash mstart.sh nolevel | tail -1
r 300 u5_mat_roads.py Fly_Paint Bridge_Concrete anylevel; r 200 u6_mat_ground.py M_MG_Ground anylevel; bash mquit.sh | tail -1; echo "CHAIN11 DONE $(date +%H:%M:%S)"; } > "$L" 2>&1
