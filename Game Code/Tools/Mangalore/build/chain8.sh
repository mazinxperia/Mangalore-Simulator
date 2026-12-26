#!/bin/bash
# flyovers in two layers (a4_road_mesh.py layer=ground / layer=fly) into the city, then the road test. args: <log> <scratch>
cd "$(dirname "$0")"; export PYL="$2/pylib"; r(){ local t=$(date +%s); local o=$(timeout 600 python mrun.py "$@" 2>&1 | tail -c 500); echo "== $(date +%H:%M:%S) $1 ${*:3} $(( $(date +%s)-t ))s: $o" | cut -c1-600; }
{ r u2_import.py 200 fly_00 fly_18 fly_22 fly_23 fly_25 folder=Fly fall=0.3 df=0 fulluv=1 anylevel; r u2_import.py 500 roads_00 roads_18 roads_22 roads_23 roads_25 folder=Roads fall=0.3 df=0 fulluv=1 anylevel
timeout 300 bash mrestart.sh | tail -1; r u3_tiles.py 200 folder=Fly label=MG_Fly shadow=1; r u57_ground_tags.py 200; r u71_still_shadows.py 120; r u35_sweep.py 100; echo CHAIN8A
OUTJ="$2/fly.jpg" WID=1900 timeout 100 bash mshot.sh 2 "fa|330,2145,g+3|250,2190,53|75" "fb|470,2105,g+1.8|560,2128,55|80" "fc|-2700,3925,g+1.8|-2640,3925,g+2|75" "fd|-2560,3990,g+14|-2660,3895,14|65"; echo CHAIN8DONE; } > "$1" 2>&1
