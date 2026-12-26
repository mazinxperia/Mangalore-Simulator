#!/bin/bash
# models that came later: only the new ones are imported, then the groups of copies that changed. args: <log> <groups ...>
cd "$(dirname "$0")"; L="$1"; shift; r(){ echo "== $(date +%H:%M:%S) $1 ${*:3}" | cut -c1-150; python mrun.py "$1" "$2" "${@:3}" 2>&1 | cut -c1-500; }
N=$(python -c "import json,os;print(' '.join('../free/glb/'+k for k in json.load(open('../../../SourceFiles/Mangalore/free/used.json')) if not os.path.exists('../../../Content/Mangalore/Meshes/Free/'+k+'.uasset')))")
again(){ bash mquit.sh | tail -1; for i in $(seq 1 20); do powershell.exe -NoProfile -Command "if(Get-Process UnrealEditor -ErrorAction SilentlyContinue){exit 1}else{exit 0}" && break; sleep 3; done; bash mstart.sh nolevel | tail -1; }
{ r u87_free_surfaces.py 1500 used anylevel; [ -n "$N" ] && r u2_import.py 1500 $N folder=Free df=0 coll=none cards=0 anylevel; r u91_free_setup.py 1500 anylevel; r u92_picture_sizes.py 900 anylevel; again; r u0_level.py 300 anylevel; for g in "$@"; do r u10_instances.py 900 $g; done; bash mquit.sh | tail -1; echo "CHAIN10 DONE $(date +%H:%M:%S)"; } > "$L" 2>&1
