#!/bin/bash
# the rest of chain12 in small groups, Unreal fresh in between (memory). args: <log>
cd "$(dirname "$0")"; L="$1"; r(){ echo "== $(date +%H:%M:%S) ${*:2}" | cut -c1-150; timeout $(( $1 + 5 )) python mrun.py "${@:2:1}" "$1" "${@:3}" 2>&1 | cut -c1-900; }
again(){ bash mquit.sh | tail -1; for i in $(seq 1 40); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 1}else{exit 0}" && break; sleep 3; done; bash mstart.sh nolevel | tail -1; }
{ for k in "07 08 09" "10 11 12" "13 14 15" "16 17 18 19" "20 21 22" "23 24 25"; do again; r 900 u2_import.py $(for q in $k; do echo roads_$q; done) folder=Roads fall=0.3 df=0 fulluv=1 anylevel | cut -c1-160; done
again; r 300 u2_import.py fly_00 fly_18 fly_22 fly_23 fly_25 folder=Fly fall=0.3 df=0 fulluv=1 anylevel | cut -c1-160; r 600 u58_people.py P8 anylevel | tail -c 300; r 400 u60_people_static.py P8 anylevel | tail -c 300
again; r 300 u0_level.py anylevel; for g in Clutter Details Green Median Trees; do r 900 u10_instances.py $g; done; r 300 u62_people_place.py | tail -c 200; r 100 u94_warli.py; r 100 q_mats.py Purple Warli Materials/Lamps/ > "$L.mats"; r 100 q_solid.py; bash mquit.sh | tail -1; echo "CHAIN13 DONE $(date +%H:%M:%S)"; } > "$L" 2>&1
