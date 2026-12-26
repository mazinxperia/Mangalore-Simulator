#!/bin/bash
# the last, better versions of the free models: pictures (free/again_tex.json), shapes (free/again.json), then the groups of copies. Waits for chain13. args: <log> <log of chain13>
cd "$(dirname "$0")"; L="$1"; r(){ echo "== $(date +%H:%M:%S) ${*:2}" | cut -c1-150; timeout $(( $1 + 5 )) python mrun.py "${@:2:1}" "$1" "${@:3}" 2>&1 | cut -c1-500; }
again(){ bash mquit.sh | tail -1; for i in $(seq 1 40); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 1}else{exit 0}" && break; sleep 3; done; bash mstart.sh nolevel | tail -1; }
for i in $(seq 1 300); do grep -q "CHAIN13 DONE" "$2" && break; sleep 5; done
{ for i in $(seq 1 20); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 1}else{exit 0}" && break; sleep 3; done; bash mstart.sh nolevel | tail -1; T=($(python -c "import json;print(' '.join(json.load(open('../../../SourceFiles/Mangalore/free/again_tex.json'))))")); n=${#T[@]}; h=$(( (n+1)/2 ))
r 900 u87_free_surfaces.py "${T[@]:0:$h}" again anylevel; again; r 900 u87_free_surfaces.py "${T[@]:$h}" again anylevel; again
r 900 u2_import.py $(python -c "import json;print(' '.join('../free/glb/'+k for k in json.load(open('../../../SourceFiles/Mangalore/free/again.json'))))") folder=Free df=0 coll=none cards=0 anylevel | cut -c1-200; r 900 u91_free_setup.py anylevel; r 900 u92_picture_sizes.py anylevel
again; r 300 u0_level.py anylevel; for g in YardTrees Yards Street Shore Vehicles Life; do r 900 u10_instances.py $g; done; bash mquit.sh | tail -1; echo "CHAIN14 DONE $(date +%H:%M:%S)"; } > "$L" 2>&1
