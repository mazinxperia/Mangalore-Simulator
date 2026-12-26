#!/bin/bash
# roads with straight lines, flyover paint, menus and sounds, people apart. args: <log>
cd "$(dirname "$0")"; L="$1"; r(){ echo "== $(date +%H:%M:%S) ${*:2}" | cut -c1-150; timeout $(( $1 + 5 )) python mrun.py "${@:2:1}" "$1" "${@:3}" 2>&1 | cut -c1-900; }
again(){ bash mquit.sh | tail -1; for i in $(seq 1 20); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 1}else{exit 0}" && break; sleep 3; done; bash mstart.sh nolevel | tail -1; }
{ bash mstart.sh nolevel | tail -1; r 60 u4_textures.py T_MG_Warli new anylevel; r 200 u5_mat_roads.py Fly_Paint anylevel; r 600 u86_ui.py anylevel only=ae surfaces; r 120 u86g_sound_groups.py anylevel
for k in "00 01 02 03 04 05 06" "07 08 09 10 11 12 13" "14 15 16 17 18 19" "20 21 22 23 24 25"; do r 900 u2_import.py $(for q in $k; do echo roads_$q; done) folder=Roads fall=0.3 df=0 fulluv=1 anylevel | cut -c1-160; done; r 300 u2_import.py fly_00 fly_18 fly_22 fly_23 fly_25 folder=Fly fall=0.3 df=0 fulluv=1 anylevel | cut -c1-160
again; r 300 u0_level.py anylevel; for g in Clutter Details Green Median Trees; do r 900 u10_instances.py $g; done; r 300 u62_people_place.py; r 100 u94_warli.py; r 100 q_mats.py Purple Warli Materials/Lamps/; r 100 q_solid.py; bash mquit.sh | tail -1; echo "CHAIN12 DONE $(date +%H:%M:%S)"; } > "$L" 2>&1
