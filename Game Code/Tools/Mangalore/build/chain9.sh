#!/bin/bash
# the prepared free models into Unreal and onto the map: surfaces, meshes, trunks, copies. args: <log> [first step 1..5]
cd "$(dirname "$0")"; L="$1"; F=${2:-1}; r(){ echo "== $(date +%H:%M:%S) $1 ${*:3}" | cut -c1-150; python mrun.py "$1" "$2" "${@:3}" 2>&1 | cut -c1-700; }
N=$(python -c "import json;print(' '.join('../free/glb/'+n for n in json.load(open('../../../SourceFiles/Mangalore/free/used.json'))))")
again(){ bash mquit.sh | tail -1; for i in $(seq 1 20); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 1}else{exit 0}" && break; sleep 3; done; bash mstart.sh nolevel | tail -1; }      # a fresh Unreal: long imports fill the memory
{ [ $F -le 1 ] && again; [ $F -le 1 ] && r u87_free_surfaces.py 1500 used anylevel; [ $F -le 2 ] && r u2_import.py 1500 $N folder=Free df=0 coll=none cards=0 anylevel; [ $F -le 3 ] && r u91_free_setup.py 1500 anylevel
[ $F -le 4 ] && again; r u0_level.py 300 anylevel; for g in Vehicles Median Extras Green YardTrees Trees Clutter Yards Street Life Details; do r u10_instances.py 900 $g; done; echo "CHAIN9 DONE $(date +%H:%M:%S)"; } > "$L" 2>&1
